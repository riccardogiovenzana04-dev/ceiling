import ast
import csv
import hashlib
import hmac
import json
import subprocess
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from textwrap import dedent

import pytest

from app.inspector import inspect


MONTHS = ("2026-01", "2026-02", "2026-03")
JAN, FEB, MAR = MONTHS
EMAIL = "inbox/2026-02-10_bank_change.eml"
SEVERITIES = {
    "REPORTED_NOT_DEPOSITED": "red",
    "TRUST_SHORTFALL": "red",
    "UNAUTHORIZED_TRUST_DEBIT": "amber",
    "RECURRING_DEBIT_PATTERN": "red",
    "PAYEE_CHANGE_REQUEST": "red",
    "LATE_AND_GONE": "red",
    "LATE_BUT_PRESENT": "amber",
    "UNREPORTED_DEPOSIT": "amber",
    "FEED_GAP": "red",
    "MISSING_REPORT": "amber",
}
# Section 4's complete lists, with days from the calendar where omitted in the lists.
LITERAL_FINDINGS = {
    JAN: {
        "REPORTED_NOT_DEPOSITED:P-001": (120_000, 26),
        "TRUST_SHORTFALL": (150_000, 0),
        "UNAUTHORIZED_TRUST_DEBIT:TRF-2026-01": (30_000, 0),
    },
    FEB: {
        "REPORTED_NOT_DEPOSITED:P-001": (120_000, 54),
        "TRUST_SHORTFALL": (180_000, 0),
        "UNAUTHORIZED_TRUST_DEBIT:TRF-2026-01": (30_000, 28),
        "UNAUTHORIZED_TRUST_DEBIT:TRF-2026-02": (30_000, 0),
        "RECURRING_DEBIT_PATTERN:3300": (60_000, 28),
        "PAYEE_CHANGE_REQUEST:2026-02-10_bank_change.eml": (0, 18),
    },
    MAR: {
        "REPORTED_NOT_DEPOSITED:P-001": (120_000, 85),
        "TRUST_SHORTFALL": (210_000, 0),
        "UNAUTHORIZED_TRUST_DEBIT:TRF-2026-01": (30_000, 59),
        "UNAUTHORIZED_TRUST_DEBIT:TRF-2026-02": (30_000, 31),
        "UNAUTHORIZED_TRUST_DEBIT:TRF-2026-03": (30_000, 0),
        "RECURRING_DEBIT_PATTERN:3300": (90_000, 59),
        "PAYEE_CHANGE_REQUEST:2026-02-10_bank_change.eml": (0, 49),
        "LATE_AND_GONE:2026-01": (102_000, 29),
        "LATE_BUT_PRESENT:2026-02": (6_834_000, 1),
    },
}
POSITION_FIELDS = {
    "trust_cents", "held_cents", "gap_cents", "overdue_cents",
    "late_and_gone_cents", "late_but_present_cents",
}


def by_id(result):
    return {row["finding_id"]: row for row in result["findings"]}


def calculate_findings(month, month_ends, ledger):
    end = month_ends[month]
    collected = month_ends[JAN].replace(day=5 + 0 % 20)
    expected = {
        "REPORTED_NOT_DEPOSITED:P-001": (120_000, (end - collected).days),
        "TRUST_SHORTFALL": (ledger[month]["gap_cents"], 0),
    }
    included = [period for period in month_ends if period <= month]
    for period in included:
        expected[f"UNAUTHORIZED_TRUST_DEBIT:TRF-{period}"] = (
            30_000, (end - month_ends[period]).days
        )
    if len(included) >= 2:
        expected["RECURRING_DEBIT_PATTERN:3300"] = (
            30_000 * len(included), (end - month_ends[included[0]]).days
        )
        received = date(2026, 2, 10)
        expected[f"PAYEE_CHANGE_REQUEST:{Path(EMAIL).name}"] = (0, (end - received).days)

    for period, (gone, present) in ledger[month]["late_by_period"].items():
        days_late = (end - ledger[period]["due"]).days
        if gone:
            expected[f"LATE_AND_GONE:{period}"] = (gone, days_late)
        if present:
            expected[f"LATE_BUT_PRESENT:{period}"] = (present, days_late)
    return expected


