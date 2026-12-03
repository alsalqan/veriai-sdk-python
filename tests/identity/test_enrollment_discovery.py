from uuid import UUID
from uuid import uuid4
from pathlib import Path
from veriai_sdk.identity.enrollment import EnrollmentClient
from veriai_sdk.transport import TransportResponse

class Transport:
    def __init__(self): self.calls=[]
    def request(self,**kwargs):
        self.calls.append(kwargs)
        body={"capabilities":[]} if kwargs["path"].startswith("/api/v2/capabilities") else ({"agents":[]} if kwargs["path"].startswith("/api/v2/approved-agents") else {"selected_agent":None,"eligible_candidates":[],"rejected_candidates":[]})
        return TransportResponse(200,{},body)

def test_capability_and_pool_reads_use_shared_transport():
    transport=Transport(); client=EnrollmentClient(transport)
    assert client.capability_catalog()=={"capabilities":[]}
    assert client.approved_agent_pool(capability_id="sanctions-screening")=={"agents":[]}
    assert transport.calls[1]["path"]=="/api/v2/approved-agents?capability_id=sanctions-screening"

def test_discovery_is_versioned_correlated_and_machine_readable():
    transport=Transport(); correlation=UUID("11111111-1111-4111-8111-111111111111")
    result=EnrollmentClient(transport).discover(required_capability="sanctions-screening",requester_organization_id="requester-org",correlation_id=correlation,allowed_provider_organization_ids=("screening-partner",),required_policy_version="v2-preview-1")
    assert result["eligible_candidates"]==[]
    assert transport.calls[0]["correlation_id"]==correlation
    assert transport.calls[0]["json_body"]["allowed_provider_organization_ids"]==["screening-partner"]

def test_enrollment_transmits_csr_and_never_private_key(tmp_path):
    class EnrollmentTransport(Transport):
        def request(self,**kwargs):
            self.calls.append(kwargs)
            body=kwargs["json_body"]
            return TransportResponse(201,{}, {"enrollment_request_id":str(uuid4()),"client_request_id":body["client_request_id"],"organization_id":body["organization_id"],"requested_agent_id":body["agent_id"],"requested_display_name":body["display_name"],"identity_id":str(uuid4()),"identity_version":1,"proposed_spiffe_id":"spiffe://iveritech.com/agent/org/agent","status":"Requested","csr_sha256":"a"*64,"public_key_sha256":"b"*64,"requested_capability_ids":body["requested_capability_ids"],"created_at":"2026-01-01T00:00:00Z"})
    csr=tmp_path/"request.pem"; csr.write_text("-----BEGIN CERTIFICATE REQUEST-----\npublic-only\n-----END CERTIFICATE REQUEST-----\n")
    transport=EnrollmentTransport(); client_request=uuid4()
    EnrollmentClient(transport).submit(csr_path=csr,agent_id="agent",display_name="Agent",organization_id="org",capabilities=("preview",),client_request_id=client_request,correlation_id=uuid4())
    rendered=str(transport.calls[0]["json_body"])
    assert "PRIVATE KEY" not in rendered and "csr_pem" in rendered
