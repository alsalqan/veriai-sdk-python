import json
from pathlib import Path


SCHEMA = (
    Path(__file__).resolve().parents[2]
    / "schemas/trust-registry-batch5.json"
)


def test_btr_a1_http_contract_snapshot():
    schema = json.loads(SCHEMA.read_text("utf-8"))
    assert schema["x-http"]["authentication"] == "direct-mtls"
    assert schema["x-http"]["api-version-header"] == (
        "VeriAI-BTR-API-Version: 1"
    )
    operations = {
        item["name"]: (item["method"], item["path"])
        for item in schema["x-http"]["operations"]
    }
    assert operations == {
        "publish": ("POST", "/api/v1/trust/publications"),
        "get-status": (
            "GET",
            "/api/v1/trust/publications?publication_request_id={publication_request_id}",
        ),
        "reconcile": (
            "POST",
            "/api/v1/trust/publications/by-digest/"
            "{publication_digest}/reconcile",
        ),
    }
