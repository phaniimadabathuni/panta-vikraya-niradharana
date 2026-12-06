"""DEVELOPMENT MODE ONLY. Local stand-in for Supabase so the login screens can be built and tested without SMS.

* No SMS is sent. send_otp() returns the code so the app can show it on screen under a red DEVELOPMENT banner.
* Codes are stored only as salted HMAC-SHA256 hashes, expire (default 5 minutes) and lock after too many tries.
* Session tokens are random and stored hashed; every data call resolves the user from the token, never from a
  user id supplied by the caller. This mirrors the Row Level Security rules in supabase/migrations.
* Data lives in a local SQLite file (git-ignored). Do not use this mode on a public deployment.
"""
import hashlib
import hmac
import json
import secrets
import sqlite3
import threading
import time
import uuid
from pathlib import Path

from .errors import AuthError, StoreError
from .models import (CONSENT_VERSION, MAX_ALERTS, MAX_PREFERRED_MARKETS, MAX_SAVED_CALCULATIONS, Session, clean_alert,
                     clean_calculation, clean_market, clean_profile)

SCHEMA = """
create table if not exists dev_users (id text primary key, phone text unique not null, created_at real not null);
create table if not exists dev_otps (phone text primary key, salt text not null, otp_hash text not null,
    expires_at real not null, attempts integer not null default 0, create_user integer not null);
create table if not exists dev_sessions (token_hash text primary key, user_id text not null, expires_at real not null);
create table if not exists profiles (id text primary key references dev_users(id) on delete cascade, full_name text not null,
    user_type text not null, district text not null, preferred_language text not null, village text,
    privacy_consent_at text, privacy_consent_version text, created_at real, updated_at real);
create table if not exists preferred_markets (id integer primary key autoincrement, user_id text not null references dev_users(id) on delete cascade,
    role text not null, district text not null, market text not null, variety text, created_at real,
    unique(user_id, role, district, market));
create table if not exists saved_calculations (id integer primary key autoincrement, user_id text not null references dev_users(id) on delete cascade,
    kind text not null, title text not null, inputs text not null, results text not null, data_as_of text, created_at real);
create table if not exists price_alerts (id integer primary key autoincrement, user_id text not null references dev_users(id) on delete cascade,
    alert_type text not null, channel text not null, district text, market text, variety text, direction text,
    threshold real, change_pct real, active integer not null default 0, created_at real);
create table if not exists notification_consents (id integer primary key autoincrement, user_id text not null references dev_users(id) on delete cascade,
    channel text not null, consented integer not null, consent_version text not null, created_at real);
"""


def _hash(value: str, salt: str = "") -> str:
    return hmac.new(salt.encode(), value.encode(), hashlib.sha256).hexdigest()


