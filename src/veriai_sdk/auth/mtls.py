"""Static mTLS credential-reference provider."""

from veriai_sdk.auth.credentials import (
    AuthenticationMaterial,
)
from veriai_sdk.models.common import ServiceName


class MTLSCredentialsProvider:
    def __init__(self, material: AuthenticationMaterial) -> None:
        self._material = material

    def prepare(
        self,
        *,
        service: ServiceName,
    ) -> AuthenticationMaterial:
        del service
        return self._material

    def refresh(self, *, service: ServiceName) -> AuthenticationMaterial:
        del service
        return self._material


class OrganizationEnrollmentCredentialsProvider:
    """Projects the organization enrollment credential only as an HTTP header."""

    def __init__(self, organization_key: str) -> None:
        if not organization_key:
            raise ValueError("organization enrollment key is required")
        self._material = AuthenticationMaterial(
            headers={"X-VeriAI-Organization-Enrollment-Key": organization_key}
        )

    def prepare(self, *, service: ServiceName) -> AuthenticationMaterial:
        del service
        return self._material

    def refresh(self, *, service: ServiceName) -> AuthenticationMaterial:
        del service
        return self._material
