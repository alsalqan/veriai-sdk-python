from __future__ import annotations

import json
from pathlib import Path
from uuid import UUID

import httpx
import pytest

from veriai_sdk.auth import (
    AuthenticationMaterial,
    MTLSCredentialsProvider,
)
from veriai_sdk.config import (
    RetryPolicy,
    SDKConfig,
    ServiceEndpoints,
    TLSConfig,
)
from veriai_sdk.exceptions import (
    AmbiguousOutcomeError,
    AuthenticationError,
    ProtocolError,
    TimeoutError,
    TransportError,
)
from veriai_sdk.models import ServiceName
from veriai_sdk.transport import OperationMetadata, SyncHTTPTransport


CORRELATION = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")


def config(
    *,
    maximum_attempts: int = 2,
    maximum_response_bytes: int = 1_048_576,
) -> SDKConfig:
    return SDKConfig(
        endpoints=ServiceEndpoints(
            authorization="https://authorization.example",
            trust_registry="https://btr.example",
        ),
        tls=TLSConfig(use_system_trust=True),
        authentication_provider=MTLSCredentialsProvider(
            AuthenticationMaterial(
                client_certificate=Path("client.pem"),
                client_private_key=Path("client-key.pem"),
            )
        ),
        retry_policy=RetryPolicy(
            maximum_attempts=maximum_attempts,
            initial_backoff_seconds=0,
            maximum_backoff_seconds=0,
        ),
        maximum_response_bytes=maximum_response_bytes,
    )


def factory(handler):
    def create(service, sdk_config, material):
        del service, sdk_config, material
        return httpx.Client(
            base_url="https://service.example",
            transport=httpx.MockTransport(handler),
        )

    return create


def success_response(request: httpx.Request) -> httpx.Response:
    del request
    return httpx.Response(
        200,
        headers={"content-type": "application/json"},
        json={"ok": True},
    )


def operation(
    *,
    retryable_after_response: bool = False,
    ambiguous: bool = True,
) -> OperationMetadata:
    return OperationMetadata(
        name="test.operation",
        retryable_after_response=retryable_after_response,
        ambiguous_after_transmission=ambiguous,
    )


def test_success_serialization_headers_and_connection_reuse():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return success_response(request)

    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(handler),
    )
    payload = {"z": "last", "a": "first"}
    for _ in range(2):
        response = transport.request(
            service=ServiceName.AUTHORIZATION,
            method="POST",
            path="/api/v1/authorization/decisions",
            json_body=payload,
            correlation_id=CORRELATION,
            operation=operation(),
        )
        assert response.json_body == {"ok": True}
    assert requests[0].content == b'{"a":"first","z":"last"}'
    assert requests[0].content == requests[1].content
    assert requests[0].headers["x-veriai-correlation-id"] == str(
        CORRELATION
    )
    assert len(transport._clients) == 1


def test_retryable_status_reuses_exact_body_and_correlation():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(
                503,
                headers={"content-type": "application/json"},
                json={
                    "api_version": "v1",
                    "error": {
                        "code": "publication_service_unavailable",
                        "message": "Service unavailable",
                        "retryable": True,
                    },
                    "correlation_id": str(CORRELATION),
                },
            )
        return success_response(request)

    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(handler),
    )
    transport.request(
        service=ServiceName.AUTHORIZATION,
        method="POST",
        path="/operation",
        json_body={"publication_request_id": "fixed"},
        correlation_id=CORRELATION,
        operation=operation(retryable_after_response=True),
    )
    assert len(requests) == 2
    assert requests[0].content == requests[1].content
    assert (
        requests[0].headers["x-veriai-correlation-id"]
        == requests[1].headers["x-veriai-correlation-id"]
        == str(CORRELATION)
    )


def test_connect_failure_retries_then_raises_sanitized_timeout():
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.ConnectError("secret-host-detail", request=request)

    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(handler),
    )
    with pytest.raises(TimeoutError) as captured:
        transport.request(
            service=ServiceName.AUTHORIZATION,
            method="POST",
            path="/operation",
            json_body={},
            correlation_id=CORRELATION,
            operation=operation(),
        )
    assert calls == 2
    assert "secret-host-detail" not in repr(captured.value)


