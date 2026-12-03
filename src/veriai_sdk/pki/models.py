"""Typed certificate, status, and verification models."""
from datetime import datetime
from enum import Enum
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from veriai_sdk.models import Sha256Hex

class AuthoritativeCertificateState(str, Enum):
    ACTIVE = "Active"
    REVOKED = "Revoked"
    EXPIRED = "Expired"
    SUPERSEDED = "Superseded"

class CertificateMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    enrollment_request_id: UUID
    status: Literal["CertificateIssued"]
    certificate_generation: int
    certificate_serial_hex: str
    certificate_fingerprint_sha256: Sha256Hex

class CertificateChain(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    pem: str

class IssuedCertificate(CertificateMetadata):
    certificate_pem: str
    certificate_chain_pem: str

    @property
    def chain(self) -> CertificateChain:
        return CertificateChain(pem=self.certificate_chain_pem)

class CertificateStatus(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    certificate_id: UUID
    fingerprint_sha256: Sha256Hex
    agent_id: str
    identity_id: UUID
    identity_version: int
    canonical_spiffe_id: str
    certificate_status: AuthoritativeCertificateState
    valid_from: datetime
    valid_until: datetime
    status_version: int
    resolved_at: datetime

class LocalCertificateVerification(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    fingerprint_sha256: Sha256Hex
    local_certificate_valid: bool
    key_matches: bool
    validity_days: int
    chain_valid: bool
    identity_valid: bool
    profile_valid: bool
    failed_checks: tuple[str, ...] = ()
