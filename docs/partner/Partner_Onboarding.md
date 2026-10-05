# Partner Onboarding

1. Obtain the approved wheel and verify its SHA-256.
2. Use Python 3.12 and an isolated environment.
3. Receive the organization enrollment credential out of band.
4. Run `veriai agent init`; confirm the private key remains local with mode `0600`.
5. Submit the CSR and requested capabilities, retain the request UUID, and poll status.
6. Retrieve the issued leaf and public CA chain.
7. Verify key correlation, 365-day validity, chain, DNS SAN, SPIFFE URI, KU/EKU, and authoritative CAS status.
8. Require BTR evidence only for a workflow whose existing SC-2 contract requires it.
9. Complete negative-path, logging, and credential-custody review.

Partners never approve, reject, or issue certificates through the SDK.
