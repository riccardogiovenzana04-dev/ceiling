"""Your own data (CEILING_DATA_DIR): docs/BACKEND_SPEC.md section 2b. Offline."""
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from app import dataset, demo_data, gateway, inspector, signing  # noqa: E402
from app.agent import SYSTEM, system_prompt  # noqa: E402
from export_demo import export  # noqa: E402
from sign_bank_statements import sign_folder  # noqa: E402

SAMPLE = ROOT / "examples" / "sample-import"


@pytest.fixture
def sample(tmp_path):
    d = tmp_path / "sample"
    shutil.copytree(SAMPLE, d)
    return d


def test_default_is_the_demo_unchanged():
    p = dataset.load(None)
    assert p["source"] == "demo"
    assert p["terms"] is demo_data.TERMS and p["months"] == demo_data.MONTHS
    assert p["names"] == {"insurer": "Harbor", "mga": "Coastline", "analyst": "Maya"}


def test_exported_demo_loads_byte_identical(tmp_path):
    root = export(tmp_path / "demo")
    assert dataset.check(root) == ([], [])
    p = dataset.load(root)
    assert p["source"] == "import" and p["months"] == demo_data.MONTHS
    assert p["labels"] == demo_data.MONTH_LABEL
    assert p["names"] == {"insurer": "Harbor", "mga": "Coastline", "analyst": "Maya"}
    for m in demo_data.MONTHS:
        assert p["month_files"](m) == demo_data.month_files(m)


def test_sample_needs_signing_then_is_clean(sample):
    errors, warnings = dataset.check(sample)
    assert errors == []
    assert len(warnings) == 2 and all(".sig is missing" in w for w in warnings)
    assert sign_folder(sample) == ["2026-04.csv", "2026-05.csv"]
    assert dataset.check(sample) == ([], [])


def test_sample_names_and_defaults(sample):
    p = dataset.load(sample)
    assert p["names"] == {"insurer": "Northwind", "mga": "Bluewater", "analyst": "Priya"}
    assert p["terms"]["tenant_id"] == "northwindmutual"
    assert p["labels"] == {"2026-04": "April", "2026-05": "May"}
    t = json.loads((sample / "terms.json").read_text())
    del t["analyst"]
    (sample / "terms.json").write_text(json.dumps(t))
    assert dataset.load(sample)["names"]["analyst"] == "the analyst"


def test_inspector_on_the_sample_finds_the_planted_problems(sample):
    sign_folder(sample)
    p = dataset.load(sample)
    terms = {**p["terms"], "insurer_short": "Northwind", "mga_short": "Bluewater"}
    verified = [f"bank-feed/{m}.csv" for m in p["months"]]
    r = inspector.inspect(sample, "2026-05", terms, verified)
    codes = {f["code"]: f for f in r["findings"]}
    assert codes["REPORTED_NOT_DEPOSITED"]["finding_id"] == "REPORTED_NOT_DEPOSITED:N-003"
    assert codes["UNAUTHORIZED_TRUST_DEBIT"]["amount_cents"] == 50_000
    assert r["position"]["gap_cents"] == 140_000          # $900 never deposited + $500 admin fee
    assert r["position"]["late_and_gone_cents"] == 79_200  # N-003's net, left out of April's payment
    text = json.dumps(r["findings"])
    assert "Bluewater" in text and "Northwind" in text
    assert "Coastline" not in text and "Harbor" not in text


def test_unsigned_or_edited_statement_is_a_warning_not_an_error(sample):
    sign_folder(sample)
    feed = sample / "bank-feed" / "2026-04.csv"
    feed.write_bytes(feed.read_bytes().replace(b"Ada Park", b"Ada Parks"))
    errors, warnings = dataset.check(sample)
    assert errors == []
    assert any("signature doesn't match" in w and "2026-04" in w for w in warnings)


