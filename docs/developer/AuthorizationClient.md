# AuthorizationClient

`AuthorizationClient` is the synchronous Partner Preview client for the frozen Authorization v1 decision operation.

## Operation

```text
POST /api/v1/authorization/decisions
```

Direct mTLS is the documented authentication boundary. The SDK does not provide bearer-token authentication.

## Example

```python
from uuid import UUID

from veriai_sdk import AuthorizationClient, AuthorizationRequest

request = AuthorizationRequest(
    target="payments:invoice:123",
    action="read",
    correlation_id="aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
)
response = AuthorizationClient(transport).authorize(request)

print(response.decision)
print(response.reason_code)
```

`correlation_id` is optional in the request. When supplied, it must be canonical UUIDv4 text. The SDK omits a missing value from request JSON and passes a supplied value to the transport for request correlation.

The request JSON fields are:

| Field | Required | Meaning |
| --- | --- | --- |
| `target` | Yes | Resource or target being accessed |
| `action` | Yes | Requested action |
| `correlation_id` | No | Canonical UUIDv4 correlation identifier |

## Response

`AuthorizationResponse` contains:

- `decision_id` and `correlation_id` UUIDv4 values
- timezone-aware `decided_at` and `authoritative_resolved_at`
- `decision` (`ALLOW` or `DENY`)
- authoritative `agent_id`, `identity_id`, `identity_version`, and `spiffe_id`
- `lifecycle_status`, `target`, and `requested_action`
- optional `matched_scope`
- `reason_code` and `policy_version`

```python
from veriai_sdk import AuthorizationDecision

if response.decision is AuthorizationDecision.ALLOW:
    proceed = True
else:
    proceed = False
```

The application must handle both `ALLOW` and `DENY` as valid service responses. A denial is not an SDK exception.

## Retry behavior

Authorization requests are not marked retryable after an HTTP response. A timeout after possible transmission produces `AmbiguousOutcomeError`. The current public Authorization contract does not expose a status-recovery operation, so applications must not assume a retry is safe.

## Limitations

The SDK does not expose policy administration, delegation, identity enrollment, certificate management, or additional Authorization endpoints.
