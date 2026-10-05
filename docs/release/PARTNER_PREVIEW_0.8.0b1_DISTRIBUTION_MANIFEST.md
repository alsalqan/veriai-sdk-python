# Partner Preview SDK 0.8.0b1 Distribution Manifest

## Artifact

| Field | Value |
| --- | --- |
| Distribution | `veriai-sdk` |
| Version | `0.8.0b1` |
| Wheel | `veriai_sdk-0.8.0b1-py3-none-any.whl` |
| SHA-256 | `e89eef4fb8b8a17896e8820c354ff00c0a3eb361c176d921ad2b360f0444b0f2` |
| Python | `>=3.12,<3.13` |
| CLI | `veriai` |

Verify before installation:

```console
sha256sum veriai_sdk-0.8.0b1-py3-none-any.whl
python3.12 -m pip install ./veriai_sdk-0.8.0b1-py3-none-any.whl
```

The calculated digest must exactly match the manifest.

## Minimum partner configuration

- Python 3.12 isolated environment
- Authorized IA base URL supplied with `--ia-url` or programmatically
- `VERIAI_ORGANIZATION_ENROLLMENT_KEY`, delivered out of band and excluded from source control and logs
- Writable private local directory for the agent key, CSR, issued certificate, and public chain
- Governed public CA trust material and reachable authorized service endpoints appropriate to the environment

## Partner workflow

1. `veriai agent init` creates the RSA-3072 private key and CSR locally; the private key is mode `0600`.
2. `veriai cert request` submits the CSR and non-authoritative requested capabilities.
3. `veriai cert status` observes the certification lifecycle.
4. Privileged administrators approve/reject/issue outside the SDK.
5. `veriai cert retrieve` obtains the issued leaf and public CA chain.
6. `veriai cert verify` checks local key correlation, validity, chain, SAN/SPIFFE identity, and certificate profile.
7. Programmatic clients resolve authoritative certificate status and evaluate trust.

## Trust behavior

- Certificate trust validates local certificate evidence, authoritative Active status, fingerprint correlation, and identity correlation.
- With `BTREvidenceRequirement.NOT_REQUIRED`, absent BTR evidence leaves `btr_evidence_valid=None` and does not invalidate certificate trust.
- With `BTREvidenceRequirement.REQUIRED`, missing, malformed, unconfirmed, or mismatched governed publication evidence fails closed.
- This release does not create or redefine BTR/SC-2 evidence or introduce a Chain/Workflow Credential.

## Exclusions and preview limitations

- No SDK or CLI approve, reject, or issue operation
- No async API, bearer-token authentication, or non-Python SDK
- No bundled production credentials or endpoint
- No production SLA, production-readiness certification, or production blockchain-readiness claim
- Positive REQUIRED BTR evidence was not exercised in the isolated lifecycle because no governed publication existed; missing required evidence was verified to fail closed
