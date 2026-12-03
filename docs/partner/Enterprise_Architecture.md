# Enterprise Architecture

VeriAIAgents separates identity, certificate, authorization, and trust-publication responsibilities. The Partner Preview SDK is a client boundary, not a replacement for those authoritative services.

## Logical architecture

```mermaid
flowchart TB
    subgraph Partner[Partner environment]
        W[Agent workload]
        S[veriai-sdk 0.8.0b3 prepared]
        C[mTLS certificate and key references]
        W --> S
        C --> S
    end

    subgraph Platform[VeriAIAgents platform]
        IA[Identity Authority]
        PKI[PKI and workload identity]
        AUTH[Authorization]
        BTR[Blockchain Trust Registry]
        CAS[Authoritative certificate evidence]
        LEDGER[Ledger adapter boundary]
        AUTH --> IA
        BTR --> IA
        BTR --> CAS
        BTR --> LEDGER
    end

    S -->|AuthorizationClient| AUTH
    S -->|TrustRegistryClient| BTR
```

## Trust boundaries

- The partner manages application behavior, SDK configuration, credential references, and secure handling of results.
- Direct TLS 1.3 mTLS authenticates the connection in a conforming Partner Preview deployment.
- Authenticated SPIFFE identity is derived from the verified peer certificate and checked against authoritative identity data.
- Authorization resolves authoritative identity and policy context before returning `ALLOW` or `DENY`.
- BTR resolves server-side certificate evidence and identity before constructing canonical publication content.
- Ledger publication is accessed through a ledger-neutral adapter. No production blockchain implementation is claimed by this preview.

## SDK boundaries

The unified namespace provides `AuthorizationClient`, `TrustRegistryClient`, bounded partner enrollment/certificate retrieval, and authoritative certificate-status verification. It does not expose IA/PKI administration, wallets, blockchain key management, RPC infrastructure, databases, schedulers, workers, or runtime composition. Partner agent private-key generation is local and remains in partner custody.

## Data flow properties

Caller-supplied BTR data is limited to an idempotency identifier, an opaque source-evidence reference, and an event type. Identity, SPIFFE ID, certificate fingerprint, trust level, certificate status, and revocation status are resolved server-side.

See [Security Model](Security_Model.md) for controls and [Deployment Model](Deployment_Model.md) for assumptions.
