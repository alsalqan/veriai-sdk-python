# Partner Preview Roadmap

This roadmap classifies known follow-on areas. It is not a delivery schedule or commitment.

## Implemented baseline

- Python 3.12 package `veriai-sdk` 0.8.0b2; 0.8.0b3 trust-boundary changes are prepared and not yet published.
- Shared immutable configuration, direct mTLS credential references, verified synchronous transport, bounded retries, compatibility metadata, and sanitized exceptions.
- `AuthorizationClient` for Authorization v1 decisions.
- `TrustRegistryClient` for BTR REST v1 publish, status, and reconciliation.
- Typed publication outcomes and safe ambiguous-publication recovery.

## Deferred SDK capabilities

| Area | Classification |
| --- | --- |
| General-purpose `IdentityClient` | Deferred; bounded partner enrollment is available through `EnrollmentClient` |
| General-purpose `PKIClient` | Deferred; certificate retrieval/status are available through the bounded partner clients |
| Async Python client | Deferred |
| Java, .NET, TypeScript, and Go SDKs | Future, separately gated |
| Bearer-token authentication | Unsupported unless an authoritative service contract later permits it |
| Automatic credential acquisition/rotation | Deferred beyond current provider boundary |

## Deployment and hardening work

- Separately authorize and validate Partner Preview endpoint composition.
- Perform live TLS 1.3 mTLS and service contract testing.
- Select, integrate, and validate a ledger adapter before claiming operational blockchain publication.
- Establish monitoring, capacity, backup, recovery, incident response, and operational ownership.
- Define service-level objectives or agreements only after measured deployment evidence.
- Complete release security and compatibility review for each artifact.

```mermaid
flowchart LR
    B[Implemented Python baseline] --> E[Authorized endpoint validation]
    E --> H[Operational hardening]
    B --> I[Identity and PKI contract gates]
    B --> L[Future language SDK gates]
    H --> R[Separately approved release]
```

No roadmap item changes the frozen current API or indicates availability until its own architecture, implementation, and validation gates complete.
