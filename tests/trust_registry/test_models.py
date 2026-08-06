from uuid import UUID

import pytest
from pydantic import ValidationError

from veriai_sdk.trust_registry import (
    PUBLICATION_RESPONSE_ADAPTER,
    PublicationEventType,
    PublicationState,
    PublicationStatusResponse,
    PublishTrustRequest,
)


REQUEST_ID = UUID("20000000-0000-4000-8000-000000000002")
EVIDENCE_ID = "40000000-0000-4000-8000-000000000004"


def test_publish_request_round_trip_and_event_values():
    request = PublishTrustRequest(
        publication_request_id=REQUEST_ID,
        source_evidence_id=EVIDENCE_ID,
        event_type=PublicationEventType.CERTIFICATE_ISSUED,
    )
    assert PublishTrustRequest.model_validate_json(
        request.model_dump_json()
    ) == request
    assert {item.value for item in PublicationEventType} == {
        "CertificateIssued",
        "CertificateRevoked",
        "CertificateSuperseded",
    }


@pytest.mark.parametrize(
    "payload",
    [
        {"publication_request_id": REQUEST_ID, "state": "Requested"},
        {
            "publication_request_id": REQUEST_ID,
            "state": "Rejected",
            "reason_code": "caller_unauthorized",
        },
        {
            "publication_request_id": REQUEST_ID,
            "state": "NotConfigured",
            "reason_code": "ledger_not_configured",
        },
        {
            "publication_request_id": REQUEST_ID,
            "state": "Submitted",
            "ledger_transaction_reference": "tx-reference",
        },
        {
            "publication_request_id": REQUEST_ID,
            "state": "Confirmed",
            "ledger_transaction_reference": "tx-reference",
            "confirmation_evidence_sha256": "a" * 64,
        },
        {
            "publication_request_id": REQUEST_ID,
            "state": "Failed",
            "reason_code": "ledger_submission_failed",
        },
        {
            "publication_request_id": REQUEST_ID,
            "state": "ReconciliationRequired",
            "reason_code": "ledger_submission_uncertain",
        },
    ],
)
def test_all_publication_response_states_are_typed(payload):
    response = PUBLICATION_RESPONSE_ADAPTER.validate_python(payload)
    assert response.state == payload["state"]


def test_publication_states_are_frozen():
    assert {item.value for item in PublicationState} == {
        "Requested",
        "Rejected",
        "NotConfigured",
        "Submitted",
        "Confirmed",
        "Failed",
        "ReconciliationRequired",
    }


def test_status_response_nests_exact_publication_union():
    status = PublicationStatusResponse(
        api_version="v1",
        publication_request_id=REQUEST_ID,
        publication_digest="b" * 64,
        publication={
            "publication_request_id": REQUEST_ID,
            "state": "Requested",
        },
    )
    assert status.publication.state == "Requested"


def test_models_forbid_authoritative_caller_fields():
    with pytest.raises(ValidationError):
        PublishTrustRequest(
            publication_request_id=REQUEST_ID,
            source_evidence_id=EVIDENCE_ID,
            event_type=PublicationEventType.CERTIFICATE_ISSUED,
            agent_id="attacker-controlled",
        )