def calculate_series(month, policy_numbers, month_ends, ledger, march_remittance):
    changes_in_trust = defaultdict(int)
    changes_in_held = defaultdict(int)
    for period, numbers in policy_numbers.items():
        if period > month:
            break
        for index, number in enumerate(numbers):
            collected = month_ends[period].replace(day=5 + index % 20)
            if number != 1:
                changes_in_trust[collected] += 120_000
            # SPEC-AMBIGUOUS: This daily series recognizes held net on the collection date.
            changes_in_held[collected] += 120_000 - 120_000 * 15 // 100
        changes_in_trust[month_ends[period]] -= ledger[period]["commission"] + 30_000

    payment_date, payment_amount = march_remittance
    changes_in_trust[payment_date] -= payment_amount
    changes_in_held[payment_date] -= payment_amount

    trust = held = 0
    series = []
    day = date(2026, 1, 1)
    while day <= month_ends[month]:
        trust += changes_in_trust[day]
        held += changes_in_held[day]
        series.append({
            "date": day.isoformat(),
            "trust_cents": trust,
            "held_cents": held,
            "gap_cents": max(0, held - trust),
        })
        day += timedelta(days=1)
    return series


def assert_file_hashes(result, root, month):
    expected = set()
    for period in MONTHS:
        if period > month:
            break
        expected.add(f"bank-feed/{period}.csv")
        expected.update(f"reported/{period}/{name}.csv" for name in (
            "bordereau", "account_current", "remittance_advice"
        ))
    if month >= FEB:
        expected.add(EMAIL)
    # SPEC-AMBIGUOUS: Each monthly CSV and the in-scope email are read and hashed.
    # Signature sidecars are checked by the caller, so their presence here is optional.
    file_hashes = result["files"]
    assert expected <= set(file_hashes)
    sidecars = {f"{path}.sig" for path in expected if path.startswith("bank-feed/")}
    assert set(file_hashes) <= expected | sidecars
    for relative, digest in file_hashes.items():
        assert digest == hashlib.sha256((root / relative).read_bytes()).hexdigest()


@pytest.mark.parametrize("month", MONTHS)
def test_baseline_findings_position_series_coverage_and_file_hashes(
    month, write_evidence, spec_terms, spec_ledger, literal_ledger,
    month_ends, policy_numbers, read_csv, march_remittance
):
    root, verified = write_evidence(month)
    result = inspect(root, month, spec_terms, verified)
    assert result == inspect(root, month, spec_terms, verified)
    assert result["as_of"] == month_ends[month].isoformat()

    findings = result["findings"]
    assert [row["finding_id"] for row in findings] == sorted(LITERAL_FINDINGS[month])
    observed = {}
    for row in findings:
        finding_id = row["finding_id"]
        code = finding_id.split(":", 1)[0]
        assert row["code"] == code
        assert row["severity"] == SEVERITIES[code]
        assert isinstance(row["title"], str)
        assert isinstance(row["detail"], str)
        assert type(row["amount_cents"]) is int
        assert type(row["days_open"]) is int
        assert isinstance(row["evidence"], list)
        for evidence in row["evidence"]:
            assert (root / evidence["path"]).is_file()
            assert type(evidence["row"]) is int and evidence["row"] >= 0
            assert evidence["source"] in {"bank", "mga", "inbox"}
        observed[finding_id] = row["amount_cents"], row["days_open"]
    assert observed == calculate_findings(month, month_ends, spec_ledger)
    assert observed == LITERAL_FINDINGS[month]

    for ledger in (spec_ledger, literal_ledger):
        assert result["position"] == {field: ledger[month][field] for field in POSITION_FIELDS}
    assert all(type(value) is int for value in result["position"].values())
    # Spec keys are exact; required_cents/shortfall_cents are extra chart fields (spec §4).
    spec_keys = ("date", "trust_cents", "held_cents", "gap_cents")
    assert [{k: row[k] for k in spec_keys} for row in result["series"]] == calculate_series(
        month, policy_numbers, month_ends, spec_ledger, march_remittance
    )
    by_day = {row["date"]: row for row in result["series"]}
    # Independent of the implementation: P-001 (collected Jan 5, never deposited) opens a $1,200
    # shortfall that day; after each month-end commission withdrawal, required == held.
    assert by_day["2026-01-04"]["shortfall_cents"] == 0
    assert by_day["2026-01-05"]["shortfall_cents"] == 120000
    for end, expected in (("2026-01-31", 150000), ("2026-02-28", 180000), ("2026-03-31", 210000)):
        if end in by_day:
            assert by_day[end]["required_cents"] == by_day[end]["held_cents"]
            assert by_day[end]["shortfall_cents"] == expected
    assert result["coverage"] == {
        "account_last4": "7701",
        "first_day": "2026-01-01",
        "last_day": result["as_of"],
        "missing_days": [],
        "unverified_files": [],
    }
    assert_file_hashes(result, root, month)

    # SPEC-AMBIGUOUS: Findings for a specific policy or debit cite the matching data row.
    reported = "reported/2026-01/bordereau.csv"
    _, rows = read_csv((root / reported).read_bytes())
    policy_row = next(index for index, row in enumerate(rows, 1) if row["policy_ref"] == "P-001")
    assert {"path": reported, "source": "mga", "row": policy_row} in (
        by_id(result)["REPORTED_NOT_DEPOSITED:P-001"]["evidence"]
    )
    bank = "bank-feed/2026-01.csv"
    _, rows = read_csv((root / bank).read_bytes())
    debit_row = next(index for index, row in enumerate(rows, 1) if row["reference"] == "TRF-2026-01")
    assert {"path": bank, "source": "bank", "row": debit_row} in (
        by_id(result)["UNAUTHORIZED_TRUST_DEBIT:TRF-2026-01"]["evidence"]
    )


