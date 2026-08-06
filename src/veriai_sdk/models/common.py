"""Service-neutral SDK models."""

from __future__ import annotations

from enum import Enum
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


ReasonCode = Annotated[
    str,
    StringConstraints(pattern=r"^[a-z0-9_]{1,64}$"),
]
Sha256Hex = Annotated[
    str,
    StringConstraints(pattern=r"^[0-9a-f]{64}$"),
]


class ServiceName(str, Enum):
    IDENTITY = "identity"
    PKI = "pki"
    AUTHORIZATION = "authorization"
    TRUST_REGISTRY = "trust_registry"


class ErrorDetail(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    code: ReasonCode
    message: str = Field(max_length=256)
    retryable: bool


class ErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    api_version: str
    error: ErrorDetail
    correlation_id: UUID
