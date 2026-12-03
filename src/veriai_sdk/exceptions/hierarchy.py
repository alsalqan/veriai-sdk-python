"""Sanitized public SDK exception hierarchy."""

from __future__ import annotations

from uuid import UUID

from veriai_sdk.models.common import ServiceName


class VeriAISDKError(Exception):
    """Base SDK failure without credential or raw-payload exposure."""

    def __init__(
        self,
        reason_code: str,
        message: str,
        *,
        service: ServiceName | None = None,
        operation: str | None = None,
        correlation_id: UUID | None = None,
        retryable: bool = False,
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.reason_code = reason_code
        self.message = message
        self.service = service
        self.operation = operation
        self.correlation_id = correlation_id
        self.retryable = retryable
        self.status_code = status_code

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(reason_code={self.reason_code!r}, "
            f"message={self.message!r}, service={self.service!r}, "
            f"operation={self.operation!r}, "
            f"correlation_id={self.correlation_id!r}, "
            f"retryable={self.retryable!r}, "
            f"status_code={self.status_code!r})"
        )


class ConfigurationError(VeriAISDKError):
    pass


class AuthenticationError(VeriAISDKError):
    pass


class TransportError(VeriAISDKError):
    pass


class TimeoutError(TransportError):
    pass


class AmbiguousOutcomeError(TransportError):
    pass


class ProtocolError(VeriAISDKError):
    pass


class CompatibilityError(VeriAISDKError):
    pass

class AuthorizationError(VeriAISDKError): pass
class RequestRejectedError(VeriAISDKError): pass
class CertificateNotIssuedError(VeriAISDKError): pass
class CertificateValidationError(VeriAISDKError): pass
class CertificateStatusError(VeriAISDKError): pass
class TrustVerificationError(VeriAISDKError):
    """Fail-closed trust failure retaining only sanitized typed evidence."""

    def __init__(self, reason_code: str, message: str, *, verification_result: object,
                 service: ServiceName | None = None, operation: str | None = None,
                 correlation_id: UUID | None = None, retryable: bool = False,
                 status_code: int | None = None) -> None:
        super().__init__(reason_code, message, service=service, operation=operation,
                         correlation_id=correlation_id, retryable=retryable,
                         status_code=status_code)
        self.verification_result = verification_result