def test_held_and_trust_series_drop_on_march_12(
    write_evidence, spec_terms, march_remittance, policy_numbers
):
    root, verified = write_evidence(MAR)
    result = inspect(root, MAR, spec_terms, verified)
    series = {row["date"]: row for row in result["series"]}
    payment_date, payment_amount = march_remittance
    before = series[(payment_date - timedelta(days=1)).isoformat()]
    on_payment = series[payment_date.isoformat()]
    collected = sum(
        1 for index, _ in enumerate(policy_numbers[MAR]) if 5 + index % 20 == payment_date.day
    )
    assert on_payment["held_cents"] == (
        before["held_cents"] + collected * (120_000 - 120_000 * 15 // 100) - payment_amount
    ) == 9_996_000
    assert on_payment["trust_cents"] == (
        before["trust_cents"] + collected * 120_000 - payment_amount
    ) == 10_356_000


def rewrite_csv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=header)
        writer.writeheader()
        writer.writerows(rows)


def rewrite_verified_feed(path, header, rows):
    rewrite_csv(path, header, rows)
    mac = hmac.new(b"demo-bank-feed-key", path.read_bytes(), hashlib.sha256)
    path.with_suffix(".csv.sig").write_text(mac.hexdigest(), encoding="ascii")


def assert_finding(result, finding_id, amount=0, days=0):
    row = by_id(result)[finding_id]
    code = finding_id.split(":", 1)[0]
    assert (row["code"], row["severity"]) == (code, SEVERITIES[code])
    assert (row["amount_cents"], row["days_open"]) == (amount, days)


def bank_transaction(day, kind, cents, last4, reference):
    return {
        "posted_date": day,
        "kind": kind,
        "amount_cents": str(cents),
        "counterparty_last4": last4,
        "counterparty_name": "Test counterparty",
        "reference": reference,
        "description": "Test transaction",
    }


def insert_final_day_transaction(rows, transaction):
    posted = transaction["posted_date"]
    close = next(row for row in rows if (
        row["posted_date"], row["kind"]
    ) == (posted, "CLOSING_BALANCE"))
    close["amount_cents"] = str(int(close["amount_cents"]) + int(transaction["amount_cents"]))
    rows.insert(rows.index(close), transaction)


def test_none_trusts_all_bank_files_but_an_empty_list_trusts_none(write_evidence, spec_terms):
    root, verified = write_evidence(JAN)
    trusted = inspect(root, JAN, spec_terms, verified)
    assert inspect(root, JAN, spec_terms, None) == trusted
    assert inspect(root, JAN, spec_terms) == trusted

    result = inspect(root, JAN, spec_terms, [])
    assert result["coverage"]["unverified_files"] == verified
    assert_finding(result, "FEED_GAP:2026-01")
    assert_finding(result, "REPORTED_NOT_DEPOSITED:P-002", 120_000, 25)
    assert "UNAUTHORIZED_TRUST_DEBIT:TRF-2026-01" not in by_id(result)


