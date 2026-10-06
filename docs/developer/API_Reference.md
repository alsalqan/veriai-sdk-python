# Python SDK API Reference

Partner Preview version: `0.8.0b2`.

`CertificateStatusClient.resolve()` sends the frozen four-field request to `POST /api/v2/certificate-status/resolve`. Configure its transport with partner mTLS separately from the organization-credential enrollment transport. The response model and certificate/BTR trust semantics are unchanged from `0.8.0b1`.

Public lifecycle clients and functions:

- `EnrollmentClient.submit`, `status`, and `retrieve_certificate`
- `generate_rsa_private_key`, `create_csr`, `inspect_csr`
- `evaluate_issued_certificate`, `verify_issued_certificate`
- `CertificateStatusClient.resolve`
- `evaluate_agent_trust` and fail-closed `verify_agent_trust`

Public typed models include `EnrollmentRequest`, `EnrollmentResponse`, `CertificationStatus`, `CertificateMetadata`, `IssuedCertificate`, `CertificateChain`, `CertificateStatus`, `TrustVerificationResult`, and `BTREvidenceRequirement`.

`BTREvidenceRequirement.NOT_REQUIRED` leaves `btr_evidence_valid=None`. `REQUIRED` requires a Confirmed `PublicationStatusResponse` correlated by the existing `publication_request_id` contract.

Administrative approve, reject, and issue operations are intentionally absent.

## CLI

The installed `veriai` entry point is a thin adapter over the same public SDK core:

- `veriai agent init`
- `veriai cert request`
- `veriai cert status`
- `veriai cert retrieve`
- `veriai cert verify`

Commands return nonzero status on failure and never print private-key or organization-credential contents. There are no administrative approve, reject, or issue commands.
