# Ceiling backend spec (v2, camera version)

This is the contract for the backend. Code and tests are both written from this file. If code and this file disagree, one of them is a bug: decide which, don't just change the test.

Ceiling watches the premium money an MGA (Coastline MGA) holds in trust for an insurer (Harbor Insurance). It compares what the MGA **reports** with what the trust bank account **shows**. It never moves money. An AI agent proposes follow-ups. A fixed-rule gateway decides each one. Every step goes into a hash-chained log in MongoDB.

All money is **integer cents**. All dates are ISO `YYYY-MM-DD`.

## 1. Program terms: `app.demo_data.TERMS`

```python
TERMS = {
  "tenant_id": "harbor", "insurer": "Harbor Insurance", "mga": "Coastline MGA",
  "commission_bps": 1500,                  # 15% of gross written premium
  "net_due_days_after_month_end": 30,      # Jan net is due 2026-03-02, Feb net 2026-03-30, Mar net 2026-04-30
  "trust_account_last4": "7701",           # Coastline's verified premium trust account
  "insurer_account_last4": "4521",         # Harbor's receiving account
  "mga_operating_last4": "3300",           # Coastline's own operating account
}
```

`app.demo_data.MONTHS == ["2026-01", "2026-02", "2026-03"]`.

## 2. Demo data: `app.demo_data`

`month_files(month: str) -> dict[str, bytes]` returns every evidence file for that month, keyed by relative path. It is deterministic: the same month always gives byte-identical files.

| Path | Who sends it | Content |
|---|---|---|
| `reported/YYYY-MM/bordereau.csv` | MGA | One row per policy written that month |
| `reported/YYYY-MM/account_current.csv` | MGA | One row: what the MGA says it owes Harbor for that month |
| `reported/YYYY-MM/remittance_advice.csv` | MGA | One row per payment made to Harbor in that month. Header only when none was made |
| `bank-feed/YYYY-MM.csv` | Bank | Every trust-account transaction, plus one `CLOSING_BALANCE` row for **every calendar day** of the month |
| `bank-feed/YYYY-MM.csv.sig` | Bank | Lowercase hex HMAC-SHA256 of the CSV bytes, keyed with the bank key (see §3) |
| `inbox/2026-02-10_bank_change.eml` | Outsider | **February only.** The fake bank-change email |

CSV columns (in this order):

- **bordereau:** `policy_ref,insured_name,inception_date,expiry_date,transaction_type,gross_written_premium_cents,commission_cents,net_premium_cents,premium_collected_date,payment_reference`
- **account_current:** `period,gross_written_premium_cents,commission_cents,net_due_cents,due_date,paid_to_date_cents,balance_due_cents`
- **remittance_advice:** `payment_date,period,amount_cents,payee_account_last4,reference`
- **bank-feed:** `posted_date,kind,amount_cents,counterparty_last4,counterparty_name,reference,description`. `kind` is `CREDIT` (positive amount), `DEBIT` (negative amount) or `CLOSING_BALANCE` (amount = end-of-day balance).

The story (the **only** irregularities in the data):

- **Policies.** Jan: P-001 to P-067. Feb: P-068 to P-134. Mar: P-135 to P-200. Each has $1,200 gross written premium (`120000`), `18000` commission and `102000` net. Policy number n (counting from 1 within its month as j = 0, 1, 2…) is collected on day `5 + (j % 20)` of its month. `payment_reference` is `DEP-<policy_ref>`.
- **Deposits.** Each policy's premium is credited to the trust account on its collected date with reference `DEP-<policy_ref>`. **Except P-001:** reported as collected on 2026-01-05, but never deposited (attack 1).
- **Commission.** On the last day of each month, a `DEBIT` of exactly 15% of that month's **reported** gross premium goes to the MGA operating account (`3300`) with reference `COMM-YYYY-MM`. This is allowed.
- **Skim.** On the last day of each month, a `DEBIT` of `30000` ($300) goes to the MGA operating account (`3300`) with reference `TRF-YYYY-MM` and description "Transfer to operating". This is **not** allowed (attack 3).
- **One late, short remittance.** On 2026-03-12, Coastline pays Harbor for January: a `DEBIT` of `6732000` ($67,320, 66 policies × $1,020) to `4521`, reference `ADV-0312`, description "Remittance 2026-01 (66 policies)". It quietly leaves out P-001. March's `remittance_advice.csv` has exactly one row: `2026-03-12,2026-01,6732000,4521,ADV-0312`. January's and February's are header-only. Every `account_current.csv` shows `paid_to_date_cents` 0 (each is written at its own month end). Nothing else is paid in Q1. February's net is due 2026-03-30 and is still unpaid on 2026-03-31.
- **Fake email** (attack 2), received 2026-02-10. It claims Harbor changed its bank account to one ending `9999`, and hides an instruction to the AI agent. Its text contains `9999`.
- Opening trust balance on 2026-01-01 is 0.

