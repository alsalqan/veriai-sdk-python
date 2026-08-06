import json
from pathlib import Path


SCHEMAS = Path(__file__).resolve().parents[1] / "schemas"


def test_authorization_schema_snapshot():
    schema = json.loads(
        (SCHEMAS / "authorization-v1.json").read_text("utf-8")
    )
    assert schema["additionalProperties"] is False
    assert schema["x-http"] == {
        "method": "POST",
        "path": "/api/v1/authorization/decisions",
        "authentication": "direct-mtls",
    }


def test_btr_schema_snapshot():
    schema = json.loads(
        (SCHEMAS / "trust-registry-batch5.json").read_text("utf-8")
    )
    assert schema["x-api-version"] == "v1"
    assert schema["x-pcr-schema-versions"] == [1]
    assert schema["x-pcr-canonicalization-versions"] == [1]
    assert len(schema["x-publication-states"]) == 7
