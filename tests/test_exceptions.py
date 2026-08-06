from uuid import UUID

from veriai_sdk.exceptions import (
    AmbiguousOutcomeError,
    TransportError,
    VeriAISDKError,
)
from veriai_sdk.models import ServiceName


def test_exception_hierarchy_and_fields():
    correlation = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
    error = AmbiguousOutcomeError(
        "outcome_ambiguous",
        "A valid response was not received",
        service=ServiceName.TRUST_REGISTRY,
        operation="trust_registry.publish",
        correlation_id=correlation,
    )
    assert isinstance(error, TransportError)
    assert isinstance(error, VeriAISDKError)
    assert error.correlation_id == correlation
    assert not error.retryable


def test_exception_repr_contains_no_unmodeled_payload():
    error = TransportError("transport_failed", "sanitized")
    assert "sanitized" in repr(error)
    assert not hasattr(error, "response_body")
