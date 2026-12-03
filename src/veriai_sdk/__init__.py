"""Public VeriAIAgents Python Partner Preview SDK."""

from veriai_sdk.authorization import (
    AuthorizationClient,
    AuthorizationDecision,
    AuthorizationRequest,
    AuthorizationResponse,
)
from veriai_sdk.config import (
    RetryPolicy,
    SDKConfig,
    ServiceEndpoints,
    TLSConfig,
    TimeoutConfig,
)
from veriai_sdk.exceptions import (
    AmbiguousOutcomeError,
    AuthenticationError,
    CompatibilityError,
    ConfigurationError,
    ProtocolError,
    TimeoutError,
    TransportError,
    VeriAISDKError,
)
from veriai_sdk.trust_registry import TrustRegistryClient
from veriai_sdk.identity import CertificationStatus, EnrollmentClient, EnrollmentRequest, EnrollmentResponse
from veriai_sdk.pki import CertificateChain, CertificateMetadata, CertificateStatus, CertificateStatusClient, IssuedCertificate, verify_issued_certificate, verify_trusted_certificate_chain
from veriai_sdk.trust import BTREvidenceRequirement, TrustVerificationResult, evaluate_agent_trust, verify_agent_trust

__version__ = "0.8.0b3"

__all__ = [
    "AmbiguousOutcomeError",
    "AuthenticationError",
    "AuthorizationClient",
    "AuthorizationDecision",
    "AuthorizationRequest",
    "AuthorizationResponse",
    "CompatibilityError",
    "ConfigurationError",
    "ProtocolError",
    "RetryPolicy",
    "SDKConfig",
    "ServiceEndpoints",
    "TLSConfig",
    "TimeoutConfig",
    "TimeoutError",
    "TransportError",
    "TrustRegistryClient",
    "VeriAISDKError",
    "EnrollmentClient", "EnrollmentRequest", "EnrollmentResponse", "CertificationStatus",
    "CertificateChain", "CertificateMetadata", "CertificateStatus", "CertificateStatusClient", "IssuedCertificate",
    "verify_issued_certificate", "verify_trusted_certificate_chain", "BTREvidenceRequirement", "TrustVerificationResult", "evaluate_agent_trust", "verify_agent_trust",
    "__version__",
]
