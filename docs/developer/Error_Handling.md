# Python SDK Error Handling

SDK failures derive from `VeriAISDKError`. Valid service business outcomes remain typed responses.

## Hierarchy

```mermaid
classDiagram
    Exception <|-- VeriAISDKError
    VeriAISDKError <|-- ConfigurationError
    VeriAISDKError <|-- AuthenticationError
    VeriAISDKError <|-- TransportError
    TransportError <|-- TimeoutError
    TransportError <|-- AmbiguousOutcomeError
    VeriAISDKError <|-- ProtocolError
    VeriAISDKError <|-- CompatibilityError
```

| Exception | Meaning |
| --- | --- |
| `ConfigurationError` | Invalid or missing local configuration or path input |
| `AuthenticationError` | HTTP 401 represented by a valid service error envelope |
| `TransportError` | HTTP or transport failure with no typed business result |
| `TimeoutError` | Connection or non-ambiguous timeout failure |
| `AmbiguousOutcomeError` | Transmission may have occurred but no safe outcome is known |
| `ProtocolError` | Content type, UTF-8, JSON, schema, size, or version violation |
| `CompatibilityError` | Unsupported compatibility version |
| `AuthorizationError` | Partner operation is not authorized |
| `RequestRejectedError` | Certification request was rejected |
| `CertificateNotIssuedError` | Certificate is not yet available |
| `CertificateValidationError` | Local key, chain, identity, validity, or profile validation failed |
| `CertificateStatusError` | Authoritative CAS status could not be established |
| `TrustVerificationError` | Explicit trust policy failed closed |

## Public fields

Every SDK exception provides `reason_code`, `message`, `service`, `operation`, `correlation_id`, `retryable`, and `status_code`. Fields may be `None` when unavailable. Representations are sanitized and do not include credentials or raw response payloads.

```python
from veriai_sdk import AmbiguousOutcomeError, VeriAISDKError

try:
    response = client.publish(request)
except AmbiguousOutcomeError as exc:
    print(exc.correlation_id)
    status = client.get_status(
        publication_request_id=request.publication_request_id,
    )
except VeriAISDKError as exc:
    print(exc.reason_code, exc.retryable)
```

Catch `AmbiguousOutcomeError` before `VeriAISDKError` when applying BTR recovery logic.

`TrustVerificationError.verification_result` retains sanitized booleans and `failed_checks`; it never contains credentials, private-key bytes, or raw service responses.

## Business outcomes versus exceptions

BTR states `Rejected`, `NotConfigured`, `Failed`, and `ReconciliationRequired` are responses. Authorization `DENY` is a response. They indicate that a valid service decision was received and must not be handled as network failure.

## Protocol failures

The transport rejects:

- responses exceeding `maximum_response_bytes`;
- a non-JSON content type;
- malformed UTF-8 or JSON;
- invalid response or error-envelope schemas;
- missing or unsupported `VeriAI-BTR-API-Version` headers.

Do not retry malformed or incompatible responses blindly. Correct the endpoint or version mismatch first.

## Redaction

Do not log application payloads or credential files around an exception. The SDK exception itself excludes raw bodies and credential material, but application logging remains the caller's responsibility.
