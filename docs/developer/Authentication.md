# Python SDK Authentication

Partner Preview service access uses direct mTLS through the SDK authentication boundary. Bearer-token authentication is not available.

## mTLS configuration

```python
from pathlib import Path

from veriai_sdk.auth import AuthenticationMaterial, MTLSCredentialsProvider

provider = MTLSCredentialsProvider(
    AuthenticationMaterial(
        client_certificate=Path("/run/secrets/client-cert.pem"),
        client_private_key=Path("/run/secrets/client-key.pem"),
    )
)
```

Certificate and private-key references must be supplied together. The transport passes these references to its verified TLS client; it does not read, log, return, or serialize private-key material through SDK models.

Server trust is configured separately:

```python
from pathlib import Path

from veriai_sdk import TLSConfig

tls = TLSConfig(trust_anchor=Path("/etc/veriai/partner-ca.pem"))
```

## Provider boundary

Custom credential providers may implement the public protocol:

```python
from veriai_sdk.auth import AuthenticationMaterial
from veriai_sdk.models import ServiceName


class WorkloadCredentialProvider:
    def prepare(self, *, service: ServiceName) -> AuthenticationMaterial:
        return self._material_for(service)

    def refresh(self, *, service: ServiceName) -> AuthenticationMaterial:
        return self._refresh_for(service)

    def _material_for(self, service: ServiceName) -> AuthenticationMaterial:
        raise NotImplementedError

    def _refresh_for(self, service: ServiceName) -> AuthenticationMaterial:
        raise NotImplementedError
```

The provider owns credential acquisition and refresh. In version 0.8.0b3, the synchronous transport calls `prepare` when creating a per-service HTTP client; automatic refresh-and-retry is not implemented.

Partner Gateway deployments use distinct authentication boundaries: the enrollment client uses its organization enrollment credential, and the certificate-status client uses partner mTLS. Do not reuse the enrollment credential for status access.

## Failure behavior

- Invalid local credential configuration fails closed during model validation.
- Missing service endpoints raise `ConfigurationError`.
- An HTTP 401 with a valid error envelope raises `AuthenticationError`.
- Service-declared BTR business outcomes such as `Rejected` remain responses, not authentication exceptions.
- Malformed error envelopes raise `ProtocolError`.

## Caller identity

The SDK does not accept an application-supplied agent identifier as authoritative authentication. The service maps the authenticated mTLS peer to authoritative caller identity. Applications should not infer authenticated identity from request JSON.

## Partner Preview limitations

The SDK does not provide bearer tokens, SPIFFE Workload API acquisition, administrative certificate issuance, service-authentication key generation, wallet integration, or automatic credential rotation. It does provide local RSA-3072 partner-agent key and CSR generation; that private key is never used as the organization enrollment credential. A custom provider can supply service-authentication references obtained by an authorized external credential system without changing service wire contracts.
