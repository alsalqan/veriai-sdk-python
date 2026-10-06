# Python SDK Quick Start

Install the pinned Partner Preview artifact with Python 3.12, then configure the organization enrollment credential without placing it in source control:

```console
python3.12 -m pip install ./veriai_sdk-0.8.0b2-py3-none-any.whl
export VERIAI_ORGANIZATION_ENROLLMENT_KEY='provided-out-of-band'
```

## Complete partner journey

```console
veriai agent init --agent-id partner-agent-01 --organization-id preview-partner --directory ./agent-01
veriai cert request --ia-url https://ia.example --csr ./agent-01/request.csr.pem --agent-id partner-agent-01 --display-name "Partner Agent 01" --organization-id preview-partner --capability partner-preview
veriai cert status --ia-url https://ia.example --enrollment-id <request-uuid>
veriai cert retrieve --ia-url https://ia.example --enrollment-id <request-uuid> --certificate-out ./agent-01/certificate.pem --chain-out ./agent-01/ca-chain.pem
veriai cert verify --certificate ./agent-01/certificate.pem --chain ./agent-01/ca-chain.pem --key ./agent-01/private-key.pem --agent-id partner-agent-01 --organization-id preview-partner
```

`agent init` creates an RSA-3072 private key with mode `0600`, derives its public key, and creates the governed CSR locally. Only the CSR is submitted. Requested capabilities are separate enrollment metadata and become authoritative only after administrator approval.

Use the organization enrollment key only with the enrollment transport. Configure a separate status transport with the Partner Gateway base URL, partner mTLS material, and a verified server trust anchor. Certificate status resolves through `POST /api/v2/certificate-status/resolve`.

Programmatic integrations use `EnrollmentClient`, `CertificateStatusClient`, `evaluate_agent_trust`, and `verify_agent_trust`. BTR evidence is explicitly `NOT_REQUIRED` or `REQUIRED`; ordinary certificate trust never silently depends on BTR.
