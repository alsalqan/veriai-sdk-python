"""Typed frozen Partner Preview enrollment contracts."""
from datetime import datetime
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from veriai_sdk.models import Sha256Hex

class EnrollmentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    agent_id: str
    display_name: str
    organization_id: str
    requested_capability_ids: tuple[str, ...] = ()
    csr_pem: str = Field(repr=False)
    client_request_id: UUID

class EnrollmentResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    enrollment_request_id: UUID
    client_request_id: UUID
    organization_id: str
    requested_agent_id: str
    requested_display_name: str
    identity_id: UUID
    identity_version: int
    proposed_spiffe_id: str
    status: str
    csr_sha256: Sha256Hex
    public_key_sha256: Sha256Hex
    requested_capability_ids: tuple[str, ...]
    created_at: datetime

class CertificationStatus(EnrollmentResponse):
    pass
