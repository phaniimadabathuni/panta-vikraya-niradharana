"""Indian mobile numbers (+91)."""
import re

_DIGITS = re.compile(r"\D")


def normalize_indian_mobile(raw) -> str | None:
    """Accepts '98765 43210', '+91-9876543210', '09876543210', '919876543210'. Returns '+919876543210' or None."""
    if raw is None:
        return None
    text = str(raw).strip()
    digits = _DIGITS.sub("", text)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    elif text.startswith("+") and not text.startswith("+91"):
        return None                        # another country code
    if len(digits) != 10 or digits[0] not in "6789":
        return None
    return "+91" + digits


def mask(phone: str) -> str:
    """'+91 ******3210' for display."""
    return f"+91 ******{phone[-4:]}" if phone else ""
