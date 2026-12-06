"""Where the program's evidence comes from: the built-in demo, or your own folder (CEILING_DATA_DIR).

The rest of the app imports TERMS, MONTHS, MONTH_LABEL, month_files, NAMES and SOURCE from here.
Spec: docs/BACKEND_SPEC.md section 2b. How to prepare a folder: docs/IMPORT.md.
"""
import calendar
import csv
import io
import json
import os
import re
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from . import demo_data, signing

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

REPORT_COLUMNS = {
    "bordereau.csv": ["policy_ref", "insured_name", "inception_date", "expiry_date", "transaction_type",
                      "gross_written_premium_cents", "commission_cents", "net_premium_cents",
                      "premium_collected_date", "payment_reference"],
    "account_current.csv": ["period", "gross_written_premium_cents", "commission_cents", "net_due_cents", "due_date",
                            "paid_to_date_cents", "balance_due_cents"],
    "remittance_advice.csv": ["payment_date", "period", "amount_cents", "payee_account_last4", "reference"],
}
BANK_COLUMNS = ["posted_date", "kind", "amount_cents", "counterparty_last4", "counterparty_name", "reference",
                "description"]
REQUIRED_TERMS = {"insurer": str, "mga": str, "commission_bps": int, "net_due_days_after_month_end": int,
                  "trust_account_last4": str, "insurer_account_last4": str}
OPTIONAL_TERMS = {"mga_operating_last4": str, "tenant_id": str, "insurer_short": str, "mga_short": str,
                  "analyst": str}
_MONTH = re.compile(r"^\d{4}-\d{2}$")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SELF_SIGNED = "self-signed for testing, not from the bank"


def names(terms: dict, default_analyst: str) -> dict:
    first = lambda s: (str(s).split() or [str(s)])[0]  # noqa: E731
    return {"insurer": terms.get("insurer_short") or first(terms["insurer"]),
            "mga": terms.get("mga_short") or first(terms["mga"]),
            "analyst": terms.get("analyst") or default_analyst}


def _months(root: Path) -> list:
    found = set()
    if (root / "reported").is_dir():
        found |= {p.name for p in (root / "reported").iterdir() if p.is_dir() and _MONTH.match(p.name)}
    if (root / "bank-feed").is_dir():
        found |= {p.stem for p in (root / "bank-feed").glob("*.csv") if _MONTH.match(p.stem)}
    return sorted(found)


def _labels(months: list) -> dict:
    years = {m[:4] for m in months}
    return {m: calendar.month_name[int(m[5:])] + (f" {m[:4]}" if len(years) > 1 else "") for m in months}


def _terms(root: Path) -> dict:
    t = json.loads((root / "terms.json").read_text())
    if not t.get("tenant_id"):
        t["tenant_id"] = re.sub(r"[^a-z0-9]", "", str(t.get("insurer", "")).lower()) or "insurer"
    return t


def folder_files(root, month: str) -> dict:
    root = Path(root)
    out = {}
    rep = root / "reported" / month
    if rep.is_dir():
        for p in sorted(rep.iterdir()):
            if p.is_file() and not p.name.startswith("."):
                out[f"reported/{month}/{p.name}"] = p.read_bytes()
    for name in (f"{month}.csv", f"{month}.csv.sig"):
        p = root / "bank-feed" / name
        if p.is_file():
            out[f"bank-feed/{name}"] = p.read_bytes()
    if (root / "inbox").is_dir():
        for p in sorted((root / "inbox").glob(f"{month}*.eml")):
            out[f"inbox/{p.name}"] = p.read_bytes()
    return out


