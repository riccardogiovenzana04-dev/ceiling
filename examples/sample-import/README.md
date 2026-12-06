# Sample import: Northwind Mutual and Bluewater Underwriting

A small, made-up program in the format Ceiling imports ([docs/IMPORT.md](../../docs/IMPORT.md)): April and May 2026, 12 policies a month at $900 each, 12% commission.

What's wrong in it, for Ceiling to find:

- **N-003** ($900) is on Bluewater's April report as collected but never reached the trust account.
- **$500 "Admin fee"** left the trust account to Bluewater's own account on May 20. Only commission may go there.
- April's payment to Northwind (May 28) is $792 short: N-003's share after commission.

By May 31, Ceiling should show **$1,400 missing from trust** and **$792 late and gone**.

Try it (from the repo folder):

    cp -R examples/sample-import my-program
    .venv/bin/python scripts/sign_bank_statements.py my-program
    .venv/bin/python scripts/check_import.py my-program
    CEILING_DATA_DIR=my-program .venv/bin/uvicorn app.main:app --port 8000

The bank statements here are unsigned on purpose: signing them is the step above.
