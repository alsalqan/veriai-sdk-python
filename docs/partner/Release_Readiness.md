# Partner Preview Release Readiness

Release evidence must include the wheel SHA-256, complete SDK test result, installation/import smoke test, CLI execution tests, local private-key custody evidence, frozen enrollment contract compatibility, certificate/status negative paths, and explicit BTR requirement policy tests.

For `0.8.0b2`, evidence must additionally prove the external `/api/v2/certificate-status/resolve` namespace, configured partner mTLS, strict response validation, and absence of an executable internal-namespace fallback.

Operational endpoint, DNS, authentication-provider, blockchain, SLA, and regulatory readiness remain environment-specific gates. Building the SDK does not claim those gates are complete.
