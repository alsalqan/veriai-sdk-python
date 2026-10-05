# VeriAIAgents Python SDK 0.8.0b1 Release Notes

Release `0.8.0b1` is the Python 3.12 Partner Preview of the unified VeriAIAgents SDK. It provides the partner certification lifecycle plus synchronous Authorization and BTR clients.

## Included

- Distribution: `veriai-sdk`
- Import namespace: `veriai_sdk`
- Supported Python: `>=3.12,<3.13`
- `AuthorizationClient` for Authorization v1 decisions
- `TrustRegistryClient` for BTR REST v1 publication, status, and reconciliation
- Typed enrollment, certificate retrieval, authoritative status, and trust APIs
- Local RSA-3072 key/CSR generation and the partner `veriai` CLI
- Explicit BTR-required versus certificate-only trust policy
- Immutable configuration and compatibility models
- Mandatory TLS verification and direct mTLS credential references
- Bounded retries, publication idempotency safeguards, response-size limits, and sanitized exceptions
- Typed BTR outcomes: `Requested`, `Rejected`, `NotConfigured`, `Submitted`, `Confirmed`, `Failed`, and `ReconciliationRequired`

## Partner Preview boundaries

Administrative approve/reject/issue operations, async APIs, bearer-token authentication, and non-Python SDKs are not available. This release does not itself establish a live endpoint, blockchain integration, SLA, or production-readiness certification.

See the [Partner Preview README](PARTNER_PREVIEW_README.md), [security policy](SECURITY.md), and [known limitations](../partner/Known_Limitations.md).
