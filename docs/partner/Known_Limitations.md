# Known Partner Preview Limitations

## SDK limitations

- Only Python 3.12 (`>=3.12,<3.13`) is supported.
- Only synchronous APIs are available.
- `AuthorizationClient`, `TrustRegistryClient`, the bounded partner `EnrollmentClient`, and `CertificateStatusClient` are implemented.
- General-purpose `IdentityClient` and `PKIClient` administration surfaces are deferred.
- Bearer-token authentication and automatic credential refresh are unavailable.
- SPIFFE Workload API acquisition and administrative certificate approval/issuance are outside the SDK. Partner agent RSA-3072 key and CSR generation are local SDK operations.
- Java, .NET, TypeScript, and Go SDKs are not included.

## BTR and deployment limitations

- The repository does not demonstrate a deployed smart contract or active production blockchain connection.
- No operational signer, wallet, RPC client, or confirmed on-chain capability is included.
- The default BTR ledger boundary is fail closed and may return `NotConfigured`.
- A typed `Confirmed` contract exists, but this documentation does not claim production confirmation evidence.
- The prepared `0.8.0b3` SDK cannot establish authoritative certificate/chain binding from its BTR status projection. BTR `REQUIRED` trust fails closed even for a correlated confirmed status; independent ledger verification is not implemented.
- Runtime-chain evidence retrieval is not exposed by the SDK. The existing three-hop BTR read route has a dashboard caller boundary; Partner Preview access is not established.
- Live Partner Preview endpoint contract tests require separate authorization and environment evidence.
- Package `0.8.0b2` defines the external Partner Gateway status contract but does not deploy the gateway, issue its service identity, or authorize its PKI peer policy.
- No operational SLA, throughput, latency, disaster-recovery, or capacity commitment is defined.

## Integration limitations

- Authorization has no Partner Preview status-recovery endpoint.
- BTR publication permits at most two transport attempts and may still produce `AmbiguousOutcomeError`.
- The partner must retain the original publication request ID for recovery.
- Compatibility is limited to API v1 and PCR schema/canonicalization version 1.
- The SDK does not deploy, configure, or monitor platform services.

## Interpretation

Reserved namespaces and configuration fields do not make deferred clients available. Typed states describe contract outcomes; they do not prove that every infrastructure-dependent outcome can be produced in an unconfigured environment.

See [Roadmap](Roadmap.md) for deferred areas without delivery commitments.
