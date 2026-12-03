# Partner Preview Release Readiness

Release evidence must include the wheel SHA-256, complete SDK test result, installation/import smoke test, CLI execution tests, local private-key custody evidence, frozen enrollment contract compatibility, certificate/status negative paths, and explicit BTR requirement policy tests.

For `0.8.0b2`, evidence must additionally prove the external `/api/v2/certificate-status/resolve` namespace, configured partner mTLS, strict response validation, and absence of an executable internal-namespace fallback.

For prepared `0.8.0b3`, additionally verify configured trust-anchor positive and negative cases, BTR-required fail-closed behavior, synchronized API/CLI and migration documentation, and runnable synthetic examples. Runtime-chain access and authoritative BTR binding remain explicitly unsupported until their partner boundaries are established. Release acceptance requires implementation, focused tests, examples and documentation to pass together; the `0.8.0b3` candidate wheel and source distribution have been built and verified, but not published.

Operational endpoint, DNS, authentication-provider, blockchain, SLA, and regulatory readiness remain environment-specific gates. Building the SDK does not claim those gates are complete.
