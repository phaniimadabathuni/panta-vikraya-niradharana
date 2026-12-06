"""Runs supabase/migrations/*.sql on a real, throw-away local PostgreSQL and checks Row Level Security:
users see and change only their own rows, anonymous visitors see nothing, limits hold, and account deletion
removes everything. Skipped when PostgreSQL server binaries are not installed (e.g. on Windows)."""
import glob
import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BIN = next((d for d in sorted(glob.glob("/usr/lib/postgresql/*/bin"), reverse=True)), None)
PSQL = shutil.which("psql")
pytestmark = pytest.mark.skipif(not (BIN and PSQL), reason="PostgreSQL server binaries not available")
A, B = str(uuid.uuid4()), str(uuid.uuid4())


def _as_postgres(cmd):
    """Postgres refuses to run as root; use the postgres system user when we are root."""
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        return ["runuser", "-u", "postgres", "--"] + cmd
    return cmd


@pytest.fixture(scope="module")
def db():
    tmp = tempfile.mkdtemp(prefix="pvn_pg_")
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        shutil.chown(tmp, "postgres")
    data = os.path.join(tmp, "data")
    subprocess.run(_as_postgres([f"{BIN}/initdb", "-D", data, "-A", "trust", "-U", "postgres"]), check=True,
                   capture_output=True)
    subprocess.run(_as_postgres([f"{BIN}/pg_ctl", "-D", data, "-w", "-l", os.path.join(tmp, "log"), "-o",
                                 f"-k {tmp} -c listen_addresses='' -p 55432", "start"]), check=True, capture_output=True)

    def sql(text, check=True):
        r = subprocess.run([PSQL, "-h", tmp, "-p", "55432", "-U", "postgres", "-d", "postgres", "-At", "-q",
                            "-v", "ON_ERROR_STOP=1", "-c", text], capture_output=True, text=True)
        if check and r.returncode:
            raise AssertionError(r.stderr)
        return r if not check else r.stdout.strip()

    sql((ROOT / "supabase/tests/local_auth_stub.sql").read_text())
    for f in sorted((ROOT / "supabase/migrations").glob("*.sql")):
        sql(f.read_text())
    sql((ROOT / "supabase/migrations").glob("*.sql").__next__().read_text())   # re-running must be safe
    sql(f"insert into auth.users values ('{A}', '+919000000001'), ('{B}', '+919000000002')")
    yield sql
    subprocess.run(_as_postgres([f"{BIN}/pg_ctl", "-D", data, "-m", "immediate", "stop"]), capture_output=True)
    shutil.rmtree(tmp, ignore_errors=True)


def as_user(uid, statement):
    claim = f"select set_config('request.jwt.claim.sub', '{uid}', true);" if uid else ""
    role = "authenticated" if uid else "anon"
    return f"begin; set local role {role}; {claim} {statement}; commit;"


def profile_sql(uid, name):
    return (f"insert into public.profiles (id, full_name, user_type, district, preferred_language, privacy_consent_at, "
            f"privacy_consent_version) values ('{uid}', '{name}', 'farmer', 'Guntur', 'te', now(), 'v1')")


def test_users_create_and_read_only_their_own_rows(db):
    db(as_user(A, profile_sql(A, "Ravi")))
    db(as_user(B, profile_sql(B, "Lakshmi")))
    db(as_user(A, "insert into public.saved_calculations (kind, title, inputs, results) values ('farmer', 'A calc', '{}', '{}')"))
    db(as_user(B, "insert into public.saved_calculations (kind, title, inputs, results) values ('trader', 'B calc', '{}', '{}')"))
    assert db(as_user(A, "select full_name from public.profiles")).splitlines()[-1] == "Ravi"
    assert db(as_user(A, "select count(*) from public.profiles")).splitlines()[-1] == "1"
    assert db(as_user(A, "select title from public.saved_calculations")).splitlines()[-1] == "A calc"


def test_user_cannot_change_or_delete_someone_else(db):
    db(as_user(A, f"update public.profiles set full_name = 'hacked' where id = '{B}'"))
    db(as_user(A, "delete from public.saved_calculations where title = 'B calc'"))
    assert db("select full_name from public.profiles where id = '%s'" % B) == "Lakshmi"
    assert db("select count(*) from public.saved_calculations where title = 'B calc'") == "1"


def test_user_cannot_write_rows_for_someone_else(db):
    # creating a profile for another id is refused by RLS
    r = db(as_user(A, profile_sql(str(uuid.uuid4()), "Fake")), check=False)
    assert r.returncode and "row-level security" in r.stderr
    # a forged user_id in the body is replaced by the caller's own id
    db(as_user(A, f"insert into public.preferred_markets (user_id, district, market) values ('{B}', 'Guntur', 'Guntur APMC')"))
    assert db("select user_id from public.preferred_markets where market = 'Guntur APMC'") == A


def test_anonymous_visitors_see_nothing(db):
    r = db(as_user(None, "select count(*) from public.profiles"), check=False)
    assert r.returncode and "permission denied" in r.stderr
    r = db(as_user(None, "select public.delete_my_account()"), check=False)
    assert r.returncode


def test_alerts_cannot_be_activated_by_users_and_consent_log_is_append_only(db):
    db(as_user(A, "insert into public.price_alerts (alert_type, market, direction, threshold, active) "
                  "values ('price_threshold', 'Guntur APMC', 'above', 2500, true)"))
    assert db("select active from public.price_alerts") == "f"
    db(as_user(A, "insert into public.notification_consents (channel, consented, consent_version) values ('sms', true, 'v1')"))
    r = db(as_user(A, "update public.notification_consents set consented = false"), check=False)
    assert r.returncode and "permission denied" in r.stderr


def test_users_cannot_truncate_tables(db):
    # TRUNCATE bypasses Row Level Security, so the grant itself must be gone
    for table in ("profiles", "saved_calculations", "preferred_markets", "price_alerts", "notification_consents"):
        r = db(as_user(B, f"truncate public.{table} cascade"), check=False)
        assert r.returncode and "permission denied" in r.stderr, table


def test_row_limit(db):
    db(as_user(B, "insert into public.preferred_markets (district, market) select 'D', 'M' || g from generate_series(1, 20) g"))
    r = db(as_user(B, "insert into public.preferred_markets (district, market) values ('D', 'one too many')"), check=False)
    assert r.returncode and "limit reached" in r.stderr


def test_delete_my_account_removes_everything_for_that_user_only(db):
    db(as_user(A, "select public.delete_my_account()"))
    assert db(f"select count(*) from auth.users where id = '{A}'") == "0"
    for table in ("profiles", "saved_calculations", "preferred_markets", "price_alerts", "notification_consents"):
        col = "id" if table == "profiles" else "user_id"
        assert db(f"select count(*) from public.{table} where {col} = '{A}'") == "0", table
    assert db(f"select count(*) from public.profiles where id = '{B}'") == "1"
