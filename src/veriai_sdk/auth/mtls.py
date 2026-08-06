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

    def refresh(
        self,
        *,
        service: ServiceName,
    ) -> AuthenticationMaterial:
        del service
        return self._material
