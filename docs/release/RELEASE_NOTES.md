# VeriAIAgents Python SDK 0.8.0b1 Release Notes

Release `0.8.0b1` is the Python 3.12 Partner Preview of the unified VeriAIAgents SDK. It provides synchronous clients for Authorization and the Blockchain Trust Registry (BTR).

## Included

- Distribution: `veriai-sdk`
- Import namespace: `veriai_sdk`
- Supported Python: `>=3.12,<3.13`
- `AuthorizationClient` for Authorization v1 decisions
- `TrustRegistryClient` for BTR REST v1 publication, status, and reconciliation
- Immutable configuration and compatibility models
- Mandatory TLS verification and direct mTLS credential references
- Bounded retries, publication idempotency safeguards, response-size limits, and sanitized exceptions
- Typed BTR outcomes: `Requested`, `Rejected`, `NotConfigured`, `Submitted`, `Confirmed`, `Failed`, and `ReconciliationRequired`

## Partner Preview boundaries

`IdentityClient`, `PKIClient`, async APIs, bearer-token authentication, and non-Python SDKs are not available. This release does not establish a live Partner Preview endpoint, active production blockchain integration, operational wallet or signer, SLA, or production-readiness certification.

See the [Partner Preview README](PARTNER_PREVIEW_README.md), [security policy](SECURITY.md), and [known limitations](../partner/Known_Limitations.md).
