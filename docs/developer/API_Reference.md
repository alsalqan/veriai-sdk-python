# Python SDK API Reference

This reference describes the public Partner Preview API implemented by `veriai-sdk` 0.8.0b1.

## Top-level exports

`veriai_sdk` exports:

- `AuthorizationClient`, `AuthorizationDecision`, `AuthorizationRequest`, `AuthorizationResponse`
- `TrustRegistryClient`
- `SDKConfig`, `ServiceEndpoints`, `TLSConfig`, `TimeoutConfig`, `RetryPolicy`
- `VeriAISDKError` and its public subclasses
- `__version__`

BTR models are imported from `veriai_sdk.trust_registry`; authentication and transport types are imported from `veriai_sdk.auth` and `veriai_sdk.transport`.

## Clients

### `AuthorizationClient`

```text
AuthorizationClient(transport: SyncTransport)

authorize(request: AuthorizationRequest) -> AuthorizationResponse
```

Uses `POST /api/v1/authorization/decisions`. See [AuthorizationClient](AuthorizationClient.md).

### `TrustRegistryClient`

```text
TrustRegistryClient(transport: SyncTransport)

publish(request: PublishTrustRequest) -> PublicationResponse

get_status(
    *,
    publication_request_id: UUID,
) -> PublicationStatusResponse | None

reconcile(
    *,
    publication_digest: str,
) -> PublicationResponse | None
```

See [TrustRegistryClient](TrustRegistryClient.md) for routes, validation, and outcomes.

## Configuration

```text
ServiceEndpoints(
    identity_authority: str | None = None,
    pki: str | None = None,
    authorization: str | None = None,
    trust_registry: str | None = None,
)

TimeoutConfig(
    connect_seconds: float = 5.0,
    read_seconds: float = 30.0,
    write_seconds: float = 30.0,
    pool_seconds: float = 5.0,
)

RetryPolicy(
    maximum_attempts: int = 2,
    initial_backoff_seconds: float = 0.25,
    maximum_backoff_seconds: float = 2.0,
    retry_http_statuses: tuple[int, ...] = (429, 502, 503, 504),
)

TLSConfig(
    use_system_trust: bool = False,
    trust_anchor: Path | None = None,
)
```

`SDKConfig` combines endpoints, TLS, an authentication provider, timeouts, retries, compatibility metadata, user agent, SDK version, and a response-size limit. See [Configuration](Configuration.md).

## Authentication and transport

```text
AuthenticationMaterial(
    client_certificate: Path | None = None,
    client_private_key: Path | None = None,
)

MTLSCredentialsProvider(material: AuthenticationMaterial)
SyncHTTPTransport(config: SDKConfig)
```

`AuthenticationProvider` is a protocol with `prepare(service=...)` and `refresh(service=...)`. The current transport calls `prepare`; automatic refresh and bearer tokens are not implemented.

## BTR models

`PublishTrustRequest` contains a UUID `publication_request_id`, canonical UUID-text `source_evidence_id`, and `PublicationEventType`.

`PublicationResponse` is a state-discriminated union:

| State | Model fields beyond request ID and state |
| --- | --- |
| `Requested` | None |
| `Rejected` | `reason_code` |
| `NotConfigured` | `reason_code` |
| `Submitted` | `ledger_transaction_reference` |
| `Confirmed` | `ledger_transaction_reference`, `confirmation_evidence_sha256` |
| `Failed` | `reason_code` |
| `ReconciliationRequired` | `reason_code` |

`PublicationStatusResponse` contains `api_version="v1"`, `publication_request_id`, a lowercase SHA-256 `publication_digest`, and nested `publication`.

## Partner Preview omissions

There is no public `IdentityClient`, `PKIClient`, asynchronous API, bearer-token provider, or general-purpose raw HTTP client contract.