def test_read_timeout_is_ambiguous_and_not_retried():
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.ReadTimeout("response lost", request=request)

    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(handler),
    )
    with pytest.raises(AmbiguousOutcomeError):
        transport.request(
            service=ServiceName.AUTHORIZATION,
            method="POST",
            path="/operation",
            json_body={},
            correlation_id=CORRELATION,
            operation=operation(),
        )
    assert calls == 1


def test_btr_timeout_retries_exactly_once_then_is_ambiguous():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        raise httpx.ReadTimeout("response lost", request=request)

    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(handler),
    )
    with pytest.raises(AmbiguousOutcomeError):
        transport.request(
            service=ServiceName.TRUST_REGISTRY,
            method="POST",
            path="/api/v1/trust/publications",
            json_body={"publication_request_id": "fixed"},
            correlation_id=CORRELATION,
            operation=OperationMetadata(
                name="trust_registry.publish",
                retryable_after_response=True,
                ambiguous_after_transmission=True,
                maximum_attempts=2,
                retry_timeout=True,
            ),
        )
    assert len(requests) == 2
    assert requests[0].content == requests[1].content
    assert (
        requests[0].headers["x-veriai-correlation-id"]
        == requests[1].headers["x-veriai-correlation-id"]
        == str(CORRELATION)
    )


def test_btr_timeout_retry_can_recover_valid_response():
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise httpx.ReadTimeout("response lost", request=request)
        return httpx.Response(
            200,
            headers={
                "content-type": "application/json",
                "VeriAI-BTR-API-Version": "1",
            },
            json={"publication_request_id": "fixed", "state": "Requested"},
        )

    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(handler),
    )
    response = transport.request(
        service=ServiceName.TRUST_REGISTRY,
        method="POST",
        path="/api/v1/trust/publications",
        json_body={"publication_request_id": "fixed"},
        correlation_id=CORRELATION,
        operation=OperationMetadata(
            name="trust_registry.publish",
            retryable_after_response=True,
            maximum_attempts=2,
            retry_timeout=True,
        ),
    )
    assert calls == 2
    assert response.status_code == 200


def test_read_only_timeout_is_nonambiguous_timeout():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("response lost", request=request)

    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(handler),
    )
    with pytest.raises(TimeoutError):
        transport.request(
            service=ServiceName.AUTHORIZATION,
            method="GET",
            path="/status",
            json_body=None,
            correlation_id=CORRELATION,
            operation=operation(ambiguous=False),
        )


def test_response_size_limit_precedes_json_parsing():
    def handler(request: httpx.Request) -> httpx.Response:
        del request
        return httpx.Response(
            200,
            headers={"content-type": "application/json"},
            content=b'{"large":"payload"}',
        )

    transport = SyncHTTPTransport(
        config(maximum_response_bytes=4),
        client_factory=factory(handler),
    )
    with pytest.raises(ProtocolError, match="configured limit"):
        transport.request(
            service=ServiceName.AUTHORIZATION,
            method="GET",
            path="/status",
            json_body=None,
            correlation_id=CORRELATION,
            operation=operation(ambiguous=False),
        )


@pytest.mark.parametrize(
    ("content_type", "content"),
    [
        ("text/plain", b"{}"),
        ("application/json", b"not-json"),
        ("application/json", b"\xff"),
    ],
)
def test_malformed_responses_fail_as_protocol_errors(
    content_type: str,
    content: bytes,
):
    def handler(request: httpx.Request) -> httpx.Response:
        del request
        return httpx.Response(
            200,
            headers={"content-type": content_type},
            content=content,
        )

    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(handler),
    )
    with pytest.raises(ProtocolError):
        transport.request(
            service=ServiceName.AUTHORIZATION,
            method="GET",
            path="/status",
            json_body=None,
            correlation_id=CORRELATION,
            operation=operation(ambiguous=False),
        )


def test_btr_version_header_is_mandatory():
    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(success_response),
    )
    with pytest.raises(ProtocolError, match="version header"):
        transport.request(
            service=ServiceName.TRUST_REGISTRY,
            method="GET",
            path="/api/v1/trust/publications/fixed",
            json_body=None,
            correlation_id=CORRELATION,
            operation=operation(ambiguous=False),
        )


