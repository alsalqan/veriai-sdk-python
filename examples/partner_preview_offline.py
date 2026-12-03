"""Run from the SDK checkout; all certificates and service responses are synthetic."""
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID, uuid4
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
from veriai_sdk import BTREvidenceRequirement, CertificateStatusClient, EnrollmentClient, verify_agent_trust
from veriai_sdk.pki import create_csr, generate_rsa_private_key
from veriai_sdk.transport import TransportResponse
from veriai_sdk.trust_registry import PublicationEventType, PublishTrustRequest, TrustRegistryClient

AGENT="preview-agent"; ORG="preview-partner"; SPIFFE=f"spiffe://iveritech.com/agent/{ORG}/{AGENT}"
EID=UUID("10000000-0000-4000-8000-000000000001"); PID=UUID("20000000-0000-4000-8000-000000000002")

def fixture(key_path):
    key=serialization.load_pem_private_key(key_path.read_bytes(),None); now=datetime.now(UTC).replace(microsecond=0)
    root_key=rsa.generate_private_key(public_exponent=65537,key_size=3072); issuer_key=rsa.generate_private_key(public_exponent=65537,key_size=3072)
    root_name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"Offline root")]); issuer_name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"Offline issuer")])
    usage=x509.KeyUsage(True,False,False,False,False,True,True,None,None)
    root=(x509.CertificateBuilder().subject_name(root_name).issuer_name(root_name).public_key(root_key.public_key()).serial_number(1).not_valid_before(now-timedelta(days=1)).not_valid_after(now+timedelta(days=730)).add_extension(x509.BasicConstraints(ca=True,path_length=1),True).add_extension(x509.SubjectKeyIdentifier.from_public_key(root_key.public_key()),False).add_extension(usage,True).sign(root_key,hashes.SHA384()))
    issuer=(x509.CertificateBuilder().subject_name(issuer_name).issuer_name(root_name).public_key(issuer_key.public_key()).serial_number(2).not_valid_before(now-timedelta(days=1)).not_valid_after(now+timedelta(days=730)).add_extension(x509.BasicConstraints(ca=True,path_length=0),True).add_extension(x509.SubjectKeyIdentifier.from_public_key(issuer_key.public_key()),False).add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(root_key.public_key()),False).add_extension(usage,True).sign(root_key,hashes.SHA384()))
    subject=x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME,"iVeriTech"),x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME,"VeriAIAgents"),x509.NameAttribute(NameOID.COMMON_NAME,AGENT)])
    leaf=(x509.CertificateBuilder().subject_name(subject).issuer_name(issuer_name).public_key(key.public_key()).serial_number(3).not_valid_before(now).not_valid_after(now+timedelta(days=365)).add_extension(x509.BasicConstraints(ca=False,path_length=None),True).add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()),False).add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer_key.public_key()),False).add_extension(x509.SubjectAlternativeName([x509.DNSName(AGENT),x509.UniformResourceIdentifier(SPIFFE)]),False).add_extension(x509.KeyUsage(True,False,True,False,False,False,False,None,None),True).add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.CLIENT_AUTH,ExtendedKeyUsageOID.SERVER_AUTH]),False).sign(issuer_key,hashes.SHA384()))
    pem=lambda cert:cert.public_bytes(serialization.Encoding.PEM)
    return leaf,pem(leaf),pem(issuer)+pem(root),pem(root)

