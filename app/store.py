"""MongoDB Atlas access and the hash-chained audit log.

The gateway connection (MONGODB_URI) can INSERT and FIND on audit_events, never UPDATE or REMOVE
(enforced by an Atlas custom role). The watcher connection (MONGODB_URI_WATCHER) is read-only.
Nothing is ever deleted: a "reset" starts a fresh program id, and old runs stay in the log.
The log is tamper-evident (hash chain), not immutable: an Atlas admin can still edit data.
"""
import hashlib
import json
import os
import threading
from datetime import datetime, timezone

from dotenv import load_dotenv
from pymongo import ASCENDING, DESCENDING, MongoClient

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

DB_NAME = os.environ.get("MONGODB_DB", "ceiling_demo")
_gateway = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=15000, tz_aware=True)
_watcher_uri = os.environ.get("MONGODB_URI_WATCHER") or os.environ["MONGODB_URI"]
_watcher = MongoClient(_watcher_uri, serverSelectionTimeoutMS=15000, tz_aware=True)

db = _gateway[DB_NAME]  # gateway: insert-only on audit_events
ro = _watcher[DB_NAME]  # watcher: read-only

_append_lock = threading.Lock()
GENESIS = "GENESIS"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def ensure_indexes():
    db.audit_events.create_index([("program_id", ASCENDING), ("seq", ASCENDING)], unique=True)
    db.proposals.create_index([("program_id", ASCENDING), ("created_at", DESCENDING)])
    db.alerts.create_index([("program_id", ASCENDING), ("created_at", DESCENDING)])
    db.alerts.create_index([("program_id", ASCENDING), ("finding_id", ASCENDING)])
    db.evidence_files.create_index([("program_id", ASCENDING), ("key", ASCENDING)])


def _canonical(event: dict) -> bytes:
    body = {k: v for k, v in event.items() if k not in ("_id", "hash")}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), default=str).encode()


def append_event(program_id: str, type_: str, actor: str, payload: dict) -> dict:
    """Append one entry to the hash-chained log. Only the gateway process calls this."""
    with _append_lock:
        last = db.audit_events.find_one({"program_id": program_id}, sort=[("seq", DESCENDING)])
        event = {
            "program_id": program_id,
            "seq": (last["seq"] + 1) if last else 1,
            "type": type_,
            "actor": actor,
            "at": now_iso(),
            "payload": payload,
            "prev_hash": last["hash"] if last else GENESIS,
        }
        event["hash"] = hashlib.sha256(_canonical(event)).hexdigest()
        db.audit_events.insert_one(event)
        event.pop("_id", None)
        return event


def verify_chain(program_id: str) -> dict:
    """Recompute every hash using the read-only login. Returns the first broken entry, if any."""
    prev = GENESIS
    count = 0
    for e in ro.audit_events.find({"program_id": program_id}).sort("seq", ASCENDING):
        count += 1
        expected = hashlib.sha256(_canonical(e)).hexdigest()
        if e.get("prev_hash") != prev or e.get("hash") != expected:
            return {"ok": False, "checked": count, "broken_seq": e["seq"], "type": e.get("type")}
        prev = e["hash"]
    return {"ok": True, "checked": count}


def get_state() -> dict:
    s = db.state.find_one({"_id": "current"})
    return s or {}


def set_state(**fields):
    db.state.update_one({"_id": "current"}, {"$set": fields}, upsert=True)
