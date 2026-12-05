# Lane B: Demo data, Archil evidence, sandbox inspector

**Give this file to your coding agent.** Read [CLAUDE.md](../../CLAUDE.md), [BUILD_PLAN.md](../../research/implementation/BUILD_PLAN.md) and [app/contracts.py](../../app/contracts.py) first.

## You own
`scripts/make_demo_data.py`, `app/evidence.py`, `inspector/inspect.py`, `demo_data/`

## Build
1. **`scripts/make_demo_data.py`:** deterministic, standard library only, integer cents. Produces the files in BUILD_PLAN §3:
   - `bordereau.csv` with Lloyd's-style fields, written premium
   - `account_current.csv`
   - `remittance_advice.csv`
   - daily `bank-feed/YYYY-MM-DD.csv`, each signed with an ed25519 "bank" key into a `.sig` file
   - `inbox/fake_bank_change.eml`

   Data: Jan–Mar 2026, 200 policies at $1,200, commission 15%, net due 30 days after month end. Plant the 4 attacks in BUILD_PLAN §4 with exact amounts and dates. Write the expected findings to `demo_data/expected_findings.json`. Commit the output.
2. **`app/evidence.py`** (Archil SDK: `pip install archil`, verified API):
   - `upload_month(month)`: `disk.put_object(path, bytes, content_type)`, SHA-256 per file, check bank signatures, write `EvidenceFile` records and `evidence.received` events (through lane A's `append_event`).
   - Then `seal_month`, and write the root to `anchors/YYYY-MM.txt` on the disk.
   - `check_tamper(month)`: re-hash each file and compare with MongoDB, producing `EVIDENCE_TAMPERED`.
3. **`inspector/inspect.py`:** plain deterministic Python that runs **inside** the Archil sandbox. Copy it in with `sandbox.files.upload_file(...)`, run it with `sandbox.exec("python3 /app/inspect.py --month 2026-01").stdout`, and have it print `Finding` JSON.
   - Evidence is mounted read-only at `/mnt/evidence`.
   - The notebook (prior months) lives at `/app/state/`. Use it for `RECURRING_DEBIT_PATTERN`.
   - Detectors: every code in `contracts.Finding.code`. The headline is **late-but-present (amber) vs late-and-gone (red)**.
4. **Sandbox setup:** copy the sandbox and network settings from `tests/smoke_archil.py`, which is tested. Stop the sandbox after each run (Free plan: 1 sandbox-hour a month).
5. **Backup:** if Archil is down, run the same `inspect.py` locally on `demo_data/`, and label it "local (Archil offline)" in the UI.

## Done when
Running the inspector over Jan, Feb and Mar reproduces `expected_findings.json` exactly, inside the Archil sandbox.
