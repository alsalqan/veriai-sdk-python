from veriai_sdk.models import CompatibilityConfig


def test_partner_preview_compatibility_is_frozen():
    compatibility = CompatibilityConfig()
    assert compatibility.sdk_api_version == "v1"
    assert compatibility.supported_service_api_versions == ("v1",)
    assert compatibility.supported_pcr_schema_versions == (1,)
    assert compatibility.supported_pcr_canonicalization_versions == (1,)
