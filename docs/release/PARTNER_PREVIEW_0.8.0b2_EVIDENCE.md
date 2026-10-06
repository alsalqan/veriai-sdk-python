# Partner Preview SDK 0.8.0b2 Release Evidence

## Artifact

- Version: `0.8.0b2`
- Python: `3.12.3`
- Wheel: `veriai_sdk-0.8.0b2-py3-none-any.whl`
- SHA-256: `a682ee4bee9884a213254be43f2a5efb5c11b12a5f878670e01360cce0fc9f46`
- Build result: PASS
- Fresh wheel installation/import: PASS
- Installed origin: isolated Python 3.12 `site-packages`
- Repository-source import: NO

## Validation

- Complete SDK suite: `121 passed`
- Strict mypy: `33 source files`, PASS
- CLI entry point/help: PASS
- External status namespace: PASS
- Internal status runtime fallback absent: PASS
- Existing mTLS certificate/key and trust-anchor projection: PASS
- Redirects disabled: PASS
- Sanitized status/authentication failure handling: PASS
- Local RSA-3072 key custody/non-transmission regressions: PASS
- Enrollment, retrieval, certificate verification, authoritative status, and trust regressions: PASS
- BTR `NOT_REQUIRED` independence: PASS
- BTR `REQUIRED` missing/malformed/unconfirmed/mismatched evidence fail closed: PASS
- Administrative partner operations absent: PASS
- Git diff whitespace validation: PASS

## Frozen compatibility boundary

Version `0.8.0b2` changes only the public Partner Gateway certificate-status route from the historical internal namespace used by `0.8.0b1` to `POST /api/v2/certificate-status/resolve`. Request and response models, certificate trust semantics, and BTR semantics are unchanged.

The Partner Gateway is not implemented by this SDK release. Future PKI authorization for `spiffe://iveritech.com/service/partner-preview-gateway` requires separate peer-policy authorization. No IA, PKI, gateway, production, CA, BTR, SC-2, Partner Demo, listener, firewall, DNS, credential, or certificate mutation was performed for this release.
