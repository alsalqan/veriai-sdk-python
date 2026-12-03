# Python SDK Compatibility

## Version matrix

| Component | Partner Preview support |
| --- | --- |
| Distribution | `veriai-sdk` |
| Package version | `0.8.0b3` (prepared, not published) |
| Python | `>=3.12,<3.13` |
| SDK API version | `v1` |
| Supported service API versions | `v1` |
| BTR response header | `VeriAI-BTR-API-Version: 1` |
| PCR schema versions | `1` |
| PCR canonicalization versions | `1` |

The package follows Semantic Versioning. Partner Preview releases use the `0.x` line; breaking public API changes may require a new minor version while the package remains pre-1.0.

## Configuration metadata

```python
from veriai_sdk.models import CompatibilityConfig

compatibility = CompatibilityConfig(
    sdk_api_version="v1",
    supported_service_api_versions=("v1",),
    supported_pcr_schema_versions=(1,),
    supported_pcr_canonicalization_versions=(1,),
)
```

The model is immutable and rejects unknown fields. These values describe the current SDK compatibility envelope; they do not negotiate or transform unsupported wire formats.

## BTR enforcement

Every BTR response must include `VeriAI-BTR-API-Version: 1`. A missing or different value raises `ProtocolError` with reason code `service_api_version_missing`. Publication status envelopes must contain `api_version: "v1"`.

## Schema snapshots

The distribution source contains frozen development snapshots for Authorization v1 and BTR Batch 5/REST v1. They define the implemented request shapes and compatibility annotations. Runtime response validation is performed by immutable Pydantic models.

## Partner Preview limitations

| Capability | Status |
| --- | --- |
| Authorization v1 decision client | Supported |
| BTR REST v1 client | Supported |
| Partner enrollment/certificate retrieval client | Supported |
| Authoritative certificate-status client | Supported |
| General-purpose IA/PKI administration clients | Deferred |
| Async API | Deferred |
| Java, .NET, TypeScript, and Go SDKs | Not part of this Python package |
| Live endpoint contract tests | Require a separately authorized environment |

Do not interpret reserved configuration fields as evidence that deferred clients or endpoints exist.

## Upgrade guidance

Before upgrading, compare the SDK version, service API version, PCR schema version, and PCR canonicalization version. `0.8.0b3` retains the `0.8.0b2` gateway status route but changes trust behavior: provide a separately trusted `trust_anchor_pem` to agent-trust evaluation; without it verification fails closed. `TrustVerificationResult` adds the required `trust_anchor_valid` field, which changes serialized result shape and direct model construction. `REQUIRED` BTR verification no longer succeeds on a confirmed request ID alone and remains unavailable pending an authoritative binding. Local `verify_issued_certificate` and CLI verification without `--trust-anchor` retain their self-check semantics and must not be interpreted as anchor validation. Runtime-chain Partner Preview access remains unconfirmed.
