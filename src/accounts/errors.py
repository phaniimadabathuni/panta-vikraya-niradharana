"""Errors carry a language-free code; the UI turns the code into Telugu or English text."""


class AuthError(Exception):
    """codes: invalid_phone, not_registered, invalid_otp, expired_otp, invalid_or_expired_otp, no_code_sent,
    cooldown, hourly_limit, too_many_attempts, rate_limited, not_configured, network, session_expired, provider_error"""

    def __init__(self, code: str, detail: str = "", wait_seconds: int = 0):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code, self.detail, self.wait_seconds = code, detail, wait_seconds


class StoreError(Exception):
    """codes: invalid_input, not_found, forbidden, limit_reached, network, session_expired, provider_error"""

    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code, self.detail = code, detail