def test_btr_version_header_is_accepted_when_exact():
    def handler(request: httpx.Request) -> httpx.Response:
        del request
        return httpx.Response(
            200,
            headers={
                "content-type": "application/json",
                "VeriAI-BTR-API-Version": "1",
            },
            json={"publication_request_id": "fixed", "state": "Requested"},
        )

    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(handler),
    )
    response = transport.request(
        service=ServiceName.TRUST_REGISTRY,
        method="POST",
        path="/api/v1/trust/publications",
        json_body={"publication_request_id": "fixed"},
        correlation_id=CORRELATION,
        operation=operation(),
    )
    assert response.status_code == 200


def test_operation_attempt_cap_overrides_larger_global_policy():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            503,
            headers={
                "content-type": "application/json",
                "VeriAI-BTR-API-Version": "1",
            },
            json={
                "api_version": "v1",
                "error": {
                    "code": "publication_service_unavailable",
                    "message": "Service unavailable",
                    "retryable": True,
                },
                "correlation_id": str(CORRELATION),
            },
        )

    sdk_config = config()
    sdk_config = sdk_config.model_copy(
        update={
            "retry_policy": RetryPolicy(
                maximum_attempts=5,
                initial_backoff_seconds=0,
                maximum_backoff_seconds=0,
            )
        }
    )
    transport = SyncHTTPTransport(
        sdk_config,
        client_factory=factory(handler),
    )
    with pytest.raises(TransportError):
        transport.request(
            service=ServiceName.TRUST_REGISTRY,
            method="POST",
            path="/api/v1/trust/publications",
            json_body={"publication_request_id": "fixed"},
            correlation_id=CORRELATION,
            operation=OperationMetadata(
                name="trust_registry.publish",
                retryable_after_response=True,
                maximum_attempts=2,
            ),
        )
    assert len(requests) == 2
    assert requests[0].content == requests[1].content
    assert (
        requests[0].headers["x-veriai-correlation-id"]
        == requests[1].headers["x-veriai-correlation-id"]
        == str(CORRELATION)
    )


def test_authentication_error_envelope_maps_without_raw_body():
    def handler(request: httpx.Request) -> httpx.Response:
        del request
        return httpx.Response(
            401,
            headers={"content-type": "application/json"},
            json={
                "api_version": "v1",
                "error": {
                    "code": "caller_authentication_failed",
                    "message": "Caller authentication failed",
                    "retryable": False,
                },
                "correlation_id": str(CORRELATION),
            },
        )

    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(handler),
    )
    with pytest.raises(AuthenticationError) as captured:
        transport.request(
            service=ServiceName.AUTHORIZATION,
            method="POST",
            path="/operation",
            json_body={},
            correlation_id=CORRELATION,
            operation=operation(),
        )
    assert captured.value.reason_code == "caller_authentication_failed"
    assert not hasattr(captured.value, "response_body")


def test_non_retryable_service_error_is_transport_error():
    def handler(request: httpx.Request) -> httpx.Response:
        del request
        return httpx.Response(
            503,
            headers={"content-type": "application/json"},
            json={
                "api_version": "v1",
                "error": {
                    "code": "publication_service_unavailable",
                    "message": "Service unavailable",
                    "retryable": True,
                },
                "correlation_id": str(CORRELATION),
            },
        )

    transport = SyncHTTPTransport(
        config(maximum_attempts=1),
        client_factory=factory(handler),
    )
    with pytest.raises(TransportError) as captured:
        transport.request(
            service=ServiceName.AUTHORIZATION,
            method="POST",
            path="/operation",
            json_body={},
            correlation_id=CORRELATION,
            operation=operation(),
        )
    assert captured.value.retryable


def test_payload_has_no_credential_material():
    captured: list[dict[str, object]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(json.loads(request.content))
        return success_response(request)

    transport = SyncHTTPTransport(
        config(),
        client_factory=factory(handler),
    )
    transport.request(
        service=ServiceName.AUTHORIZATION,
        method="POST",
        path="/operation",
        json_body={"target": "resource", "action": "read"},
        correlation_id=CORRELATION,
        operation=operation(),
    )
    rendered = json.dumps(captured)
    assert "client-key.pem" not in rendered
    assert "authorization" not in rendered.lower()