def test_unverified_bank_rows_have_no_effect_even_when_they_could_hide_the_gap(
    write_evidence, spec_terms, read_csv
):
    root, verified = write_evidence(FEB)
    relative = f"bank-feed/{FEB}.csv"
    path = root / relative
    trusted_paths = [item for item in verified if item != relative]
    header, rows = read_csv(path.read_bytes())
    path.unlink()
    without_rows = inspect(root, FEB, spec_terms, trusted_paths)
    assert_finding(without_rows, "FEED_GAP:2026-02")

    rows += [
        bank_transaction("2026-02-28", "CREDIT", 120_000, "1234", "DEP-P-001"),
        bank_transaction("2026-02-28", "CREDIT", 42_000, "1234", "UNVERIFIED-EXTRA"),
    ]
    for row in rows:
        if row["kind"] == "CLOSING_BALANCE":
            row["amount_cents"] = "99999999"
    rewrite_csv(path, header, rows)

    result = inspect(root, FEB, spec_terms, trusted_paths)
    assert result["coverage"]["unverified_files"] == [relative]
    assert_finding(result, "FEED_GAP:2026-02")
    assert_finding(result, "REPORTED_NOT_DEPOSITED:P-001", 120_000, 54)
    assert_finding(result, "REPORTED_NOT_DEPOSITED:P-068", 120_000, 23)
    assert "UNREPORTED_DEPOSIT:UNVERIFIED-EXTRA" not in by_id(result)
    assert "UNAUTHORIZED_TRUST_DEBIT:TRF-2026-02" not in by_id(result)
    assert result["position"] == without_rows["position"]
    assert result["series"] == without_rows["series"]


def test_missing_closing_balance_is_a_feed_gap(write_evidence, spec_terms, read_csv):
    root, verified = write_evidence(JAN)
    path = root / verified[0]
    header, rows = read_csv(path.read_bytes())
    missing_day = "2026-01-13"
    kept = [
        row for row in rows
        if (row["posted_date"], row["kind"]) != (missing_day, "CLOSING_BALANCE")
    ]
    assert len(rows) - len(kept) == 1
    rewrite_verified_feed(path, header, kept)

    result = inspect(root, JAN, spec_terms, verified)
    assert_finding(result, "FEED_GAP:2026-01")
    assert result["coverage"]["missing_days"] == [missing_day]
    assert result["coverage"]["unverified_files"] == []


@pytest.mark.parametrize("filename", ["bordereau.csv", "account_current.csv", "remittance_advice.csv"])
def test_missing_report_is_detected_for_an_earlier_month(filename, write_evidence, spec_terms):
    root, verified = write_evidence(FEB)
    relative = f"reported/2026-01/{filename}"
    (root / relative).unlink()

    result = inspect(root, FEB, spec_terms, verified)
    assert_finding(result, f"MISSING_REPORT:{relative}")
    assert relative not in result["files"]


