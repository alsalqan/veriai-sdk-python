# Python SDK Quick Start

Install the pinned Partner Preview artifact with Python 3.12, then configure the organization enrollment credential without placing it in source control:

```console
python3.12 -m pip install ./veriai_sdk-0.8.0b3-py3-none-any.whl
export VERIAI_ORGANIZATION_ENROLLMENT_KEY='provided-out-of-band'
```

## Complete partner journey

```console
veriai agent init --agent-id partner-agent-01 --organization-id preview-partner --directory ./agent-01
veriai cert request --ia-url https://ia.example --csr ./agent-01/request.csr.pem --agent-id partner-agent-01 --display-name "Partner Agent 01" --organization-id preview-partner --capability partner-preview
veriai cert status --ia-url https://ia.example --enrollment-id <request-uuid>
veriai cert retrieve --ia-url https://ia.example --enrollment-id <request-uuid> --certificate-out ./agent-01/certificate.pem --chain-out ./agent-01/ca-chain.pem
veriai cert verify --certificate ./agent-01/certificate.pem --chain ./agent-01/ca-chain.pem --key ./agent-01/private-key.pem --agent-id partner-agent-01 --organization-id preview-partner --trust-anchor /etc/veriai/agent-trust-root.pem
```

`agent init` creates an RSA-3072 private key with mode `0600`, derives its public key, and creates the governed CSR locally. Only the CSR is submitted. Requested capabilities are separate enrollment metadata and become authoritative only after administrator approval.

Use the organization enrollment key only with the enrollment transport. Configure a separate status transport with the Partner Gateway base URL, partner mTLS material, and a verified server trust anchor. Certificate status resolves through `POST /api/v2/certificate-status/resolve`.

Programmatic integrations use `EnrollmentClient`, `CertificateStatusClient`, `evaluate_agent_trust`, and `verify_agent_trust`. Supply the independently obtained root PEM as `trust_anchor_pem` for trust evaluation. The CLI command above performs local and anchor checks; it does not query status. BTR `REQUIRED` currently fails closed because authoritative certificate/chain binding is not exposed by the SDK status contract.

For a runnable **offline, synthetic-only** exercise of enrollment, retrieval, certificate status, local/anchor verification and BTR client operations, run `PYTHONPATH=src python examples/partner_preview_offline.py` from `repository root`. It contacts no service and does not demonstrate live issuance or ledger confirmation. The `0.8.0b3` wheel is not published by this preparation.
