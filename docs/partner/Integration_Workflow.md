# Partner Integration Workflow

```text
local RSA-3072 key -> local CSR -> enrollment request -> Requested
-> administrator approval -> Approved -> issuance -> CertificateIssued
-> retrieve leaf/chain -> local verification -> authoritative CAS status
-> optional BTR evidence only when the governed workflow requires it
```

The private key never enters an HTTP payload. Capabilities remain enrollment metadata; the CSR contains identity material only. Preserve the enrollment request UUID for status and retrieval idempotency.

For `0.8.0b3`, route authoritative status through the Partner Preview Gateway with partner mTLS. Keep that transport separate from enrollment authentication; administrative approval, rejection, and issuance remain server-side only.

Certificate trust and BTR evidence are separate dimensions. `NOT_REQUIRED` does not consult BTR. In `0.8.0b3`, `REQUIRED` fails closed even for a confirmed correlated publication: the SDK status projection does not establish authoritative binding to the certificate or chain.
