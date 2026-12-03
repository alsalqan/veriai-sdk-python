from __future__ import annotations

from pathlib import Path
import ssl
from urllib.parse import urlsplit
from uuid import uuid4

import httpx
from pydantic import BaseModel, ConfigDict, Field, model_validator

from veriai_sdk.auth import AuthenticationMaterial, MTLSCredentialsProvider
from veriai_sdk.config import RetryPolicy, SDKConfig, ServiceEndpoints, TLSConfig, TimeoutConfig
from veriai_sdk.models import ServiceName
from veriai_sdk.pki import CertificateStatusClient
from veriai_sdk.pki.models import CertificateStatus
from veriai_sdk.transport import OperationMetadata, SyncHTTPTransport, SyncTransport
from .models import CapabilityCatalog

AIAGENTSGW_SERVER_NAME="aiagentsgw.iveritech.com"
AIAGENTSGW_ROUTE_ALLOWLIST = frozenset(
    {
        ("POST", "/api/v2/enrollment-requests"),
        ("GET", "/api/v2/enrollment-requests/{request_id}"),
        ("GET", "/api/v2/enrollment-requests/{request_id}/certificate"),
        ("GET", "/api/v2/capabilities"),
        ("POST", "/api/v2/certificate-status/resolve"),
    }
)


class AIAgentsGWConnection(BaseModel):
    model_config=ConfigDict(extra="forbid",frozen=True)
    base_url:str
    trust_anchor:Path
    client_certificate:Path
    client_private_key:Path=Field(repr=False)
    organization_enrollment_key:str|None=Field(default=None,repr=False,min_length=1)
    connect_timeout_seconds:float=Field(default=2.0,gt=0,le=5)
    read_timeout_seconds:float=Field(default=10.0,gt=0,le=30)

    @model_validator(mode="after")
    def fixed_boundary(self)->"AIAgentsGWConnection":
        parsed=urlsplit(self.base_url)
        if parsed.scheme!="https" or parsed.username is not None or parsed.password is not None or parsed.query or parsed.fragment or parsed.path not in {"","/"} or parsed.hostname not in {"127.0.0.1","::1",AIAGENTSGW_SERVER_NAME}:
            raise ValueError("AIAgentsGW base URL is invalid")
        if any(not path.is_absolute() for path in (self.trust_anchor,self.client_certificate,self.client_private_key)):
            raise ValueError("AIAgentsGW credential paths must be absolute")
        return self


class AIAgentsGWClient:
    def __init__(self,transport:SyncTransport): self._transport=transport; self._status=CertificateStatusClient(transport)
    def capabilities(self)->CapabilityCatalog:
        response=self._transport.request(service=ServiceName.IDENTITY,method="GET",path="/api/v2/capabilities",json_body=None,correlation_id=uuid4(),operation=OperationMetadata(name="aiagentsgw.capabilities",retryable_after_response=True,ambiguous_after_transmission=False,maximum_attempts=2)).json_body
        return CapabilityCatalog.model_validate(response)
    def certificate_status_resolve(self,fingerprint_sha256:str)->CertificateStatus:
        return self._status.resolve(fingerprint_sha256)

    def close(self) -> None:
        close = getattr(self._transport, "close", None)
        if close is not None:
            close()

    def __enter__(self) -> "AIAgentsGWClient":
        return self

    def __exit__(self, *args: object) -> None:
        del args
        self.close()


def build_aiagentsgw_client(connection:AIAgentsGWConnection)->AIAgentsGWClient:
    # The initial two-action status client never transmits the optional
    # enrollment credential. A future enrollment client must attach it only to
    # the enrollment-creation operation.
    provider=MTLSCredentialsProvider(AuthenticationMaterial(client_certificate=connection.client_certificate,client_private_key=connection.client_private_key))
    config=SDKConfig(endpoints=ServiceEndpoints(identity_authority=connection.base_url,pki=connection.base_url),tls=TLSConfig(trust_anchor=connection.trust_anchor,server_name=AIAGENTSGW_SERVER_NAME),authentication_provider=provider,timeouts=TimeoutConfig(connect_seconds=connection.connect_timeout_seconds,read_seconds=connection.read_timeout_seconds,write_seconds=connection.read_timeout_seconds,pool_seconds=connection.connect_timeout_seconds),retry_policy=RetryPolicy(maximum_attempts=2))
    return AIAgentsGWClient(SyncHTTPTransport(config, client_factory=_gateway_client))


def _gateway_client(_service, config: SDKConfig, material: AuthenticationMaterial) -> httpx.Client:
    context = ssl.create_default_context(cafile=str(config.tls.trust_anchor))
    context.minimum_version = ssl.TLSVersion.TLSv1_3
    context.maximum_version = ssl.TLSVersion.TLSv1_3
    context.check_hostname = True
    if material.client_certificate is None or material.client_private_key is None:
        raise ValueError("AIAgentsGW mTLS material is required")
    context.load_cert_chain(
        str(material.client_certificate), str(material.client_private_key)
    )
    timeout = httpx.Timeout(
        connect=config.timeouts.connect_seconds,
        read=config.timeouts.read_seconds,
        write=config.timeouts.write_seconds,
        pool=config.timeouts.pool_seconds,
    )
    endpoint = config.endpoints.endpoint_for(_service)
    if endpoint is None:
        raise ValueError("AIAgentsGW endpoint is required")
    return httpx.Client(
        base_url=endpoint,
        verify=context,
        timeout=timeout,
        headers={"User-Agent": config.user_agent, **dict(material.headers)},
        follow_redirects=False,
        trust_env=False,
    )
