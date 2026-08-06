"""Synchronous Authorization Partner Preview client."""

from __future__ import annotations

from pydantic import ValidationError

from veriai_sdk.authorization.models import (
    AuthorizationRequest,
    AuthorizationResponse,
)
from veriai_sdk.exceptions import ProtocolError
from veriai_sdk.models.common import ServiceName
from veriai_sdk.transport.protocol import (
    OperationMetadata,
    SyncTransport,
)


class AuthorizationClient:
    def __init__(self, transport: SyncTransport) -> None:
        self._transport = transport

    def authorize(
        self,
        request: AuthorizationRequest,
    ) -> AuthorizationResponse:
        response = self._transport.request(
            service=ServiceName.AUTHORIZATION,
            method="POST",
            path="/api/v1/authorization/decisions",
            json_body=request.model_dump(
                mode="json",
                exclude_none=True,
            ),
            correlation_id=request.correlation_id,
            operation=OperationMetadata(
                name="authorization.authorize",
                retryable_after_response=False,
                ambiguous_after_transmission=True,
            ),
        )
        try:
            return AuthorizationResponse.model_validate(
                response.json_body
            )
        except ValidationError as exc:
            raise ProtocolError(
                "authorization_response_invalid",
                "The Authorization response is invalid",
                service=ServiceName.AUTHORIZATION,
                operation="authorization.authorize",
                correlation_id=request.correlation_id,
            ) from exc
