"""Wire and canonical-evidence compatibility metadata."""

from pydantic import BaseModel, ConfigDict


class CompatibilityConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    sdk_api_version: str = "v1"
    supported_service_api_versions: tuple[str, ...] = ("v1",)
    supported_pcr_schema_versions: tuple[int, ...] = (1,)
    supported_pcr_canonicalization_versions: tuple[int, ...] = (1,)
