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

__version__ = "0.8.0b1"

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
    "__version__",
]
