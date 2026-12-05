import calendar
import csv
import io
import socket
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True)
def prohibit_unit_network(request, monkeypatch):
    if request.path.name == "test_api.py":
        yield
        return

    attempts = []

    def denied(*args, **kwargs):
        attempts.append(True)
        raise AssertionError("Unit tests must run without network access")

    monkeypatch.setattr(socket, "create_connection", denied)
    monkeypatch.setattr(socket, "getaddrinfo", denied)
    monkeypatch.setattr(socket.socket, "connect", denied)
    monkeypatch.setattr(socket.socket, "connect_ex", denied)
    monkeypatch.setattr(socket.socket, "sendto", denied)
    yield
    assert not attempts, "Application attempted network access in a unit test"


@pytest.fixture
def spec_terms():
    return {
        "tenant_id": "harbor",
        "insurer": "Harbor Insurance",
        "mga": "Coastline MGA",
        "commission_bps": 1500,
        "net_due_days_after_month_end": 30,
        "trust_account_last4": "7701",
        "insurer_account_last4": "4521",
        "mga_operating_last4": "3300",
    }


@pytest.fixture(scope="module")
def policy_numbers():
    return {
        "2026-01": range(1, 68),
        "2026-02": range(68, 135),
        "2026-03": range(135, 201),
    }


@pytest.fixture(scope="module")
def month_ends(policy_numbers):
    ends = {}
    for month in policy_numbers:
        first = date.fromisoformat(f"{month}-01")
        ends[month] = first.replace(day=calendar.monthrange(first.year, first.month)[1])
    return ends


@pytest.fixture(scope="module")
def march_remittance(policy_numbers):
    january_net_per_policy = 120_000 - 120_000 * 15 // 100
    deposited_policies = sum(1 for number in policy_numbers["2026-01"] if number != 1)
    return date(2026, 3, 12), deposited_policies * january_net_per_policy


@pytest.fixture(scope="module")
def spec_ledger(policy_numbers, month_ends, march_remittance):
    """Compute the baseline ledger independently of all backend exports."""
    payment_date, payment_amount = march_remittance
    ledger = {}
    trust = held = 0
    for month, numbers in policy_numbers.items():
        gross = len(numbers) * 120_000
        commission = gross * 15 // 100
        net = gross - commission
        deposited = sum(120_000 for number in numbers if number != 1)
        remitted = payment_amount if payment_date.strftime("%Y-%m") == month else 0
        trust += deposited - commission - 30_000 - remitted
        held += net - remitted
        gap = max(0, held - trust)
        due = month_ends[month] + timedelta(days=30)
        ledger[month] = {
            "gross": gross,
            "commission": commission,
            "net": net,
            "due": due,
            "trust_cents": trust,
            "held_cents": held,
            "gap_cents": gap,
        }

    for month, end in month_ends.items():
        payments_left = payment_amount if payment_date <= end else 0
        trust_left = ledger[month]["trust_cents"]
        late_by_period = {}
        for period in sorted(ledger):
            if period > month:
                break
            entry = ledger[period]
            paid = min(entry["net"], payments_left)
            payments_left -= paid
            unpaid = entry["net"] - paid
            if end <= entry["due"] or unpaid == 0:
                continue
            numbers = policy_numbers[period]
            undeposited_net = entry["net"] // len(numbers) if 1 in numbers else 0
            traced = min(unpaid, undeposited_net)
            present = min(unpaid - traced, trust_left)
            trust_left -= present
            late_by_period[period] = (unpaid - present, present)
        total_gone = sum(gone for gone, _ in late_by_period.values())
        total_present = sum(present for _, present in late_by_period.values())
        ledger[month].update(
            overdue_cents=total_gone + total_present,
            late_and_gone_cents=total_gone,
            late_but_present_cents=total_present,
            late_by_period=late_by_period,
        )
    return ledger


@pytest.fixture(scope="module")
def literal_ledger():
    # Section 2, in table order: gross, commission, net, trust, held, gone.
    table = {
        "2026-01": (8_040_000, 1_206_000, 6_834_000, 6_684_000, 6_834_000, 150_000),
        "2026-02": (8_040_000, 1_206_000, 6_834_000, 13_488_000, 13_668_000, 180_000),
        "2026-03": (7_920_000, 1_188_000, 6_732_000, 13_458_000, 13_668_000, 210_000),
    }
    columns = ("gross", "commission", "net", "trust_cents", "held_cents", "gap_cents")
    ledger = {month: dict(zip(columns, row)) for month, row in table.items()}
    ledger["2026-01"].update(due=date(2026, 3, 2))
    ledger["2026-02"].update(due=date(2026, 3, 30))
    ledger["2026-03"].update(due=date(2026, 4, 30))
    for month, (overdue, gone, present) in {
        "2026-01": (0, 0, 0),
        "2026-02": (0, 0, 0),
        "2026-03": (6_936_000, 102_000, 6_834_000),
    }.items():
        ledger[month].update(
            overdue_cents=overdue,
            late_and_gone_cents=gone,
            late_but_present_cents=present,
        )
    return ledger


@pytest.fixture
def read_csv():
    def read(data):
        reader = csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""))
        return reader.fieldnames, list(reader)

    return read


@pytest.fixture
def write_evidence(tmp_path, policy_numbers, monkeypatch):
    from app.demo_data import month_files

    monkeypatch.delenv("BANK_FEED_KEY", raising=False)

    def write(as_of):
        verified = []
        for month in policy_numbers:
            if month > as_of:
                break
            for relative, data in month_files(month).items():
                path = tmp_path / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            verified.append(f"bank-feed/{month}.csv")
        return tmp_path, verified

    return write
