# Partner Integration Workflow

```text
local RSA-3072 key -> local CSR -> enrollment request -> Requested
-> administrator approval -> Approved -> issuance -> CertificateIssued
-> retrieve leaf/chain -> local verification -> authoritative CAS status
-> optional BTR evidence only when the governed workflow requires it
```

The private key never enters an HTTP payload. Capabilities remain enrollment metadata; the CSR contains identity material only. Preserve the enrollment request UUID for status and retrieval idempotency.

For `0.8.0b2`, route authoritative status through the Partner Preview Gateway with partner mTLS. Keep that transport separate from enrollment authentication; administrative approval, rejection, and issuance remain server-side only.

Certificate trust and BTR evidence are separate dimensions. `NOT_REQUIRED` does not consult BTR. `REQUIRED` fails closed unless existing BTR publication evidence is Confirmed and correlated by its governed publication request ID.