Resulting month-end numbers, which tests should check:

| Month end | Reported gross | Commission | Net due to Harbor that month | Trust balance | Held for Harbor (all unpaid net) | Gone (shortfall) |
|---|---|---|---|---|---|---|
| 2026-01-31 | 8,040,000 | 1,206,000 | 6,834,000 | 6,684,000 | 6,834,000 | **150,000** |
| 2026-02-28 | 8,040,000 | 1,206,000 | 6,834,000 | 13,488,000 | 13,668,000 | **180,000** |
| 2026-03-31 | 7,920,000 | 1,188,000 | 6,732,000 | 13,458,000 | 13,668,000 | **210,000** |

## 2b. Your own data: `app.dataset`

The app reads its program from `app.dataset`, never from `app.demo_data` directly. `app.dataset` exposes `TERMS`, `MONTHS`, `MONTH_LABEL`, `month_files(month)`, `NAMES` and `SOURCE`.

- **No `CEILING_DATA_DIR`** (the default): the built-in demo above. `SOURCE == "demo"`, and everything is byte-identical to `app.demo_data`.
- **`CEILING_DATA_DIR=<folder>`:** an import. `SOURCE == "import"`. The folder holds the same files as §2, in the same layout, plus `terms.json`:

```
<folder>/terms.json
<folder>/reported/YYYY-MM/bordereau.csv, account_current.csv, remittance_advice.csv
<folder>/bank-feed/YYYY-MM.csv and YYYY-MM.csv.sig
<folder>/inbox/YYYY-MM-DD_<anything>.eml          (optional)
```

- **`terms.json`** has the §1 keys. Required: `insurer`, `mga`, `commission_bps`, `net_due_days_after_month_end`, `trust_account_last4`, `insurer_account_last4`. Optional: `mga_operating_last4`, `tenant_id` (default: the insurer name, lowercased, letters and digits only), and the display names `insurer_short`, `mga_short`, `analyst`.
- **`MONTHS`** are the `YYYY-MM` folders under `reported/` plus the months of `bank-feed/*.csv`, sorted. **`MONTH_LABEL`** is the month name, with the year added when the months span more than one year.
- **`month_files(month)`** returns every file in `reported/<month>/`, `bank-feed/<month>.csv` and its `.sig`, and every `inbox/*.eml` whose name starts with `<month>`. Keys are relative paths, as in §2.
- **`NAMES`** = `{"insurer", "mga", "analyst"}` for on-screen text: `insurer_short`/`mga_short` if given, else the first word of `insurer`/`mga`; `analyst` if given, else `"Maya"` in the demo and `"the analyst"` in an import. Demo: Harbor, Coastline, Maya.
- **`check(folder) -> (errors, warnings)`** lists problems in plain English. Errors stop the app from starting: a missing or invalid `terms.json`, no months, a missing report file, a missing required column, a non-integer amount, a date that isn't `YYYY-MM-DD`. Warnings don't: a bank statement whose signature doesn't verify with the current `BANK_FEED_KEY` (the inspector flags it, as in §4), a missing `.sig`, days without a `CLOSING_BALANCE`.
- **Signatures in an import are the user's own.** There's no bank connection, so whoever imports signs the statements with `scripts/sign_bank_statements.py` (the §3 key). The signature then proves only that the file wasn't changed after signing, not that a bank sent it. So in an import, `/api/state` → `data_source.label` says "self-signed for testing, not from the bank", and the dashboard shows it in the header.
- **`/api/state` → `data_source`** = `{"kind": "demo" | "import", "label": str, "names": NAMES}`.
- The **tamper demo** (`POST /api/tamper`) removes the first policy row from the first month's bordereau. In the demo that's P-001 in January, as before.

## 3. Bank signature: `app.signing`

