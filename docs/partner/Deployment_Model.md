# Partner Preview Deployment Model

The SDK runs inside the partner application process. It uses synchronous verified HTTPS connections to separately operated enrollment, certificate-status, Authorization, and BTR endpoints as required by the partner workflow.

Enrollment and certificate status use separate logical transports. Enrollment uses the organization credential; Partner Gateway status resolution uses partner mTLS. This separation does not make administrative certification operations available to partners.

## Reference topology

```mermaid
flowchart LR
    subgraph Partner
        APP[Python 3.12 application]
        SDK[veriai-sdk 0.8.0b3 prepared]
        SEC[Mounted certificate, key, and CA references]
        APP --> SDK
        SEC --> SDK
    end
    subgraph PreviewEnvironment[Authorized Partner Preview environment]
        AUTH[Authorization endpoint]
        BTR[BTR endpoint]
        DEP[Authoritative dependencies]
        AUTH --> DEP
        BTR --> DEP
    end
    SDK -->|Direct TLS 1.3 mTLS| AUTH
    SDK -->|Direct TLS 1.3 mTLS| BTR
```

## Assumptions

- Python is `>=3.12,<3.13`.
- Endpoint URLs, certificates, private-key references, and trust anchors are provisioned by authorized operators.
- Network paths permit direct verified mTLS without TLS interception that breaks peer validation.
- The environment supplies authoritative identity, policy, and certificate evidence dependencies.
- Any ledger adapter is explicitly configured and independently operated.

The SDK reuses a connection pool per configured service. Partners should close the transport through its context manager. The SDK does not deploy servers or manage containers, service discovery, databases, wallets, keys, blockchain nodes, RPC connections, schedulers, or workers.

## Security responsibilities

Partners own endpoint allowlisting, secret-file permissions, credential lifecycle, trust-anchor updates, application logging, result handling, and operational monitoring. Platform operators own service-side TLS 1.3 enforcement, peer-certificate validation, authoritative dependency configuration, durable storage, and ledger-adapter configuration.

## Evidence boundary

No current repository evidence establishes a live Partner Preview environment, production BTR route deployment, active blockchain connection, production signer, operational wallet, capacity result, or SLA. Those require separate deployment and readiness authorization.

See [Partner Onboarding](Partner_Onboarding.md) and [Release Readiness](Release_Readiness.md).
