"""Immutable validated SDK configuration."""

from __future__ import annotations

from pathlib import Path
import re

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.json_schema import SkipJsonSchema

from veriai_sdk.auth.credentials import AuthenticationProvider
from veriai_sdk.models.compatibility import CompatibilityConfig
from veriai_sdk.models.common import ServiceName


class ServiceEndpoints(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    identity_authority: str | None = None
    pki: str | None = None
    authorization: str | None = None
    trust_registry: str | None = None

    def endpoint_for(self, service: ServiceName) -> str | None:
        mapping = {
            ServiceName.IDENTITY: self.identity_authority,
            ServiceName.PKI: self.pki,
            ServiceName.AUTHORIZATION: self.authorization,
            ServiceName.TRUST_REGISTRY: self.trust_registry,
        }
        return mapping[service]


class TimeoutConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    connect_seconds: float = Field(default=5.0, gt=0)
    read_seconds: float = Field(default=30.0, gt=0)
    write_seconds: float = Field(default=30.0, gt=0)
    pool_seconds: float = Field(default=5.0, gt=0)


class RetryPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    maximum_attempts: int = Field(default=2, ge=1, le=5)
    initial_backoff_seconds: float = Field(default=0.25, ge=0)
    maximum_backoff_seconds: float = Field(default=2.0, ge=0)
    retry_http_statuses: tuple[int, ...] = (429, 502, 503, 504)

    @model_validator(mode="after")
    def validate_backoff(self) -> "RetryPolicy":
        if self.initial_backoff_seconds > self.maximum_backoff_seconds:
            raise ValueError("initial backoff exceeds maximum backoff")
        return self


class TLSConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    use_system_trust: bool = False
    trust_anchor: Path | None = None
    server_name: str | None = None

    @model_validator(mode="after")
    def require_trust(self) -> "TLSConfig":
        if self.use_system_trust == (self.trust_anchor is not None):
            raise ValueError(
                "select exactly one of system trust or an explicit trust anchor"
            )
        if self.server_name is not None:
            if self.trust_anchor is None or re.fullmatch(
                r"[a-z0-9](?:[a-z0-9.-]{0,251}[a-z0-9])?",
                self.server_name,
            ) is None:
                raise ValueError("explicit TLS server name is invalid")
        return self


class SDKConfig(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        arbitrary_types_allowed=True,
    )

    endpoints: ServiceEndpoints
    tls: TLSConfig
    authentication_provider: SkipJsonSchema[AuthenticationProvider] = Field(
        repr=False
    )
    timeouts: TimeoutConfig = TimeoutConfig()
    retry_policy: RetryPolicy = RetryPolicy()
    compatibility: CompatibilityConfig = CompatibilityConfig()
    user_agent: str = "veriai-sdk/0.8.0b3"
    sdk_version: str = "0.8.0b3"
    maximum_response_bytes: int = Field(default=1_048_576, ge=1)
