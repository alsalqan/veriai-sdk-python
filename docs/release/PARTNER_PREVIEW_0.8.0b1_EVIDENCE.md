# Partner Preview SDK 0.8.0b1 Release Evidence

This document preserves the bounded validation evidence for the Python Partner Preview release candidate. It is not a production-readiness, endpoint-availability, blockchain-readiness, or SLA claim.

## Artifact identity

- Distribution: `veriai-sdk`
- Version: `0.8.0b1`
- Supported Python: `>=3.12,<3.13`
- Wheel: `veriai_sdk-0.8.0b1-py3-none-any.whl`
- SHA-256: `e89eef4fb8b8a17896e8820c354ff00c0a3eb361c176d921ad2b360f0444b0f2`

## Phase 2 implementation validation

- Complete SDK suite: `92 passed`
- Strict static typing: `33 source files`, pass
- Package build: pass
- Isolated package installation/import smoke: pass
- CLI help and execution smoke: pass
- RSA-3072 local key generation and mode `0600`: pass
- Private-key non-transmission tests: pass
- Certificate/key, chain, SAN/SPIFFE, profile, status, and trust tests: pass

## Phase 3 partner-consumption validation

The exact wheel was installed into a fresh Python 3.12 environment and imported from that environment's `site-packages`, not the repository source tree. An isolated governed lifecycle used ephemeral IA data, CA material, real OpenSSL signer state, PKI composition, and CAS state.

- Partner CLI initialization: pass
- Enrollment submission and status: pass
- Governed administration outside the partner SDK: pass
- Certificate issuance, retrieval, local verification, and Active authoritative status: pass
- Certificate trust with `BTREvidenceRequirement.NOT_REQUIRED`: pass; `btr_evidence_valid=None`
- `BTREvidenceRequirement.REQUIRED` without evidence: fail closed as required
- Positive REQUIRED BTR evidence: not exercised because the isolated lifecycle has no governed BTR publication; no evidence was manufactured
- Production, CA, SC-2, Partner Demo, DNS, and authentication mutations: none

Representative isolated evidence (ephemeral identifiers, not production records):

- Agent: `phase3-agent-4a33d549bc3b`
- Enrollment request: `f2cd462f-68a5-4c4b-9746-b8d77c545209`
- Identity: `cdf7de72-cebf-5eb2-8c78-b4678c907b72`
- Certificate serial: `1000`
- Certificate SHA-256 fingerprint: `afd2414f1c8ba809b5390f2bc2f0f0e0e9c0017f7878808ceb31008fadfd7767`
- Authoritative status: `Active`
- Certificate trusted: `true`

## Explicit release boundaries

- Administrative approve, reject, and issue operations are excluded.
- Async APIs, bearer-token authentication, and non-Python SDKs are excluded.
- No live production endpoint, production SLA, production blockchain readiness, or general production-readiness claim is made.
- No Chain/Workflow Credential is introduced, and SC-2 semantics are unchanged.
