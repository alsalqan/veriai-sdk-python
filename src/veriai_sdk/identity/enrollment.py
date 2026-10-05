"""Partner enrollment client over the shared governed transport."""
from __future__ import annotations
from pathlib import Path
from uuid import UUID
from pydantic import BaseModel, ValidationError
from typing import TypeVar
from veriai_sdk.auth import OrganizationEnrollmentCredentialsProvider
from veriai_sdk.config import SDKConfig, ServiceEndpoints, TLSConfig
from veriai_sdk.exceptions import (
    AuthorizationError, CertificateNotIssuedError, ProtocolError,
    RequestRejectedError, TransportError,
)
from veriai_sdk.identity.models import CertificationStatus, EnrollmentRequest, EnrollmentResponse
from veriai_sdk.models import ServiceName
from veriai_sdk.pki.models import IssuedCertificate
from veriai_sdk.transport import OperationMetadata, SyncHTTPTransport, SyncTransport

class EnrollmentClient:
    def __init__(self, transport_or_url: SyncTransport | str, organization_key: str | None = None,
                 timeout_seconds: float = 10.0) -> None:
        del timeout_seconds
        if isinstance(transport_or_url, str):
            if organization_key is None:
                raise ValueError("organization enrollment key is required")
            config = SDKConfig(
                endpoints=ServiceEndpoints(identity_authority=transport_or_url.rstrip("/")),
                tls=TLSConfig(use_system_trust=True),
                authentication_provider=OrganizationEnrollmentCredentialsProvider(organization_key),
            )
            self._transport: SyncTransport = SyncHTTPTransport(config)
        else:
            self._transport = transport_or_url

    def submit(self, *, csr_path: Path, agent_id: str, display_name: str,
               organization_id: str, capabilities: tuple[str, ...],
               client_request_id: UUID, correlation_id: UUID) -> EnrollmentResponse:
        request = EnrollmentRequest(
            agent_id=agent_id, display_name=display_name, organization_id=organization_id,
            requested_capability_ids=capabilities,
            csr_pem=csr_path.read_text(encoding="ascii"), client_request_id=client_request_id,
        )
        response = self._request("POST", "/api/v2/enrollment-requests",
            request.model_dump(mode="json"), correlation_id, "enrollment.submit", (201,))
        return _parse(EnrollmentResponse, response, "enrollment_response_invalid")

    def status(self, enrollment_request_id: UUID) -> CertificationStatus:
        response = self._request("GET", f"/api/v2/enrollment-requests/{enrollment_request_id}",
            None, None, "enrollment.status")
        result = _parse(CertificationStatus, response, "certification_status_invalid")
        if result.status == "Rejected":
            raise RequestRejectedError("certification_request_rejected", "Certification request was rejected",
                                       service=ServiceName.IDENTITY, operation="enrollment.status")
        return result

    def retrieve_certificate(self, enrollment_request_id: UUID) -> IssuedCertificate:
        try:
            response = self._request("GET", f"/api/v2/enrollment-requests/{enrollment_request_id}/certificate",
                None, None, "certificate.retrieve")
        except TransportError as exc:
            if exc.status_code in {404, 409}:
                raise CertificateNotIssuedError("certificate_not_issued", "Certificate is not yet available",
                    service=ServiceName.IDENTITY, operation="certificate.retrieve") from exc
            raise
        return _parse(IssuedCertificate, response, "issued_certificate_invalid")

    def capability_catalog(self) -> object:
        return self._request("GET", "/api/v2/capabilities", None, None, "capability.catalog")

    def approved_agent_pool(self, *, capability_id: str | None = None) -> object:
        suffix = "" if capability_id is None else f"?capability_id={capability_id}"
        return self._request("GET", f"/api/v2/approved-agents{suffix}", None, None, "agent.pool")

    def discover(self, *, required_capability: str, requester_organization_id: str,
                 correlation_id: UUID, allowed_provider_organization_ids: tuple[str, ...] = (),
                 allowed_trust_levels: tuple[str, ...] = ("Internal", "Partner"),
                 required_policy_version: str | None = None) -> object:
        return self._request("POST", "/api/v2/discovery/select", {
            "required_capability": required_capability,
            "requester_organization_id": requester_organization_id,
            "allowed_provider_organization_ids": list(allowed_provider_organization_ids),
            "allowed_trust_levels": list(allowed_trust_levels),
            "required_policy_version": required_policy_version,
        }, correlation_id, "agent.discover")

    def _request(self, method: str, path: str, body: dict[str, object] | None,
                 correlation_id: UUID | None, name: str,
                 success: tuple[int, ...] = (200,)) -> object:
        try:
            return self._transport.request(service=ServiceName.IDENTITY, method=method, path=path,
                json_body=body, correlation_id=correlation_id,
                operation=OperationMetadata(name=name, retryable_after_response=method == "GET",
                    ambiguous_after_transmission=method != "GET", success_statuses=success)).json_body
        except TransportError as exc:
            if exc.status_code == 403:
                raise AuthorizationError(exc.reason_code, "The partner operation is not authorized",
                    service=ServiceName.IDENTITY, operation=name, status_code=403) from exc
            raise

ModelT = TypeVar("ModelT", bound=BaseModel)

def _parse(model: type[ModelT], payload: object, reason: str) -> ModelT:
    try:
        return model.model_validate(payload)
    except ValidationError as exc:
        raise ProtocolError(reason, "The service response does not match the frozen contract",
                            service=ServiceName.IDENTITY) from exc
