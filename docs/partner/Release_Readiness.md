# Partner Preview Release Readiness

SDK implementation validation is complete for `veriai-sdk` 0.8.0b1: the SDK-I1 and SDK-I2 focused suites passed, package build and wheel inspection passed, and developer documentation validation passed. This is software evidence, not live deployment evidence.

## Readiness categories

| Category | Current evidence | Partner release requirement |
| --- | --- | --- |
| Python package | Version 0.8.0b1 built and inspected | Deliver approved artifact and checksum |
| Unit behavior | SDK-I2 regression suite: 68 passed | Preserve results for released source |
| Public clients | Authorization and BTR implemented | Verify intended imports in release artifact |
| TLS/mTLS configuration | Unit-validated boundaries | Verify TLS 1.3 mTLS against target environment |
| Wire compatibility | Frozen schemas and unit validation | Run separately authorized endpoint contract tests |
| BTR persistence/service behavior | Batch 4C and Batch 5 validation completed | Verify deployed service composition |
| Blockchain operation | Not evidenced | Required only if claiming operational publication |
| Operations and SLA | Not defined | Establish separately before an operational commitment |

## Release gate

```mermaid
flowchart TD
    S[SDK artifact and tests] --> C[Contract and compatibility review]
    C --> M[Target TLS 1.3 mTLS validation]
    M --> E[Authorized endpoint contract tests]
    E --> O[Operational and security acceptance]
    O --> P[Partner Preview release decision]
```

## Required evidence before partner use

- Approved wheel provenance, version, and SHA-256.
- Supported Python and dependency review.
- Environment-specific endpoint ownership and trust anchors.
- Successful mutual TLS authentication and SPIFFE caller mapping.
- Authorization outcome tests and BTR publish/status/reconcile contract tests.
- Negative-path evidence for fail-closed dependencies and malformed responses.
- Partner review of retry, idempotency, redaction, and credential storage.
- Explicit statement of whether the ledger is disabled, test-only, or operational.

Release approval must not imply a production blockchain, SLA, regulatory certification, or deferred API availability without separate evidence.
