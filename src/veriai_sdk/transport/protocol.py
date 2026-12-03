"""Transport-neutral synchronous request contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Protocol
from uuid import UUID

from veriai_sdk.models.common import ServiceName


@dataclass(frozen=True, slots=True)
class OperationMetadata:
    name: str
    retryable_after_response: bool = False
    ambiguous_after_transmission: bool = True
    maximum_attempts: int | None = None
    retry_timeout: bool = False
    success_statuses: tuple[int, ...] = (200,)


@dataclass(frozen=True, slots=True)
class TransportResponse:
    status_code: int
    headers: Mapping[str, str]
    json_body: object


class SyncTransport(Protocol):
    def request(
        self,
        *,
        service: ServiceName,
        method: str,
        path: str,
        json_body: Mapping[str, object] | None,
        correlation_id: UUID | None,
        operation: OperationMetadata,
    ) -> TransportResponse: ...
