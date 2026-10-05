# Banking Use Case

## Scenario: controlled invoice-review agent

A bank operates an internal agent that reviews invoices but must not approve payments outside its delegated scope. The scenario demonstrates the intended trust chain without claiming a live production deployment.

```mermaid
flowchart LR
    R[Register agent identity] --> C[Issue workload certificate and SPIFFE identity]
    C --> A[Request authorization for invoice read]
    A -->|ALLOW| W[Perform approved review]
    A -->|DENY| X[Stop and audit denial]
    C --> P[Publish certificate lifecycle event]
    P --> S[Inspect publication status]
    S --> V[Verify typed trust-publication outcome]
```

## Concise workflow

1. The partner locally creates the agent key and CSR and submits the bounded enrollment request through `EnrollmentClient`; authoritative ownership and lifecycle attributes remain platform-controlled.
2. Privileged administrators approve and issue outside the partner SDK. The partner then retrieves the certificate/chain and verifies its SPIFFE identity and authoritative status through the bounded SDK APIs.
3. The agent connects using direct TLS 1.3 mTLS. The service derives caller identity from the authenticated peer rather than accepting an agent ID from request JSON.
4. `AuthorizationClient` requests a decision for a target such as `payments:invoice:123` and action `read`.
5. The application proceeds only on typed `ALLOW`; typed `DENY` stops the operation without being treated as a network error.
6. After authoritative certificate evidence exists, `TrustRegistryClient.publish` submits a certificate lifecycle event using one stable `publication_request_id` and the opaque evidence ID.
7. The application handles `Requested`, `Submitted`, `Confirmed`, `Rejected`, `NotConfigured`, `Failed`, or `ReconciliationRequired` explicitly.
8. If the publish response is lost, the application calls status lookup using the original request ID. If required, it invokes digest-based reconciliation.

## What this demonstrates

The flow demonstrates authoritative identity resolution, mTLS caller binding, policy decisions, canonical trust publication, and safe recovery semantics. It does not demonstrate a production blockchain, banking certification, regulatory approval, operational availability, or an SLA.

See [Security Model](Security_Model.md) and [Release Readiness](Release_Readiness.md).
