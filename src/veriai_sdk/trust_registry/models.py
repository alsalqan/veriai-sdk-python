"""Frozen Batch 5 and BTR-A1 public wire models."""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    TypeAdapter,
)

from veriai_sdk.models.common import ErrorResponse, ReasonCode, Sha256Hex


CanonicalSourceEvidenceId = Annotated[
    str,
    StringConstraints(
        pattern=(
            r"^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-"
            r"[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
        )
    ),
]


class PublicationEventType(str, Enum):
    CERTIFICATE_ISSUED = "CertificateIssued"
    CERTIFICATE_REVOKED = "CertificateRevoked"
    CERTIFICATE_SUPERSEDED = "CertificateSuperseded"


class PublicationState(str, Enum):
    REQUESTED = "Requested"
    REJECTED = "Rejected"
    NOT_CONFIGURED = "NotConfigured"
    SUBMITTED = "Submitted"
    CONFIRMED = "Confirmed"
    FAILED = "Failed"
    RECONCILIATION_REQUIRED = "ReconciliationRequired"


class PublishTrustRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    publication_request_id: UUID
    source_evidence_id: CanonicalSourceEvidenceId
    event_type: PublicationEventType


class RequestedPublicationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    publication_request_id: UUID
    state: Literal["Requested"]


class NonSuccessPublicationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    publication_request_id: UUID
    state: Literal[
        "Rejected",
        "NotConfigured",
        "Failed",
        "ReconciliationRequired",
    ]
    reason_code: ReasonCode


class SubmittedPublicationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    publication_request_id: UUID
    state: Literal["Submitted"]
    ledger_transaction_reference: str = Field(min_length=1, max_length=256)


class ConfirmedPublicationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    publication_request_id: UUID
    state: Literal["Confirmed"]
    ledger_transaction_reference: str = Field(min_length=1, max_length=256)
    confirmation_evidence_sha256: Sha256Hex


PublicationResponse = Annotated[
    RequestedPublicationResponse
    | NonSuccessPublicationResponse
    | SubmittedPublicationResponse
    | ConfirmedPublicationResponse,
    Field(discriminator="state"),
]
PUBLICATION_RESPONSE_ADAPTER: TypeAdapter[PublicationResponse] = TypeAdapter(PublicationResponse)


class PublicationStatusResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    api_version: Literal["v1"]
    publication_request_id: UUID
    publication_digest: Sha256Hex
    publication: PublicationResponse


__all__ = [
    "ConfirmedPublicationResponse",
    "ErrorResponse",
    "NonSuccessPublicationResponse",
    "PUBLICATION_RESPONSE_ADAPTER",
    "PublicationEventType",
    "PublicationResponse",
    "PublicationState",
    "PublicationStatusResponse",
    "PublishTrustRequest",
    "RequestedPublicationResponse",
    "SubmittedPublicationResponse",
]
