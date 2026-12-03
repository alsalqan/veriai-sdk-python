# Python SDK Developer Guide

The `veriai-sdk` Partner Preview supports Python 3.12 and provides synchronous clients for Authorization, the Blockchain Trust Registry (BTR), partner certification enrollment/retrieval, and authoritative certificate status. General-purpose IA/PKI administration clients are deferred.

In prepared `0.8.0b3`, public certificate-status resolution uses the Partner Preview Gateway operation `POST /api/v2/certificate-status/resolve`. Its partner-mTLS transport is configured separately from organization-credential enrollment. See [API reference](API_Reference.md) for independently configured agent-certificate anchors and BTR-required fail-closed limitations.

## Contents

- [Quick Start](Quick_Start.md)
- [API Reference](API_Reference.md)
- [Configuration](Configuration.md)
- [Authentication](Authentication.md)
- [TrustRegistryClient](TrustRegistryClient.md)
- [AuthorizationClient](AuthorizationClient.md)
- [Error Handling](Error_Handling.md)
- [Retry and Idempotency](Retry_and_Idempotency.md)
- [Compatibility](Compatibility.md)

## Architecture

```mermaid
flowchart LR
    App[Partner application] --> AC[AuthorizationClient]
    App --> BC[TrustRegistryClient]
    AC --> T[SyncHTTPTransport]
    BC --> T
    T --> C[SDKConfig]
    T --> AP[AuthenticationProvider]
    AP --> M[mTLS certificate and key references]
    T --> AS[Authorization service]
    T --> BS[BTR service]
```

Models are immutable Pydantic models. Clients serialize them to the frozen JSON wire contracts. The shared transport provides TLS verification, mTLS credential references, timeouts, bounded retries, response limits, correlation IDs, and sanitized errors.

## Supported surface

| Area | Partner Preview status |
| --- | --- |
| Authorization client | Available |
| BTR client and models | Available |
| Partner enrollment and certificate retrieval | Available through `EnrollmentClient` |
| Authoritative certificate status | Available through `CertificateStatusClient` |
| General-purpose IA/PKI administration clients | Deferred |
| Synchronous transport | Available |
| Asynchronous transport | Not available |
| Direct mTLS | Available |
| Bearer-token authentication | Not available |

The SDK does not manage wallets, private keys, blockchain nodes, databases, schedulers, or service runtime composition. An mTLS private-key path is a credential reference; the SDK does not expose key contents.

## Development principles

- Keep a publication's `publication_request_id` unchanged across retries and recovery.
- Treat BTR business states as typed responses, not exceptions.
- Treat transport, protocol, authentication, configuration, compatibility, and ambiguous-outcome failures as SDK exceptions.
- Never disable TLS verification.
- Use `close()` or a context manager to release pooled HTTP connections.
- Pin integrations to supported API and PCR compatibility versions.

See [Compatibility](Compatibility.md) for the current version matrix and [Retry and Idempotency](Retry_and_Idempotency.md) before adding application-level retries.
