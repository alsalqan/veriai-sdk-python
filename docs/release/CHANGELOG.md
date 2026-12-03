# Changelog

All notable Partner Preview SDK changes are recorded here. The project uses Semantic Versioning and the Partner Preview remains on a pre-1.0 line.

## 0.8.0b3 (prepared, not published)

- Add configured client-certificate trust-anchor path verification and an optional CLI `--trust-anchor` check. Existing local self-certificate validation remains distinct.
- Require a separately supplied trust anchor for agent trust evaluation. `REQUIRED` BTR trust fails closed because the SDK projection does not establish authoritative certificate/chain binding. These are intentional security-related behavior changes from `0.8.0b2`.
- Document and exercise enrollment, retrieval, status, certificate and BTR client boundaries with an offline synthetic example. Runtime-chain retrieval and independent ledger verification remain unsupported.

## 0.8.0b2

### Changed

- The public partner certificate-status client now calls `POST /api/v2/certificate-status/resolve` through the Partner Preview Gateway.
- Enrollment organization credentials and status partner-mTLS configuration remain separate.

The frozen request and response schemas, certificate trust behavior, and BTR requirement semantics are unchanged. Administrative approve/reject/issue operations remain excluded, and no Chain/Workflow Credential is introduced. This beta release makes no production-readiness, SLA, live-endpoint, or production-blockchain claim.

## 0.8.0b1

### Added

- Python 3.12 package metadata and typed `veriai_sdk` namespace.
- Shared immutable configuration, compatibility, authentication-provider, transport, and exception foundations.
- Synchronous `AuthorizationClient` and frozen Authorization v1 models.
- Synchronous `TrustRegistryClient` with publish, status, and reconciliation operations.
- Seven-state discriminated BTR publication response model.
- BTR API-version enforcement, strict UUID/digest paths, status recovery, and ambiguous-outcome handling.
- Developer and partner documentation sets.
- A Partner Preview example using the real SDK core and configured service endpoint.
- Typed certification enrollment, request status, and certificate retrieval.
- Local key/CSR generation, chain/key/SAN/SPIFFE/profile verification, and CAS status client.
- Explicit certificate trust and optional governed BTR evidence evaluation.
- Partner-facing agent/certificate CLI journey and real SDK-core example.

### Security

- TLS verification cannot be disabled through SDK configuration.
- Direct mTLS certificate and private-key references are paired and redacted.
- Publication retries preserve the original request ID, serialized body, and correlation ID.
- Service business outcomes remain typed responses rather than transport exceptions.

### Deferred

- General-purpose Identity Authority and PKI administration clients; the bounded partner `EnrollmentClient` and `CertificateStatusClient` are included.
- Async and non-Python SDKs.
- Live endpoint contract testing and production blockchain composition.

No earlier public Partner Preview release is documented by this package.