def test_missing_terms_is_a_plain_error(tmp_path):
    (tmp_path / "x").mkdir()
    errors, _ = dataset.check(tmp_path / "x")
    assert errors and "terms.json is missing" in errors[0]
    with pytest.raises(ValueError):
        dataset.load(tmp_path / "x")


@pytest.mark.parametrize("change, expected", [
    (lambda d: (d / "reported/2026-04/account_current.csv").unlink(), "account_current.csv is missing"),
    (lambda d: (d / "bank-feed/2026-05.csv").unlink(), "bank-feed/2026-05.csv is missing"),
    (lambda d: _edit(d / "reported/2026-04/bordereau.csv", "net_premium_cents", "net"), "missing column(s) net_premium_cents"),
    (lambda d: _edit(d / "reported/2026-04/bordereau.csv", ",90000,", ",900.00,"), "must be whole cents"),
    (lambda d: _edit(d / "bank-feed/2026-04.csv", "2026-04-03,", "03/04/2026,"), "must be a date like"),
    (lambda d: _edit(d / "bank-feed/2026-04.csv", "CREDIT", "DEPOSIT"), "kind must be CREDIT, DEBIT or CLOSING_BALANCE"),
    (lambda d: _terms(d, trust_account_last4="24680"), "last 4 digits"),
    (lambda d: _terms(d, commission_bps="12%"), "'commission_bps' must be a whole number"),
])
def test_check_explains_what_is_wrong(sample, change, expected):
    change(sample)
    errors, _ = dataset.check(sample)
    assert any(expected in e for e in errors), errors


def test_month_labels_add_the_year_across_years(tmp_path):
    assert dataset._labels(["2025-12", "2026-01"]) == {"2025-12": "December 2025", "2026-01": "January 2026"}


def test_month_files_includes_that_months_emails_only(sample):
    (sample / "inbox").mkdir()
    (sample / "inbox" / "2026-05-02_note.eml").write_text("hello")
    (sample / "inbox" / "2026-04-30_other.eml").write_text("hi")
    files = dataset.load(sample)["month_files"]("2026-05")
    assert "inbox/2026-05-02_note.eml" in files and "inbox/2026-04-30_other.eml" not in files


def test_gateway_uses_the_program_names():
    p = {"action": "update_payee", "finding_id": "F1", "target_id": None}
    demo = gateway.decide(p, {"finding_ids": {"F1"}})
    assert demo["what"] == "Change Harbor's receiving bank account" and "PAYEE_LOCK: Harbor's" in demo["hard_rules"][0]
    mine = gateway.decide(p, {"finding_ids": {"F1"}, "names": {"insurer": "Northwind", "mga": "Bluewater", "analyst": "Priya"}})
    assert mine["outcome"] == "blocked" and mine["what"] == "Change Northwind's receiving bank account"
    esc = gateway.decide({"action": "escalate", "finding_id": "F1"}, {"finding_ids": {"F1"}, "names": {"analyst": "Priya"}})
    assert esc["outcome"] == "approval" and "Priya must click Approve" in esc["reason"]


def test_agent_prompt_uses_the_program_names():
    assert "You are Ceiling's oversight assistant for Harbor Insurance. You work for Maya" in SYSTEM
    s = system_prompt({"insurer": "Northwind Mutual", "mga": "Bluewater Underwriting", "trust_account_last4": "2468",
                       "analyst": "Priya"})
    assert "Northwind Mutual" in s and "Bluewater Underwriting" in s and "ending 2468" in s and "Priya" in s
    assert "Harbor" not in s and "Coastline" not in s and "7701" not in s and "Maya" not in s


def test_self_signed_label_on_imports():
    assert "self-signed for testing, not from the bank" in dataset.SELF_SIGNED
    assert signing.verify(b"x", signing.sign(b"x", b"k"), b"k")


def _edit(path, old, new):
    path.write_text(path.read_text().replace(old, new, 1))


def _terms(d, **changes):
    t = json.loads((d / "terms.json").read_text())
    t.update(changes)
    (d / "terms.json").write_text(json.dumps(t))
