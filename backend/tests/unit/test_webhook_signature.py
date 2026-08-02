"""Unit tests for GitHub Webhook HMAC signature verification."""

import hashlib
import hmac

from app.interface.api.routers.webhooks import verify_github_signature


def test_verify_github_signature_valid() -> None:
    raw_body = b'{"action": "opened", "number": 1}'
    secret = "my_top_secret_webhook_key"

    expected_hmac = hmac.new(
        secret.encode("utf-8"),
        msg=raw_body,
        digestmod=hashlib.sha256,
    ).hexdigest()

    signature_header = f"sha256={expected_hmac}"
    assert verify_github_signature(raw_body, signature_header, secret) is True


def test_verify_github_signature_invalid() -> None:
    raw_body = b'{"action": "opened", "number": 1}'
    secret = "my_top_secret_webhook_key"
    bad_signature_header = "sha256=invalid_hex_digest_string_1234567890"

    assert verify_github_signature(raw_body, bad_signature_header, secret) is False


def test_verify_github_signature_missing_header_or_secret() -> None:
    raw_body = b'{"action": "opened"}'
    secret = "my_secret"

    assert verify_github_signature(raw_body, None, secret) is False
    assert verify_github_signature(raw_body, "sha256=abc", "") is False


def test_verify_github_signature_wrong_prefix() -> None:
    raw_body = b'{"action": "opened"}'
    secret = "my_secret"
    signature_header = "sha1=abc123456"

    assert verify_github_signature(raw_body, signature_header, secret) is False
