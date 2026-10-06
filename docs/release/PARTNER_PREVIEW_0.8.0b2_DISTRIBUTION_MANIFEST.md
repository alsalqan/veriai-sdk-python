# Partner Preview SDK 0.8.0b2 Distribution Manifest

| Field | Value |
| --- | --- |
| Package | `veriai-sdk` |
| Version | `0.8.0b2` |
| Python | `>=3.12,<3.13` |
| Wheel | `veriai_sdk-0.8.0b2-py3-none-any.whl` |
| SHA-256 | `a682ee4bee9884a213254be43f2a5efb5c11b12a5f878670e01360cce0fc9f46` |
| CLI | `veriai` |

Verify and install the exact local artifact:

```console
sha256sum veriai_sdk-0.8.0b2-py3-none-any.whl
python3.12 -m pip install ./veriai_sdk-0.8.0b2-py3-none-any.whl
```

## Partner Gateway configuration

- Enrollment uses the organization enrollment credential through its own configured transport.
- Certificate status uses a separately configured transport with partner mTLS and verified server trust.
- The external status operation is `POST /api/v2/certificate-status/resolve`.
- The frozen request fields are `protocol_version`, `request_id`, `requested_at`, and `fingerprint_sha256`.
- The frozen response fields are `certificate_id`, `fingerprint_sha256`, `agent_id`, `identity_id`, `identity_version`, `canonical_spiffe_id`, `certificate_status`, `valid_from`, `valid_until`, `status_version`, and `resolved_at`.

Certificate trust is independent of BTR when BTR is `NOT_REQUIRED`. When BTR is `REQUIRED`, governed evidence is validated fail closed. Administrative approve/reject/issue operations are excluded. This preview introduces no Chain/Workflow Credential and makes no production-readiness, SLA, live-endpoint, or production-blockchain claim.
