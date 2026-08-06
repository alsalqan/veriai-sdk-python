# Partner Preview Security Model

The security model is fail closed: missing trust configuration, authentication, authoritative dependencies, compatible protocol data, or ledger capability does not become a successful trust assertion.

## Connection and caller identity

- Partner Preview deployments require direct TLS 1.3 mTLS.
- The SDK always verifies server TLS using either the system trust store or one explicit trust anchor. There is no `verify=False` option.
- Client certificate and private-key references must be configured together.
- Private-key content is not part of SDK request models and is excluded from representations.
- The platform derives the caller's SPIFFE identity from the authenticated certificate and validates it against the `spiffe://iveritech.com` trust domain and authoritative identity data.
- Bearer-token authentication is not supported by the current SDK contract.

## Decision and publication integrity

Authorization returns typed `ALLOW` or `DENY` decisions with authoritative identity context. BTR accepts no caller-provided authoritative identity or certificate claims. It constructs canonical publication records from authoritative evidence and preserves durable lifecycle transitions and event history.

```mermaid
flowchart TD
    R[Partner request] --> T{TLS 1.3 and mTLS valid?}
    T -->|No| F[Fail closed]
    T -->|Yes| S[Derive authenticated SPIFFE identity]
    S --> A{Authoritative identity and evidence valid?}
    A -->|No or unavailable| F
    A -->|Yes| D[Authorization decision or canonical publication]
    D --> L{Ledger configured and outcome known?}
    L -->|No| O[Typed NotConfigured, Failed, or ReconciliationRequired]
    L -->|Yes| P[Typed publication state]
```

## Failure semantics

Valid negative outcomes are data, not SDK failures:

- Authorization `DENY` is a typed response.
- BTR `Rejected`, `NotConfigured`, `Failed`, and `ReconciliationRequired` are typed responses.
- Transport, authentication, protocol, compatibility, configuration, timeout, and ambiguous-outcome failures are sanitized SDK exceptions.

The SDK enforces response-size limits, UTF-8 JSON, response schemas, and the BTR version header. It does not expose raw malformed payloads through exceptions.

## Shared responsibility

Partners must protect certificate and key files, restrict filesystem permissions, provision trusted CA material, rotate credentials outside the current SDK, validate endpoint ownership, retain original publication IDs, and avoid logging secrets or sensitive payloads. VeriAIAgents services remain responsible for authoritative resolution, policy enforcement, canonical publication, and fail-closed service outcomes.

See [Deployment Model](Deployment_Model.md) and [Known Limitations](Known_Limitations.md).