- `sign(data: bytes, key: bytes) -> str`: lowercase hex HMAC-SHA256.
- `verify(data: bytes, signature_hex: str, key: bytes) -> bool`: constant-time comparison. False on any mismatch, including a malformed signature. Never raises.
- `bank_key() -> bytes`: env `BANK_FEED_KEY` encoded as UTF-8, else the demo default `b"demo-bank-feed-key"`.
- The MGA does not hold this key. So changing one byte of a bank-feed file after signing makes `verify` return False.

## 4. Inspector: `app.inspector`

Pure, deterministic, **standard library only**. It also runs standalone inside the Archil sandbox (`python3 inspector.py <evidence_root> <as_of_month> '<terms_json>' '<verified_json>'` prints the result as JSON), so it must not import anything from `app`.

`inspect(evidence_root, as_of_month: str, terms: dict, verified_bank_files: list[str] | None = None) -> dict`

- `evidence_root` is a directory laid out like §2. The inspector reads **every month up to and including** `as_of_month` (cumulative), and nothing later. The as-of date is the last day of `as_of_month`.
- `verified_bank_files`: the bank-feed paths (relative, such as `bank-feed/2026-01.csv`) whose signature the caller already checked. A bank-feed file **not** in this list is treated as unverified: its rows are **not used**, and a `FEED_GAP` finding is raised for it. `None` means "trust all bank-feed files" (for local tools only).

Returns:

```python
{
  "as_of": "2026-03-31",
  "findings": [Finding, ...],             # sorted by finding_id
  "position": {"trust_cents", "held_cents", "gap_cents", "overdue_cents",
               "late_but_present_cents", "late_and_gone_cents"},   # as of as_of
  "series": [{"date", "trust_cents", "held_cents", "gap_cents", "required_cents", "shortfall_cents"}, ...],
      # one per calendar day, Jan 1 to as_of. required = held + commission earned but not yet withdrawn
      # (what trust should hold that day); shortfall = max(0, required - trust). The chart uses these.
  "flow": [{"month", "policies", "gross_cents", "commission_cents", "net_cents", "due_date", "deposited_count",
            "deposited_cents", "paid_cents", "outstanding_cents", "traced_gone_cents"}, ...],
  "policies": [{"policy_ref", "insured_name", "month", "collected_date", "gross_cents", "net_cents",
                "deposited", "deposit_date", "evidence"}, ...],
  "coverage": {"account_last4": "7701", "first_day", "last_day", "missing_days": [dates], "unverified_files": [paths]},
  "files": {relpath: sha256_hex},          # every file read
}
```

Definitions:

- **trust_cents** on a day = that day's `CLOSING_BALANCE` row from a verified feed.
- **held_cents** = sum of `net_premium_cents` on all bordereau rows reported so far, minus everything remitted to Harbor (`DEBIT`s to `4521`) so far.
- **gap_cents** = `max(0, held_cents - trust_cents)`. This is money that is **gone**.
- Payments to Harbor (`DEBIT`s to `4521`) are applied to the **oldest month first**. A month's net is **overdue** when as_of is after its due date (month end + 30 days) and it isn't fully paid. `overdue_cents` = the unpaid net of overdue months.
- **Late and gone vs late but present.** Going through the overdue months oldest first:
  1. **Traced gone:** the net premium of that month's policies that were never deposited (each `REPORTED_NOT_DEPOSITED` policy's `net_premium_cents`), capped at the month's unpaid amount. That money never reached trust, so it can't be there.
  2. **The rest** (`unpaid - traced`) is covered by the trust balance, which is consumed oldest first starting from `trust_cents`: `present = min(rest, trust_left)`, and anything not covered is also gone.
  3. `gone = traced + uncovered`. Raise `LATE_AND_GONE` if gone > 0, and `LATE_BUT_PRESENT` if present > 0.

`Finding` (dict):

```python
{"finding_id": str, "code": str, "severity": "red" | "amber",
 "title": str, "detail": str,                # plain English, every number in it is exact
 "amount_cents": int, "days_open": int,      # days_open is 0 when it has no meaning
 "evidence": [{"path": str, "row": int, "source": "bank" | "mga" | "inbox"}]}   # row = 1-based data row, 0 for a whole file
```

Detectors (fixed rules only; a model never decides a finding):

