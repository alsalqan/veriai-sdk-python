"""Explicit certificate trust and optional governed BTR evidence evaluation."""
from enum import Enum
from pathlib import Path
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from veriai_sdk.exceptions import CertificateStatusError, CertificateValidationError, TrustVerificationError
from veriai_sdk.pki import CertificateStatusClient, IssuedCertificate, evaluate_issued_certificate, verify_trusted_certificate_chain
from veriai_sdk.trust_registry import PublicationState, PublicationStatusResponse

class BTREvidenceRequirement(str, Enum):
    NOT_REQUIRED = "not_required"
    REQUIRED = "required"

class TrustVerificationResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    certificate_trusted: bool
    local_certificate_valid: bool
    certificate_key_match: bool
    chain_valid: bool
    trust_anchor_valid: bool
    identity_san_spiffe_valid: bool
    profile_valid: bool
    authoritative_status_valid: bool
    authoritative_fingerprint_match: bool
    authoritative_identity_match: bool
    btr_evidence_required: bool
    btr_evidence_valid: bool | None
    trusted: bool
    failed_checks: tuple[str, ...]
    certificate_fingerprint_sha256: str

def evaluate_agent_trust(*, issued: IssuedCertificate, key_path: Path,
    agent_id: str, organization_id: str, status_client: CertificateStatusClient,
    btr_requirement: BTREvidenceRequirement,
    btr_evidence: PublicationStatusResponse | None = None,
    expected_btr_publication_request_id: UUID | None = None,
    trust_anchor_pem: bytes | None = None) -> TrustVerificationResult:
    if not isinstance(btr_requirement, BTREvidenceRequirement):
        raise ValueError("btr_requirement_invalid")
    local = evaluate_issued_certificate(certificate_pem=issued.certificate_pem.encode("ascii"),
        chain_pem=issued.certificate_chain_pem.encode("ascii"), key_path=key_path,
        agent_id=agent_id, organization_id=organization_id)
    failures = list(local.failed_checks)
    anchor_valid = False
    if trust_anchor_pem is None:
        failures.append("certificate_trust_anchor_required")
    else:
        try:
            verify_trusted_certificate_chain(certificate_pem=issued.certificate_pem.encode("ascii"),
                chain_pem=issued.certificate_chain_pem.encode("ascii"), trust_anchor_pem=trust_anchor_pem)
            anchor_valid = True
        except (CertificateValidationError, UnicodeError):
            failures.append("certificate_trust_anchor_invalid")
    status_valid = fingerprint_match = identity_match = False
    try:
        status = status_client.resolve(local.fingerprint_sha256)
        status_valid = status.certificate_status.value == "Active"
        fingerprint_match = status.fingerprint_sha256 == local.fingerprint_sha256 == issued.certificate_fingerprint_sha256
        identity_match = status.agent_id == agent_id and status.canonical_spiffe_id == f"spiffe://iveritech.com/agent/{organization_id}/{agent_id}"
        if not status_valid: failures.append("certificate_status_not_active")
        if not fingerprint_match: failures.append("certificate_status_fingerprint_mismatch")
        if not identity_match: failures.append("certificate_status_identity_mismatch")
    except CertificateStatusError:
        failures.append("certificate_status_unavailable")
    certificate_trusted = local.local_certificate_valid and anchor_valid and status_valid and fingerprint_match and identity_match
    required = btr_requirement is BTREvidenceRequirement.REQUIRED
    btr_valid: bool | None = None
    if required:
        btr_valid = False
        if btr_evidence is None:
            failures.append("btr_evidence_required_but_missing")
        elif not isinstance(btr_evidence, PublicationStatusResponse):
            failures.append("btr_evidence_invalid")
        elif expected_btr_publication_request_id is None:
            failures.append("btr_evidence_correlation_required")
        elif (btr_evidence.publication_request_id != expected_btr_publication_request_id
              or btr_evidence.publication.publication_request_id != expected_btr_publication_request_id):
            failures.append("btr_evidence_mismatch")
        elif btr_evidence.publication.state != PublicationState.CONFIRMED.value:
            failures.append("btr_evidence_not_confirmed")
        else:
            # The status projection has no authoritative certificate/chain binding.
            # A matching request ID alone must never establish required trust.
            failures.append("btr_authoritative_binding_unavailable")
    trusted = certificate_trusted and (not required or btr_valid is True)
    return TrustVerificationResult(certificate_trusted=certificate_trusted,
        local_certificate_valid=local.local_certificate_valid,
        certificate_key_match=local.key_matches, chain_valid=local.chain_valid, trust_anchor_valid=anchor_valid,
        identity_san_spiffe_valid=local.identity_valid, profile_valid=local.profile_valid,
        authoritative_status_valid=status_valid,
        authoritative_fingerprint_match=fingerprint_match,
        authoritative_identity_match=identity_match,
        btr_evidence_required=required, btr_evidence_valid=btr_valid,
        trusted=trusted, failed_checks=tuple(failures),
        certificate_fingerprint_sha256=local.fingerprint_sha256)

def verify_agent_trust(*, issued: IssuedCertificate, key_path: Path,
    agent_id: str, organization_id: str, status_client: CertificateStatusClient,
    btr_requirement: BTREvidenceRequirement,
    btr_evidence: PublicationStatusResponse | None = None,
    expected_btr_publication_request_id: UUID | None = None,
    trust_anchor_pem: bytes | None = None) -> TrustVerificationResult:
    result = evaluate_agent_trust(issued=issued, key_path=key_path,
        agent_id=agent_id, organization_id=organization_id,
        status_client=status_client, btr_requirement=btr_requirement,
        btr_evidence=btr_evidence,
        expected_btr_publication_request_id=expected_btr_publication_request_id,
        trust_anchor_pem=trust_anchor_pem)
    if not result.trusted:
        raise TrustVerificationError("agent_trust_verification_failed",
            "Required VeriAIAgents trust evidence failed closed",
            verification_result=result)
    return result

__all__ = ["BTREvidenceRequirement", "TrustVerificationResult", "evaluate_agent_trust", "verify_agent_trust"]
