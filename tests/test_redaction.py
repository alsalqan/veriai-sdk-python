from veriai_sdk.transport.redaction import redact_headers


def test_sensitive_headers_are_redacted_case_insensitively():
    redacted = redact_headers(
        {
            "Authorization": "Bearer secret",
            "Cookie": "session=secret",
            "X-Correlation-ID": "safe",
        }
    )
    assert redacted["Authorization"] == "<redacted>"
    assert redacted["Cookie"] == "<redacted>"
    assert redacted["X-Correlation-ID"] == "safe"
