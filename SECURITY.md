# Partner Preview Security Guidance

## Supported release

This package documents `veriai-sdk` 0.8.0b2 for Python 3.12. As a beta Partner Preview, it must be evaluated in an authorized non-production environment before broader use.

## Reporting security issues

Use the private security-reporting channel supplied by the VeriAIAgents Partner Preview program. Do not publish suspected vulnerabilities, credentials, certificate material, endpoint details, or reproduction data in a public issue. This repository does not define a public response-time commitment or SLA.

## Partner responsibilities

- Protect mTLS certificates, private-key files, and trust anchors with least-privilege filesystem controls.
- Validate endpoint ownership and require direct TLS 1.3 mTLS in the preview environment.
- Never disable certificate verification or infer caller identity from request JSON.
- Avoid logging credentials, raw sensitive payloads, or private-key material.
- Retain each original BTR `publication_request_id` for retry and status recovery.
- Treat `AmbiguousOutcomeError` as potentially committed and use status lookup rather than generating a replacement ID.
- Handle negative Authorization and BTR business outcomes explicitly.
- Keep organization enrollment credentials separate from the partner-mTLS material used by the Partner Preview Gateway status transport.

## SDK security properties

The SDK enforces verified TLS configuration, paired mTLS credential references, bounded retries, response-size limits, UTF-8 JSON and schema validation, BTR version headers, and sanitized exceptions. The platform resolves authoritative identity and publication evidence server-side.

## Exclusions

The SDK does not manage certificate issuance, private keys, wallets, blockchain nodes, RPC, databases, schedulers, workers, or service deployment. Repository evidence does not establish operational blockchain confirmation or live-service security validation.

See the detailed [Security Model](docs/partner/Security_Model.md) and [Authentication guide](docs/developer/Authentication.md).
