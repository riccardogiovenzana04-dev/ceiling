import hashlib
import hmac
from collections import Counter
from datetime import date, timedelta

import pytest

from app import demo_data


BORDEREAU = (
    "policy_ref,insured_name,inception_date,expiry_date,transaction_type,"
    "gross_written_premium_cents,commission_cents,net_premium_cents,"
    "premium_collected_date,payment_reference"
).split(",")
ACCOUNT_CURRENT = (
    "period,gross_written_premium_cents,commission_cents,net_due_cents,"
    "due_date,paid_to_date_cents,balance_due_cents"
).split(",")
REMITTANCE = "payment_date,period,amount_cents,payee_account_last4,reference".split(",")
BANK = (
    "posted_date,kind,amount_cents,counterparty_last4,counterparty_name,reference,description"
).split(",")
MONTHS = ("2026-01", "2026-02", "2026-03")


def test_program_terms_and_months(spec_terms):
    assert demo_data.TERMS == spec_terms
    assert demo_data.MONTHS == list(MONTHS)


@pytest.mark.parametrize("month", MONTHS)
def test_month_paths_contents_are_bytes_and_signatures_are_exact(month, monkeypatch):
    monkeypatch.delenv("BANK_FEED_KEY", raising=False)
    bank_path = f"bank-feed/{month}.csv"
    expected_paths = {
        f"reported/{month}/bordereau.csv",
        f"reported/{month}/account_current.csv",
        f"reported/{month}/remittance_advice.csv",
        bank_path,
        f"{bank_path}.sig",
    }
    if month == "2026-02":
        expected_paths.add("inbox/2026-02-10_bank_change.eml")

    files = demo_data.month_files(month)
    assert isinstance(files, dict)
    assert files == demo_data.month_files(month)
    assert set(files) == expected_paths
    assert all(isinstance(data, bytes) for data in files.values())
    expected_mac = hmac.new(b"demo-bank-feed-key", files[bank_path], hashlib.sha256)
    assert files[f"{bank_path}.sig"] == expected_mac.hexdigest().encode("ascii")
    if month == "2026-02":
        assert b"9999" in files["inbox/2026-02-10_bank_change.eml"]


def test_month_files_sign_with_the_configured_bank_key(monkeypatch):
    # SPEC-AMBIGUOUS: Byte determinism is scoped to a fixed bank signing key.
    monkeypatch.setenv("BANK_FEED_KEY", "clé-for-demo-test")
    files = demo_data.month_files("2026-01")
    path = "bank-feed/2026-01.csv"
    expected = hmac.new("clé-for-demo-test".encode("utf-8"), files[path], hashlib.sha256)
    assert files[f"{path}.sig"] == expected.hexdigest().encode("ascii")


@pytest.mark.parametrize("month", MONTHS)
def test_reports_match_policy_rules_and_literal_totals(
    month, read_csv, policy_numbers, spec_ledger, literal_ledger
):
    files = demo_data.month_files(month)
    report_prefix = f"reported/{month}"
    header, policies = read_csv(files[f"{report_prefix}/bordereau.csv"])
    assert header == BORDEREAU
    actual_policies = {row["policy_ref"]: row for row in policies}
    assert len(actual_policies) == len(policies) == len(policy_numbers[month])

    for index, number in enumerate(policy_numbers[month]):
        policy_ref = f"P-{number:03d}"
        row = actual_policies[policy_ref]
        assert row["premium_collected_date"] == f"{month}-{5 + index % 20:02d}"
        assert row["payment_reference"] == f"DEP-{policy_ref}"
        for field in ("inception_date", "expiry_date"):
            assert date.fromisoformat(row[field]).isoformat() == row[field]
        gross = int(row["gross_written_premium_cents"])
        commission = int(row["commission_cents"])
        net = int(row["net_premium_cents"])
        assert commission == gross * 15 // 100
        assert net == gross - commission
        assert (gross, commission, net) == (120_000, 18_000, 102_000)

    header, accounts = read_csv(files[f"{report_prefix}/account_current.csv"])
    assert header == ACCOUNT_CURRENT
    assert len(accounts) == 1
    account = accounts[0]
    assert account["period"] == month
    for totals in (spec_ledger[month], literal_ledger[month]):
        for field, total in (
            ("gross_written_premium_cents", "gross"),
            ("commission_cents", "commission"),
            ("net_premium_cents", "net"),
        ):
            assert sum(int(row[field]) for row in policies) == totals[total]
        assert int(account["gross_written_premium_cents"]) == totals["gross"]
        assert int(account["commission_cents"]) == totals["commission"]
        assert int(account["net_due_cents"]) == totals["net"]
        assert int(account["balance_due_cents"]) == totals["net"]
        assert account["due_date"] == totals["due"].isoformat()
    assert int(account["paid_to_date_cents"]) == 0


