# VeriAIAgents Python SDK 0.8.0b3 Release Notes (prepared, not published)

`0.8.0b3` adds separately configured trust-anchor validation, requires that anchor for agent trust evaluation, and fails required BTR trust closed until authoritative certificate/chain binding is available. It does not publish a package or claim independent ledger verification. See [API reference](docs/developer/API_Reference.md), [compatibility and migration](docs/developer/Compatibility.md), and the offline synthetic example in `examples/partner_preview_offline.py`.

## Previous 0.8.0b2 release

Release `0.8.0b2` is the Python 3.12 Partner Preview compatibility release for the Partner Preview Gateway. It supersedes `0.8.0b1` for external certificate-status access while retaining the partner certification lifecycle plus synchronous Authorization and BTR clients.

The certificate-status client uses `POST /api/v2/certificate-status/resolve`. Status uses partner mTLS; enrollment continues to use a separately configured organization enrollment credential. The frozen request/response models, certificate trust semantics, and BTR semantics are unchanged.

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

No Chain/Workflow Credential is introduced.

See the [Partner Preview README](PARTNER_PREVIEW_README.md), [security policy](SECURITY.md), and [known limitations](docs/partner/Known_Limitations.md).
