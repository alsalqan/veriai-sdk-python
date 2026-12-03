from __future__ import annotations

from uuid import UUID

import pytest

from veriai_sdk.exceptions import (
    AmbiguousOutcomeError,
    ConfigurationError,
    ProtocolError,
    TransportError,
)
from veriai_sdk.models import ServiceName
from veriai_sdk.transport import TransportResponse
from veriai_sdk.trust_registry import (
    PublicationEventType,
    PublishTrustRequest,
    TrustRegistryClient,
)


REQUEST_ID = UUID("20000000-0000-4000-8000-000000000002")
EVIDENCE_ID = "40000000-0000-4000-8000-000000000004"
DIGEST = "a" * 64


class StubTransport:
    def __init__(
        self,
        body: object = None,
        *,
        error: Exception | None = None,
    ) -> None:
        self.body = body
        self.error = error
        self.calls: list[dict[str, object]] = []

    def request(self, **kwargs: object) -> TransportResponse:
        self.calls.append(kwargs)
        if self.error is not None:
            raise self.error
        return TransportResponse(200, {}, self.body)


def request() -> PublishTrustRequest:
    return PublishTrustRequest(
        publication_request_id=REQUEST_ID,
        source_evidence_id=EVIDENCE_ID,
        event_type=PublicationEventType.CERTIFICATE_ISSUED,
    )


@pytest.mark.parametrize(
    "payload",
    [
        {"publication_request_id": str(REQUEST_ID), "state": "Requested"},
        {
            "publication_request_id": str(REQUEST_ID),
            "state": "Rejected",
            "reason_code": "caller_unauthorized",
        },
        {
            "publication_request_id": str(REQUEST_ID),
            "state": "NotConfigured",
            "reason_code": "ledger_not_configured",
        },
        {
            "publication_request_id": str(REQUEST_ID),
            "state": "Submitted",
            "ledger_transaction_reference": "tx-reference",
        },
        {
            "publication_request_id": str(REQUEST_ID),
            "state": "Confirmed",
            "ledger_transaction_reference": "tx-reference",
            "confirmation_evidence_sha256": "b" * 64,
        },
        {
            "publication_request_id": str(REQUEST_ID),
            "state": "Failed",
            "reason_code": "ledger_submission_failed",
        },
        {
            "publication_request_id": str(REQUEST_ID),
            "state": "ReconciliationRequired",
            "reason_code": "ledger_submission_uncertain",
        },
    ],
)
def test_publish_parses_every_typed_business_outcome(payload):
    transport = StubTransport(payload)
    result = TrustRegistryClient(transport).publish(request())
    call = transport.calls[0]
    assert result.state == payload["state"]
    assert call["service"] is ServiceName.TRUST_REGISTRY
    assert call["method"] == "POST"
    assert call["path"] == "/api/v1/trust/publications"
    assert call["json_body"] == {
        "publication_request_id": str(REQUEST_ID),
        "source_evidence_id": EVIDENCE_ID,
        "event_type": "CertificateIssued",
    }
    metadata = call["operation"]
    assert metadata.maximum_attempts == 2
    assert metadata.retryable_after_response
    assert metadata.retry_timeout


def test_publish_rejects_malformed_success_schema():
    client = TrustRegistryClient(StubTransport({"state": "Submitted"}))
    with pytest.raises(ProtocolError) as captured:
        client.publish(request())
    assert captured.value.reason_code == "publication_response_invalid"


def test_status_uses_canonical_uuid_path_and_parses_envelope():
    body = {
        "api_version": "v1",
        "publication_request_id": str(REQUEST_ID),
        "publication_digest": DIGEST,
        "publication": {
            "publication_request_id": str(REQUEST_ID),
            "state": "Requested",
        },
    }
    transport = StubTransport(body)
    status = TrustRegistryClient(transport).get_status(
        publication_request_id=REQUEST_ID
    )
    assert status is not None
    assert status.publication_digest == DIGEST
    assert transport.calls[0]["path"] == (
        f"/api/v1/trust/publications?publication_request_id={REQUEST_ID}&limit=1"
    )