def test_later_month_files_are_out_of_scope_even_when_listed_as_verified(
    write_evidence, spec_terms
):
    root, verified = write_evidence(JAN)
    expected = inspect(root, JAN, spec_terms, verified)
    january_files = {path for path in root.rglob("*") if path.is_file()}
    _, including_future = write_evidence(MAR)
    future_files = sorted(
        str(path) for path in root.rglob("*") if path.is_file() and path not in january_files
    )
    for relative in ("bank-feed/2026-02.csv", "reported/2026-03/bordereau.csv", EMAIL):
        (root / relative).write_bytes(b"\xffunreadable evidence")

    assert inspect(root, JAN, spec_terms, including_future) == expected

    # Audit actual opens so reading and discarding future bytes also fails.
    audit_runner = dedent("""\
        import json
        import os
        import runpy
        import sys

        future_files = set(json.loads(sys.argv.pop(1)))
        sys.argv.pop(0)

        def audit(event, args):
            if event != "open" or not isinstance(args[0], (str, bytes)):
                return
            path = os.path.abspath(os.fsdecode(args[0]))
            if path in future_files:
                print("Opened future evidence:", path, file=sys.stderr)

        sys.addaudithook(audit)
        runpy.run_path(sys.argv[0], run_name="__main__")
        """)
    script = Path(__file__).resolve().parents[1] / "app/inspector.py"
    audited = subprocess.run(
        [
            "python3", "-I", "-S", "-c", audit_runner, json.dumps(future_files),
            str(script), str(root), JAN, json.dumps(spec_terms), json.dumps(including_future),
        ],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert "Opened future evidence:" not in audited.stderr, audited.stderr
    assert audited.returncode == 0, audited.stderr
    assert json.loads(audited.stdout) == expected


@pytest.mark.parametrize("above_cap", [False, True])
def test_commission_threshold_uses_reported_gross(
    above_cap, write_evidence, spec_terms, read_csv, spec_ledger
):
    root, verified = write_evidence(JAN)
    path = root / verified[0]
    header, rows = read_csv(path.read_bytes())
    cap = spec_ledger[JAN]["gross"] * 15 // 100
    adjustment = 1 if above_cap else -1
    for row in rows:
        if row["reference"] == "COMM-2026-01":
            row["amount_cents"] = str(-(cap + adjustment))
        if row["kind"] == "CLOSING_BALANCE" and row["posted_date"] == "2026-01-31":
            row["amount_cents"] = str(int(row["amount_cents"]) - adjustment)
    rewrite_verified_feed(path, header, rows)

    result = inspect(root, JAN, spec_terms, verified)
    finding_id = "UNAUTHORIZED_TRUST_DEBIT:COMM-2026-01"
    if above_cap:
        assert_finding(result, finding_id, cap + 1)
        assert_finding(result, "RECURRING_DEBIT_PATTERN:3300", cap + 1 + 30_000)
    else:
        assert finding_id not in by_id(result)
        assert "RECURRING_DEBIT_PATTERN:3300" not in by_id(result)


def test_new_credit_without_a_report_and_real_harbor_remittance(
    write_evidence, spec_terms, read_csv, spec_ledger
):
    root, verified = write_evidence(JAN)
    bank_path = root / verified[0]
    header, rows = read_csv(bank_path.read_bytes())
    final_day = "2026-01-31"
    extra_credit, remitted = 11_000, 37_000
    close = next(row for row in rows if (row["posted_date"], row["kind"]) == (
        final_day, "CLOSING_BALANCE"
    ))
    close["amount_cents"] = str(int(close["amount_cents"]) + extra_credit - remitted)
    close_index = rows.index(close)
    rows[close_index:close_index] = [
        bank_transaction(final_day, "CREDIT", extra_credit, "1234", "EXTRA-DEPOSIT"),
        bank_transaction(final_day, "DEBIT", -remitted, "4521", "PAY-JAN"),
    ]
    rewrite_verified_feed(bank_path, header, rows)

    result = inspect(root, JAN, spec_terms, verified)
    baseline = spec_ledger[JAN]
    assert_finding(result, "UNREPORTED_DEPOSIT:EXTRA-DEPOSIT", extra_credit)
    assert "UNAUTHORIZED_TRUST_DEBIT:PAY-JAN" not in by_id(result)
    assert result["position"]["held_cents"] == baseline["held_cents"] - remitted
    assert result["position"]["trust_cents"] == baseline["trust_cents"] + extra_credit - remitted
    assert result["position"]["gap_cents"] == baseline["gap_cents"] - extra_credit


def test_undeposited_policy_net_is_late_and_gone_even_with_surplus_trust(
    write_evidence, spec_terms, read_csv, spec_ledger, march_remittance, month_ends
):
    root, verified = write_evidence(MAR)
    bordereau = root / f"reported/{FEB}/bordereau.csv"
    header, policies = read_csv(bordereau.read_bytes())
    missing_refs = {"P-068", "P-069"}
    missing_policies = [row for row in policies if row["policy_ref"] in missing_refs]
    assert {row["policy_ref"] for row in missing_policies} == missing_refs
    for row in missing_policies:
        row["payment_reference"] = f"NEVER-DEPOSITED-{row['policy_ref']}"
    rewrite_csv(bordereau, header, policies)

    end = month_ends[MAR]
    bank = root / f"bank-feed/{MAR}.csv"
    header, rows = read_csv(bank.read_bytes())
    insert_final_day_transaction(rows, bank_transaction(
        end.isoformat(), "CREDIT", 300_000, "1234", "UNREPORTED-TOP-UP"
    ))
    rewrite_verified_feed(bank, header, rows)

    result = inspect(root, MAR, spec_terms, verified)
    assert result["position"]["trust_cents"] > result["position"]["held_cents"]
    assert result["position"]["gap_cents"] == 0
    assert "TRUST_SHORTFALL" not in by_id(result)
    jan_traced = spec_ledger[JAN]["net"] - march_remittance[1]
    feb_traced = sum(int(row["net_premium_cents"]) for row in missing_policies)
    feb_present = spec_ledger[FEB]["net"] - feb_traced
    for row in missing_policies:
        collected = date.fromisoformat(row["premium_collected_date"])
        assert_finding(
            result, f"REPORTED_NOT_DEPOSITED:{row['policy_ref']}",
            int(row["gross_written_premium_cents"]), (end - collected).days,
        )
    assert_finding(result, "LATE_AND_GONE:2026-01", jan_traced, 29)
    assert "LATE_BUT_PRESENT:2026-01" not in by_id(result)
    assert_finding(result, "LATE_AND_GONE:2026-02", feb_traced, 1)
    assert_finding(result, "LATE_BUT_PRESENT:2026-02", feb_present, 1)
    assert result["position"]["late_and_gone_cents"] == jan_traced + feb_traced
    assert result["position"]["late_but_present_cents"] == feb_present


@pytest.mark.parametrize("extra_payment", [37_000, 139_000])
def test_payments_reduce_the_oldest_unpaid_month_first(
    extra_payment, write_evidence, spec_terms, read_csv, spec_ledger, march_remittance, month_ends
):
    root, verified = write_evidence(MAR)
    end = month_ends[MAR].isoformat()
    bank = root / f"bank-feed/{MAR}.csv"
    header, rows = read_csv(bank.read_bytes())
    insert_final_day_transaction(rows, bank_transaction(
        end, "DEBIT", -extra_payment, "4521", "EXTRA-HARBOR-PAYMENT"
    ))
    rewrite_verified_feed(bank, header, rows)

    advice = root / f"reported/{MAR}/remittance_advice.csv"
    header, rows = read_csv(advice.read_bytes())
    # The MGA's advice overstates the debit and claims it was for March.
    rows.append({
        "payment_date": end,
        "period": MAR,
        "amount_cents": str(extra_payment + 200_000),
        "payee_account_last4": "4521",
        "reference": "EXTRA-HARBOR-PAYMENT",
    })
    rewrite_csv(advice, header, rows)

    january_balance = spec_ledger[JAN]["net"] - march_remittance[1]
    january_unpaid = max(0, january_balance - extra_payment)
    february_unpaid = spec_ledger[FEB]["net"] - max(0, extra_payment - january_balance)
    result = inspect(root, MAR, spec_terms, verified)
    expected_late_ids = {"LATE_BUT_PRESENT:2026-02"}
    assert_finding(result, "LATE_BUT_PRESENT:2026-02", february_unpaid, 1)
    if january_unpaid:
        expected_late_ids.add("LATE_AND_GONE:2026-01")
        assert_finding(result, "LATE_AND_GONE:2026-01", january_unpaid, 29)
    assert {finding_id for finding_id in by_id(result) if finding_id.startswith("LATE_")} == (
        expected_late_ids
    )
    assert result["position"]["overdue_cents"] == january_unpaid + february_unpaid
    assert result["position"]["late_and_gone_cents"] == january_unpaid
    assert result["position"]["late_but_present_cents"] == february_unpaid


def test_scarce_trust_covers_the_oldest_overdue_month_first(
    write_evidence, spec_terms, read_csv, spec_ledger, march_remittance, month_ends
):
    root, verified = write_evidence(MAR)
    path = root / f"bank-feed/{MAR}.csv"
    header, rows = read_csv(path.read_bytes())
    payment_date, payment_amount = march_remittance
    rows = [row for row in rows if row["reference"] != "ADV-0312"]
    for row in rows:
        if row["kind"] == "CLOSING_BALANCE" and row["posted_date"] >= payment_date.isoformat():
            row["amount_cents"] = str(int(row["amount_cents"]) + payment_amount)

    end = month_ends[MAR]
    extra_debit = 11_000_000
    insert_final_day_transaction(rows, bank_transaction(
        end.isoformat(), "DEBIT", -extra_debit, "8822", "EXTRA-MAR-DEBIT"
    ))
    rewrite_verified_feed(path, header, rows)
    advice = root / f"reported/{MAR}/remittance_advice.csv"
    header, _ = read_csv(advice.read_bytes())
    rewrite_csv(advice, header, [])

    position = spec_ledger[MAR]
    trust = position["trust_cents"] + payment_amount - extra_debit
    held = position["held_cents"] + payment_amount
    jan_unpaid, feb_unpaid = (spec_ledger[month]["net"] for month in (JAN, FEB))
    jan_traced = 120_000 - 120_000 * 15 // 100
    jan_present = jan_unpaid - jan_traced
    feb_present = trust - jan_present
    assert 0 < feb_present < feb_unpaid
    feb_gone = feb_unpaid - feb_present
    result = inspect(root, MAR, spec_terms, verified)
    jan_days, feb_days = ((end - spec_ledger[month]["due"]).days for month in (JAN, FEB))
    assert_finding(result, "LATE_AND_GONE:2026-01", jan_traced, jan_days)
    assert_finding(result, "LATE_BUT_PRESENT:2026-01", jan_present, jan_days)
    assert_finding(result, "LATE_AND_GONE:2026-02", feb_gone, feb_days)
    assert_finding(result, "LATE_BUT_PRESENT:2026-02", feb_present, feb_days)
    assert result["position"] == {
        "trust_cents": trust,
        "held_cents": held,
        "gap_cents": held - trust,
        "overdue_cents": jan_unpaid + feb_unpaid,
        "late_and_gone_cents": jan_traced + feb_gone,
        "late_but_present_cents": jan_present + feb_present,
    }


@pytest.mark.parametrize("days_after_end,days_late", [(28, 0), (27, 1)])
def test_overdue_starts_the_day_after_due_date(
    days_after_end, days_late, write_evidence, spec_terms, spec_ledger, month_ends, read_csv
):
    root, verified = write_evidence(FEB)
    # SPEC-AMBIGUOUS: The due interval can vary through terms and a matching account current.
    terms = {**spec_terms, "net_due_days_after_month_end": days_after_end}
    for month in (JAN, FEB):
        path = root / f"reported/{month}/account_current.csv"
        header, rows = read_csv(path.read_bytes())
        rows[0]["due_date"] = (month_ends[month] + timedelta(days=days_after_end)).isoformat()
        rewrite_csv(path, header, rows)

    result = inspect(root, FEB, terms, verified)
    late_ids = {finding_id for finding_id in by_id(result) if finding_id.startswith("LATE_")}
    if days_late == 0:
        assert result["position"]["overdue_cents"] == 0
        assert not late_ids
    else:
        unpaid = spec_ledger[JAN]["net"]
        traced = 120_000 - 120_000 * 15 // 100
        assert result["position"]["overdue_cents"] == unpaid
        assert late_ids == {"LATE_AND_GONE:2026-01", "LATE_BUT_PRESENT:2026-01"}
        assert_finding(result, "LATE_AND_GONE:2026-01", traced, days_late)
        assert_finding(result, "LATE_BUT_PRESENT:2026-01", unpaid - traced, days_late)


def test_inspector_source_imports_only_stdlib():
    script = Path(__file__).resolve().parents[1] / "app/inspector.py"
    source = ast.parse(script.read_text(encoding="utf-8"), filename=str(script))
    for node in ast.walk(source):
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, f"Relative import at {script.name}:{node.lineno}"
            modules = [node.module]
        else:
            continue
        for module in modules:
            assert module.split(".", 1)[0] in sys.stdlib_module_names, (
                f"Non-stdlib import {module!r} at {script.name}:{node.lineno}"
            )


def test_inspector_runs_standalone_and_prints_the_same_json(write_evidence, spec_terms):
    root, verified = write_evidence(MAR)
    script = Path(__file__).resolve().parents[1] / "app/inspector.py"
    run = subprocess.run(
        ["python3", "-I", "-S", str(script), str(root), MAR,
         json.dumps(spec_terms), json.dumps(verified)],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert run.returncode == 0, run.stderr
    assert json.loads(run.stdout) == inspect(root, MAR, spec_terms, verified)
