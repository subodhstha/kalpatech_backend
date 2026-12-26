import json
import urllib.parse
import urllib.request

from django.conf import settings
from rest_framework import serializers


def verify_turnstile_token(token: str, urlopen_fn=None) -> None:
    """Verify a Cloudflare Turnstile token via the Siteverify API when a secret key is configured."""
    secret = getattr(settings, "TURNSTILE_SECRET_KEY", "").strip()
    if not secret:
        return
    if not token:
        raise serializers.ValidationError(
            {"turnstile_token": "CAPTCHA verification is required."}
        )

    payload = urllib.parse.urlencode(
        {"secret": secret, "response": token}
    ).encode("utf-8")
    req = urllib.request.Request(
        settings.TURNSTILE_VERIFY_URL,
        data=payload,
        method="POST",
    )
    opener = urlopen_fn or urllib.request.urlopen
    try:
        with opener(req, timeout=5) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        raise serializers.ValidationError(
            {"turnstile_token": "CAPTCHA verification failed. Please try again."}
        ) from exc

    if not result.get("success"):
        raise serializers.ValidationError(
            {"turnstile_token": "CAPTCHA verification failed. Please try again."}
        )
