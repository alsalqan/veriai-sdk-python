from pydantic import BaseModel, ConfigDict


class Capability(BaseModel):
    model_config=ConfigDict(extra="forbid",frozen=True)
    capability_id:str
    display_name:str
    description:str
    catalog_version:str
    enabled:bool


class CapabilityCatalog(BaseModel):
    model_config=ConfigDict(extra="forbid",frozen=True)
    capabilities:tuple[Capability,...]
