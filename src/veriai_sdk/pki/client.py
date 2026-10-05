"""Authoritative Certificate Status client."""
from datetime import UTC, datetime
from uuid import uuid4
from pydantic import ValidationError
from veriai_sdk.exceptions import CertificateStatusError, ProtocolError, TransportError
from veriai_sdk.models import ServiceName
from veriai_sdk.pki.models import CertificateStatus
from veriai_sdk.transport import OperationMetadata, SyncTransport

class CertificateStatusClient:
    def __init__(self, transport: SyncTransport) -> None: self._transport = transport
    def resolve(self, fingerprint_sha256: str) -> CertificateStatus:
        request_id = uuid4()
        payload = {"protocol_version": "VERIAI_CERT_STATUS_PROTOCOL_V1",
            "request_id": str(request_id),
            "requested_at": datetime.now(UTC).isoformat(timespec="microseconds").replace("+00:00", "Z"),
            "fingerprint_sha256": fingerprint_sha256}
        try:
            response = self._transport.request(service=ServiceName.PKI, method="POST",
                path="/internal/v1/certificate-status/resolve", json_body=payload,
                correlation_id=request_id, operation=OperationMetadata(
                    name="certificate_status.resolve", maximum_attempts=1,
                    ambiguous_after_transmission=False)).json_body
        except TransportError as exc:
            raise CertificateStatusError(exc.reason_code, "Authoritative certificate status is unavailable",
                service=ServiceName.PKI, operation="certificate_status.resolve",
                status_code=exc.status_code) from exc
        try: return CertificateStatus.model_validate(response)
        except ValidationError as exc:
            raise ProtocolError("certificate_status_response_invalid",
                "Certificate status response violates the frozen contract", service=ServiceName.PKI) from exc
