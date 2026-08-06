from pathlib import Path

import pytest
from pydantic import ValidationError

from veriai_sdk.auth import (
    AuthenticationMaterial,
    MTLSCredentialsProvider,
)
from veriai_sdk.config import (
    SDKConfig,
    ServiceEndpoints,
    TLSConfig,
)


def test_tls_requires_exactly_one_trust_source():
    with pytest.raises(ValidationError):
        TLSConfig()
    with pytest.raises(ValidationError):
        TLSConfig(
            use_system_trust=True,
            trust_anchor=Path("ca.pem"),
        )
    assert TLSConfig(use_system_trust=True).use_system_trust
    assert TLSConfig(trust_anchor=Path("ca.pem")).trust_anchor


def test_no_tls_verification_disable_field_exists():
    assert "verify" not in TLSConfig.model_fields
    assert "verify" not in SDKConfig.model_fields


def test_mtls_material_requires_certificate_key_pair():
    with pytest.raises(ValidationError):
        AuthenticationMaterial(
            client_certificate=Path("client.pem")
        )


def test_private_key_and_provider_are_redacted_from_repr():
    material = AuthenticationMaterial(
        client_certificate=Path("client.pem"),
        client_private_key=Path("highly-secret-key.pem"),
    )
    provider = MTLSCredentialsProvider(material)
    config = SDKConfig(
        endpoints=ServiceEndpoints(
            authorization="https://authorization.example"
        ),
        tls=TLSConfig(use_system_trust=True),
        authentication_provider=provider,
    )
    assert "highly-secret-key.pem" not in repr(material)
    assert "MTLSCredentialsProvider" not in repr(config)


def test_configuration_is_immutable():
    config = TLSConfig(use_system_trust=True)
    with pytest.raises(ValidationError):
        config.use_system_trust = False
