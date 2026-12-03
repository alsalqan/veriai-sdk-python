# Partner Preview SDK 0.8.0b3 release candidate

Status: **candidate prepared; publication not authorized**. This record does not
claim a live service, independent ledger verification, runtime-chain partner access,
or production readiness.

The candidate artifacts are in `dist/0.8.0b3-candidate/`:

| Artifact | SHA-256 |
| --- | --- |
| `veriai_sdk-0.8.0b3-py3-none-any.whl` | `1d843432dd39364c25fc193dfcd5c048f9f470cffa30e4ef0181c7c4656ff27f` |
| `veriai_sdk-0.8.0b3.tar.gz` | `f495be8ee0201b144ad241fe7f460443457f03dfb930980b167584f69c8477e0` |

Verify the candidate before approval or transfer:

```console
cd dist/0.8.0b3-candidate
sha256sum --check SHA256SUMS
```

The wheel was built from the source distribution with an offline isolated copy and
local build dependencies. Its source modules match the candidate working tree. The
source distribution contains the README, runnable examples, schema snapshots and
tests. The wheel contains the SDK and CLI, but not the separate documentation tree.

Validation: retained focused SDK tests passed; the candidate wheel installed offline
into a fresh Python 3.12 environment using supported `cryptography 45.0.7`; installed
metadata and import origin, dependency consistency, CLI help, and the documented
offline synthetic enrollment/retrieval/status/trust/BTR example passed. No focused
suite was repeated during artifact preparation. The initial incomplete artifact
attempt was retained separately at `/tmp/veriai-sdk-b3-incomplete-artifacts/`; it is
not the release candidate.

Compatibility and security behavior are in [Compatibility](../developer/Compatibility.md)
and [API Reference](../developer/API_Reference.md). In particular, trust evaluation
requires a separately configured anchor; BTR `REQUIRED` fails closed until its
authoritative binding is available; runtime-chain Partner Preview access remains
unconfirmed. The local self-certificate check remains distinct from trusted path
verification and authorization.

Publication requires a separate explicit approval identifying the publication
destination and the two artifact SHA-256 values above. This preparation does not
authorize or perform a publication.
