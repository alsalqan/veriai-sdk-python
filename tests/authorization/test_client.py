from datetime import datetime, timezone
from uuid import UUID

import pytest

from veriai_sdk.authorization import (
    AuthorizationClient,
    AuthorizationRequest,
)
from veriai_sdk.exceptions import ProtocolError
from veriai_sdk.models import ServiceName
from veriai_sdk.transport import TransportResponse


CORRELATION = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")


class StubTransport:
    def __init__(self, body: object) -> None:
        self.body = body
        self.calls: list[dict[str, object]] = []

    def request(self, **kwargs: object) -> TransportResponse:
        self.calls.append(kwargs)
        return TransportResponse(200, {}, self.body)


def response_body() -> dict[str, object]:
    timestamp = datetime(2026, 8, 4, tzinfo=timezone.utc).isoformat()
    return {
        "decision_id": str(CORRELATION),
        "correlation_id": str(CORRELATION),
        "decided_at": timestamp,
        "decision": "ALLOW",
        "agent_id": "agent-partner",
        "identity_id": "50000000-0000-4000-8000-000000000005",
        "identity_version": 1,
        "spiffe_id": "spiffe://iveritech.com/agent/agent-partner",
        "lifecycle_status": "Active",
        "target": "ledger:publication",
        "requested_action": "read",
        "matched_scope": "ledger:*",
        "reason_code": "scope_allowed",
        "policy_version": "v1",
        "authoritative_resolved_at": timestamp,
    }


def test_client_uses_frozen_authorization_contract():
    transport = StubTransport(response_body())
    client = AuthorizationClient(transport)
    request = AuthorizationRequest(
        target="ledger:publication",
        action="read",
        correlation_id=str(CORRELATION),
    )
    response = client.authorize(request)
    call = transport.calls[0]
    assert response.decision.value == "ALLOW"
    assert call["service"] is ServiceName.AUTHORIZATION
    assert call["method"] == "POST"
    assert call["path"] == "/api/v1/authorization/decisions"
    assert call["correlation_id"] == CORRELATION


def test_client_rejects_malformed_success_response():
    client = AuthorizationClient(StubTransport({"decision": "ALLOW"}))
    with pytest.raises(ProtocolError):
        client.authorize(
            AuthorizationRequest(target="target", action="read")
        )
