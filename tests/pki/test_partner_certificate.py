from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4
import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
from veriai_sdk.exceptions import CertificateValidationError, TrustVerificationError
from veriai_sdk.pki import CertificateStatusClient, IssuedCertificate, evaluate_issued_certificate, generate_rsa_private_key, verify_issued_certificate
from veriai_sdk.pki.models import CertificateStatus
from veriai_sdk.transport import TransportResponse
from veriai_sdk.trust import BTREvidenceRequirement, evaluate_agent_trust, verify_agent_trust
from veriai_sdk.trust_registry.models import ConfirmedPublicationResponse, PublicationStatusResponse, RequestedPublicationResponse

AGENT="partner-agent-01"; ORG="preview-partner"; SPIFFE=f"spiffe://iveritech.com/agent/{ORG}/{AGENT}"

def material(tmp_path: Path, *, key_size=3072):
    tmp_path.mkdir(parents=True, exist_ok=True)
    key_path=tmp_path/f"key-{key_size}.pem"
    if key_size==3072: generate_rsa_private_key(key_path)
    else:
        generated=rsa.generate_private_key(public_exponent=65537,key_size=key_size)
        key_path.write_bytes(generated.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    key=serialization.load_pem_private_key(key_path.read_bytes(),None); now=datetime.now(UTC).replace(microsecond=0)
    root_key=rsa.generate_private_key(public_exponent=65537,key_size=3072); root_name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"Root")])
    root=(x509.CertificateBuilder().subject_name(root_name).issuer_name(root_name).public_key(root_key.public_key()).serial_number(1).not_valid_before(now-timedelta(days=1)).not_valid_after(now+timedelta(days=730)).add_extension(x509.BasicConstraints(ca=True,path_length=1),True).sign(root_key,hashes.SHA384()))
    int_key=rsa.generate_private_key(public_exponent=65537,key_size=3072); int_name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"Intermediate")])
    intermediate=(x509.CertificateBuilder().subject_name(int_name).issuer_name(root_name).public_key(int_key.public_key()).serial_number(2).not_valid_before(now-timedelta(days=1)).not_valid_after(now+timedelta(days=730)).add_extension(x509.BasicConstraints(ca=True,path_length=0),True).sign(root_key,hashes.SHA384()))
    subject=x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME,"iVeriTech"),x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME,"VeriAIAgents"),x509.NameAttribute(NameOID.COMMON_NAME,AGENT)])
    leaf=(x509.CertificateBuilder().subject_name(subject).issuer_name(int_name).public_key(key.public_key()).serial_number(3).not_valid_before(now).not_valid_after(now+timedelta(days=365)).add_extension(x509.SubjectAlternativeName([x509.DNSName(AGENT),x509.UniformResourceIdentifier(SPIFFE)]),False).add_extension(x509.KeyUsage(True,False,True,False,False,False,False,None,None),True).add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.CLIENT_AUTH,ExtendedKeyUsageOID.SERVER_AUTH]),False).sign(int_key,hashes.SHA384()))
    pem=leaf.public_bytes(serialization.Encoding.PEM); chain=intermediate.public_bytes(serialization.Encoding.PEM)+root.public_bytes(serialization.Encoding.PEM)
    return key_path,pem,chain,leaf

def test_local_verification_and_fail_closed_identity(tmp_path):
    key,pem,chain,_=material(tmp_path)
    result=verify_issued_certificate(certificate_pem=pem,chain_pem=chain,key_path=key,agent_id=AGENT,organization_id=ORG)
    assert result.key_matches and result.chain_valid and result.validity_days==365
    with pytest.raises(CertificateValidationError): verify_issued_certificate(certificate_pem=pem,chain_pem=chain,key_path=key,agent_id="wrong",organization_id=ORG)

class Transport:
    def __init__(self, body): self.body=body; self.calls=[]
    def request(self,**kwargs): self.calls.append(kwargs); return TransportResponse(200,{},self.body)

def trust_fixture(tmp_path):
    key,pem,chain,leaf=material(tmp_path); fingerprint=leaf.fingerprint(hashes.SHA256()).hex(); now=datetime.now(UTC)
    body={"certificate_id":str(uuid4()),"fingerprint_sha256":fingerprint,"agent_id":AGENT,"identity_id":str(uuid4()),"identity_version":1,"canonical_spiffe_id":SPIFFE,"certificate_status":"Active","valid_from":now.isoformat(),"valid_until":leaf.not_valid_after_utc.isoformat(),"status_version":1,"resolved_at":now.isoformat()}
    status=CertificateStatusClient(Transport(body)); assert status.resolve(fingerprint).certificate_status.value=="Active"
    issued=IssuedCertificate(enrollment_request_id=uuid4(),status="CertificateIssued",certificate_generation=1,certificate_serial_hex="03",certificate_fingerprint_sha256=fingerprint,certificate_pem=pem.decode(),certificate_chain_pem=chain.decode())
    publication_id=uuid4()
    publication=PublicationStatusResponse(api_version="v1",publication_request_id=publication_id,publication_digest="a"*64,publication=ConfirmedPublicationResponse(publication_request_id=publication_id,state="Confirmed",ledger_transaction_reference="tx",confirmation_evidence_sha256="b"*64))
    return key,pem,chain,leaf,body,status,issued,publication_id,publication

