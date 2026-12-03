from pathlib import Path

import pytest
from cryptography.hazmat.primitives import hashes, serialization

from veriai_sdk.pki.local_identity import LocalIdentityError, create_csr, generate_rsa_private_key, inspect_csr, verify_certificate_private_key


def test_local_rsa_3072_key_and_csr(tmp_path: Path) -> None:
    key = tmp_path / "private.pem"; csr = tmp_path / "request.pem"
    public_hash = generate_rsa_private_key(key)
    assert key.stat().st_mode & 0o777 == 0o600
    inspected = create_csr(key_path=key, output_path=csr, agent_id="payments-agent-01", organization_id="buyer-finance")
    assert inspected == inspect_csr(csr)
    assert inspected.public_key_sha256 == public_hash
    assert inspected.rsa_bits == 3072 and inspected.signature_valid
    assert inspected.dns_sans == ("payments-agent-01",)
    assert inspected.uri_sans == ("spiffe://iveritech.com/agent/buyer-finance/payments-agent-01",)
    loaded = serialization.load_pem_private_key(key.read_bytes(), password=None)
    assert loaded.key_size == 3072


def test_key_generation_refuses_overwrite(tmp_path: Path) -> None:
    path = tmp_path / "private.pem"; path.write_text("preserve")
    with pytest.raises(FileExistsError): generate_rsa_private_key(path)
    assert path.read_text() == "preserve"


def test_csr_requires_rsa_3072_key(tmp_path: Path) -> None:
    path = tmp_path / "private.pem"
    from cryptography.hazmat.primitives.asymmetric import rsa
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    path.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    with pytest.raises(LocalIdentityError, match="private_key_profile_invalid"):
        create_csr(key_path=path, output_path=tmp_path / "request.pem", agent_id="agent-01", organization_id="org-01")


def test_certificate_private_key_verification(tmp_path: Path) -> None:
    from datetime import UTC, datetime, timedelta
    from cryptography import x509
    from cryptography.x509.oid import NameOID
    key_path=tmp_path/"key.pem"; generate_rsa_private_key(key_path)
    key=serialization.load_pem_private_key(key_path.read_bytes(), password=None)
    now=datetime.now(UTC)
    certificate=(x509.CertificateBuilder().subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"agent")])).issuer_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"agent")])).public_key(key.public_key()).serial_number(1).not_valid_before(now).not_valid_after(now+timedelta(days=1)).sign(key, hashes.SHA384()))
    cert_path=tmp_path/"cert.pem"; cert_path.write_bytes(certificate.public_bytes(serialization.Encoding.PEM))
    assert verify_certificate_private_key(certificate_path=cert_path,key_path=key_path) == __import__("hashlib").sha256(certificate.public_bytes(serialization.Encoding.DER)).hexdigest()
