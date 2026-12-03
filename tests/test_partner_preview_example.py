"""The documented offline example exercises the real SDK with synthetic data."""
from pathlib import Path
import runpy


def test_offline_partner_preview_example(capsys):
    example = Path(__file__).resolve().parents[1] / "examples" / "partner_preview_offline.py"
    runpy.run_path(str(example), run_name="__main__")
    assert capsys.readouterr().out.strip() == "OFFLINE_ENROLLMENT_RETRIEVAL_STATUS_TRUST_AND_BTR=PASS"
