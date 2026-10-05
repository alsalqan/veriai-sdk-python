import json, stat
from veriai_sdk.cli.main import run

def test_agent_init_executes_shared_core(tmp_path,capsys):
    target=tmp_path/"agent"
    assert run(["agent","init","--agent-id","partner-agent-01","--organization-id","preview-partner","--directory",str(target)])==0
    result=json.loads(capsys.readouterr().out)
    assert result["spiffe_id"]=="spiffe://iveritech.com/agent/preview-partner/partner-agent-01"
    assert stat.S_IMODE((target/"private-key.pem").stat().st_mode)==0o600
    assert "PRIVATE KEY" not in json.dumps(result)

def test_cli_errors_are_machine_readable_and_secret_free(tmp_path,capsys,monkeypatch):
    monkeypatch.delenv("VERIAI_ORGANIZATION_ENROLLMENT_KEY",raising=False)
    code=run(["cert","status","--ia-url","https://ia.example","--enrollment-id","11111111-1111-4111-8111-111111111111"])
    assert code==2 and json.loads(capsys.readouterr().err)=={"error":"cli_operation_failed"}
