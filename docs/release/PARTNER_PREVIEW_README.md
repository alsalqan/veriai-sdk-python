# VeriAIAgents Python Partner Preview

This release package accompanies `veriai-sdk` 0.8.0b1. It contains release metadata, mock-only examples, and links to the validated developer and partner documentation. It does not duplicate the SDK source tree.

## Start here

1. Review the [release notes](RELEASE_NOTES.md), [changelog](CHANGELOG.md), and [security guidance](SECURITY.md).
2. Confirm the [compatibility matrix](../python/Compatibility.md) and [known limitations](../partner/Known_Limitations.md).
3. Follow the [Python Quick Start](../python/Quick_Start.md).
4. Run the examples from `sdk/python/examples/` with the SDK and its declared dependencies available.
5. Complete the [partner onboarding](../partner/Partner_Onboarding.md) and [release-readiness](../partner/Release_Readiness.md) checks before endpoint testing.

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

- SDK: `sdk/python/`
- Examples: `sdk/python/examples/`
- Developer documentation: `docs/sdk/python/`
- Partner documentation: `docs/sdk/partner/`
- Release documentation: `docs/sdk/release/`