def test_status_404_publication_not_found_returns_none():
    error = TransportError(
        "publication_not_found",
        "Publication not found",
        status_code=404,
    )
    client = TrustRegistryClient(StubTransport(error=error))
    assert client.get_status(publication_request_id=REQUEST_ID) is None


def test_status_other_404_is_not_hidden():
    error = TransportError(
        "unknown_api_path",
        "Unknown API path",
        status_code=404,
    )
    client = TrustRegistryClient(StubTransport(error=error))
    with pytest.raises(TransportError):
        client.get_status(publication_request_id=REQUEST_ID)


def test_reconcile_uses_frozen_path_and_parses_response():
    transport = StubTransport(
        {
            "publication_request_id": str(REQUEST_ID),
            "state": "Confirmed",
            "ledger_transaction_reference": "tx-reference",
            "confirmation_evidence_sha256": "b" * 64,
        }
    )
    result = TrustRegistryClient(transport).reconcile(
        publication_digest=DIGEST
    )
    assert result is not None
    assert result.state == "Confirmed"
    assert transport.calls[0]["path"] == (
        "/api/v1/trust/publications/by-digest/"
        f"{DIGEST}/reconcile"
    )
    assert transport.calls[0]["json_body"] is None


def test_reconcile_returns_none_only_for_frozen_not_found():
    not_found = TransportError(
        "publication_not_found",
        "Publication not found",
        status_code=404,
    )
    assert TrustRegistryClient(
        StubTransport(error=not_found)
    ).reconcile(publication_digest=DIGEST) is None

    unavailable = TransportError(
        "publication_repository_unavailable",
        "Repository unavailable",
        status_code=503,
    )
    with pytest.raises(TransportError):
        TrustRegistryClient(
            StubTransport(error=unavailable)
        ).reconcile(publication_digest=DIGEST)


@pytest.mark.parametrize(
    "digest",
    ["", "a" * 63, "a" * 65, "A" * 64, "g" * 64],
)
def test_reconcile_rejects_noncanonical_digest_before_transport(digest):
    transport = StubTransport({})
    with pytest.raises(ConfigurationError) as captured:
        TrustRegistryClient(transport).reconcile(
            publication_digest=digest
        )
    assert captured.value.reason_code == "publication_digest_invalid"
    assert transport.calls == []


def test_status_rejects_non_uuid_before_transport():
    transport = StubTransport({})
    with pytest.raises(ConfigurationError) as captured:
        TrustRegistryClient(transport).get_status(
            publication_request_id="not-a-uuid"
        )
    assert captured.value.reason_code == "publication_request_id_invalid"
    assert transport.calls == []


def test_ambiguous_publish_preserves_request_for_status_recovery():
    ambiguous = AmbiguousOutcomeError(
        "outcome_ambiguous",
        "A valid response was not received",
        correlation_id=UUID(
            "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
        ),
    )
    publishing = TrustRegistryClient(StubTransport(error=ambiguous))
    original = request()
    with pytest.raises(AmbiguousOutcomeError):
        publishing.publish(original)
    assert original.publication_request_id == REQUEST_ID

    status_transport = StubTransport(
        {
            "api_version": "v1",
            "publication_request_id": str(REQUEST_ID),
            "publication_digest": DIGEST,
            "publication": {
                "publication_request_id": str(REQUEST_ID),
                "state": "Submitted",
                "ledger_transaction_reference": "tx-reference",
            },
        }
    )
    recovered = TrustRegistryClient(status_transport).get_status(
        publication_request_id=original.publication_request_id
    )
    assert recovered is not None
    assert recovered.publication_request_id == REQUEST_ID


def test_status_rejects_malformed_envelope():
    client = TrustRegistryClient(
        StubTransport({"api_version": "v1"})
    )
    with pytest.raises(ProtocolError) as captured:
        client.get_status(publication_request_id=REQUEST_ID)
    assert captured.value.reason_code == (
        "publication_status_response_invalid"
    )
