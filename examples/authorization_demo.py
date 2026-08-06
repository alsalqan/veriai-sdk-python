"""AuthorizationClient example using a deterministic mocked transport."""

from __future__ import annotations

from typing import Any

from veriai_sdk import AuthorizationClient, AuthorizationDecision, AuthorizationRequest
from veriai_sdk.transport import TransportResponse


class MockAuthorizationTransport:
    """Returns one frozen Authorization v1 response without network access."""

    def request(self, **kwargs: Any) -> TransportResponse:
        request_body = kwargs["json_body"]
        assert request_body == {
            "action": "read",
            "target": "payments:invoice:123",
        }
        return TransportResponse(
            status_code=200,
            headers={},
            json_body={
                "decision_id": "10000000-0000-4000-8000-000000000001",
                "correlation_id": "20000000-0000-4000-8000-000000000002",
                "decided_at": "2026-08-04T12:00:00Z",
                "decision": "ALLOW",
                "agent_id": "agent-finance-001",
                "identity_id": "identity-finance-001",
                "identity_version": 1,
                "spiffe_id": (
                    "spiffe://iveritech.com/agent/finance/agent-finance-001"
                ),
                "lifecycle_status": "Active",
                "target": "payments:invoice:123",
                "requested_action": "read",
                "matched_scope": "payments:invoice:*:read",
                "reason_code": "authorized",
                "policy_version": "partner-preview-v1",
                "authoritative_resolved_at": "2026-08-04T12:00:00Z",
            },
        )


def main() -> None:
    client = AuthorizationClient(MockAuthorizationTransport())
    response = client.authorize(
        AuthorizationRequest(
            target="payments:invoice:123",
            action="read",
        )
    )
    assert response.decision is AuthorizationDecision.ALLOW
    print(f"Authorization decision: {response.decision.value}")


if __name__ == "__main__":
    main()
