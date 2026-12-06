"""Shared data shapes and input validation (used by both the Supabase and the development backends)."""
from dataclasses import dataclass
import time

from .errors import StoreError

USER_TYPES = ("farmer", "trader")
LANGUAGES = ("te", "en")
MARKET_ROLES = ("any", "buy", "sell")
CALC_KINDS = ("farmer", "trader")
ALERT_TYPES = ("price_threshold", "price_change", "msp_announcement", "procurement_update")
CHANNELS = ("in_app", "sms", "whatsapp", "email")
DIRECTIONS = ("above", "below")
MAX_SAVED_CALCULATIONS = 200      # per user; also enforced by a database trigger
MAX_PREFERRED_MARKETS = 20
MAX_ALERTS = 50
CONSENT_VERSION = "2026-12-05"    # bump when the privacy / alert consent text changes


@dataclass(frozen=True)
class Session:
    user_id: str
    phone: str
    access_token: str
    refresh_token: str = ""
    expires_at: float = 0.0          # unix seconds

    def needs_refresh(self, now=None, margin=60) -> bool:
        return bool(self.expires_at) and (now or time.time()) > self.expires_at - margin


def _text(value, field, max_len, required=True):
    value = (value or "").strip() if isinstance(value, str) or value is None else str(value).strip()
    if required and not value:
        raise StoreError("invalid_input", f"{field} is required")
    if len(value) > max_len:
        raise StoreError("invalid_input", f"{field} is too long")
    return value or None


def clean_profile(data: dict) -> dict:
    """Only the fields the app asks for. No Aadhaar, PAN or documents are ever collected."""
    out = {"full_name": _text(data.get("full_name"), "full_name", 100),
           "user_type": data.get("user_type"),
           "district": _text(data.get("district"), "district", 80),
           "preferred_language": data.get("preferred_language", "te"),
           "village": _text(data.get("village"), "village", 100, required=False)}
    if out["user_type"] not in USER_TYPES:
        raise StoreError("invalid_input", "user_type")
    if out["preferred_language"] not in LANGUAGES:
        raise StoreError("invalid_input", "preferred_language")
    return out


def clean_market(role, district, market, variety=None) -> dict:
    if role not in MARKET_ROLES:
        raise StoreError("invalid_input", "role")
    return {"role": role, "district": _text(district, "district", 80), "market": _text(market, "market", 120),
            "variety": _text(variety, "variety", 80, required=False)}


def clean_calculation(kind, title, inputs, results, data_as_of=None) -> dict:
    if kind not in CALC_KINDS:
        raise StoreError("invalid_input", "kind")
    if not isinstance(inputs, dict) or not isinstance(results, dict):
        raise StoreError("invalid_input", "inputs/results")
    return {"kind": kind, "title": _text(title, "title", 120), "inputs": inputs, "results": results,
            "data_as_of": str(data_as_of) if data_as_of else None}


def clean_alert(alert: dict) -> dict:
    a = dict(alert)
    if a.get("alert_type") not in ALERT_TYPES:
        raise StoreError("invalid_input", "alert_type")
    if a.get("channel", "in_app") not in CHANNELS:
        raise StoreError("invalid_input", "channel")
    out = {"alert_type": a["alert_type"], "channel": a.get("channel", "in_app"),
           "district": _text(a.get("district"), "district", 80, required=False),
           "market": _text(a.get("market"), "market", 120, required=False),
           "variety": _text(a.get("variety"), "variety", 80, required=False),
           "direction": a.get("direction"), "threshold": a.get("threshold"), "change_pct": a.get("change_pct"),
           "active": False}   # nothing is sent yet; alerts stay inactive until a verified sender exists
    if out["alert_type"] in ("price_threshold", "price_change") and not out["market"]:
        raise StoreError("invalid_input", "market")
    if out["alert_type"] == "price_threshold":
        if out["direction"] not in DIRECTIONS or not out["threshold"] or float(out["threshold"]) <= 0:
            raise StoreError("invalid_input", "threshold")
        out["threshold"] = float(out["threshold"])
    else:
        out["direction"], out["threshold"] = None, None
    if out["alert_type"] == "price_change":
        if not out["change_pct"] or not 0 < float(out["change_pct"]) <= 100:
            raise StoreError("invalid_input", "change_pct")
        out["change_pct"] = float(out["change_pct"])
    else:
        out["change_pct"] = None
    return out
