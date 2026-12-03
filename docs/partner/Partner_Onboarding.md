# Partner Onboarding

1. Use an approved wheel and verify its published SHA-256. `0.8.0b3` is prepared but not yet published; no artifact hash is claimed here.
2. Use Python 3.12 and an isolated environment.
3. Receive the organization enrollment credential out of band.
4. Run `veriai agent init`; confirm the private key remains local with mode `0600`.
5. Submit the CSR and requested capabilities, retain the request UUID, and poll status.
6. Retrieve the issued leaf and public CA chain.
7. Configure the separate partner-mTLS status transport and verify key correlation, 365-day validity, chain, DNS SAN, SPIFFE URI, KU/EKU, and authoritative status through the Partner Preview Gateway.
8. Require BTR evidence only for a workflow whose existing SC-2 contract requires it.
9. Complete negative-path, logging, and credential-custody review.

Partners never approve, reject, or issue certificates through the SDK.
