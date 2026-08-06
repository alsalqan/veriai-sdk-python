"""Frozen Authorization v1 wire models."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, UUID4, field_validator


class AuthorizationDecision(str, Enum):
    ALLOW = "ALLOW"
    DENY = "DENY"


class AuthorizationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    target: str
    action: str
    correlation_id: UUID4 | None = None

    @field_validator("correlation_id", mode="before")
    @classmethod
    def require_canonical_uuid4(cls, value: object) -> object:
        if value is None:
            return value
        if not isinstance(value, str):
            raise ValueError("correlation_id must be canonical UUIDv4")
        parsed = UUID(value)
        if parsed.version != 4 or str(parsed) != value:
            raise ValueError("correlation_id must be canonical UUIDv4")
        return value


class AuthorizationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    decision_id: UUID4
    correlation_id: UUID4
    decided_at: datetime
    decision: AuthorizationDecision
    agent_id: str
    identity_id: str
    identity_version: int
    spiffe_id: str
    lifecycle_status: str
    target: str
    requested_action: str
    matched_scope: str | None
    reason_code: str
    policy_version: str
    authoritative_resolved_at: datetime

    @field_validator("decided_at", "authoritative_resolved_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamp must be timezone-aware")
        return value
