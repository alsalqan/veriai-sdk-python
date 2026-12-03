"""Shared local X.509 verification used by SDK and CLI."""
from datetime import UTC, datetime, timedelta
import hashlib, re
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
from cryptography.x509.verification import PolicyBuilder, Store
from veriai_sdk.exceptions import CertificateValidationError
from veriai_sdk.pki.models import LocalCertificateVerification

def verify_trusted_certificate_chain(*, certificate_pem: bytes, chain_pem: bytes,
                                     trust_anchor_pem: bytes,
                                     now: datetime | None = None) -> None:
    """Verify a client certificate against separately configured trust anchors.

    This does not check authoritative status, identity ownership or authorization.
    The supplied chain is untrusted intermediate material, never a trust store.
    """
    try:
        leaf = x509.load_pem_x509_certificate(certificate_pem)
        chain = x509.load_pem_x509_certificates(chain_pem)
        anchors = x509.load_pem_x509_certificates(trust_anchor_pem)
        if not anchors:
            raise ValueError("trust_anchor_missing")
        verifier = PolicyBuilder().store(Store(anchors)).time(now or datetime.now(UTC)).build_client_verifier()
        verifier.verify(leaf, chain)
    except Exception as exc:
        raise CertificateValidationError("certificate_trust_anchor_invalid",
            "The certificate path failed configured trust-anchor verification") from exc

def evaluate_issued_certificate(*, certificate_pem: bytes, chain_pem: bytes,
                              key_path: Path, agent_id: str,
                              organization_id: str,
                              now: datetime | None = None) -> LocalCertificateVerification:
    failures: list[str] = []
    try:
        leaf = x509.load_pem_x509_certificate(certificate_pem)
        fingerprint = hashlib.sha256(leaf.public_bytes(serialization.Encoding.DER)).hexdigest()
    except Exception:
        return LocalCertificateVerification(fingerprint_sha256="0" * 64,
            local_certificate_valid=False, key_matches=False, validity_days=0,
            chain_valid=False, identity_valid=False, profile_valid=False,
            failed_checks=("local_certificate_invalid",))
    try:
        key = serialization.load_pem_private_key(key_path.read_bytes(), password=None)
        key_matches = leaf.public_key().public_bytes(serialization.Encoding.DER,
            serialization.PublicFormat.SubjectPublicKeyInfo) == key.public_key().public_bytes(
                serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    except Exception: key_matches = False
    if not key_matches: failures.append("certificate_key_mismatch")
    current = now or datetime.now(UTC)
    validity = leaf.not_valid_after_utc - leaf.not_valid_before_utc
    if not leaf.not_valid_before_utc <= current <= leaf.not_valid_after_utc:
        failures.append("certificate_validity_invalid")
    if validity != timedelta(days=365): failures.append("certificate_validity_policy_mismatch")
    try:
        chain = x509.load_pem_x509_certificates(chain_pem)
        if len(chain) < 2: raise ValueError
        _verify_signature(leaf, chain[0])
        for child, issuer in zip(chain, chain[1:]): _verify_signature(child, issuer)
        _verify_signature(chain[-1], chain[-1]); chain_valid = True
    except Exception: chain_valid = False
    if not chain_valid: failures.append("certificate_chain_invalid")
    try:
        expected_subject = x509.Name([
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "iVeriTech"),
            x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, "VeriAIAgents"),
            x509.NameAttribute(NameOID.COMMON_NAME, agent_id),
        ])
        if leaf.subject != expected_subject: raise ValueError
        san = leaf.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
        if san.get_values_for_type(x509.DNSName) != [agent_id] or san.get_values_for_type(
            x509.UniformResourceIdentifier) != [f"spiffe://iveritech.com/agent/{organization_id}/{agent_id}"]:
            raise ValueError
        identity_valid = True
    except Exception: identity_valid = False
    if not identity_valid: failures.append("certificate_identity_invalid")
    try:
        eku = leaf.extensions.get_extension_for_class(x509.ExtendedKeyUsage).value
        if eku != x509.ExtendedKeyUsage([ExtendedKeyUsageOID.CLIENT_AUTH, ExtendedKeyUsageOID.SERVER_AUTH]):
            raise ValueError
        usage = leaf.extensions.get_extension_for_class(x509.KeyUsage).value
        if not usage.digital_signature or not usage.key_encipherment or usage.key_cert_sign:
            raise ValueError
        leaf_public_key = leaf.public_key()
        if not isinstance(leaf_public_key, rsa.RSAPublicKey) or leaf_public_key.key_size != 3072:
            raise ValueError
        profile_valid = True
    except Exception: profile_valid = False
    if not profile_valid: failures.append("certificate_profile_invalid")
    return LocalCertificateVerification(fingerprint_sha256=fingerprint,
        local_certificate_valid=not failures, key_matches=key_matches,
        validity_days=int(validity.total_seconds() // 86400), chain_valid=chain_valid,
        identity_valid=identity_valid, profile_valid=profile_valid,
        failed_checks=tuple(failures))

def verify_issued_certificate(*, certificate_pem: bytes, chain_pem: bytes,
                              key_path: Path, agent_id: str,
                              organization_id: str,
                              now: datetime | None = None) -> LocalCertificateVerification:
    result = evaluate_issued_certificate(certificate_pem=certificate_pem,
        chain_pem=chain_pem, key_path=key_path, agent_id=agent_id,
        organization_id=organization_id, now=now)
    if not result.local_certificate_valid:
        raise CertificateValidationError("certificate_validation_failed",
            "The certificate failed local VeriAIAgents validation")
    return result

def _verify_signature(child: x509.Certificate, issuer: x509.Certificate) -> None:
    key = issuer.public_key()
    if not isinstance(key, rsa.RSAPublicKey):
        raise ValueError("unsupported issuer key")
    algorithm = child.signature_hash_algorithm
    if algorithm is None: raise ValueError("signature hash unavailable")
    key.verify(child.signature, child.tbs_certificate_bytes, padding.PKCS1v15(), algorithm)
