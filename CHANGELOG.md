# Changelog

All notable Partner Preview SDK changes are recorded here. The project uses Semantic Versioning and the Partner Preview remains on a pre-1.0 line.

## 0.8.0b1

### Added

- Python 3.12 package metadata and typed `veriai_sdk` namespace.
- Shared immutable configuration, compatibility, authentication-provider, transport, and exception foundations.
- Synchronous `AuthorizationClient` and frozen Authorization v1 models.
- Synchronous `TrustRegistryClient` with publish, status, and reconciliation operations.
- Seven-state discriminated BTR publication response model.
- BTR API-version enforcement, strict UUID/digest paths, status recovery, and ambiguous-outcome handling.
- Developer and partner documentation sets.
- Mock-only Partner Preview examples.

### Security

- TLS verification cannot be disabled through SDK configuration.
- Direct mTLS certificate and private-key references are paired and redacted.
- Publication retries preserve the original request ID, serialized body, and correlation ID.
- Service business outcomes remain typed responses rather than transport exceptions.

### Deferred

- Identity Authority and PKI clients.
- Async and non-Python SDKs.
- Live endpoint contract testing and production blockchain composition.

No earlier public Partner Preview release is documented by this package.
