# Lane A: MongoDB, gateway, audit log

**Give this file to your coding agent.** Read [CLAUDE.md](../../CLAUDE.md), [BUILD_PLAN.md](../../research/implementation/BUILD_PLAN.md) and [app/contracts.py](../../app/contracts.py) first.

## You own
`app/db.py`, `app/audit.py`, `app/gateway.py`, `app/positions.py`

## Build
1. **`db.py`:** `get_db()` reads `MONGODB_URI` and `MONGODB_DB` from `.env`. Indexes, including unique `(tenant_id, seq)` on `audit_events`. Seed `programs` from `ProgramTerms`. Use only the collections the `ceiling_gateway` role allows (BUILD_PLAN §5). The role has **no delete anywhere**, so make every write idempotent: upsert by ID.
2. **`audit.py`:**
   - `append_event(tenant_id, type, actor, payload) -> AuditEvent`: SHA-256 over canonical JSON (`sort_keys=True`) of every field except `hash`, with `prev_hash` taken from `audit_heads`.
   - `verify_chain(tenant_id) -> (ok, broken_at_seq)`.
   - `seal_month(tenant_id, month, file_hashes)`: month root = SHA-256 of the sorted file hashes. Append a `month.sealed` event, and return the root so lane B can write it to Archil at `anchors/YYYY-MM.txt`.
3. **`gateway.py`:** `decide(proposal, terms) -> Decision`.
   - Scores (S×R×I):
     - `send_reminder` (1,1,1)
     - `request_evidence` (1,1,1)
     - `escalate` (1,2,3) = 6, needs approval
     - `mark_resolved` (2,1,2) = 4
     - `update_payee` (3,3,3) = 27, **always blocked**
   - Bands: 1–4 auto, 6–9 needs approval, 12–27 blocked. Scores 5, 10 and 11 go to approval.
   - Rules can only make the band stricter (`docs/LOG.md`). The model never supplies scores or bank details.
   - Every decision gets `append_event("gateway.decision", ...)`.
4. **`positions.py`:** aggregation over `bank_transactions` and `premiums` producing, for each day, `trust_balance_cents` vs `owed_to_insurer_cents`. This drives the chart and the late-but-present vs late-and-gone check.

## Handoff to the others
- **Lane B** calls `append_event` and `seal_month`.
- **Lane C** calls `decide`, `verify_chain` and `positions`.

## Done when
`tests/smoke_mongo.py` passes, a tampered event makes `verify_chain` return its exact `seq`, and `update_payee` returns `blocked` with exposure 27.
