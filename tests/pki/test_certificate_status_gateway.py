from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID, uuid4

import httpx
import pytest

from veriai_sdk.auth import AuthenticationMaterial, MTLSCredentialsProvider
from veriai_sdk.config import SDKConfig, ServiceEndpoints, TLSConfig
from veriai_sdk.exceptions import (
    AuthenticationError,
    CertificateStatusError,
    ProtocolError,
    TransportError,
)
from veriai_sdk.models import ServiceName
from veriai_sdk.pki import CertificateStatusClient
from veriai_sdk.transport import SyncHTTPTransport, TransportResponse
from veriai_sdk.transport import http as http_transport


EXTERNAL_STATUS_PATH = "/api/v2/certificate-status/resolve"
INTERNAL_STATUS_PATH = "/" + "internal/v1/certificate-status/resolve"
FINGERPRINT = "a" * 64
AGENT_ID = "partner-agent-01"
SPIFFE_ID = "spiffe://iveritech.com/agent/preview-partner/partner-agent-01"


def valid_status_response() -> dict[str, object]:
    now = datetime.now(UTC)
    return {
        "certificate_id": str(uuid4()),
        "fingerprint_sha256": FINGERPRINT,
        "agent_id": AGENT_ID,
        "identity_id": str(uuid4()),
        "identity_version": 1,
        "canonical_spiffe_id": SPIFFE_ID,
        "certificate_status": "Active",
        "valid_from": now.isoformat(),
        "valid_until": (now + timedelta(days=365)).isoformat(),
        "status_version": 1,
        "resolved_at": now.isoformat(),
    }


class RecordingTransport:
    def __init__(self, response: object) -> None:
        self.response = response
        self.calls: list[dict[str, object]] = []

    def request(self, **kwargs: object) -> TransportResponse:
        self.calls.append(kwargs)
        return TransportResponse(200, {}, self.response)


def test_partner_status_uses_only_external_namespace_and_frozen_request() -> None:
    transport = RecordingTransport(valid_status_response())
    result = CertificateStatusClient(transport).resolve(FINGERPRINT)

    assert result.certificate_status.value == "Active"
    assert len(transport.calls) == 1
    call = transport.calls[0]
    assert call["service"] is ServiceName.PKI
    assert call["method"] == "POST"
    assert call["path"] == EXTERNAL_STATUS_PATH
    assert call["path"] != INTERNAL_STATUS_PATH
    body = call["json_body"]
    assert isinstance(body, dict)
    assert set(body) == {
        "protocol_version",
        "request_id",
        "requested_at",
        "fingerprint_sha256",
    }
    assert body["protocol_version"] == "VERIAI_CERT_STATUS_PROTOCOL_V1"
    assert body["fingerprint_sha256"] == FINGERPRINT
    UUID(str(body["request_id"]))
    assert datetime.fromisoformat(str(body["requested_at"]).replace("Z", "+00:00")).tzinfo is not None


@pytest.mark.parametrize("field", tuple(valid_status_response()))
def test_missing_status_response_field_fails_closed(field: str) -> None:
    response = valid_status_response()
    response.pop(field)
    with pytest.raises(ProtocolError, match="frozen contract"):
        CertificateStatusClient(RecordingTransport(response)).resolve(FINGERPRINT)


def test_extra_status_response_field_fails_closed() -> None:
    response = valid_status_response() | {"certificate_serial": "secret-internal-field"}
    with pytest.raises(ProtocolError, match="frozen contract"):
        CertificateStatusClient(RecordingTransport(response)).resolve(FINGERPRINT)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("fingerprint_sha256", "invalid"),
        ("certificate_status", "Unknown"),
        ("certificate_id", "not-a-uuid"),
        ("identity_id", "not-a-uuid"),
        ("valid_from", "not-a-timestamp"),
        ("resolved_at", "not-a-timestamp"),
    ],
)
def test_invalid_status_response_field_fails_closed(field: str, value: str) -> None:
    response = valid_status_response()
    response[field] = value
    with pytest.raises(ProtocolError, match="frozen contract"):
        CertificateStatusClient(RecordingTransport(response)).resolve(FINGERPRINT)


