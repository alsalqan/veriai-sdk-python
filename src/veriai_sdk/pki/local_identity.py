from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

MAX_PEM_BYTES = 64 * 1024


class LocalIdentityError(ValueError):
    pass


@dataclass(frozen=True)
class CSRInspection:
    csr_sha256: str
    public_key_sha256: str
    rsa_bits: int
    signature_valid: bool
    subject: str
    dns_sans: tuple[str, ...]
    uri_sans: tuple[str, ...]


def _exclusive_write(path: Path, content: bytes, mode: int = 0o600) -> None:
    path = path.absolute()
    if path.parent.is_symlink() or path.is_symlink():
        raise LocalIdentityError("unsafe_output_path")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    try:
        with os.fdopen(descriptor, "wb", closefd=False) as output:
            output.write(content); output.flush(); os.fsync(output.fileno())
    finally:
        os.close(descriptor)


def generate_rsa_private_key(path: Path) -> str:
    key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    _exclusive_write(path, pem)
    return hashlib.sha256(key.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)).hexdigest()


def create_csr(*, key_path: Path, output_path: Path, agent_id: str, organization_id: str) -> CSRInspection:
    if not agent_id or not organization_id:
        raise LocalIdentityError("identity_required")
    raw = key_path.read_bytes()
    if len(raw) > MAX_PEM_BYTES or key_path.is_symlink():
        raise LocalIdentityError("private_key_invalid")
    key = serialization.load_pem_private_key(raw, password=None)
    if not isinstance(key, rsa.RSAPrivateKey) or key.key_size != 3072:
        raise LocalIdentityError("private_key_profile_invalid")
    spiffe = f"spiffe://iveritech.com/agent/{organization_id}/{agent_id}"
    csr = (x509.CertificateSigningRequestBuilder()
        .subject_name(x509.Name([
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "iVeriTech"),
            x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, "VeriAIAgents"),
            x509.NameAttribute(NameOID.COMMON_NAME, agent_id),
        ]))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName(agent_id), x509.UniformResourceIdentifier(spiffe)]), critical=False)
        .sign(key, hashes.SHA384()))
    _exclusive_write(output_path, csr.public_bytes(serialization.Encoding.PEM))
    return inspect_csr(output_path)


def inspect_csr(path: Path) -> CSRInspection:
    raw = path.read_bytes()
    if len(raw) > MAX_PEM_BYTES or path.is_symlink():
        raise LocalIdentityError("csr_invalid")
    csr = x509.load_pem_x509_csr(raw)
    key = csr.public_key()
    if not csr.is_signature_valid or not isinstance(key, rsa.RSAPublicKey) or key.key_size != 3072:
        raise LocalIdentityError("csr_key_invalid")
    san = csr.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    return CSRInspection(
        csr_sha256=hashlib.sha256(csr.public_bytes(serialization.Encoding.DER)).hexdigest(),
        public_key_sha256=hashlib.sha256(key.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)).hexdigest(),
        rsa_bits=key.key_size, signature_valid=csr.is_signature_valid,
        subject=csr.subject.rfc4514_string(), dns_sans=tuple(san.get_values_for_type(x509.DNSName)),
        uri_sans=tuple(san.get_values_for_type(x509.UniformResourceIdentifier)),
    )


def verify_certificate_private_key(*, certificate_path: Path, key_path: Path) -> str:
    try:
        certificate_pem = certificate_path.read_bytes()
    except OSError as exc:
        raise LocalIdentityError("certificate_or_key_invalid") from exc
    return verify_certificate_pem_private_key(certificate_pem=certificate_pem, key_path=key_path)


def verify_certificate_pem_private_key(*, certificate_pem: bytes, key_path: Path) -> str:
    try:
        certificate = x509.load_pem_x509_certificate(certificate_pem)
        key = serialization.load_pem_private_key(key_path.read_bytes(), password=None)
    except (OSError, ValueError) as exc:
        raise LocalIdentityError("certificate_or_key_invalid") from exc
    if not isinstance(key, rsa.RSAPrivateKey) or key.key_size != 3072:
        raise LocalIdentityError("private_key_profile_invalid")
    certificate_spki = certificate.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    key_spki = key.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    if certificate_spki != key_spki:
        raise LocalIdentityError("certificate_private_key_mismatch")
    return hashlib.sha256(certificate.public_bytes(serialization.Encoding.DER)).hexdigest()
