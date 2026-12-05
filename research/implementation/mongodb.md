> **AI agent draft (Codex GPT-6-Luna, 2026-12-05).** Where this disagrees with [BUILD_PLAN.md](BUILD_PLAN.md), follow BUILD_PLAN.md.

# MongoDB Atlas implementation

**Build target:** Python + PyMongo, one Atlas database `ceiling`, one ordinary collection per record type, integer cents, UTC timestamps. This is the system of record for the demo; models only read evidence and write proposals through the app. Keep source files outside MongoDB or store only fixture metadata and hashes.

## Atlas setup and verified constraints

Use an Atlas **Free** cluster for the hackathon; it supports replica-set transactions and direct driver change streams, with a documented limit of five open change streams. Flex documents change-stream filtering limits and a ten-stream limit, but Atlas Trigger documentation inconsistently says Flex does not support change streams. For certainty, run the direct PyMongo smoke check below on the chosen tier; do not depend on Atlas Triggers. Watch one database stream for the UI and watcher. [Free limits](https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/), [Flex limits](https://www.mongodb.com/docs/atlas/reference/flex-limitations/), [Trigger/change-stream limits](https://www.mongodb.com/docs/atlas/atlas-ui/triggers/limitations/), [change streams](https://www.mongodb.com/docs/manual/changestreams/).

Transactions work on replica sets and sharded clusters; Atlas Free is a replica set. Keep the transaction small. PyMongo `with_transaction()` may invoke its callback more than once, so do no network/model call inside it. [MongoDB transactions](https://www.mongodb.com/docs/manual/core/transactions/), [PyMongo transactions](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/crud/transactions/).

Atlas supports project-level custom database roles using collection-scoped actions such as `INSERT`, `FIND`, `UPDATE`, `REMOVE`; create them in **Database & Network Access → Custom Roles**, then assign to database users. Create two users: `ceiling_gateway` (read/write app collections; **only INSERT** on `audit_log`, UPDATE on `audit_heads`) and `ceiling_reader` (FIND only). Do not give gateway a built-in `readWrite` role on the database because it would grant audit updates/deletes too. Role deployment can take up to 30 seconds on Free/Flex. [Atlas custom roles](https://www.mongodb.com/docs/atlas/security-add-mongodb-roles/), [actions](https://www.mongodb.com/docs/atlas/reference/custom-role-actions/).

In Atlas UI, add the role `ceiling_gateway`: grant `FIND`, `INSERT`, `UPDATE`, `REMOVE` on the ordinary app collections individually; grant `FIND`,`INSERT` on `audit_log`; grant `FIND`,`INSERT`,`UPDATE` on `audit_heads`. `ceiling_reader` gets `FIND` on all collections. Grant no role that overrides these restrictions. Only an Atlas project/database administrator can still change roles/data; the log is tamper-evident against the app/agent credentials, not cryptographically immutable against an administrator.

```sh
pip install pymongo
export MONGODB_URI='mongodb+srv://...'
```

## Collections and record shapes

All records include `_id` (UUID string), `program_id`, and `created_at` UTC unless noted. Amounts are integer cents. Never use floats for money.

| Collection | Document fields |
|---|---|
| `programs` | `{_id, insurer, mga, currency:"USD", remit_days:15, commission_rate_bps:1000, insurer_payee:{name, routing_last4, account_last4}, status:"active"}`. Payee changes are a human-controlled, versioned update. |
| `policies` | `{_id, program_id, policy_no, effective_at, expires_at, insured, premium_cents, commission_rate_bps, status}` |
| `premiums` | `{_id, program_id, policy_id, source_ref, collected_at, amount_cents, due_at, remitted_cents:0, status:"open"}`. One document per collected premium; `due_at` is explicit (contract schedule overrides program default). |
| `bank_transactions` | `{_id, program_id, bank_ref, posted_at, direction:"credit"|"debit", amount_cents, account:"trust", counterparty, payee_fingerprint, memo, matched_premium_id, source_file_hash}` |
| `ledger` | `{_id, program_id, posted_at, kind:"trust_in"|"trust_out"|"insurer_owed_inc"|"insurer_remitted"|"commission_taken"|"commission_earned", amount_cents, premium_id, bank_txn_id, source_ref}`. Positive amount; direction is represented by kind. This normalized ledger drives rollups. |
| `proposals` | `{_id, program_id, type:"remit"|"chase"|"escalate"|"freeze", payload:{amount_cents,payee_fingerprint,premium_ids}, evidence_ids:[], status:"pending"|"approved"|"blocked", created_at}` |
| `decisions` | `{_id, program_id, proposal_id, outcome:"auto"|"human"|"blocked", score:{sensitivity,reach,irreversibility,total}, reason, decided_by, decided_at}` |
| `audit_log` | `{_id, seq, program_id, at, event, actor, proposal_id, decision_id, evidence_ids:[], prev_hash, hash}`. Append-only from application credentials. |
| `audit_heads` | Single doc `{_id:"global", seq:0, hash:"GENESIS"}`. Gateway atomically advances this inside each proposal/decision transaction. |
| `alerts` | `{_id, program_id, type, severity, evidence_ids:[], summary, created_at, status:"open"}`. Watcher inserts; UI acknowledges with status update. |

For minimal demo, seed `programs`, `policies`, `premiums`, `bank_transactions`, and corresponding `ledger` rows; do not attempt file ingestion. Represent suspicious payee changes as a `proposal` and have fixed code reject any fingerprint not equal to the program's approved payee.

## Indexes and validation

Run once at startup (production deployments should run migrations). `unique` keys make seed/import retryable and prevent duplicate financial evidence.

```python
from pymongo import ASCENDING, DESCENDING

def create_indexes(db):
    db.programs.create_index([("_id", ASCENDING)], unique=True)
    db.policies.create_index([("program_id", 1), ("policy_no", 1)], unique=True)
    db.premiums.create_index([("program_id", 1), ("source_ref", 1)], unique=True)
    db.premiums.create_index([("program_id", 1), ("due_at", 1), ("status", 1)])
    db.bank_transactions.create_index([("program_id", 1), ("bank_ref", 1)], unique=True)
    db.bank_transactions.create_index([("program_id", 1), ("posted_at", 1)])
    db.ledger.create_index([("program_id", 1), ("posted_at", 1), ("kind", 1)])
    db.ledger.create_index([("program_id", 1), ("premium_id", 1)])
    db.proposals.create_index([("program_id", 1), ("status", 1), ("created_at", -1)])
    db.decisions.create_index([("proposal_id", 1)], unique=True)
    db.audit_log.create_index([("seq", 1)], unique=True)
    db.audit_log.create_index([("program_id", 1), ("at", -1)])
    db.alerts.create_index([("program_id", 1), ("status", 1), ("created_at", -1)])
```

Add MongoDB JSON Schema validators (optional for the 90-minute build); at minimum validate required fields and enums in Pydantic/API models. A unique `audit_log.seq` index is mandatory.

## Hash-chained event append and verify

Canonical JSON makes the digest stable. The head document is a serialization point: concurrent writers contend/retry rather than creating two successors. Hash the complete event body excluding `hash`; verification checks sequence, previous digest, and recomputed digest. Store UTC ISO timestamps as normalized strings for digest stability.

```python
import hashlib, json
from datetime import datetime, timezone
from uuid import uuid4

def digest(doc):
    raw = json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()

def append_audit(db, event, session):
    head = db.audit_heads.find_one({"_id": "global"}, session=session)
    if not head:
        head = {"_id": "global", "seq": 0, "hash": "GENESIS"}
        db.audit_heads.insert_one(head, session=session)
    body = {"_id": str(uuid4()), "seq": head["seq"] + 1,
            "program_id": event["program_id"],
            "at": datetime.now(timezone.utc).isoformat(),
            "event": event["event"], "actor": event["actor"],
            "proposal_id": event.get("proposal_id"),
            "decision_id": event.get("decision_id"),
            "evidence_ids": event.get("evidence_ids", []),
            "prev_hash": head["hash"]}
    entry = {**body, "hash": digest(body)}
    db.audit_log.insert_one(entry, session=session)
    result = db.audit_heads.update_one(
        {"_id": "global", "seq": head["seq"], "hash": head["hash"]},
        {"$set": {"seq": entry["seq"], "hash": entry["hash"]}}, session=session)
    if result.modified_count != 1:
        raise RuntimeError("audit head raced; retry transaction")
    return entry

def verify_chain(db):
    prev, expected = "GENESIS", 1
    for row in db.audit_log.find({}, {"_id": 0}).sort("seq", 1):
        claimed = row.pop("hash")
        if row["seq"] != expected or row["prev_hash"] != prev or digest(row) != claimed:
            return False, expected
        prev, expected = claimed, expected + 1
    head = db.audit_heads.find_one({"_id": "global"}) or {"seq": 0, "hash": "GENESIS"}
    return (head["seq"] == expected - 1 and head["hash"] == prev,
            expected - 1 if head["seq"] == expected - 1 else "head mismatch")
```

Use `with_transaction()` so a crash cannot persist a decision without its corresponding audit event. Only persist the final deterministic decision; human approval is a separate decision event. `with_transaction` may rerun callback: do not send emails/payments or call models inside it.

```python
def record_decision(db, proposal_id, decision):
    def txn(s):
        p = db.proposals.find_one({"_id": proposal_id}, session=s)
        if not p or p["status"] != "pending":
            raise ValueError("proposal missing or already decided")
        db.proposals.update_one({"_id": proposal_id, "status": "pending"},
                                {"$set": {"status": decision["outcome"]}}, session=s)
        did = str(uuid4())
        db.decisions.insert_one({"_id": did, "program_id": p["program_id"],
                                 "proposal_id": proposal_id, **decision,
                                 "decided_at": datetime.now(timezone.utc)}, session=s)
        append_audit(db, {"program_id": p["program_id"], "event": "decision",
                          "actor": decision["decided_by"], "proposal_id": proposal_id,
                          "decision_id": did, "evidence_ids": p["evidence_ids"]}, s)
    with db.client.start_session() as s:
        s.with_transaction(txn)
```

The gateway's `audit_log` permissions are insert/find only. An insert-only custom role prevents normal app credentials from updating/deleting entries; admins can still override access, so describe the chain as tamper-evident, not impossible to alter.

## Reconciliation pipelines

All events below are signed by kind logic: `trust_in` adds trust cash; `trust_out` subtracts; `insurer_owed_inc` adds liability; `insurer_remitted` subtracts it. The daily end-of-day view uses cumulative sums and joins the two measures. Replace `PROGRAM` and date literals in API code.

```python
from datetime import datetime, timezone
from pymongo import ASCENDING

def daily_trust_vs_owed(db, program_id, start, end):
    return list(db.ledger.aggregate([
      {"$match": {"program_id": program_id, "posted_at": {"$lt": end}}},
      {"$project": {"day": {"$dateTrunc": {"date": "$posted_at", "unit": "day"}},
                    "trust_delta": {"$switch": {"branches": [
                      {"case": {"$eq": ["$kind", "trust_in"]}, "then": "$amount_cents"},
                      {"case": {"$eq": ["$kind", "trust_out"]}, "then": {"$subtract": [0, "$amount_cents"]}}], "default": 0}},
                    "owed_delta": {"$switch": {"branches": [
                      {"case": {"$eq": ["$kind", "insurer_owed_inc"]}, "then": "$amount_cents"},
                      {"case": {"$eq": ["$kind", "insurer_remitted"]}, "then": {"$subtract": [0, "$amount_cents"]}}], "default": 0}}}},
      {"$group": {"_id": "$day", "trust_delta": {"$sum": "$trust_delta"},
                  "owed_delta": {"$sum": "$owed_delta"}}},
      {"$sort": {"_id": ASCENDING}},
      {"$setWindowFields": {"sortBy": {"_id": 1}, "output": {
          "trust_cents": {"$sum": "$trust_delta", "window": {"documents": ["unbounded", "current"]}},
          "owed_cents": {"$sum": "$owed_delta", "window": {"documents": ["unbounded", "current"]}}}}},
      {"$match": {"_id": {"$gte": start}}},
      {"$set": {"shortfall_cents": {"$max": [0, {"$subtract": ["$owed_cents", "$trust_cents"]}]}}}
    ]))
```

Seed one opening balance/liability row before the demo date; otherwise cumulative balances start at zero. The shortfall is `max(owed - trust, 0)`.

```python
def overdue_premiums(db, program_id, now):
    return list(db.premiums.aggregate([
      {"$match": {"program_id": program_id, "due_at": {"$lt": now}}},
      {"$set": {"outstanding_cents": {"$subtract": ["$amount_cents", {"$ifNull": ["$remitted_cents", 0]}]}}},
      {"$match": {"outstanding_cents": {"$gt": 0}}},
      {"$sort": {"due_at": 1}}
    ]))

def commission_variance(db, program_id):
    return list(db.ledger.aggregate([
      {"$match": {"program_id": program_id, "kind": {"$in": ["commission_taken", "commission_earned"]}}},
      {"$group": {"_id": "$program_id",
         "taken_cents": {"$sum": {"$cond": [{"$eq": ["$kind", "commission_taken"]}, "$amount_cents", 0]}},
         "earned_cents": {"$sum": {"$cond": [{"$eq": ["$kind", "commission_earned"]}, "$amount_cents", 0]}}}},
      {"$set": {"overdrawn_cents": {"$max": [0, {"$subtract": ["$taken_cents", "$earned_cents"]}]}}}
    ]))
```

If the demo uses a single program and tiny fixtures, compute daily balances from ledger this way rather than maintaining a second mutable summary. Emit an `alerts` record when shortfall or commission overdrawn is positive.

## Live watcher and UI

Use one app-side database stream on a dedicated thread/task; each event can update the UI and enqueue a watcher scan. Watch `audit_log`, `ledger`, `bank_transactions`, and `proposals`; persist `resume_token` in a small `watch_state` collection after processing if reliable restart matters. For the demo, reconnect from the last in-memory token and do a full alert recompute on resume failure. Change streams are resumable, but their resume token is only useful while corresponding oplog history remains. Avoid opening a stream per browser client: server owns one stream and broadcasts over WebSocket/SSE.

```python
def watch_changes(db, on_event):
    pipeline = [{"$match": {"operationType": {"$in": ["insert", "update", "replace"]}}}]
    with db.watch(pipeline, max_await_time_ms=1000) as stream:
        for change in stream:
            on_event(change["ns"]["coll"], change.get("fullDocument"), change["_id"])
```

Direct change streams need a replica set or sharded deployment and the reader's `FIND` + `CHANGE_STREAM` permission. Free and Flex have small stream limits; use one stream. Atlas Triggers are unnecessary for this local demo. If the selected Atlas tier rejects `watch()`, keep the same callback and poll `audit_log` by increasing `seq` every second.

## Cut list

1. If Atlas setup consumes time, run with one gateway DB user, but retain audit hash chain + verifier and explain custom role as the deployment hardening step.
2. If transactions error on the chosen cluster, use one aggregate `decision_event` document embedding proposal outcome and audit body (single-document writes are atomic); don't silently split decision and audit writes.
3. Skip Vector Search. Fraud examples are deterministic: unapproved payee fingerprint, unexplained trust debit, and repeated small `commission_taken` deltas. Embedding/search setup adds no value for these structured attacks within the demo.
4. If live streams do not work, poll; do not build Atlas Triggers or a vector index.

### Rejected options

- Atlas Vector Search for this demo: structured signals have exact deterministic checks; semantic retrieval adds setup and latency.
- Time-series collections: ledger needs joins/transactional writes and should be observable with change streams.
- Atlas Triggers: local Python watcher is simpler; Flex trigger support is restricted/ambiguous.
