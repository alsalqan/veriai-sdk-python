"""Real Partner Preview enrollment example using the public SDK core.

Requires VERIAI_IA_URL and VERIAI_ORGANIZATION_ENROLLMENT_KEY. If a certificate
is issued, VERIAI_AGENT_TRUST_ANCHOR names an independently trusted root PEM.
It performs no administrative operation and never transmits the private key.
"""
import os
from pathlib import Path
from uuid import uuid4
from veriai_sdk.identity import EnrollmentClient
from veriai_sdk.pki import create_csr, generate_rsa_private_key, verify_issued_certificate, verify_trusted_certificate_chain

def main() -> None:
    base_url=os.environ["VERIAI_IA_URL"]
    credential=os.environ["VERIAI_ORGANIZATION_ENROLLMENT_KEY"]
    directory=Path(os.environ.get("VERIAI_AGENT_DIRECTORY","partner-agent-01"))
    directory.mkdir(mode=0o700,exist_ok=False)
    key=directory/"private-key.pem"; csr=directory/"request.csr.pem"
    generate_rsa_private_key(key)
    create_csr(key_path=key,output_path=csr,agent_id="partner-agent-01",organization_id="preview-partner")
    client=EnrollmentClient(base_url,credential)
    enrollment=client.submit(csr_path=csr,agent_id="partner-agent-01",display_name="Partner Agent 01",organization_id="preview-partner",capabilities=("partner-preview",),client_request_id=uuid4(),correlation_id=uuid4())
    print(f"Enrollment: {enrollment.enrollment_request_id} ({enrollment.status})")
    status=client.status(enrollment.enrollment_request_id)
    print(f"Status: {status.status}")
    if status.status=="CertificateIssued":
        issued=client.retrieve_certificate(enrollment.enrollment_request_id)
        result=verify_issued_certificate(certificate_pem=issued.certificate_pem.encode("ascii"),chain_pem=issued.certificate_chain_pem.encode("ascii"),key_path=key,agent_id="partner-agent-01",organization_id="preview-partner")
        verify_trusted_certificate_chain(certificate_pem=issued.certificate_pem.encode("ascii"),chain_pem=issued.certificate_chain_pem.encode("ascii"),trust_anchor_pem=Path(os.environ["VERIAI_AGENT_TRUST_ANCHOR"]).read_bytes())
        print(f"Local certificate and configured trust anchor verified: {result.fingerprint_sha256}")

if __name__=="__main__": main()
