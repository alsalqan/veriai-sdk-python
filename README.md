# VeriAIAgents Python Partner Preview

This release package accompanies `veriai-sdk` 0.8.0b2. It contains release metadata, a real SDK-core partner lifecycle example, and links to the validated developer and partner documentation. It does not duplicate the SDK source tree. Version `0.8.0b2` supersedes `0.8.0b1` for Partner Preview Gateway certificate-status access.

## Start here

1. Verify the [distribution manifest](docs/release/PARTNER_PREVIEW_0.8.0b2_DISTRIBUTION_MANIFEST.md) and review the [release evidence](docs/release/PARTNER_PREVIEW_0.8.0b2_EVIDENCE.md), [release notes](RELEASE_NOTES.md), [changelog](CHANGELOG.md), and [security guidance](SECURITY.md). Historical `0.8.0b1` evidence remains preserved under `docs/release/`.
2. Confirm the [compatibility matrix](docs/developer/Compatibility.md) and [known limitations](docs/partner/Known_Limitations.md).
3. Follow the [Python Quick Start](docs/developer/Quick_Start.md).
4. Run the examples from `examples/` with the SDK and its declared dependencies available.
5. Complete the [partner onboarding](docs/partner/Partner_Onboarding.md) and [release-readiness](docs/partner/Release_Readiness.md) checks before endpoint testing.

## Current SDK surface

| Capability | Availability |
| --- | --- |
| `AuthorizationClient` | Available |
| `TrustRegistryClient` | Available |
| `EnrollmentClient` | Available |
| Local identity and CSR | Available |
| Certificate retrieval and verification | Available |
| Authoritative certificate status | Available |
| Explicit certificate/BTR trust evaluation | Available |
| Async client | Deferred |

The partner lifecycle example uses the real SDK core and configured endpoints. No example exposes administrative certificate operations.

## Source locations

- SDK: `src/veriai_sdk/`
- Examples: `examples/`
- Developer documentation: `docs/developer/`
- Partner documentation: `docs/partner/`
- Release documentation: `docs/release/`
