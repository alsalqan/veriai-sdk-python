# VeriAIAgents Partner Preview Overview

The Partner Preview exposes a Python 3.12 SDK for local agent identity initialization, certification enrollment/retrieval, certificate trust/status verification, Authorization, and Blockchain Trust Registry (BTR) contracts. The prepared `veriai-sdk` version is 0.8.0b3; it is not yet published. It retains the 0.8.0b2 Partner Preview Gateway status route and tightens trust checks as described in the [compatibility notes](../developer/Compatibility.md).

## Available now

| Capability | Status |
| --- | --- |
| `AuthorizationClient` | Implemented for Authorization v1 decisions |
| `TrustRegistryClient` | Implemented for BTR REST v1 publish, status, and reconciliation |
| Synchronous verified HTTP transport | Implemented |
| Direct mTLS credential references | Implemented |
| Typed authorization and publication outcomes | Implemented |
| Bounded retry and BTR idempotency safeguards | Implemented |

Bounded partner IA/PKI operations are available through `EnrollmentClient` and `CertificateStatusClient`; general-purpose IA/PKI administration clients are not available. Async clients, bearer-token authentication, and non-Python SDKs are also deferred.

## Preview objective

The preview lets a partner validate two integration paths:

1. Ask the Authorization service for an authoritative `ALLOW` or `DENY` decision.
2. Publish and inspect canonical trust events through BTR without treating caller-supplied identity fields as authoritative.

```mermaid
flowchart LR
    P[Partner agent application] -->|Python SDK over TLS 1.3 mTLS| A[Authorization service]
    P -->|Python SDK over TLS 1.3 mTLS| B[BTR REST v1 contract]
    A --> I[Authoritative identity and policy data]
    B --> E[Authoritative certificate evidence]
    B --> L[Configured ledger adapter boundary]
```

TLS 1.3 with direct mTLS is the Partner Preview deployment requirement. The service derives caller identity from the authenticated peer and authoritative service data, not an untrusted JSON identity claim.

## Important qualification

The BTR implementation is a fail-closed publication boundary. Repository evidence does not establish a deployed smart contract, active production blockchain connection, operational signer or wallet, production endpoint, or operational SLA. A disabled ledger returns `NotConfigured`; it cannot fabricate confirmation.

Continue with [Enterprise Architecture](Enterprise_Architecture.md), [Security Model](Security_Model.md), and [Partner Onboarding](Partner_Onboarding.md).
