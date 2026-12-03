import veriai_sdk
import veriai_sdk.identity
import veriai_sdk.pki


def test_public_version_and_authorization_exports():
    assert veriai_sdk.__version__ == "0.8.0b3"
    assert "AuthorizationClient" in veriai_sdk.__all__


def test_deferred_clients_are_not_exported():
    assert "IdentityClient" not in veriai_sdk.__all__
    assert "PKIClient" not in veriai_sdk.__all__
    assert "TrustRegistryClient" in veriai_sdk.__all__
    assert hasattr(veriai_sdk, "TrustRegistryClient")
    assert not hasattr(veriai_sdk.identity, "IdentityClient")
    assert not hasattr(veriai_sdk.pki, "PKIClient")