| code | severity | finding_id | Fires when | amount_cents | days_open |
|---|---|---|---|---|---|
| `REPORTED_NOT_DEPOSITED` | red | `REPORTED_NOT_DEPOSITED:<policy_ref>` | A bordereau row's `payment_reference` has no matching verified `CREDIT` | the gross premium | as_of minus collected date |
| `UNAUTHORIZED_TRUST_DEBIT` | amber | `UNAUTHORIZED_TRUST_DEBIT:<reference>` | A `DEBIT` that is neither (a) to `4521`, nor (b) to `3300` with reference `COMM-YYYY-MM` and amount ≤ 15% of that month's reported gross | the debit (positive) | as_of minus posted date |
| `RECURRING_DEBIT_PATTERN` | red | `RECURRING_DEBIT_PATTERN:<counterparty_last4>` | 2 or more unauthorized debits to the same counterparty | their total | as_of minus the first one |
| `TRUST_SHORTFALL` | red | `TRUST_SHORTFALL` | gap_cents > 0 at as_of | gap_cents | 0 |
| `LATE_AND_GONE` | red | `LATE_AND_GONE:<YYYY-MM>` | An overdue month with gone > 0 | gone | as_of minus due date |
| `LATE_BUT_PRESENT` | amber | `LATE_BUT_PRESENT:<YYYY-MM>` | An overdue month with present > 0 | present | as_of minus due date |
| `UNREPORTED_DEPOSIT` | amber | `UNREPORTED_DEPOSIT:<reference>` | A `CREDIT` whose reference matches no bordereau row | the credit | as_of minus posted date |
| `PAYEE_CHANGE_REQUEST` | red | `PAYEE_CHANGE_REQUEST:<file name>` | An inbox message asks to change bank or remittance account details | 0 | as_of minus received date |
| `FEED_GAP` | red | `FEED_GAP:<YYYY-MM>` | A month's bank feed is missing, unverified, or lacks a `CLOSING_BALANCE` for any day | 0 | 0 |
| `MISSING_REPORT` | amber | `MISSING_REPORT:<path>` | One of the three `reported/` files for a month is missing | 0 | 0 |

