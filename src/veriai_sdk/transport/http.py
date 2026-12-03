"""Synchronous HTTP transport with mandatory TLS and bounded retries."""

from __future__ import annotations

from collections.abc import Callable
import json
from pathlib import Path
import time
from typing import Mapping
from uuid import UUID, uuid4

import httpx
from pydantic import ValidationError

from veriai_sdk.auth.credentials import AuthenticationMaterial
from veriai_sdk.config.models import SDKConfig
from veriai_sdk.exceptions import (
    AmbiguousOutcomeError,
    AuthenticationError,
    ConfigurationError,
    ProtocolError,
    TimeoutError,
    TransportError,
)
from veriai_sdk.models.common import ErrorResponse, ServiceName
from veriai_sdk.transport.protocol import (
    OperationMetadata,
    TransportResponse,
)
from veriai_sdk.transport.retry import backoff_seconds


ClientFactory = Callable[
    [ServiceName, SDKConfig, AuthenticationMaterial],
    httpx.Client,
]


class SyncHTTPTransport:
    def __init__(
        self,
        config: SDKConfig,
        *,
        client_factory: ClientFactory | None = None,
        sleeper: Callable[[float], None] = time.sleep,
    ) -> None:
        self._config = config
        self._client_factory = client_factory or _default_client
        self._sleeper = sleeper
        self._clients: dict[ServiceName, httpx.Client] = {}

    def request(
        self,
        *,
        service: ServiceName,
        method: str,
        path: str,
        json_body: Mapping[str, object] | None,
        correlation_id: UUID | None,
        operation: OperationMetadata,
    ) -> TransportResponse:
        correlation = correlation_id or uuid4()
        body = (
            None
            if json_body is None
            else json.dumps(
                json_body,
                ensure_ascii=True,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("utf-8")
        )
        headers = {
            "Accept": "application/json",
            "X-VeriAI-Correlation-ID": str(correlation),
        }
        if body is not None:
            headers["Content-Type"] = "application/json"

        policy = self._config.retry_policy
        maximum_attempts = policy.maximum_attempts
        if operation.maximum_attempts is not None:
            maximum_attempts = min(
                maximum_attempts,
                operation.maximum_attempts,
            )
        for attempt in range(1, maximum_attempts + 1):
            client = self._client(service)
            try:
                response = client.request(
                    method=method,
                    url=path,
                    content=body,
                    headers=headers,
                    extensions=(
                        {"sni_hostname": self._config.tls.server_name}
                        if self._config.tls.server_name is not None
                        else None
                    ),
                )
            except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
                if attempt < maximum_attempts:
                    self._sleeper(backoff_seconds(policy, attempt))
                    continue
                raise TimeoutError(
                    "connect_failed",
                    "Connection could not be established",
                    service=service,
                    operation=operation.name,
                    correlation_id=correlation,
                    retryable=True,
                ) from exc
            except (httpx.ReadTimeout, httpx.WriteTimeout) as exc:
                if operation.retry_timeout and attempt < maximum_attempts:
                    self._sleeper(backoff_seconds(policy, attempt))
                    continue
                error_type = (
                    AmbiguousOutcomeError
                    if operation.ambiguous_after_transmission
                    else TimeoutError
                )
                raise error_type(
                    "outcome_ambiguous"
                    if operation.ambiguous_after_transmission
                    else "request_timeout",
                    "A valid response was not received",
                    service=service,
                    operation=operation.name,
                    correlation_id=correlation,
                    retryable=False,
                ) from exc
            except httpx.HTTPError as exc:
                raise TransportError(
                    "transport_failed",
                    "The HTTP transport failed",
                    service=service,
                    operation=operation.name,
                    correlation_id=correlation,
                    retryable=False,
                ) from exc

            if (
                response.status_code in policy.retry_http_statuses
                and operation.retryable_after_response
                and attempt < maximum_attempts
            ):
                self._sleeper(backoff_seconds(policy, attempt))
                continue

            return self._decode(
                response,
                service=service,
                operation=operation,
                correlation_id=correlation,
            )

        raise AssertionError("bounded retry loop did not return or raise")

    def close(self) -> None:
        for client in self._clients.values():
            client.close()
        self._clients.clear()

    def __enter__(self) -> "SyncHTTPTransport":
        return self

    def __exit__(self, *args: object) -> None:
        del args
        self.close()

    def _client(self, service: ServiceName) -> httpx.Client:
        client = self._clients.get(service)
        if client is not None:
            return client
        endpoint = self._config.endpoints.endpoint_for(service)
        if endpoint is None:
            raise ConfigurationError(
                "service_endpoint_missing",
                "The service endpoint is not configured",
                service=service,
            )
        material = self._config.authentication_provider.prepare(
            service=service
        )
        client = self._client_factory(service, self._config, material)
        self._clients[service] = client
        return client

    def _decode(
        self,
        response: httpx.Response,
        *,
        service: ServiceName,
        operation: OperationMetadata,
        correlation_id: UUID,
    ) -> TransportResponse:
        content = response.content
        if len(content) > self._config.maximum_response_bytes:
            raise ProtocolError(
                "response_too_large",
                "The service response exceeded the configured limit",
                service=service,
                operation=operation.name,
                correlation_id=correlation_id,
            )
        content_type = response.headers.get("content-type", "")
        if "application/json" not in content_type.lower():
            raise ProtocolError(
                "response_content_type_invalid",
                "The service response content type is invalid",
                service=service,
                operation=operation.name,
                correlation_id=correlation_id,
            )
        try:
            decoded = json.loads(content.decode("utf-8"))
        except (UnicodeError, ValueError) as exc:
            raise ProtocolError(
                "response_malformed",
                "The service response is malformed",
                service=service,
                operation=operation.name,
                correlation_id=correlation_id,
            ) from exc

        if service is ServiceName.TRUST_REGISTRY:
            if response.headers.get("VeriAI-BTR-API-Version") != "1":
                raise ProtocolError(
                    "service_api_version_missing",
                    "The BTR API version header is missing or unsupported",
                    service=service,
                    operation=operation.name,
                    correlation_id=correlation_id,
                )

        if response.status_code not in operation.success_statuses:
            try:
                error = ErrorResponse.model_validate(decoded)
                reason, message, error_correlation, retryable = (
                    error.error.code, error.error.message,
                    error.correlation_id, error.error.retryable,
                )
            except ValidationError:
                detail = decoded.get("detail") if isinstance(decoded, dict) else None
                if not isinstance(detail, str) or not detail:
                    raise ProtocolError(
                        "error_response_invalid",
                        "The service error response is invalid",
                        service=service,
                        operation=operation.name,
                        correlation_id=correlation_id,
                    ) from None
                reason, message, error_correlation, retryable = (
                    detail, "The service rejected the request", correlation_id, False,
                )
            error_type = (
                AuthenticationError
                if response.status_code == 401
                else TransportError
            )
            raise error_type(
                reason,
                message,
                service=service,
                operation=operation.name,
                correlation_id=error_correlation,
                retryable=retryable,
                status_code=response.status_code,
            )

        return TransportResponse(
            status_code=response.status_code,
            headers=dict(response.headers),
            json_body=decoded,
        )


def _default_client(
    service: ServiceName,
    config: SDKConfig,
    material: AuthenticationMaterial,
) -> httpx.Client:
    endpoint = config.endpoints.endpoint_for(service)
    if endpoint is None:
        raise ConfigurationError(
            "service_endpoint_missing",
            "The service endpoint is not configured",
            service=service,
        )
    verify: bool | str = (
        True
        if config.tls.use_system_trust
        else str(config.tls.trust_anchor)
    )
    cert: tuple[str, str] | None = None
    if material.client_certificate is not None:
        assert material.client_private_key is not None
        cert = (
            str(material.client_certificate),
            str(material.client_private_key),
        )
    timeout = httpx.Timeout(
        connect=config.timeouts.connect_seconds,
        read=config.timeouts.read_seconds,
        write=config.timeouts.write_seconds,
        pool=config.timeouts.pool_seconds,
    )
    return httpx.Client(
        base_url=endpoint,
        verify=verify,
        cert=cert,
        timeout=timeout,
        headers={"User-Agent": config.user_agent, **dict(material.headers)},
        follow_redirects=False,
    )
