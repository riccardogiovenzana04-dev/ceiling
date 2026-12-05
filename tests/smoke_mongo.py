"""Smoke test: MongoDB Atlas connection and the gateway user's permissions.

Run: .venv/bin/python tests/smoke_mongo.py
Uses MONGODB_URI (user `ceiling_gateway`) and optional MONGODB_DB from .env.

The gateway role can find/insert on `audit_events` but never update or delete, and no collection
allows delete. So this test leaves no junk behind: it upserts a single `state` doc (_id "smoke")
and proves that edits/deletes on the audit log are refused. Refused operations use a filter that
matches nothing, so even if the role were wrong, no real event would change.
"""
import hashlib, json, os, sys, time
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import OperationFailure

load_dotenv()
uri = os.environ.get("MONGODB_URI")
if not uri:
    sys.exit("FAIL: MONGODB_URI missing from .env")

client = MongoClient(uri, serverSelectionTimeoutMS=8000)
t = time.time()
client.admin.command("ping")
print(f"PASS ping ({(time.time()-t)*1000:.0f} ms)")
status = client.admin.command("connectionStatus")["authInfo"]
print(f"INFO logged in as {[u['user'] for u in status['authenticatedUsers']]}")

db = client[os.environ.get("MONGODB_DB", "ceiling_demo")]

# 1. Normal read/write on an app collection (idempotent upsert, no junk)
db.state.update_one({"_id": "smoke"}, {"$set": {"ok": True, "at": time.time()}}, upsert=True)
print(("PASS" if db.state.find_one({"_id": "smoke"})["ok"] else "FAIL") + " upsert + read on `state`")

# 2. Audit log is append-only for this user
NOMATCH = {"_id": "__never_exists__"}
for name, op in [
    ("update", lambda: db.audit_events.update_one(NOMATCH, {"$set": {"x": 1}})),
    ("replace", lambda: db.audit_events.replace_one(NOMATCH, {"x": 1})),
    ("delete", lambda: db.audit_events.delete_one(NOMATCH)),
]:
    try:
        op(); print(f"FAIL audit_events {name} was allowed (role is too broad)")
    except OperationFailure as e:
        print(f"PASS audit_events {name} refused ({e.code})")
print(f"INFO audit_events currently holds {db.audit_events.estimated_document_count()} events")

# 3. Hash-chain logic (pure, in memory): verifies, and detects a tampered event
def h(body): return "sha256:" + hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
events, prev = [], "genesis"
for i in range(3):
    body = {"seq": i, "prev_hash": prev, "payload": {"msg": f"event {i}"}}
    events.append({**body, "hash": h(body)}); prev = events[-1]["hash"]
def verify(evs):
    prev = "genesis"
    for e in evs:
        body = {k: v for k, v in e.items() if k != "hash"}
        if e["prev_hash"] != prev or e["hash"] != h(body): return e["seq"]
        prev = e["hash"]
    return None
print(("PASS" if verify(events) is None else "FAIL") + " hash chain verifies")
events[1]["payload"]["msg"] = "tampered"
print(("PASS" if verify(events) == 1 else "FAIL") + f" tampering detected at event {verify(events)}")

# 4. Transactions (proposal -> decision -> log happen together)
try:
    with client.start_session() as s:
        s.with_transaction(lambda sess: db.state.update_one({"_id": "smoke"}, {"$set": {"txn": True}}, session=sess))
    print("PASS multi-document transaction")
except Exception as e:
    print(f"FAIL transaction: {e}")

# 5. Change streams (live dashboard), opened and closed immediately
try:
    with db.audit_events.watch(max_await_time_ms=500) as stream:
        stream.try_next()
    print("PASS change stream on audit_events opens (per-collection; whole-db streams need find on the db)")
except Exception as e:
    print(f"FAIL change stream: {e}")