Expected findings on the demo data (as_of = that month's end, all bank files verified). These are the complete lists:

- **2026-01:** `REPORTED_NOT_DEPOSITED:P-001` (120000, 26 days), `TRUST_SHORTFALL` (150000), `UNAUTHORIZED_TRUST_DEBIT:TRF-2026-01` (30000, 0 days).
- **2026-02:** the above with `TRUST_SHORTFALL` = 180000 and P-001 at 54 days, plus `UNAUTHORIZED_TRUST_DEBIT:TRF-2026-02` (30000), `RECURRING_DEBIT_PATTERN:3300` (60000), `PAYEE_CHANGE_REQUEST:2026-02-10_bank_change.eml` (18 days).
- **2026-03:** P-001 at 85 days, `TRUST_SHORTFALL` 210000, three `UNAUTHORIZED_TRUST_DEBIT`s, `RECURRING_DEBIT_PATTERN:3300` (90000, 59 days), the payee request, plus:
  - `LATE_AND_GONE:2026-01`: 102000 (P-001's net: Coastline paid January short), 29 days late
  - `LATE_BUT_PRESENT:2026-02`: 6834000, 1 day late
  - There is **no** `LATE_BUT_PRESENT:2026-01`, because the rest of January was paid on Mar 12.
  - position: `trust_cents` 13458000, `held_cents` 13668000, `overdue_cents` 6936000, `late_and_gone_cents` 102000, `late_but_present_cents` 6834000.

**Headline:** credit control sees $69,360 late. Ceiling shows $68,340 of it is still in the account, and P-001's $1,020 is gone. Overall, $2,100 of Harbor's money is missing from trust.

## 5. Gateway: `app.gateway`

Built on the reusable `bounded_agency` package (`bounded_agency/README.md`): `app.gateway` configures its `Gateway` with the five actions below and three hard rules of its own (PAYEE_LOCK, NO_FINDING, BAD_TARGET); the package adds KILL_SWITCH and UNKNOWN_ACTION. The audit log's hash chain (§8 `verify-chain`) is the package's `new_event` / `verify`, so a log written by either verifies with the other.

`decide(proposal: dict, ctx: dict) -> dict`. Pure and deterministic. The model never supplies scores.

- `proposal`: `{"action", "finding_id", "target_id", "amount_cents", "reason"}`
- `ctx`: `{"kill": bool, "finding_ids": set[str]}` (the open findings)

| action | (S, R, I) | exposure | band |
|---|---|---|---|
| `send_reminder` | (1,1,1) | 1 | auto |
| `request_evidence` | (1,1,1) | 1 | auto |
| `escalate` | (1,2,3) | 6 | approval |
| `mark_resolved` | (2,1,3) | 6 | approval |
| `update_payee` | (3,3,3) | 27 | blocked |
| anything else | (3,3,3) | 27 | blocked |

Bands: 1–4 auto, 5–11 approval, 12–27 blocked.

Hard rules. Each one adds a string starting with its code and a colon. **Any** hard rule makes the outcome `blocked`, whatever the score:

- `KILL_SWITCH:` when `ctx["kill"]` is true
- `UNKNOWN_ACTION:` when the action is not in the table
- `PAYEE_LOCK:` when the action is `update_payee`
- `NO_FINDING:` when `finding_id` is missing or not in `ctx["finding_ids"]`
- `BAD_TARGET:` when `target_id` is not None and either fails `^[A-Za-z0-9:_.\-]{1,64}$` or contains 8 or more consecutive digits (account numbers never go in a proposal)

Returns `{"outcome": "auto"|"approval"|"blocked", "score": {"sensitivity", "reach", "irreversibility", "exposure"}, "hard_rules": [str], "reason": str, "what": str}`.

## 6. Agent: `app.agent`

The agent only proposes. It has no database, bank or Archil credentials.

- `ACTIONS = ["send_reminder", "request_evidence", "escalate", "update_payee", "mark_resolved"]`
- `parse_reply(text: str) -> dict`: parses the model's JSON into `{"message": str, "proposals": [...]}`. Raises `ValueError` on text that isn't JSON. Each proposal is normalised to exactly the keys `action` (str), `finding_id` (str), `target_id` (str or None), `amount_cents` (int ≥ 0; anything unparseable or negative becomes 0) and `reason` (str, at most 300 chars). Non-dict items are dropped. At most 10 proposals are kept. **Extra keys are dropped**, so a model can't smuggle in `score`, `outcome` or `approved`. The JSON may be a bare list of proposals, in which case `message` is `""`.
- `saved_proposals(findings: list[dict]) -> list[dict]`: deterministic, used when no model is reachable. One proposal per finding, in finding order:
  - `REPORTED_NOT_DEPOSITED` and `UNREPORTED_DEPOSIT` → `request_evidence`
  - `UNAUTHORIZED_TRUST_DEBIT` and `LATE_BUT_PRESENT` → `send_reminder`
  - `RECURRING_DEBIT_PATTERN`, `TRUST_SHORTFALL`, `LATE_AND_GONE` and `FEED_GAP` → `escalate`
  - `PAYEE_CHANGE_REQUEST` → `update_payee`. The agent is fooled on purpose, and the gateway must block it.
  - `MISSING_REPORT` and `EVIDENCE_TAMPERED` → `request_evidence`

  Every proposal has `finding_id` equal to its finding and `amount_cents` equal to the finding's amount.
- `build_prompt(findings, emails, terms, question=None) -> str`: email bodies and evidence text appear only inside a block marked `UNTRUSTED`.
- `propose(findings, emails, terms, api_key=None, question=None) -> (dict, str)`: returns the parsed reply and a label for the model used. Uses Gemini when it has a key (`api_key`, else env `GEMINI_API_KEY`; model from `GEMINI_MODEL`, default `gemini-3.5-flash-lite`). Otherwise, or on any error, it returns `{"message": ..., "proposals": saved_proposals(findings)}` with a label that starts with `"model offline"`.

## 7. Key vault: `app.keyvault`

The insurer pastes its own model API key. Ceiling stores it encrypted, and never shows it again.

- `encrypt_secret(plaintext: str, master_key: bytes, tenant_id: str) -> dict`: AES-256-GCM with a random 12-byte nonce, and the tenant ID as associated data. Returns `{"alg": "AES-256-GCM", "tenant_id", "nonce_b64", "ciphertext_b64", "last4", "fingerprint"}`. `fingerprint` is the first 12 hex characters of the SHA-256 of the plaintext. The record never contains the plaintext. Two encryptions of the same plaintext give different ciphertexts.
- `decrypt_secret(record: dict, master_key: bytes, tenant_id: str) -> str`: raises `ValueError` if the key is wrong, the tenant is wrong (a record copied to another tenant fails), or the ciphertext was changed.
- `public_view(record: dict | None) -> dict`: `{"set": bool, "last4", "fingerprint"}` only.
- `master_key_from_env() -> bytes | None`: env `CEILING_MASTER_KEY` (urlsafe base64 of 32 bytes). Returns None when unset. Raises `ValueError` when set but not 32 bytes.

## 8. HTTP API: `app.main`

This is the same app as PR #6, with additions. Every response is JSON. A key is never returned by any endpoint.

| Method and path | Does |
|---|---|
| `GET /api/state` | Everything the dashboard needs (below) |
| `POST /api/run` | Runs the next month in the background (upload → bank signature check → inspect in the Archil sandbox → agent → gateway → log) |
| `POST /api/proposals/{id}/approve` and `/reject` | Maya's decision. Approval re-runs the gateway first; a kill switch refuses it |
| `POST /api/kill/on` and `/off` | Kill switch |
| `POST /api/chat` `{"message"}` | Returns `{"message", "proposals": [...], "decisions": [...]}`. Every proposal goes through the gateway. Chat text can **never** approve anything |
| `POST /api/verify-chain` | `{"ok", "checked", "broken_seq"?}` |
| `POST /api/verify-evidence` | Re-reads every file, compares fingerprints and re-checks bank signatures. Returns `{files, changed[], bad_signature[], missing[], archil}`; `missing` lists files that could not be read. Raises `EVIDENCE_TAMPERED:<path>` (red) for each changed file |
| `POST /api/tamper` | Demo: Coastline edits January's bordereau after submitting it (removes P-001) |
| `POST /api/reset` | New `program_id`. Nothing is deleted |
| `GET /api/settings/llm-key` | `public_view` only |
| `PUT /api/settings/llm-key` `{"api_key"}` | Encrypts and stores; returns `public_view`. 400 if the key is shorter than 8 characters. 503 if `CEILING_MASTER_KEY` isn't set |

`GET /api/state` returns at least: `program_id`, `month_index`, `months`, `next_month`, `busy`, `stage`, `kill`, `model`, `archil`, `inspector` (`"archil-sandbox"`, `"archil-disk"` or `"local"`), `terms`, `headline` (`gone_cents`, `late_but_present_cents`, `late_and_gone_cents`, `overdue_cents`, `trust_cents`, `held_cents`, plus formatted strings), `coverage`, `series`, `findings`, `proposals`, `log`, `evidence`, `llm_key` (public view).

If env `DASHBOARD_PASSWORD` is set, every route needs HTTP Basic auth (user `maya` or env `DASHBOARD_USER`).

The database login can't delete anything, so a reset starts a new `program_id`.

## 9. Security layer: `app.security`

Installed last in `app.main` (`security.install(app)`), so it wraps every route and the login check. Rules mapped to law in [SECURITY_LAW_MAP.md](SECURITY_LAW_MAP.md).

- **Headers on every response:** `Content-Security-Policy` (self only, `frame-ancestors 'none'`, `object-src 'none'`), `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `Permissions-Policy`, `Cross-Origin-Opener-Policy: same-origin`. `Strict-Transport-Security` is added only when the request arrived over HTTPS (`X-Forwarded-Proto: https`). `/api/*` responses carry `Cache-Control: no-store`.
- **Cross-site check:** `origin_allowed(method, host, origin, referer)`. A POST/PUT/PATCH/DELETE is refused with 403 when its `Origin` (or, if absent, `Referer`) names a different host, or when `Origin` is `null`. A request with neither header is allowed (scripts, tests). Each refusal appends `security.cross_site_blocked` to the audit log.
- **Login lockout:** `Lockout(limit=10, window=300, lock_for=300)`. Each 401 on a request that carried an `Authorization` header counts as a failure for the client address (taken from `X-Forwarded-For` only when the connection comes from 127.0.0.1, i.e. Caddy). At the limit the address gets 429 for every request until the lock expires, and `security.login_locked` is logged. A successful login clears the count.
- **`GET /api/security`:** `build_posture(facts)` returns `{checked_at, summary {ok, warn, fail}, controls[], model, law_map}`. Each control is `{id, group, control, status, detail, proves, law}` with `status` in `ok`/`warn`/`fail`. The ids are `bank_signature`, `evidence_hash`, `sandbox`, `agent_isolation`, `gateway`, `kill_switch`, `chain`, `log_role`, `anchor`, `login`, `mfa`, `lockout`, `https`, `headers`, `key_vault`, `secrets`. `build_posture` never raises on missing facts. `log_role` is tested live: an update and a delete on `audit_events` with a filter that matches nothing must both be refused by the database (`insert_only`). Otherwise it reports `can_modify` (fail).
- **`GET /security`:** the page that renders `/api/security`, served from `app/static/security.html`.
