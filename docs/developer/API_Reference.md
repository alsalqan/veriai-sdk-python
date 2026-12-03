# Python SDK API Reference

Partner Preview version: `0.8.0b3` (prepared; not published).

`CertificateStatusClient.resolve()` sends the frozen four-field request to `POST /api/v2/certificate-status/resolve`. Configure its transport with partner mTLS separately from the organization-credential enrollment transport.

Public lifecycle clients and functions:

- `EnrollmentClient.submit`, `status`, and `retrieve_certificate`
- `generate_rsa_private_key`, `create_csr`, `inspect_csr`
- `evaluate_issued_certificate`, `verify_issued_certificate`
- `verify_trusted_certificate_chain(certificate_pem=..., chain_pem=..., trust_anchor_pem=..., now=None)`
- `CertificateStatusClient.resolve`
- `evaluate_agent_trust` and fail-closed `verify_agent_trust`

Public typed models include `EnrollmentRequest`, `EnrollmentResponse`, `CertificationStatus`, `CertificateMetadata`, `IssuedCertificate`, `CertificateChain`, `CertificateStatus`, `TrustVerificationResult`, and `BTREvidenceRequirement`.

`verify_issued_certificate` is a local self-certificate check, including the local key; its `chain_valid` is not a configured trust-anchor decision. `verify_trusted_certificate_chain` verifies the X.509 client-certificate path against the separately supplied PEM anchor, without a private key; it raises `CertificateValidationError` on failure. It does not bind the certificate to a caller-supplied expected agent identity, resolve certificate status, prove possession of a peer key, or authorize actions. Trust anchors must come from an independently configured trusted source, not from the supplied certificate chain.

`evaluate_agent_trust` and `verify_agent_trust` accept `trust_anchor_pem=...` and combine local self-certificate checks, that configured-anchor validation, and authoritative status/identity/fingerprint checks. Without an anchor they fail closed with `certificate_trust_anchor_required`. The result exposes `trust_anchor_valid`. `BTREvidenceRequirement.NOT_REQUIRED` leaves `btr_evidence_valid=None`. `REQUIRED` always fails closed in this preview: the current SDK status projection cannot authoritatively bind a confirmed BTR publication to the certificate. A confirmed, ID-correlated response reports `btr_authoritative_binding_unavailable`; it is not independent ledger verification. Invalid BTR requirement types raise `ValueError`.

Administrative approve, reject, and issue operations are intentionally absent.

## CLI

The installed `veriai` entry point is a thin adapter over the same public SDK core:

- `veriai agent init`
- `veriai cert request`
- `veriai cert status`
- `veriai cert retrieve`
- `veriai cert verify`

`veriai cert verify` remains a local self-certificate check by default. Add `--trust-anchor /absolute/path/root.pem` for configured-anchor path verification; success then includes `trust_anchor_valid: true`. Neither variant checks authoritative status or BTR. Both require the local key file and return JSON with exit code 0 on success or a sanitized JSON error and exit code 2 on failure.

Runtime-chain evidence retrieval is not exposed by this SDK. The existing BTR three-hop read route requires a dashboard caller; Partner Preview access is not established. No dynamic-chain authorization or new chain credential is provided.

Commands return nonzero status on failure and never print private-key or organization-credential contents. There are no administrative approve, reject, or issue commands.
