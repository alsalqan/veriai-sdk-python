# Python SDK Configuration

SDK configuration models are immutable, reject unknown fields, and validate their bounds during construction.

## Complete example

```python
from pathlib import Path

from veriai_sdk import (
    RetryPolicy,
    SDKConfig,
    ServiceEndpoints,
    TLSConfig,
    TimeoutConfig,
)
from veriai_sdk.auth import AuthenticationMaterial, MTLSCredentialsProvider
from veriai_sdk.models import CompatibilityConfig

config = SDKConfig(
    endpoints=ServiceEndpoints(
        authorization="https://authorization.partner.example",
        trust_registry="https://btr.partner.example",
    ),
    tls=TLSConfig(trust_anchor=Path("/etc/veriai/partner-ca.pem")),
    authentication_provider=MTLSCredentialsProvider(
        AuthenticationMaterial(
            client_certificate=Path("/run/secrets/client-cert.pem"),
            client_private_key=Path("/run/secrets/client-key.pem"),
        )
    ),
    timeouts=TimeoutConfig(
        connect_seconds=5.0,
        read_seconds=30.0,
        write_seconds=30.0,
        pool_seconds=5.0,
    ),
    retry_policy=RetryPolicy(
        maximum_attempts=2,
        initial_backoff_seconds=0.25,
        maximum_backoff_seconds=2.0,
        retry_http_statuses=(429, 502, 503, 504),
    ),
    compatibility=CompatibilityConfig(),
    maximum_response_bytes=1_048_576,
)
```

## Endpoints

Configure only services the application uses. A client request without its service endpoint raises `ConfigurationError` with reason code `service_endpoint_missing`.

Identity Authority and PKI endpoints support enrollment and certificate-status clients. Organization enrollment credentials are projected through `OrganizationEnrollmentCredentialsProvider`; certificate-status service authentication uses the governed mTLS provider.

For the Partner Preview Gateway, configure separate logical transports: enrollment uses the organization enrollment credential, while certificate status uses partner mTLS and the PKI/status endpoint. The public status operation is `POST /api/v2/certificate-status/resolve`; the organization enrollment credential is not status authorization.

The CLI reads `VERIAI_ORGANIZATION_ENROLLMENT_KEY`. It never prints this value and never accepts private-key contents as configuration.

## TLS

Choose exactly one:

```python
TLSConfig(use_system_trust=True)
```

```python
TLSConfig(trust_anchor=Path("/etc/veriai/partner-ca.pem"))
```

Neither zero nor two trust modes are valid. TLS verification cannot be disabled.

## Timeouts and connection reuse

Timeouts are positive seconds and map to HTTP connect, read, write, and connection-pool phases. `SyncHTTPTransport` reuses one client per configured service. Close it explicitly or use it as a context manager.

## Retries

`maximum_attempts` includes the first attempt and is between 1 and 5. Backoff starts at `initial_backoff_seconds` and is capped by `maximum_backoff_seconds`. BTR publication independently caps total attempts at 2 even when the shared policy permits more.

See [Retry and Idempotency](Retry_and_Idempotency.md) before changing retry statuses.

## Response limits and identity

`maximum_response_bytes` defaults to 1 MiB. Oversized responses raise `ProtocolError`. The default user agent and SDK version are `veriai-sdk/0.8.0b2` and `0.8.0b2`.

## Security notes

- Do not place private-key contents in configuration; provide filesystem references.
- `authentication_provider` and private-key references are excluded or redacted from model representations.
- The SDK does not select configuration from environment variables automatically.
