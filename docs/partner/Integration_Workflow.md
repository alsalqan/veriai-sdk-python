# Partner Integration Workflow

This workflow covers only the implemented Python Partner Preview clients.

## Preparation

1. Confirm Python 3.12 and obtain the approved `veriai-sdk` 0.8.0b1 artifact.
2. Obtain Partner Preview Authorization and BTR base URLs from the environment operator.
3. Provision the trusted CA and mTLS certificate/key references through an approved credential process.
4. Confirm supported API v1 and PCR schema/canonicalization version 1.
5. Configure bounded timeouts, response limits, and retries.

## Runtime workflow

```mermaid
sequenceDiagram
    participant App as Partner agent
    participant SDK as Python SDK
    participant Auth as Authorization
    participant BTR as Trust Registry

    App->>SDK: authorize(target, action)
    SDK->>Auth: POST decision over TLS 1.3 mTLS
    Auth-->>SDK: typed ALLOW or DENY
    SDK-->>App: AuthorizationResponse
    App->>SDK: publish(original request ID, evidence ID, event)
    SDK->>BTR: POST publication, at most 2 attempts
    BTR-->>SDK: typed publication outcome
    SDK-->>App: PublicationResponse
    opt Outcome is ambiguous
        SDK-->>App: AmbiguousOutcomeError
        App->>SDK: get_status(original request ID)
        SDK->>BTR: GET publication status
        BTR-->>SDK: status or publication_not_found
    end
    opt Reconciliation is required
        App->>SDK: reconcile(publication digest)
        SDK->>BTR: POST reconciliation
        BTR-->>SDK: typed outcome or publication_not_found
    end
```

## Integration rules

- Do not place identity, trust level, certificate fingerprint, or SPIFFE identity into BTR requests as authoritative claims.
- Generate a publication request ID once and preserve it across attempts and recovery.
- Handle every typed publication state explicitly.
- Treat `AmbiguousOutcomeError` as potentially committed; use status lookup with the original request ID.
- Reconciliation accepts exactly 64 lowercase hexadecimal digest characters.
- Do not add unbounded application retries around the SDK.

Detailed code examples are in the [Python Quick Start](../developer/Quick_Start.md), [TrustRegistryClient guide](../developer/TrustRegistryClient.md), and [AuthorizationClient guide](../developer/AuthorizationClient.md).