def status_config() -> SDKConfig:
    return SDKConfig(
        endpoints=ServiceEndpoints(pki="https://status.partner.example"),
        tls=TLSConfig(trust_anchor=Path("/run/trust/partner-gateway-ca.pem")),
        authentication_provider=MTLSCredentialsProvider(
            AuthenticationMaterial(
                client_certificate=Path("/run/credentials/status-client.pem"),
                client_private_key=Path(
                    "/run/credentials/do-not-disclose-status-client-key.pem"
                ),
            )
        ),
    )


def mock_client_factory(handler):
    def create(service, sdk_config, material):
        assert service is ServiceName.PKI
        assert sdk_config.tls.trust_anchor == Path(
            "/run/trust/partner-gateway-ca.pem"
        )
        assert material.client_certificate == Path(
            "/run/credentials/status-client.pem"
        )
        assert material.client_private_key == Path(
            "/run/credentials/do-not-disclose-status-client-key.pem"
        )
        return httpx.Client(
            base_url="https://status.partner.example",
            transport=httpx.MockTransport(handler),
            follow_redirects=False,
        )

    return create


def test_partner_status_uses_existing_mtls_and_explicit_server_trust() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            200,
            headers={"content-type": "application/json"},
            json=valid_status_response(),
        )

    config = status_config()
    transport = SyncHTTPTransport(
        config,
        client_factory=mock_client_factory(handler),
    )
    result = CertificateStatusClient(transport).resolve(FINGERPRINT)

    assert result.certificate_status.value == "Active"
    assert requests[0].url.path == EXTERNAL_STATUS_PATH
    assert "do-not-disclose-status-client-key.pem" not in repr(config)


def test_default_transport_projects_mtls_trust_and_disables_redirects(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, object] = {}

    def capture_client(**kwargs: object) -> object:
        captured.update(kwargs)
        return object()

    monkeypatch.setattr(http_transport.httpx, "Client", capture_client)
    config = status_config()
    material = config.authentication_provider.prepare(service=ServiceName.PKI)
    http_transport._default_client(ServiceName.PKI, config, material)

    assert captured["base_url"] == "https://status.partner.example"
    assert captured["verify"] == "/run/trust/partner-gateway-ca.pem"
    assert captured["cert"] == (
        "/run/credentials/status-client.pem",
        "/run/credentials/do-not-disclose-status-client-key.pem",
    )
    assert captured["follow_redirects"] is False
    assert "do-not-disclose-status-client-key.pem" not in repr(captured["headers"])


@pytest.mark.parametrize("status_code", [401, 403, 404, 429, 502, 503])
def test_gateway_errors_are_governed_and_sanitized(status_code: int) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        del request
        return httpx.Response(
            status_code,
            headers={"content-type": "application/json"},
            json={"detail": "partner_gateway_request_failed"},
        )

    client = CertificateStatusClient(
        SyncHTTPTransport(
            status_config(),
            client_factory=mock_client_factory(handler),
        )
    )
    expected_error = AuthenticationError if status_code == 401 else CertificateStatusError
    with pytest.raises(expected_error) as captured:
        client.resolve(FINGERPRINT)
    assert captured.value.status_code == status_code
    assert "do-not-disclose-status-client-key.pem" not in repr(captured.value)
    if status_code == 401:
        assert captured.value.__cause__ is None
    else:
        assert isinstance(captured.value.__cause__, TransportError)


@pytest.mark.parametrize(
    ("content_type", "content"),
    [
        ("text/plain", b"{}"),
        ("application/json", b"not-json"),
    ],
)
def test_malformed_gateway_response_fails_closed(
    content_type: str,
    content: bytes,
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        del request
        return httpx.Response(
            200,
            headers={"content-type": content_type},
            content=content,
        )

    client = CertificateStatusClient(
        SyncHTTPTransport(
            status_config(),
            client_factory=mock_client_factory(handler),
        )
    )
    with pytest.raises(ProtocolError):
        client.resolve(FINGERPRINT)
