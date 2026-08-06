from datetime import datetime, timezone
from uuid import UUID

import pytest
from pydantic import ValidationError

from veriai_sdk.authorization import (
    AuthorizationDecision,
    AuthorizationRequest,
    AuthorizationResponse,
)


CORRELATION = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"


def test_authorization_request_round_trip():
    request = AuthorizationRequest(
        target="ledger:publication",
        action="read",
        correlation_id=CORRELATION,
    )
    assert AuthorizationRequest.model_validate_json(
        request.model_dump_json()
    ) == request


def test_authorization_request_forbids_unknown_and_noncanonical_fields():
    with pytest.raises(ValidationError):
        AuthorizationRequest(
            target="target",
            action="read",
            unexpected=True,
        )
    with pytest.raises(ValidationError):
        AuthorizationRequest(
            target="target",
            action="read",
            correlation_id=UUID(CORRELATION),
        )


def test_authorization_response_accepts_allow_and_deny():
    values = {
        "decision_id": CORRELATION,
        "correlation_id": CORRELATION,
        "decided_at": datetime(2026, 8, 4, tzinfo=timezone.utc),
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
        "authoritative_resolved_at": datetime(
            2026, 8, 4, tzinfo=timezone.utc
        ),
    }
    for decision in AuthorizationDecision:
        response = AuthorizationResponse(
            decision=decision,
            **values,
        )
        assert response.decision is decision