def _rows(path: Path):
    text = path.read_text(encoding="utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    return reader.fieldnames or [], list(reader)


def _check_csv(path: Path, rel: str, columns: list, ints: list, dates: list, errors: list) -> list:
    header, rows = _rows(path)
    missing = [c for c in columns if c not in header]
    if missing:
        errors.append(f"{rel}: missing column(s) {', '.join(missing)}. Expected: {','.join(columns)}")
        return []
    for i, r in enumerate(rows, 2):  # row 1 is the header
        for c in ints:
            v = (r.get(c) or "").strip()
            if v and not re.fullmatch(r"-?\d+", v):
                errors.append(f"{rel} line {i}: {c} must be whole cents (e.g. 120000 for $1,200), got '{v}'")
        for c in dates:
            v = (r.get(c) or "").strip()
            if v and not _DATE.match(v):
                errors.append(f"{rel} line {i}: {c} must be a date like 2026-01-31, got '{v}'")
    return rows


def check(folder) -> tuple:
    """Plain-English problems with an import folder: (errors, warnings). Errors stop the app from starting."""
    root = Path(folder).expanduser()
    errors, warnings = [], []
    if not root.is_dir():
        return [f"{root} is not a folder"], []
    try:
        terms = _terms(root)
    except FileNotFoundError:
        return [f"{root}/terms.json is missing. Copy it from examples/sample-import/terms.json and edit it."], []
    except json.JSONDecodeError as e:
        return [f"terms.json isn't valid JSON: {e}"], []
    for k, typ in REQUIRED_TERMS.items():
        if k not in terms:
            errors.append(f"terms.json: '{k}' is missing")
        elif not isinstance(terms[k], typ) or isinstance(terms[k], bool):
            errors.append(f"terms.json: '{k}' must be {'a whole number' if typ is int else 'text'}")
    for k, typ in OPTIONAL_TERMS.items():
        if k in terms and not isinstance(terms[k], typ):
            errors.append(f"terms.json: '{k}' must be text")
    for k in ("trust_account_last4", "insurer_account_last4", "mga_operating_last4"):
        if isinstance(terms.get(k), str) and not re.fullmatch(r"\d{4}", terms[k]):
            errors.append(f"terms.json: '{k}' must be the last 4 digits of the account, like \"7701\"")
    months = _months(root)
    if not months:
        errors.append("No months found. Put each month's reports in reported/YYYY-MM/ and its bank statement "
                      "in bank-feed/YYYY-MM.csv")
    key = signing.bank_key()
    for m in months:
        for name, cols in REPORT_COLUMNS.items():
            rel = f"reported/{m}/{name}"
            p = root / rel
            if not p.is_file():
                errors.append(f"{rel} is missing (a header-only file is fine if there's nothing to report)")
                continue
            ints = [c for c in cols if c.endswith("_cents")]
            dates = [c for c in cols if c.endswith("_date")]
            _check_csv(p, rel, cols, ints, dates, errors)
        rel = f"bank-feed/{m}.csv"
        p = root / rel
        if not p.is_file():
            errors.append(f"{rel} is missing: Ceiling needs the trust account's bank statement for every month")
            continue
        rows = _check_csv(p, rel, BANK_COLUMNS, ["amount_cents"], ["posted_date"], errors)
        kinds = {(r.get("kind") or "").strip() for r in rows} - {"CREDIT", "DEBIT", "CLOSING_BALANCE"}
        if kinds:
            errors.append(f"{rel}: kind must be CREDIT, DEBIT or CLOSING_BALANCE, found {', '.join(sorted(kinds))}")
        days = {(r.get("posted_date") or "").strip() for r in rows if (r.get("kind") or "").strip() == "CLOSING_BALANCE"}
        y, mo = int(m[:4]), int(m[5:])
        missing_days = [d for d in range(1, calendar.monthrange(y, mo)[1] + 1)
                        if date(y, mo, d).isoformat() not in days]
        if missing_days:
            warnings.append(f"{rel}: no CLOSING_BALANCE row for {len(missing_days)} day(s) of {m}. "
                            "Ceiling will report a gap in the bank evidence for those days.")
        sig = root / "bank-feed" / f"{m}.csv.sig"
        if not sig.is_file():
            warnings.append(f"bank-feed/{m}.csv.sig is missing. Run: .venv/bin/python scripts/sign_bank_statements.py "
                            f"{folder}")
        elif not signing.verify(p.read_bytes(), sig.read_text(), key):
            warnings.append(f"bank-feed/{m}.csv: the signature doesn't match (edited after signing, or signed with a "
                            "different BANK_FEED_KEY). Ceiling will ignore this statement. Re-sign it with "
                            "scripts/sign_bank_statements.py")
    return errors, warnings


def load(folder=None) -> dict:
    """The program: {"source", "terms", "months", "labels", "month_files", "names", "root"}."""
    if not folder:
        return {"source": "demo", "terms": demo_data.TERMS, "months": demo_data.MONTHS,
                "labels": demo_data.MONTH_LABEL, "month_files": demo_data.month_files,
                "names": names(demo_data.TERMS, "Maya"), "root": None}
    root = Path(folder).expanduser().resolve()
    errors, _ = check(root)
    if errors:
        raise ValueError("\n".join(errors))
    terms = _terms(root)
    months = _months(root)
    return {"source": "import", "terms": terms, "months": months, "labels": _labels(months),
            "month_files": lambda month: folder_files(root, month),
            "names": names(terms, "the analyst"), "root": str(root)}


def _load_from_env() -> dict:
    folder = os.environ.get("CEILING_DATA_DIR", "").strip()
    try:
        return load(folder or None)
    except ValueError as e:
        raise SystemExit(f"\nCeiling can't read the import folder {folder} (CEILING_DATA_DIR):\n  - "
                         + str(e).replace("\n", "\n  - ")
                         + f"\nCheck it with: .venv/bin/python scripts/check_import.py {folder}\n")


PROGRAM = _load_from_env()
SOURCE = PROGRAM["source"]
TERMS = PROGRAM["terms"]
MONTHS = PROGRAM["months"]
MONTH_LABEL = PROGRAM["labels"]
NAMES = PROGRAM["names"]
month_files = PROGRAM["month_files"]


def data_source() -> dict:
    if SOURCE == "demo":
        label = "Synthetic records · simulated bank feed · no money moves"
    else:
        label = f"Your files · bank statements {SELF_SIGNED} · no money moves"
    return {"kind": SOURCE, "label": label, "names": NAMES}
