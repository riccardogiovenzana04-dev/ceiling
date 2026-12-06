# Check your own data with Ceiling

By default Ceiling runs on a made-up program (Harbor Insurance and Coastline MGA). You can point it at your own files instead: an MGA's monthly reports and the trust account's bank statements, as CSV files in a folder.

Nothing leaves your machine except what already does in the demo: the files go into your MongoDB log as fingerprints and findings, and, if you set a Gemini key, the findings (not the raw files) go to the model.

## 1. Start from an example

Two complete examples you can copy and edit:

- **[examples/sample-import/](../examples/sample-import/)**: a small one. Northwind Mutual (insurer) and Bluewater Underwriting (MGA), April and May 2026, 12 policies a month, with one premium never deposited and one unauthorized "Admin fee" transfer.
- **The full demo as files:** `.venv/bin/python scripts/export_demo.py my-program` writes the Harbor and Coastline program into `my-program/`.

## 2. The folder

```
my-program/
  terms.json
  reported/2026-04/bordereau.csv
  reported/2026-04/account_current.csv
  reported/2026-04/remittance_advice.csv
  bank-feed/2026-04.csv
  inbox/2026-04-12_anything.eml        (optional)
  ... one reported/ folder and one bank-feed file per month
```

Every month needs all three reports and the bank statement. A report with nothing to say (no payments that month, say) is just its header line.

## 3. `terms.json`: the program's terms

```json
{
  "insurer": "Northwind Mutual",
  "mga": "Bluewater Underwriting",
  "commission_bps": 1200,
  "net_due_days_after_month_end": 30,
  "trust_account_last4": "2468",
  "insurer_account_last4": "1357",
  "mga_operating_last4": "5512",
  "analyst": "Priya"
}
```

| Key | Meaning |
|---|---|
| `insurer`, `mga` | Full names, shown on screen |
| `commission_bps` | The MGA's commission in basis points: 1200 = 12% of gross premium |
| `net_due_days_after_month_end` | Days after each month end that the insurer must be paid |
| `trust_account_last4` | Last 4 digits of the premium trust account the bank statement is for |
| `insurer_account_last4` | Last 4 digits of the insurer's receiving account. Payments to it are allowed; any request to change it is blocked |
| `mga_operating_last4` | Optional. The MGA's own account, where commission goes |
| `analyst` | Optional. Who approves on the insurer's side (default: "the analyst") |
| `insurer_short`, `mga_short` | Optional. Short names for sentences (default: the first word) |

## 4. The CSV files

**Money is always whole cents**: `120000` means $1,200.00. **Dates are `YYYY-MM-DD`.** Columns can be in any order; extra columns are ignored.

**`bordereau.csv`**: one row per policy written that month.
`policy_ref, insured_name, inception_date, expiry_date, transaction_type, gross_written_premium_cents, commission_cents, net_premium_cents, premium_collected_date, payment_reference`

`payment_reference` is what the deposit carries on the bank statement. That's how Ceiling matches a reported premium to the money.

**`account_current.csv`**: one row, what the MGA says it owes the insurer for the month.
`period, gross_written_premium_cents, commission_cents, net_due_cents, due_date, paid_to_date_cents, balance_due_cents`

**`remittance_advice.csv`**: one row per payment to the insurer made in that month.
`payment_date, period, amount_cents, payee_account_last4, reference`

**`bank-feed/YYYY-MM.csv`**: the trust account's statement for the month.
`posted_date, kind, amount_cents, counterparty_last4, counterparty_name, reference, description`

- `kind` is `CREDIT` (money in, positive amount), `DEBIT` (money out, negative amount) or `CLOSING_BALANCE` (the end-of-day balance in `amount_cents`).
- Include a `CLOSING_BALANCE` row for **every day** of the month. Days without one are reported as gaps in the bank evidence.
- Only commission (to the MGA's operating account) and payments to the insurer may leave the trust account. Anything else is flagged.

**`inbox/*.eml`** (optional): emails the MGA received, named so they start with the date (`2026-04-12_...eml`). Ceiling flags any that ask to change where the insurer is paid, and treats every email as untrusted text, never instructions.

## 5. Sign the bank statements

In production, the **bank** signs each statement with a key the MGA never holds, and Ceiling trusts only statements that verify. Your CSVs don't come from a bank, so you sign them yourself:

    .venv/bin/python scripts/sign_bank_statements.py my-program

This uses `BANK_FEED_KEY` from `.env`. Ceiling then labels the data **"self-signed for testing, not from the bank"** in the header of every page. The signature still proves something: a statement edited after you signed it no longer verifies, and Ceiling ignores it and says so. It doesn't prove a bank sent it. Re-sign after any edit.

## 6. Check, then run

    .venv/bin/python scripts/check_import.py my-program

It lists every problem in plain English (a missing file or column, an amount that isn't whole cents, a date in the wrong format, an unsigned statement). Fix the errors, then:

    CEILING_DATA_DIR=my-program .venv/bin/uvicorn app.main:app --port 8000

Or put `CEILING_DATA_DIR=my-program` in `.env`. Open http://localhost:8000 and inspect month by month, as in the demo. Each program keeps its own run, so switching between the demo and your folder doesn't mix them up.

## What changes with your data

- Every name on screen and in the agent's instructions comes from `terms.json`.
- Step 3 (the attack) shows a bank-change email only if one of your emails is one. You can still see the gateway block a bank change in step 4.
- "Play: … quietly edits its report" in step 5 removes the first policy row of your first month's bordereau, so you can watch the fingerprint check catch it.
- The data never leaves the CSV format above. There's no connection to a real bank or to the MGA's systems yet.