def test_active_without_required_btr_is_trusted(tmp_path):
    key,_,_,_,_,status,issued,_,_=trust_fixture(tmp_path)
    result=verify_agent_trust(issued=issued,key_path=key,agent_id=AGENT,organization_id=ORG,status_client=status,btr_requirement=BTREvidenceRequirement.NOT_REQUIRED)
    assert result.trusted and result.certificate_trusted and result.btr_evidence_valid is None

def test_required_confirmed_correlated_btr_is_trusted(tmp_path):
    key,_,_,_,_,status,issued,pid,publication=trust_fixture(tmp_path)
    result=verify_agent_trust(issued=issued,key_path=key,agent_id=AGENT,organization_id=ORG,status_client=status,btr_requirement=BTREvidenceRequirement.REQUIRED,btr_evidence=publication,expected_btr_publication_request_id=pid)
    assert result.trusted and result.btr_evidence_valid is True

@pytest.mark.parametrize("case",["missing","unconfirmed","mismatch"])
def test_required_btr_failures_retain_evidence(tmp_path,case):
    key,_,_,_,_,status,issued,pid,publication=trust_fixture(tmp_path)
    evidence=publication; expected=pid
    if case=="missing": evidence=None; code="btr_evidence_required_but_missing"
    elif case=="mismatch": expected=uuid4(); code="btr_evidence_mismatch"
    else:
        evidence=PublicationStatusResponse(api_version="v1",publication_request_id=pid,publication_digest="a"*64,publication=RequestedPublicationResponse(publication_request_id=pid,state="Requested")); code="btr_evidence_not_confirmed"
    with pytest.raises(TrustVerificationError) as caught:
        verify_agent_trust(issued=issued,key_path=key,agent_id=AGENT,organization_id=ORG,status_client=status,btr_requirement=BTREvidenceRequirement.REQUIRED,btr_evidence=evidence,expected_btr_publication_request_id=expected)
    assert code in caught.value.verification_result.failed_checks

@pytest.mark.parametrize("mutation,code",[("revoked","certificate_status_not_active"),("fingerprint","certificate_status_fingerprint_mismatch"),("identity","certificate_status_identity_mismatch")])
def test_authoritative_status_failures(tmp_path,mutation,code):
    key,_,_,_,body,_,issued,_,_=trust_fixture(tmp_path)
    if mutation=="revoked": body["certificate_status"]="Revoked"
    elif mutation=="fingerprint": body["fingerprint_sha256"]="0"*64
    else: body["canonical_spiffe_id"]="spiffe://iveritech.com/agent/other/wrong"
    result=evaluate_agent_trust(issued=issued,key_path=key,agent_id=AGENT,organization_id=ORG,status_client=CertificateStatusClient(Transport(body)),btr_requirement=BTREvidenceRequirement.NOT_REQUIRED)
    assert not result.trusted and code in result.failed_checks

def test_local_key_chain_san_and_profile_failures(tmp_path):
    key,pem,chain,_=material(tmp_path)
    other=tmp_path/"other.pem"; generate_rsa_private_key(other)
    assert "certificate_key_mismatch" in evaluate_issued_certificate(certificate_pem=pem,chain_pem=chain,key_path=other,agent_id=AGENT,organization_id=ORG).failed_checks
    assert "certificate_chain_invalid" in evaluate_issued_certificate(certificate_pem=pem,chain_pem=b"bad",key_path=key,agent_id=AGENT,organization_id=ORG).failed_checks
    assert "certificate_identity_invalid" in evaluate_issued_certificate(certificate_pem=pem,chain_pem=chain,key_path=key,agent_id=AGENT,organization_id="wrong").failed_checks
    bad_key,bad_pem,bad_chain,_=material(tmp_path/"bad-profile",key_size=2048)
    assert "certificate_profile_invalid" in evaluate_issued_certificate(certificate_pem=bad_pem,chain_pem=bad_chain,key_path=bad_key,agent_id=AGENT,organization_id=ORG).failed_checks

@pytest.mark.parametrize(
    "failure,expected_check",
    [
        ("key", "certificate_key_mismatch"),
        ("chain", "certificate_chain_invalid"),
        ("identity", "certificate_identity_invalid"),
        ("profile", "certificate_profile_invalid"),
    ],
)
def test_agent_trust_fails_closed_for_each_local_certificate_failure(tmp_path, failure, expected_check):
    key,_,_,_,body,status,issued,_,_=trust_fixture(tmp_path)
    checked_key=key; checked_agent=AGENT
    if failure == "key":
        checked_key=tmp_path/"unrelated-private-key.pem"; generate_rsa_private_key(checked_key)
    elif failure == "chain":
        issued=issued.model_copy(update={"certificate_chain_pem": "not-a-certificate"})
    elif failure == "identity":
        checked_agent="different-agent"
    else:
        checked_key,bad_pem,bad_chain,bad_leaf=material(tmp_path/"bad-profile",key_size=2048)
        fingerprint=bad_leaf.fingerprint(hashes.SHA256()).hex()
        issued=issued.model_copy(update={
            "certificate_pem": bad_pem.decode(),
            "certificate_chain_pem": bad_chain.decode(),
            "certificate_fingerprint_sha256": fingerprint,
        })
        body={**body,"fingerprint_sha256":fingerprint}
        status=CertificateStatusClient(Transport(body))
    result=evaluate_agent_trust(
        issued=issued,key_path=checked_key,agent_id=checked_agent,
        organization_id=ORG,status_client=status,
        btr_requirement=BTREvidenceRequirement.NOT_REQUIRED,
    )
    assert not result.trusted
    assert expected_check in result.failed_checks
