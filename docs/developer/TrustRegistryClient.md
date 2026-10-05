# TrustRegistryClient

`TrustRegistryClient` is the synchronous Partner Preview client for BTR REST API v1. Direct mTLS and the response header `VeriAI-BTR-API-Version: 1` are required.

## Operations

| Method | HTTP operation | Return type |
| --- | --- | --- |
| `publish(request)` | `POST /api/v1/trust/publications` | `PublicationResponse` |
| `get_status(publication_request_id=...)` | `GET /api/v1/trust/publications?publication_request_id={publication_request_id}&limit=1` | `PublicationStatusResponse | None` |
| `reconcile(publication_digest=...)` | `POST /api/v1/trust/publications/by-digest/{publication_digest}/reconcile` | `PublicationResponse | None` |

All successful and error responses must use `application/json`. A missing or unsupported BTR version header raises `ProtocolError`.

## Publish

```python
from uuid import UUID

from veriai_sdk.trust_registry import (
    PublicationEventType,
    PublishTrustRequest,
    TrustRegistryClient,
)

request = PublishTrustRequest(
    publication_request_id=UUID("20000000-0000-4000-8000-000000000002"),
    source_evidence_id="40000000-0000-4000-8000-000000000004",
    event_type=PublicationEventType.CERTIFICATE_ISSUED,
)
response = TrustRegistryClient(transport).publish(request)
```

The serialized body is exactly:

```json
{
  "event_type": "CertificateIssued",
  "publication_request_id": "20000000-0000-4000-8000-000000000002",
  "source_evidence_id": "40000000-0000-4000-8000-000000000004"
}
```

Supported event types are `CertificateIssued`, `CertificateRevoked`, and `CertificateSuperseded`.

## Publication outcomes

The response is discriminated by `state`:

- `Requested`: `RequestedPublicationResponse`
- `Rejected`, `NotConfigured`, `Failed`, or `ReconciliationRequired`: `NonSuccessPublicationResponse` with `reason_code`
- `Submitted`: `SubmittedPublicationResponse` with `ledger_transaction_reference`
- `Confirmed`: `ConfirmedPublicationResponse` with transaction reference and lowercase SHA-256 confirmation evidence

These seven states are business outcomes and are never converted to SDK exceptions.

```python
from veriai_sdk.trust_registry import PublicationState

if response.state == PublicationState.CONFIRMED:
    print(response.ledger_transaction_reference)
elif response.state == PublicationState.RECONCILIATION_REQUIRED:
    print(response.reason_code)
```

## Status lookup

```python
status = TrustRegistryClient(transport).get_status(
    publication_request_id=request.publication_request_id,
)
if status is not None:
    print(status.publication_digest)
    print(status.publication.state)
```

The request ID argument must be a `UUID`; the generated path uses canonical lowercase UUID text. The method returns `None` only for HTTP 404 with reason code `publication_not_found`. Other errors propagate.

## Reconciliation

```python
result = TrustRegistryClient(transport).reconcile(
    publication_digest="a" * 64,
)
if result is None:
    print("No matching publication")
```

The digest must contain exactly 64 lowercase hexadecimal characters. Invalid values fail before transport. Reconciliation returns `None` only for HTTP 404 with reason code `publication_not_found`.

## Error envelope

Non-200 responses use the standard envelope:

```json
{
  "api_version": "v1",
  "correlation_id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
  "error": {
    "code": "publication_not_found",
    "message": "Publication not found",
    "retryable": false
  }
}
```

The SDK maps HTTP 401 to `AuthenticationError` and other valid error responses to `TransportError`, except for the narrowly defined not-found returns above.

## Retry safety

Publication has at most two total transport attempts. The exact body, `publication_request_id`, and generated correlation ID are preserved. If a valid outcome cannot be determined after possible transmission, the SDK raises `AmbiguousOutcomeError`; recover with `get_status` using the original request ID. See [Retry and Idempotency](Retry_and_Idempotency.md).
