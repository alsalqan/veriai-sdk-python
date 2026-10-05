"""Credential-reference boundary with redacted representations."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping, Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict, Field, model_validator

from veriai_sdk.models.common import ServiceName


class AuthenticationMaterial(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    client_certificate: Path | None = None
    client_private_key: Path | None = Field(default=None, repr=False)
    headers: Mapping[str, str] = Field(default_factory=dict, repr=False)

    @model_validator(mode="after")
    def require_pair(self) -> "AuthenticationMaterial":
        if (self.client_certificate is None) != (
            self.client_private_key is None
        ):
            raise ValueError("mTLS certificate and key must be configured together")
        return self


@runtime_checkable
class AuthenticationProvider(Protocol):
    def prepare(
        self,
        *,
        service: ServiceName,
    ) -> AuthenticationMaterial: ...

    def refresh(
        self,
        *,
        service: ServiceName,
    ) -> AuthenticationMaterial: ...
