# Python SDK Quick Start

## Requirements and installation

The Partner Preview requires Python 3.12. Install the built distribution from your approved artifact source:

```console
python3.12 -m pip install veriai-sdk==0.8.0b1
```

The package requires `httpx` and Pydantic. It supports Python `>=3.12,<3.13`.

## Configure a client

The following example uses an explicit trust anchor and direct mTLS credential references:

```python
from pathlib import Path

from veriai_sdk import SDKConfig, ServiceEndpoints, TLSConfig
from veriai_sdk.auth import AuthenticationMaterial, MTLSCredentialsProvider
from veriai_sdk.transport import SyncHTTPTransport
from veriai_sdk.trust_registry import TrustRegistryClient

credentials = MTLSCredentialsProvider(
    AuthenticationMaterial(
        client_certificate=Path("/run/secrets/client-cert.pem"),
        client_private_key=Path("/run/secrets/client-key.pem"),
    )
)
config = SDKConfig(
    endpoints=ServiceEndpoints(
        trust_registry="https://btr.partner.example",
    ),
    tls=TLSConfig(
        trust_anchor=Path("/etc/veriai/partner-ca.pem"),
    ),
    authentication_provider=credentials,
)

with SyncHTTPTransport(config) as transport:
    trust_registry = TrustRegistryClient(transport)
```

`TLSConfig(use_system_trust=True)` selects the operating-system trust store instead. Exactly one trust mode must be selected. There is no `verify=False` option.

## Publish trust evidence

```python
from uuid import UUID

from veriai_sdk.trust_registry import (
    PublicationEventType,
    PublishTrustRequest,
)

request = PublishTrustRequest(
    publication_request_id=UUID("20000000-0000-4000-8000-000000000002"),
    source_evidence_id="40000000-0000-4000-8000-000000000004",
    event_type=PublicationEventType.CERTIFICATE_ISSUED,
)

with SyncHTTPTransport(config) as transport:
    response = TrustRegistryClient(transport).publish(request)
    print(response.state)
```

Keep `request` and its `publication_request_id` until the outcome is known. A publication may return `Rejected`, `NotConfigured`, `Failed`, or `ReconciliationRequired`; these are valid typed responses.

## Recover an ambiguous publication

```python
from veriai_sdk import AmbiguousOutcomeError

with SyncHTTPTransport(config) as transport:
    client = TrustRegistryClient(transport)
    try:
        response = client.publish(request)
    except AmbiguousOutcomeError:
        status = client.get_status(
            publication_request_id=request.publication_request_id,
        )
        if status is None:
            print("Publication is not currently known")
        else:
            print(status.publication.state)
```

Never create a replacement request ID after an ambiguous result. See [Retry and Idempotency](Retry_and_Idempotency.md).

## Next steps

- Configure endpoints and limits in [Configuration](Configuration.md).
- Review mTLS handling in [Authentication](Authentication.md).
- Use the complete [TrustRegistryClient guide](TrustRegistryClient.md).
- Use the separate [AuthorizationClient guide](AuthorizationClient.md).
