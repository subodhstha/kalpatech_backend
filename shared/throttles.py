from rest_framework.throttling import SimpleRateThrottle


class EmailRateThrottle(SimpleRateThrottle):
    """Limits submissions per email address across rotating IPs."""

    scope = "email_submission"

    def get_cache_key(self, request, view):
        raw_email = request.data.get("email")
        if not raw_email or not isinstance(raw_email, str):
            return None

        normalized = raw_email.strip().lower()
        if not normalized:
            return None

        return self.cache_format % {
            "scope": self.scope,
            "ident": normalized,
        }
