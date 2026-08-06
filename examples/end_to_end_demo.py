"""Authorization-to-BTR flow using deterministic mocked transports only."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from veriai_sdk import AuthorizationClient, AuthorizationDecision, AuthorizationRequest
from veriai_sdk.models import ServiceName
from veriai_sdk.transport import TransportResponse
from veriai_sdk.trust_registry import (
    PublicationEventType,
    PublicationState,
    PublishTrustRequest,
    TrustRegistryClient,
)


REQUEST_ID = UUID("20000000-0000-4000-8000-000000000002")
EVIDENCE_ID = "40000000-0000-4000-8000-000000000004"
DIGEST = "a" * 64


class MockPartnerPreviewTransport:
    """Dispatches frozen responses in memory; it has no HTTP client."""

    def request(self, **kwargs: Any) -> TransportResponse:
        service = kwargs["service"]
        path = kwargs["path"]
        if service is ServiceName.AUTHORIZATION:
            return TransportResponse(
                200,
                {},
                {
                    "decision_id": "10000000-0000-4000-8000-000000000001",
                    "correlation_id": "30000000-0000-4000-8000-000000000003",
                    "decided_at": "2026-08-04T12:00:00Z",
                    "decision": "ALLOW",
                    "agent_id": "agent-finance-001",
                    "identity_id": "identity-finance-001",
                    "identity_version": 1,
                    "spiffe_id": (
                        "spiffe://iveritech.com/agent/finance/"
                        "agent-finance-001"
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
        if path == "/api/v1/trust/publications":
            return self._btr_response(
                {
                    "publication_request_id": str(REQUEST_ID),
                    "state": "Confirmed",
                    "ledger_transaction_reference": "tx-demo-confirmed",
                    "confirmation_evidence_sha256": "b" * 64,
                }
            )
        if path == f"/api/v1/trust/publications/{REQUEST_ID}":
            return self._btr_response(
                {
                    "api_version": "v1",
                    "publication_request_id": str(REQUEST_ID),
                    "publication_digest": DIGEST,
                    "publication": {
                        "publication_request_id": str(REQUEST_ID),
                        "state": "Confirmed",
                        "ledger_transaction_reference": "tx-demo-confirmed",
                        "confirmation_evidence_sha256": "b" * 64,
                    },
                }
            )
        raise AssertionError(f"Unexpected mock request: {service} {path}")

    @staticmethod
    def _btr_response(body: object) -> TransportResponse:
        return TransportResponse(
            200,
            {"VeriAI-BTR-API-Version": "1"},
            body,
        )


def main() -> None:
    transport = MockPartnerPreviewTransport()
    authorization = AuthorizationClient(transport).authorize(
        AuthorizationRequest(
            target="payments:invoice:123",
            action="read",
        )
    )
    assert authorization.decision is AuthorizationDecision.ALLOW

    trust_registry = TrustRegistryClient(transport)
    publication = trust_registry.publish(
        PublishTrustRequest(
            publication_request_id=REQUEST_ID,
            source_evidence_id=EVIDENCE_ID,
            event_type=PublicationEventType.CERTIFICATE_ISSUED,
        )
    )
    assert publication.state == PublicationState.CONFIRMED

    verification = trust_registry.get_status(
        publication_request_id=REQUEST_ID,
    )
    assert verification is not None
    assert verification.publication.state == PublicationState.CONFIRMED
    print("Agent authorization: ALLOW")
    print("Trust publication: Confirmed")
    print("Trust verification: successful")


if __name__ == "__main__":
    main()
