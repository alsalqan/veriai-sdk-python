"""Authentication boundary exports."""

from veriai_sdk.auth.credentials import (
    AuthenticationMaterial,
    AuthenticationProvider,
)
from veriai_sdk.auth.mtls import MTLSCredentialsProvider

__all__ = [
    "AuthenticationMaterial",
    "AuthenticationProvider",
    "MTLSCredentialsProvider",
]
