# VeriAIAgents Python Partner Preview

This release package accompanies `veriai-sdk` 0.8.0b1. It contains release metadata, mock-only examples, and links to the validated developer and partner documentation. It does not duplicate the SDK source tree.

## Start here

1. Review the [release notes](RELEASE_NOTES.md), [changelog](CHANGELOG.md), and [security guidance](SECURITY.md).
2. Confirm the [compatibility matrix](docs/developer/Compatibility.md) and [known limitations](docs/partner/Known_Limitations.md).
3. Follow the [Python Quick Start](docs/developer/Quick_Start.md).
4. Run the examples from `examples/` with the SDK and its declared dependencies available.
5. Complete the [partner onboarding](docs/partner/Partner_Onboarding.md) and [release-readiness](docs/partner/Release_Readiness.md) checks before endpoint testing.

## Current SDK surface

| Capability | Availability |
| --- | --- |
| `AuthorizationClient` | Available |
| `TrustRegistryClient` | Available |
| `IdentityClient` | Deferred |
| `PKIClient` | Deferred |
| Async client | Deferred |

The examples use deterministic mocked transports and make no network requests. They demonstrate client composition and typed results, not a live service, production blockchain, or operational SLA.

## Source locations

- SDK: repository root
- Examples: `examples/`
- Developer documentation: `docs/developer/`
- Partner documentation: `docs/partner/`
- Release documentation: `docs/release/`
