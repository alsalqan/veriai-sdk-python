from pathlib import Path

from veriai_sdk.cli.main import parser


def test_cli_exposes_local_and_enrollment_commands() -> None:
    assert parser().parse_args(["agent","init","--agent-id","a","--organization-id","o","--directory","/tmp/agent"]).directory == Path("/tmp/agent")
    args = parser().parse_args(["cert", "status", "--ia-url", "https://ia.example", "--enrollment-id", "11111111-1111-1111-1111-111111111111"])
    assert str(args.enrollment_id) == "11111111-1111-1111-1111-111111111111"
    certificate = parser().parse_args(["cert", "retrieve", "--ia-url", "https://ia.example", "--enrollment-id", "11111111-1111-1111-1111-111111111111", "--certificate-out", "/tmp/cert.pem", "--chain-out", "/tmp/chain.pem"])
    assert certificate.certificate_out == Path("/tmp/cert.pem")
