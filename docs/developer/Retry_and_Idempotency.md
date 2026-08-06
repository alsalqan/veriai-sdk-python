# Retry and Idempotency

The synchronous transport implements bounded retries. Operation metadata narrows the shared retry policy for each client operation.

## Retry flow

```mermaid
flowchart TD
    A[Create exact serialized request and correlation ID] --> B[Attempt request]
    B --> C{Result}
    C -->|Authorized retry condition and attempts remain| D[Bounded backoff]
    D --> B
    C -->|Typed response| E[Return response]
    C -->|Outcome may be ambiguous| F[Raise AmbiguousOutcomeError]
    F --> G[BTR status lookup with original request ID]
    C -->|Other failure| H[Raise SDK exception]
```

## Shared policy

Defaults are two total attempts, 0.25-second initial backoff, 2-second maximum backoff, and retryable HTTP statuses 429, 502, 503, and 504. Connection failures and connect timeouts may be retried while attempts remain. Client operations decide whether response statuses and read/write timeouts are retryable.

The correlation ID and serialized body are created once before the retry loop and reused unchanged.

## BTR publication

Publication is capped at two total attempts, even if `RetryPolicy.maximum_attempts` is higher. Authorized connection, timeout, and configured transient-response retry handling does not mutate the body or replace `publication_request_id`.

```python
from veriai_sdk import AmbiguousOutcomeError

try:
    result = client.publish(request)
except AmbiguousOutcomeError:
    known = client.get_status(
        publication_request_id=request.publication_request_id,
    )
    if known is None:
        # Retain the original request and ID; do not manufacture a new one.
        pass
```

An ambiguous exception means the server may have committed the request. Status lookup is the safe recovery mechanism. Reusing the original request is essential to server-side idempotency and conflict handling.

## Status and reconciliation

Status lookup and reconciliation are retryable under their frozen transport conditions and do not create a new publication request. A frozen `publication_not_found` 404 maps to `None`; other failures remain exceptions.

## Authorization

Authorization does not retry after a received transient HTTP response. A read/write timeout after possible transmission is ambiguous. No Partner Preview status lookup is available for Authorization, so do not invent recovery behavior.

## Application guidance

- Do not layer an unbounded retry loop around the SDK.
- Honor `retryable` only within the operation's safety and attempt limits.
- Never retry protocol, compatibility, authentication, or malformed-response failures as if they were transient.
- Persist or otherwise retain the original BTR publication request ID until a terminal result is known.
- Treat valid negative business outcomes as final responses according to application policy.
