# Partner Onboarding

## Prerequisites

- Python 3.12 runtime.
- Approved `veriai-sdk` 0.8.0b1 package artifact and integrity information.
- Authorized Authorization and BTR Partner Preview endpoints.
- A trusted CA bundle or approved system trust configuration.
- A client certificate and matching private-key reference for direct mTLS.
- An authoritative platform identity and SPIFFE assignment provisioned outside the SDK.
- Agreement on API v1 and PCR schema/canonicalization version 1.
- An application owner for error handling, idempotency, credential protection, and audit integration.

## Onboarding checklist

1. Review the [Partner Preview Overview](Partner_Preview_Overview.md) and [Known Limitations](Known_Limitations.md).
2. Verify the Python and compatibility matrix.
3. Install the approved wheel in an isolated environment.
4. Configure separate Authorization and BTR base URLs.
5. Configure TLS verification and paired mTLS credential references.
6. Validate an Authorization `ALLOW` and `DENY` response in the authorized preview environment.
7. Validate all BTR publication business states expected by the integration.
8. Exercise ambiguous publication recovery with the original request ID.
9. Confirm logs contain no private-key material or sensitive payloads.
10. Record environment-specific owners, escalation paths, and readiness evidence.

## Acceptance criteria

```mermaid
flowchart TD
    P[Prerequisites complete] --> T[TLS 1.3 mTLS connectivity verified]
    T --> A[Authorization outcomes handled]
    A --> B[BTR outcomes and recovery handled]
    B --> S[Security and logging review]
    S --> R[Partner preview acceptance]
```

Partner acceptance is environment-specific. SDK unit tests and package validation do not prove live endpoint readiness, blockchain operation, performance, availability, or regulatory compliance.

Use the [Python Quick Start](../developer/Quick_Start.md) for code and [Release Readiness](Release_Readiness.md) for the evidence gate.
