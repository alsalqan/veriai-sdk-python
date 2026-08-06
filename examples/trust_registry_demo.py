"""TrustRegistryClient example using a deterministic mocked transport."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from veriai_sdk.transport import TransportResponse
from veriai_sdk.trust_registry import (
    PublicationEventType,
    PublicationState,
    PublishTrustRequest,
    TrustRegistryClient,
)


REQUEST_ID = UUID("20000000-0000-4000-8000-000000000002")
EVIDENCE_ID = "40000000-0000-4000-8000-000000000004"


class MockTrustRegistryTransport:
    """Returns one frozen Confirmed outcome without network access."""

    def request(self, **kwargs: Any) -> TransportResponse:
        assert kwargs["path"] == "/api/v1/trust/publications"
        assert kwargs["json_body"] == {
            "event_type": "CertificateIssued",
            "publication_request_id": str(REQUEST_ID),
            "source_evidence_id": EVIDENCE_ID,
        }
        return TransportResponse(
            status_code=200,
            headers={"VeriAI-BTR-API-Version": "1"},
            json_body={
                "publication_request_id": str(REQUEST_ID),
                "state": "Confirmed",
                "ledger_transaction_reference": "tx-demo-confirmed",
                "confirmation_evidence_sha256": "b" * 64,
            },
        )


def main() -> None:
    client = TrustRegistryClient(MockTrustRegistryTransport())
    response = client.publish(
        PublishTrustRequest(
            publication_request_id=REQUEST_ID,
            source_evidence_id=EVIDENCE_ID,
            event_type=PublicationEventType.CERTIFICATE_ISSUED,
        )
    )
    assert response.state == PublicationState.CONFIRMED
    print(f"Publication state: {response.state}")


if __name__ == "__main__":
    main()
