"""MongoDB Atlas access and the hash-chained audit log.

The gateway connection (MONGODB_URI) can INSERT and FIND on audit_events, never UPDATE or REMOVE
(enforced by an Atlas custom role). The watcher connection (MONGODB_URI_WATCHER) is read-only.
Nothing is ever deleted: a "reset" starts a fresh program id, and old runs stay in the log.
The log is tamper-evident (hash chain), not immutable: an Atlas admin can still edit data.
"""
import os
import threading
from datetime import datetime, timezone

from dotenv import load_dotenv
from pymongo import ASCENDING, DESCENDING, MongoClient

from bounded_agency import log as chain  # the hash chain itself: canonical form, hashing, verification

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

def _uri(name: str) -> str:
    """A connection string from .env, or "" if it's missing or still the placeholder."""
    v = os.environ.get(name, "").strip()
    return v if v.startswith(("mongodb://", "mongodb+srv://")) else ""


_gateway_uri = _uri("MONGODB_URI")
if not _gateway_uri:
    raise SystemExit(
        "\nCeiling needs a MongoDB database, and MONGODB_URI in .env is empty or still the placeholder.\n"
        "  Quickest: create a free cluster at https://cloud.mongodb.com, add a database user,\n"
        "  and paste its connection string (mongodb+srv://...) into .env as MONGODB_URI.\n"
        "  See 'Run it yourself' in README.md.\n")
DB_NAME = os.environ.get("MONGODB_DB", "ceiling_demo")
_gateway = MongoClient(_gateway_uri, serverSelectionTimeoutMS=15000, tz_aware=True)
# One login is enough to try it. With only MONGODB_URI, the read-only side reuses it, and the Security page says so.
_watcher_uri = _uri("MONGODB_URI_WATCHER") or _gateway_uri
_watcher = MongoClient(_watcher_uri, serverSelectionTimeoutMS=15000, tz_aware=True)

db = _gateway[DB_NAME]  # gateway: insert-only on audit_events
ro = _watcher[DB_NAME]  # watcher: read-only

_append_lock = threading.Lock()
GENESIS = chain.GENESIS


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def ensure_indexes():
    db.audit_events.create_index([("program_id", ASCENDING), ("seq", ASCENDING)], unique=True)
    db.proposals.create_index([("program_id", ASCENDING), ("created_at", DESCENDING)])
    db.alerts.create_index([("program_id", ASCENDING), ("created_at", DESCENDING)])
    db.alerts.create_index([("program_id", ASCENDING), ("finding_id", ASCENDING)])
    db.evidence_files.create_index([("program_id", ASCENDING), ("key", ASCENDING)])


_canonical = chain.canonical


def append_event(program_id: str, type_: str, actor: str, payload: dict) -> dict:
    """Append one entry to the hash-chained log. Only the gateway process calls this."""
    with _append_lock:
        last = db.audit_events.find_one({"program_id": program_id}, sort=[("seq", DESCENDING)])
        event = chain.new_event(last, type_, actor, payload, at=now_iso(), program_id=program_id)
        db.audit_events.insert_one(event)
        event.pop("_id", None)
        return event


def verify_chain(program_id: str) -> dict:
    """Recompute every hash using the read-only login. Returns the first broken entry, if any."""
    return chain.verify(ro.audit_events.find({"program_id": program_id}).sort("seq", ASCENDING))


def _state_id() -> str:
    # One run state per program: the demo keeps "current"; an import (CEILING_DATA_DIR) gets its own.
    from .dataset import SOURCE, TERMS
    return "current" if SOURCE == "demo" else f"current:{TERMS['tenant_id']}"


def get_state() -> dict:
    s = db.state.find_one({"_id": _state_id()})
    return s or {}


def set_state(**fields):
    db.state.update_one({"_id": _state_id()}, {"$set": fields}, upsert=True)