class DevBackend:
    is_development = True

    def __init__(self, db_path, otp_ttl_seconds=300, max_attempts=5, session_ttl_seconds=12 * 3600, clock=time.time):
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.otp_ttl, self.max_attempts, self.session_ttl, self.clock = otp_ttl_seconds, max_attempts, session_ttl_seconds, clock
        self._lock = threading.Lock()
        self._db = sqlite3.connect(self.db_path, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.execute("pragma foreign_keys = on")
        self._db.executescript(SCHEMA)

    def _q(self, sql, args=(), one=False):
        with self._lock:
            cur = self._db.execute(sql, args)
            self._db.commit()
            rows = [dict(r) for r in cur.fetchall()]
        return (rows[0] if rows else None) if one else rows

    # ------------------------------------------------------------------ auth
    def send_otp(self, phone: str, create_user: bool) -> str:
        exists = self._q("select id from dev_users where phone = ?", (phone,), one=True)
        if not create_user and not exists:
            raise AuthError("not_registered")
        code = f"{secrets.randbelow(10 ** 6):06d}"
        salt = secrets.token_hex(16)
        self._q("insert or replace into dev_otps values (?,?,?,?,0,?)",
                (phone, salt, _hash(code, salt), self.clock() + self.otp_ttl, int(bool(create_user))))
        return code          # shown on screen in dev mode only

    def verify_otp(self, phone: str, code: str) -> Session:
        row = self._q("select * from dev_otps where phone = ?", (phone,), one=True)
        if not row:
            raise AuthError("no_code_sent")
        if self.clock() > row["expires_at"]:
            self._q("delete from dev_otps where phone = ?", (phone,))
            raise AuthError("expired_otp")
        if row["attempts"] >= self.max_attempts:
            self._q("delete from dev_otps where phone = ?", (phone,))
            raise AuthError("too_many_attempts")
        if not hmac.compare_digest(_hash(str(code).strip(), row["salt"]), row["otp_hash"]):
            self._q("update dev_otps set attempts = attempts + 1 where phone = ?", (phone,))
            raise AuthError("invalid_otp")
        self._q("delete from dev_otps where phone = ?", (phone,))          # one use only
        user = self._q("select id from dev_users where phone = ?", (phone,), one=True)
        if not user:
            if not row["create_user"]:
                raise AuthError("not_registered")
            user = {"id": str(uuid.uuid4())}
            self._q("insert into dev_users values (?,?,?)", (user["id"], phone, self.clock()))
        return self._new_session(user["id"], phone)

    def _new_session(self, user_id, phone):
        token, refresh = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        expires = self.clock() + self.session_ttl
        self._q("insert into dev_sessions values (?,?,?)", (_hash(token), user_id, expires))
        self._q("insert into dev_sessions values (?,?,?)", (_hash("refresh:" + refresh), user_id, expires + 7 * 86400))
        return Session(user_id, phone, token, refresh, expires)

    def refresh(self, session: Session) -> Session:
        row = self._q("select * from dev_sessions where token_hash = ?", (_hash("refresh:" + session.refresh_token),), one=True)
        if not row or row["expires_at"] < self.clock() or row["user_id"] != session.user_id:
            raise AuthError("session_expired")
        self._q("delete from dev_sessions where token_hash in (?, ?)",
                (_hash(session.access_token), _hash("refresh:" + session.refresh_token)))
        return self._new_session(row["user_id"], session.phone)

    def sign_out(self, session: Session):
        self._q("delete from dev_sessions where token_hash in (?, ?)",
                (_hash(session.access_token), _hash("refresh:" + session.refresh_token)))

    def _uid(self, session: Session) -> str:
        """The only way to learn who is asking: a valid, unexpired access token (like auth.uid() in Postgres)."""
        row = self._q("select user_id, expires_at from dev_sessions where token_hash = ?",
                      (_hash(session.access_token),), one=True) if session else None
        if not row or row["expires_at"] < self.clock():
            raise StoreError("session_expired")
        return row["user_id"]

    def delete_account(self, session: Session):
        uid = self._uid(session)
        self._q("delete from dev_sessions where user_id = ?", (uid,))
        self._q("delete from dev_users where id = ?", (uid,))      # cascades to every table

    # ------------------------------------------------------------------ data
    def get_profile(self, s):
        return self._q("select * from profiles where id = ?", (self._uid(s),), one=True)

    def save_profile(self, s, data, consent=False):
        uid, row, now = self._uid(s), clean_profile(data), self.clock()
        current = self.get_profile(s)
        consent_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) if consent else (current or {}).get("privacy_consent_at")
        version = CONSENT_VERSION if consent else (current or {}).get("privacy_consent_version")
        if not consent_at:
            raise StoreError("invalid_input", "privacy consent is required")
        self._q("""insert into profiles values (?,?,?,?,?,?,?,?,?,?) on conflict(id) do update set full_name=excluded.full_name,
                   user_type=excluded.user_type, district=excluded.district, preferred_language=excluded.preferred_language,
                   village=excluded.village, privacy_consent_at=excluded.privacy_consent_at,
                   privacy_consent_version=excluded.privacy_consent_version, updated_at=excluded.updated_at""",
                (uid, row["full_name"], row["user_type"], row["district"], row["preferred_language"], row["village"],
                 consent_at, version, now, now))
        return self.get_profile(s)

    def _count(self, table, uid):
        return self._q(f"select count(*) n from {table} where user_id = ?", (uid,), one=True)["n"]

    def list_markets(self, s):
        return self._q("select * from preferred_markets where user_id = ? order by id", (self._uid(s),))

    def add_market(self, s, role, district, market, variety=None):
        uid, m = self._uid(s), clean_market(role, district, market, variety)
        if self._count("preferred_markets", uid) >= MAX_PREFERRED_MARKETS:
            raise StoreError("limit_reached")
        self._q("insert or ignore into preferred_markets (user_id, role, district, market, variety, created_at) values (?,?,?,?,?,?)",
                (uid, m["role"], m["district"], m["market"], m["variety"], self.clock()))
        return m

    def delete_market(self, s, market_id):
        self._q("delete from preferred_markets where id = ? and user_id = ?", (int(market_id), self._uid(s)))

    def list_calculations(self, s, kind=None):
        uid = self._uid(s)
        rows = self._q("select * from saved_calculations where user_id = ? and (? is null or kind = ?) order by id desc",
                       (uid, kind, kind))
        for r in rows:
            r["inputs"], r["results"] = json.loads(r["inputs"]), json.loads(r["results"])
        return rows

    def save_calculation(self, s, kind, title, inputs, results, data_as_of=None):
        uid, c = self._uid(s), clean_calculation(kind, title, inputs, results, data_as_of)
        if self._count("saved_calculations", uid) >= MAX_SAVED_CALCULATIONS:
            raise StoreError("limit_reached")
        self._q("insert into saved_calculations (user_id, kind, title, inputs, results, data_as_of, created_at) values (?,?,?,?,?,?,?)",
                (uid, c["kind"], c["title"], json.dumps(c["inputs"]), json.dumps(c["results"]), c["data_as_of"], self.clock()))
        return c

    def delete_calculation(self, s, calc_id):
        self._q("delete from saved_calculations where id = ? and user_id = ?", (int(calc_id), self._uid(s)))

    def list_alerts(self, s):
        return self._q("select * from price_alerts where user_id = ? order by id desc", (self._uid(s),))

    def save_alert(self, s, alert):
        uid, a = self._uid(s), clean_alert(alert)
        if self._count("price_alerts", uid) >= MAX_ALERTS:
            raise StoreError("limit_reached")
        self._q("""insert into price_alerts (user_id, alert_type, channel, district, market, variety, direction, threshold,
                   change_pct, active, created_at) values (?,?,?,?,?,?,?,?,?,0,?)""",
                (uid, a["alert_type"], a["channel"], a["district"], a["market"], a["variety"], a["direction"],
                 a["threshold"], a["change_pct"], self.clock()))
        return a

    def delete_alert(self, s, alert_id):
        self._q("delete from price_alerts where id = ? and user_id = ?", (int(alert_id), self._uid(s)))

    def record_consent(self, s, channel, consented, version):
        self._q("insert into notification_consents (user_id, channel, consented, consent_version, created_at) values (?,?,?,?,?)",
                (self._uid(s), channel, int(bool(consented)), version, self.clock()))

    def list_consents(self, s):
        return self._q("select * from notification_consents where user_id = ? order by id desc", (self._uid(s),))
