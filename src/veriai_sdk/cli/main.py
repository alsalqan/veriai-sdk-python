"""Thin JSON CLI over the Partner Preview SDK core."""
from __future__ import annotations
import argparse, json, os, sys
from pathlib import Path
from uuid import UUID, uuid4
from veriai_sdk.exceptions import VeriAISDKError
from veriai_sdk.identity import EnrollmentClient
from veriai_sdk.pki import create_csr, generate_rsa_private_key, verify_issued_certificate, verify_trusted_certificate_chain

def _client(args: argparse.Namespace) -> EnrollmentClient:
    key = os.environ.get("VERIAI_ORGANIZATION_ENROLLMENT_KEY")
    if not key: raise ValueError("VERIAI_ORGANIZATION_ENROLLMENT_KEY is required")
    return EnrollmentClient(args.ia_url, key)

def parser() -> argparse.ArgumentParser:
    root=argparse.ArgumentParser(prog="veriai", description="VeriAIAgents Partner Preview CLI")
    commands=root.add_subparsers(dest="command", required=True)
    agent=commands.add_parser("agent").add_subparsers(dest="agent_command", required=True)
    init=agent.add_parser("init"); init.add_argument("--agent-id",required=True); init.add_argument("--organization-id",required=True); init.add_argument("--directory",type=Path,required=True)
    cert=commands.add_parser("cert").add_subparsers(dest="cert_command",required=True)
    request=cert.add_parser("request"); _remote(request); request.add_argument("--csr",type=Path,required=True); request.add_argument("--agent-id",required=True); request.add_argument("--display-name",required=True); request.add_argument("--organization-id",required=True); request.add_argument("--capability",action="append",default=[]); request.add_argument("--idempotency-key",type=UUID,default=None)
    status=cert.add_parser("status"); _remote(status); status.add_argument("--enrollment-id",type=UUID,required=True)
    retrieve=cert.add_parser("retrieve"); _remote(retrieve); retrieve.add_argument("--enrollment-id",type=UUID,required=True); retrieve.add_argument("--certificate-out",type=Path,required=True); retrieve.add_argument("--chain-out",type=Path,required=True)
    verify=cert.add_parser("verify"); verify.add_argument("--certificate",type=Path,required=True); verify.add_argument("--chain",type=Path,required=True); verify.add_argument("--key",type=Path,required=True); verify.add_argument("--agent-id",required=True); verify.add_argument("--organization-id",required=True); verify.add_argument("--trust-anchor",type=Path)
    return root

def _remote(command: argparse.ArgumentParser) -> None: command.add_argument("--ia-url",required=True)

def run(argv: list[str] | None=None) -> int:
    args=parser().parse_args(argv)
    try:
        if args.command=="agent":
            args.directory.mkdir(mode=0o700,parents=True,exist_ok=False)
            key=args.directory/"private-key.pem"; csr=args.directory/"request.csr.pem"
            digest=generate_rsa_private_key(key)
            inspection=create_csr(key_path=key,output_path=csr,agent_id=args.agent_id,organization_id=args.organization_id)
            result={"agent_id":args.agent_id,"private_key_path":str(key),"csr_path":str(csr),"public_key_sha256":digest,"spiffe_id":inspection.uri_sans[0]}
        elif args.cert_command=="request":
            result=_client(args).submit(csr_path=args.csr,agent_id=args.agent_id,display_name=args.display_name,organization_id=args.organization_id,capabilities=tuple(args.capability),client_request_id=args.idempotency_key or uuid4(),correlation_id=uuid4()).model_dump(mode="json")
        elif args.cert_command=="status": result=_client(args).status(args.enrollment_id).model_dump(mode="json")
        elif args.cert_command=="retrieve":
            issued=_client(args).retrieve_certificate(args.enrollment_id)
            _public_write(args.certificate_out,issued.certificate_pem); _public_write(args.chain_out,issued.certificate_chain_pem)
            result=issued.model_dump(mode="json",exclude={"certificate_pem","certificate_chain_pem"})|{"certificate_path":str(args.certificate_out),"chain_path":str(args.chain_out)}
        else:
            certificate_pem=args.certificate.read_bytes(); chain_pem=args.chain.read_bytes()
            result=verify_issued_certificate(certificate_pem=certificate_pem,chain_pem=chain_pem,key_path=args.key,agent_id=args.agent_id,organization_id=args.organization_id).model_dump(mode="json")
            if args.trust_anchor is not None:
                verify_trusted_certificate_chain(certificate_pem=certificate_pem,chain_pem=chain_pem,trust_anchor_pem=args.trust_anchor.read_bytes())
                result["trust_anchor_valid"]=True
        print(json.dumps(result,sort_keys=True,default=str)); return 0
    except (VeriAISDKError, ValueError, OSError) as exc:
        reason=getattr(exc,"reason_code","cli_operation_failed")
        print(json.dumps({"error":reason}),file=sys.stderr); return 2

def _public_write(path: Path, content: str) -> None:
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
    with os.fdopen(fd,"w",encoding="ascii") as stream: stream.write(content); stream.flush(); os.fsync(stream.fileno())

def main() -> None: raise SystemExit(run())
if __name__=="__main__": main()
