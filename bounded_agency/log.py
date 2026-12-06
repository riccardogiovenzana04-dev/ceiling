"""A hash-chained audit log: every entry carries the SHA-256 of the one before it.

Tamper-evident, not immutable. Anyone who can write the storage can still change it, but verify() then
shows exactly where. Make it stronger by keeping it outside the agent's reach: give the app a login that can
only ADD entries (Ceiling does this with a MongoDB custom role), and keep a copy of the latest hash somewhere
else.

Use the functions with any storage (new_event, verify), or one of the two small logs here:
  MemoryLog()           for tests
  JsonlLog("audit.jsonl")  one JSON line per entry, append-only file
"""
import hashlib
import json
import os
import threading
from datetime import datetime, timezone
from typing import Iterable, Optional

GENESIS = "GENESIS"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def canonical(event: dict) -> bytes:
    """The bytes that get hashed: every field except storage ids and the hash itself, keys sorted."""
    body = {k: v for k, v in event.items() if k not in ("_id", "hash")}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), default=str).encode()


def hash_event(event: dict) -> str:
    return hashlib.sha256(canonical(event)).hexdigest()


def new_event(last: Optional[dict], type_: str, actor: str, payload: dict, at: Optional[str] = None,
              **extra) -> dict:
    """The next entry after `last` (None for the first). `extra` fields (e.g. a run id) are hashed too."""
    event = {**extra, "seq": (last["seq"] + 1) if last else 1, "type": type_, "actor": actor,
             "at": at or now_iso(), "payload": payload, "prev_hash": last["hash"] if last else GENESIS}
    event["hash"] = hash_event(event)
    return event


def verify(events: Iterable[dict]) -> dict:
    """Recompute every hash, in seq order. {"ok": True, "checked": n}, or the first broken entry:
    {"ok": False, "checked": n, "broken_seq": seq, "type": type}."""
    prev, count = GENESIS, 0
    for e in events:
        count += 1
        if e.get("prev_hash") != prev or e.get("hash") != hash_event(e):
            return {"ok": False, "checked": count, "broken_seq": e.get("seq"), "type": e.get("type")}
        prev = e["hash"]
    return {"ok": True, "checked": count}


class MemoryLog:
    def __init__(self):
        self.events, self._lock = [], threading.Lock()

    def append(self, type_: str, actor: str, payload: dict, **extra) -> dict:
        with self._lock:
            e = new_event(self.events[-1] if self.events else None, type_, actor, payload, **extra)
            self.events.append(e)
            return dict(e)

    def __iter__(self):
        return iter(list(self.events))

    def verify(self) -> dict:
        return verify(self)


class JsonlLog:
    """One JSON object per line. Opened in append mode only; nothing here rewrites a line."""

    def __init__(self, path):
        self.path, self._lock = str(path), threading.Lock()
        self._last = None
        if os.path.exists(self.path):
            for e in self:
                self._last = e

    def append(self, type_: str, actor: str, payload: dict, **extra) -> dict:
        with self._lock:
            e = new_event(self._last, type_, actor, payload, **extra)
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(e, sort_keys=True, default=str) + "\n")
                f.flush()
                os.fsync(f.fileno())
            self._last = e
            return dict(e)

    def __iter__(self):
        if not os.path.exists(self.path):
            return iter([])
        with open(self.path, encoding="utf-8") as f:
            return iter([json.loads(line) for line in f if line.strip()])

    def verify(self) -> dict:
        return verify(self)
