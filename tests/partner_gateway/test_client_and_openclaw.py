from datetime import UTC,datetime,timedelta
from pathlib import Path
from uuid import uuid4

import httpx
import pytest

from veriai_sdk.auth import AuthenticationMaterial,MTLSCredentialsProvider
from veriai_sdk.config import SDKConfig,ServiceEndpoints,TLSConfig
from veriai_sdk.integrations.openclaw import OpenClawAIAgentsGWSkill
from veriai_sdk.partner_gateway import AIAGENTSGW_ROUTE_ALLOWLIST,AIAgentsGWClient,AIAgentsGWConnection
from veriai_sdk.transport import SyncHTTPTransport


def status():
    now=datetime.now(UTC)
    return {"certificate_id":str(uuid4()),"fingerprint_sha256":"a"*64,"agent_id":"agent-1","identity_id":str(uuid4()),"identity_version":1,"canonical_spiffe_id":"spiffe://iveritech.com/agent/test/agent-1","certificate_status":"Active","valid_from":now.isoformat(),"valid_until":(now+timedelta(days=1)).isoformat(),"status_version":1,"resolved_at":now.isoformat()}


def client(handler):
    provider=MTLSCredentialsProvider(AuthenticationMaterial(client_certificate=Path("/tmp/client.pem"),client_private_key=Path("/tmp/private-do-not-log.pem")))
    config=SDKConfig(endpoints=ServiceEndpoints(identity_authority="https://127.0.0.1:1",pki="https://127.0.0.1:1"),tls=TLSConfig(trust_anchor=Path("/tmp/ca.pem"),server_name="aiagentsgw.iveritech.com"),authentication_provider=provider)
    def factory(_service, _config, material):
        return httpx.Client(
            base_url="https://127.0.0.1:1",
            headers=dict(material.headers),
            transport=httpx.MockTransport(handler),
        )
    return AIAgentsGWClient(SyncHTTPTransport(config,client_factory=factory))


def test_gateway_connection_is_loopback_or_planned_name_only():
    values=dict(base_url="https://127.0.0.1:9443",trust_anchor=Path("/tmp/ca.pem"),client_certificate=Path("/tmp/client.pem"),client_private_key=Path("/tmp/key.pem"),organization_enrollment_key="secret")
    assert AIAgentsGWConnection(**values).base_url.endswith("9443")
    for url in ("http://127.0.0.1:9443","https://example.test","https://127.0.0.1:9443/internal"):
        with pytest.raises(ValueError): AIAgentsGWConnection(**{**values,"base_url":url})


def test_explicit_server_name_reaches_httpcore_extension_without_enrollment_credential():
    seen={}
    def handler(request):
        seen["extensions"]=request.extensions; seen["header"]=request.headers.get("x-veriai-organization-enrollment-key")
        return httpx.Response(200,headers={"content-type":"application/json"},json={"capabilities":[]})
    result=client(handler).capabilities()
    assert result.capabilities==()
    assert seen["extensions"]["sni_hostname"]=="aiagentsgw.iveritech.com"
    assert seen["header"] is None


def test_gateway_route_allowlist_is_exact_and_contains_no_internal_route():
    assert AIAGENTSGW_ROUTE_ALLOWLIST == {
        ("POST", "/api/v2/enrollment-requests"),
        ("GET", "/api/v2/enrollment-requests/{request_id}"),
        ("GET", "/api/v2/enrollment-requests/{request_id}/certificate"),
        ("GET", "/api/v2/capabilities"),
        ("POST", "/api/v2/certificate-status/resolve"),
    }
    assert all("internal" not in path for _method, path in AIAGENTSGW_ROUTE_ALLOWLIST)


def test_openclaw_skill_exposes_exactly_two_actions_and_normalizes_results():
    def handler(request):
        body={"capabilities":[{"capability_id":"status","display_name":"Status","description":"Resolve status","catalog_version":"1","enabled":True}]} if request.url.path.endswith("capabilities") else status()
        return httpx.Response(200,headers={"content-type":"application/json"},json=body)
    skill=OpenClawAIAgentsGWSkill(client(handler))
    assert skill.actions==("capabilities","certificate_status_resolve")
    assert skill.execute("capabilities")["capabilities"][0]["capability_id"]=="status"
    assert skill.execute("certificate_status_resolve",{"fingerprint_sha256":"a"*64})["certificate_status"]=="Active"


@pytest.mark.parametrize(("action","arguments"),[("enrollment_create",{}),("publication_evidence",{}),("capabilities",{"url":"https://evil"}),("certificate_status_resolve",{"fingerprint_sha256":"bad"}),("certificate_status_resolve",{"fingerprint_sha256":"a"*64,"path":"/etc/shadow"})])
def test_openclaw_skill_rejects_unapproved_actions_and_arguments(action,arguments):
    skill=OpenClawAIAgentsGWSkill(client(lambda request:httpx.Response(500,request=request)))
    with pytest.raises(ValueError): skill.execute(action,arguments)


def test_secret_material_is_redacted_from_models_and_provider_repr():
    connection=AIAgentsGWConnection(base_url="https://127.0.0.1:9443",trust_anchor=Path("/tmp/ca.pem"),client_certificate=Path("/tmp/client.pem"),client_private_key=Path("/tmp/private-do-not-log.pem"),organization_enrollment_key="secret-enrollment-key")
    assert "secret-enrollment-key" not in repr(connection)
    assert "private-do-not-log" not in repr(connection)
