"""Synchronous Blockchain Trust Registry Partner Preview client."""

from __future__ import annotations

import re
from uuid import UUID

from pydantic import ValidationError

from veriai_sdk.exceptions import (
    ConfigurationError,
    ProtocolError,
    TransportError,
)
from veriai_sdk.models.common import ServiceName
from veriai_sdk.transport.protocol import (
    OperationMetadata,
    SyncTransport,
)
from veriai_sdk.trust_registry.models import (
    PUBLICATION_RESPONSE_ADAPTER,
    PublicationResponse,
    PublicationStatusResponse,
    PublishTrustRequest,
)


_PUBLICATION_DIGEST = re.compile(r"^[0-9a-f]{64}$")


class TrustRegistryClient:
    def __init__(self, transport: SyncTransport) -> None:
        self._transport = transport

    def publish(
        self,
        request: PublishTrustRequest,
    ) -> PublicationResponse:
        response = self._transport.request(
            service=ServiceName.TRUST_REGISTRY,
            method="POST",
            path="/api/v1/trust/publications",
            json_body=request.model_dump(mode="json"),
            correlation_id=None,
            operation=OperationMetadata(
                name="trust_registry.publish",
                retryable_after_response=True,
                ambiguous_after_transmission=True,
                maximum_attempts=2,
                retry_timeout=True,
            ),
        )
        return self._parse_publication(
            response.json_body,
            operation="trust_registry.publish",
        )

    def get_status(
        self,
        *,
        publication_request_id: UUID,
    ) -> PublicationStatusResponse | None:
        request_id = _canonical_uuid(
            publication_request_id,
            field="publication_request_id",
        )
        try:
            response = self._transport.request(
                service=ServiceName.TRUST_REGISTRY,
                method="GET",
                path=(
                    "/api/v1/trust/publications?publication_request_id="
                    f"{request_id}&limit=1"
                ),
                json_body=None,
                correlation_id=None,
                operation=OperationMetadata(
                    name="trust_registry.get_status",
                    retryable_after_response=True,
                    ambiguous_after_transmission=False,
                    retry_timeout=True,
                ),
            )
        except TransportError as exc:
            if (
                exc.status_code == 404
                and exc.reason_code == "publication_not_found"
            ):
                return None
            raise
        try:
            payload = response.json_body
            if isinstance(payload, dict) and set(payload) == {
                "api_version", "publication_request_id", "publication_digest", "publication"
            }:
                return PublicationStatusResponse.model_validate(payload)
            if not isinstance(payload, dict) or set(payload) != {"api_version", "items", "page"}:
                raise ValueError
            items = payload["items"]
            if not isinstance(items, list) or len(items) > 1:
                raise ValueError
            if not items:
                return None
            item = items[0]
            state = item["publication_state"]
            publication: dict[str, object] = {
                "publication_request_id": item["publication_request_id"], "state": state
            }
            if state in {"Failed", "ReconciliationRequired"}:
                publication["reason_code"] = item["reason_code"]
            elif state == "Submitted":
                publication["ledger_transaction_reference"] = item["ledger_transaction_reference"]
            elif state == "Confirmed":
                evidence = item["ledger_evidence"]
                publication["ledger_transaction_reference"] = evidence["transaction_reference"]
                publication["confirmation_evidence_sha256"] = evidence["evidence_sha256"]
            return PublicationStatusResponse.model_validate({
                "api_version": "v1", "publication_request_id": item["publication_request_id"],
                "publication_digest": item["publication_digest"], "publication": publication,
            })
        except (ValidationError, KeyError, TypeError, ValueError) as exc:
            raise ProtocolError(
                "publication_status_response_invalid",
                "The BTR publication status response is invalid",
                service=ServiceName.TRUST_REGISTRY,
                operation="trust_registry.get_status",
            ) from exc

    def reconcile(
        self,
        *,
        publication_digest: str,
    ) -> PublicationResponse | None:
        digest = _validated_digest(publication_digest)
        try:
            response = self._transport.request(
                service=ServiceName.TRUST_REGISTRY,
                method="POST",
                path=(
                    "/api/v1/trust/publications/by-digest/"
                    f"{digest}/reconcile"
                ),
                json_body=None,
                correlation_id=None,
                operation=OperationMetadata(
                    name="trust_registry.reconcile",
                    retryable_after_response=True,
                    ambiguous_after_transmission=False,
                    retry_timeout=True,
                ),
            )
        except TransportError as exc:
            if (
                exc.status_code == 404
                and exc.reason_code == "publication_not_found"
            ):
                return None
            raise
        return self._parse_publication(
            response.json_body,
            operation="trust_registry.reconcile",
        )

    @staticmethod
    def _parse_publication(
        payload: object,
        *,
        operation: str,
    ) -> PublicationResponse:
        try:
            return PUBLICATION_RESPONSE_ADAPTER.validate_python(payload)
        except ValidationError as exc:
            raise ProtocolError(
                "publication_response_invalid",
                "The BTR publication response is invalid",
                service=ServiceName.TRUST_REGISTRY,
                operation=operation,
            ) from exc


def _canonical_uuid(value: UUID, *, field: str) -> str:
    if not isinstance(value, UUID):
        raise ConfigurationError(
            f"{field}_invalid",
            f"{field} must be a UUID",
            service=ServiceName.TRUST_REGISTRY,
        )
    rendered = str(value)
    if UUID(rendered) != value or rendered.lower() != rendered:
        raise ConfigurationError(
            f"{field}_invalid",
            f"{field} must be canonical lowercase UUID text",
            service=ServiceName.TRUST_REGISTRY,
        )
    return rendered


def _validated_digest(value: str) -> str:
    if (
        not isinstance(value, str)
        or _PUBLICATION_DIGEST.fullmatch(value) is None
    ):
        raise ConfigurationError(
            "publication_digest_invalid",
            "publication_digest must be 64 lowercase hexadecimal characters",
            service=ServiceName.TRUST_REGISTRY,
        )
    return value
