# VeriAIAgents Python Partner Preview

This documentation describes the prepared, unpublished `veriai-sdk` 0.8.0b3 source update. The last retained release evidence is for 0.8.0b2. The new update retains that version's Partner Preview Gateway status route while tightening trust verification.

## Start here

1. Review the [release notes](RELEASE_NOTES.md), [changelog](CHANGELOG.md), and [security guidance](SECURITY.md). Historical 0.8.0b1 and 0.8.0b2 artifact evidence remains unchanged; no 0.8.0b3 artifact has been published.
2. Confirm the [compatibility matrix](../developer/Compatibility.md) and [known limitations](../partner/Known_Limitations.md).
3. Follow the [Python Quick Start](../developer/Quick_Start.md).
4. Run the examples from `examples/` with the SDK and its declared dependencies available.
5. Complete the [partner onboarding](../partner/Partner_Onboarding.md) and [release-readiness](../partner/Release_Readiness.md) checks before endpoint testing.

## Current SDK surface

| Capability | Availability |
| --- | --- |
| `AuthorizationClient` | Available |
| `TrustRegistryClient` | Available |
| `EnrollmentClient` | Available |
| Local identity and CSR | Available |
| Certificate retrieval and verification | Available |
| Authoritative certificate status | Available |
| Certificate trust evaluation | Available with separately configured trust anchor and authoritative status |
| Required BTR-bound trust | Fail closed; authoritative binding unavailable to SDK |
| Runtime-chain evidence retrieval | Deferred; Partner Preview access unconfirmed |
| Async client | Deferred |

The partner lifecycle example uses the real SDK core and configured endpoints; the offline example uses synthetic material and mocked transport. No example exposes administrative certificate operations.

## Source locations

- SDK: `repository root`
- Examples: `examples/`
- Developer documentation: `docs/developer/`
- Partner documentation: `docs/partner/`
- Release documentation: `docs/release/`