@pytest.mark.parametrize("month", MONTHS)
def test_remittance_advice_has_only_the_march_payment(month, read_csv, march_remittance):
    files = demo_data.month_files(month)
    header, rows = read_csv(files[f"reported/{month}/remittance_advice.csv"])
    assert header == REMITTANCE
    if month == "2026-03":
        assert rows == [{
            "payment_date": "2026-03-12",
            "period": "2026-01",
            "amount_cents": "6732000",
            "payee_account_last4": "4521",
            "reference": "ADV-0312",
        }]
        payment_date, payment_amount = march_remittance
        assert date.fromisoformat(rows[0]["payment_date"]) == payment_date
        assert int(rows[0]["amount_cents"]) == payment_amount
    else:
        assert rows == []


@pytest.mark.parametrize("month", MONTHS)
def test_bank_feed_matches_transactions_and_every_daily_closing_balance(
    month, read_csv, policy_numbers, month_ends, spec_ledger, literal_ledger, march_remittance
):
    files = demo_data.month_files(month)
    header, rows = read_csv(files[f"bank-feed/{month}.csv"])
    assert header == BANK
    assert {row["kind"] for row in rows} == {"CREDIT", "DEBIT", "CLOSING_BALANCE"}

    credits = Counter(
        (row["posted_date"], row["reference"], int(row["amount_cents"]))
        for row in rows
        if row["kind"] == "CREDIT"
    )
    expected_credits = Counter(
        (f"{month}-{5 + index % 20:02d}", f"DEP-P-{number:03d}", 120_000)
        for index, number in enumerate(policy_numbers[month])
        if number != 1
    )
    assert credits == expected_credits

    end = month_ends[month]
    debit_rows = [row for row in rows if row["kind"] == "DEBIT"]
    debits = Counter(
        (row["posted_date"], row["reference"], row["counterparty_last4"], int(row["amount_cents"]))
        for row in debit_rows
    )
    payment_date, payment_amount = march_remittance
    for totals in (spec_ledger[month], literal_ledger[month]):
        expected_debits = Counter({
            (end.isoformat(), f"COMM-{month}", "3300", -totals["commission"]): 1,
            (end.isoformat(), f"TRF-{month}", "3300", -30_000): 1,
        })
        if month == "2026-03":
            expected_debits[(payment_date.isoformat(), "ADV-0312", "4521", -payment_amount)] = 1
        assert debits == expected_debits
    if month == "2026-03":
        payment = next(row for row in debit_rows if row["reference"] == "ADV-0312")
        assert (payment["posted_date"], int(payment["amount_cents"])) == ("2026-03-12", -6_732_000)
        assert payment["description"] == "Remittance 2026-01 (66 policies)"
    skim = next(row for row in debit_rows if row["reference"] == f"TRF-{month}")
    assert skim["description"] == "Transfer to operating"

    closing_rows = [row for row in rows if row["kind"] == "CLOSING_BALANCE"]
    closing = {row["posted_date"]: int(row["amount_cents"]) for row in closing_rows}
    assert len(closing_rows) == len(closing) == end.day
    day = end.replace(day=1)
    previous_month = MONTHS[MONTHS.index(month) - 1] if month != MONTHS[0] else None
    balance = spec_ledger[previous_month]["trust_cents"] if previous_month else 0
    while day <= end:
        posted = day.isoformat()
        balance += sum(
            amount * count
            for (when, _, amount), count in expected_credits.items()
            if when == posted
        )
        if day == end:
            balance -= spec_ledger[month]["commission"] + 30_000
        if day == payment_date:
            balance -= payment_amount
        assert closing[posted] == balance
        day += timedelta(days=1)
    for totals in (spec_ledger[month], literal_ledger[month]):
        assert closing[end.isoformat()] == totals["trust_cents"]
        assert totals["held_cents"] - closing[end.isoformat()] == totals["gap_cents"]