class OfflineTransport:
    def __init__(self, leaf, certificate, chain): self.leaf=leaf; self.certificate=certificate; self.chain=chain; self.request_id=None
    def request(self, **kwargs):
        path=kwargs["path"]; method=kwargs["method"]; fingerprint=self.leaf.fingerprint(hashes.SHA256()).hex()
        if path=="/api/v2/enrollment-requests" and method=="POST":
            body=kwargs["json_body"]; assert "PRIVATE KEY" not in str(body); self.request_id=body["client_request_id"]
        if path in ("/api/v2/enrollment-requests",f"/api/v2/enrollment-requests/{EID}"):
            body={"enrollment_request_id":str(EID),"client_request_id":self.request_id,"organization_id":ORG,"requested_agent_id":AGENT,"requested_display_name":"Preview Agent","identity_id":str(PID),"identity_version":1,"proposed_spiffe_id":SPIFFE,"status":"Requested" if method=="POST" else "CertificateIssued","csr_sha256":"a"*64,"public_key_sha256":"b"*64,"requested_capability_ids":[],"created_at":"2026-01-01T00:00:00Z"}
            return TransportResponse(201 if method=="POST" else 200,{},body)
        if path==f"/api/v2/enrollment-requests/{EID}/certificate":
            return TransportResponse(200,{}, {"enrollment_request_id":str(EID),"status":"CertificateIssued","certificate_generation":1,"certificate_serial_hex":"03","certificate_fingerprint_sha256":fingerprint,"certificate_pem":self.certificate.decode(),"certificate_chain_pem":self.chain.decode()})
        if path=="/api/v2/certificate-status/resolve":
            return TransportResponse(200,{}, {"certificate_id":str(EID),"fingerprint_sha256":fingerprint,"agent_id":AGENT,"identity_id":str(PID),"identity_version":1,"canonical_spiffe_id":SPIFFE,"certificate_status":"Active","valid_from":self.leaf.not_valid_before_utc.isoformat(),"valid_until":self.leaf.not_valid_after_utc.isoformat(),"status_version":1,"resolved_at":datetime.now(UTC).isoformat()})
        publication={"publication_request_id":str(PID),"state":"Confirmed","ledger_transaction_reference":"synthetic","confirmation_evidence_sha256":"b"*64}
        if path=="/api/v1/trust/publications": return TransportResponse(200,{},publication)
        if path==f"/api/v1/trust/publications?publication_request_id={PID}&limit=1": return TransportResponse(200,{}, {"api_version":"v1","publication_request_id":str(PID),"publication_digest":"a"*64,"publication":publication})
        if path=="/api/v1/trust/publications/by-digest/"+"a"*64+"/reconcile": return TransportResponse(200,{},publication)
        raise AssertionError("unexpected offline endpoint")

def main():
    with TemporaryDirectory(prefix="veriai-sdk-example-") as name:
        directory=Path(name);key=directory/"key.pem";csr=directory/"request.pem"
        generate_rsa_private_key(key);create_csr(key_path=key,output_path=csr,agent_id=AGENT,organization_id=ORG)
        leaf,certificate,chain,anchor=fixture(key);transport=OfflineTransport(leaf,certificate,chain)
        client=EnrollmentClient(transport); submitted=client.submit(csr_path=csr,agent_id=AGENT,display_name="Preview Agent",organization_id=ORG,capabilities=(),client_request_id=uuid4(),correlation_id=uuid4())
        assert client.status(submitted.enrollment_request_id).status=="CertificateIssued"
        issued=client.retrieve_certificate(submitted.enrollment_request_id)
        result=verify_agent_trust(issued=issued,key_path=key,agent_id=AGENT,organization_id=ORG,status_client=CertificateStatusClient(transport),btr_requirement=BTREvidenceRequirement.NOT_REQUIRED,trust_anchor_pem=anchor)
        assert result.trusted and result.trust_anchor_valid
        btr=TrustRegistryClient(transport)
        assert btr.publish(PublishTrustRequest(publication_request_id=PID,source_evidence_id=str(EID),event_type=PublicationEventType.CERTIFICATE_ISSUED)).state=="Confirmed"
        assert btr.get_status(publication_request_id=PID) is not None
        assert btr.reconcile(publication_digest="a"*64) is not None
        print("OFFLINE_ENROLLMENT_RETRIEVAL_STATUS_TRUST_AND_BTR=PASS")

if __name__=="__main__": main()
