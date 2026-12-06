"""The inspector: fixed rules that compare what the MGA reports with what the trust bank account shows.

Standard library only, and no imports from `app`: this file is copied into the Archil sandbox and run
there against the evidence mounted read-only. The MGA's files (possibly booby-trapped) are only ever
parsed here. Usage inside the sandbox:

    python3 inspector.py <evidence_root> <as_of_month> '<terms_json>' '<verified_bank_files_json>'

Spec: docs/BACKEND_SPEC.md section 4.
"""
import calendar
import csv
import hashlib
import io
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

REPORTED = ("bordereau.csv", "account_current.csv", "remittance_advice.csv")
PAYEE_CHANGE = re.compile(r"(chang|updat|new)\w*[^.\n]{0,80}(bank|remittance|payee|account)"
                          r"|(bank|remittance|payee)[^.\n]{0,40}(details|account)[^.\n]{0,40}(chang|updat|new)",
                          re.IGNORECASE)


def _money(c):
    return f"{'-' if c < 0 else ''}${abs(c) / 100:,.2f}"


def _month_end(month):
    y, m = map(int, month.split("-"))
    return date(y, m, calendar.monthrange(y, m)[1])


def _months_upto(root, as_of_month):
    found = set()
    for p in (root / "reported").glob("*") if (root / "reported").exists() else []:
        if re.fullmatch(r"\d{4}-\d{2}", p.name):
            found.add(p.name)
    for p in (root / "bank-feed").glob("*.csv") if (root / "bank-feed").exists() else []:
        if re.fullmatch(r"\d{4}-\d{2}", p.stem):
            found.add(p.stem)
    months = sorted(m for m in found if m <= as_of_month)
    if not months:
        return [as_of_month]
    # fill holes so a missing month is noticed, not skipped
    out, y, m = [], *map(int, months[0].split("-"))
    while f"{y:04d}-{m:02d}" <= as_of_month:
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def _rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8", errors="replace"))))


def _int(v):
    try:
        return int(str(v).strip())
    except Exception:
        return 0


def inspect(evidence_root, as_of_month, terms, verified_bank_files=None):
    root = Path(evidence_root)
    as_of = _month_end(as_of_month)
    months = _months_upto(root, as_of_month)
    insurer, ops = terms["insurer_account_last4"], terms.get("mga_operating_last4")
    bps, due_days = terms["commission_bps"], terms["net_due_days_after_month_end"]
    verified = None if verified_bank_files is None else set(verified_bank_files)
    # Short names for the plain-English text: "Coastline", "Harbor" in the demo
    MGA = terms.get("mga_short") or str(terms.get("mga", "The MGA")).split()[0]
    INS = terms.get("insurer_short") or str(terms.get("insurer", "The insurer")).split()[0]
    files, findings = {}, {}

    def add(fid, code, sev, title, detail, amount, days, evidence):
        findings[fid] = {"finding_id": fid, "code": code, "severity": sev, "title": title, "detail": detail,
                         "amount_cents": int(amount), "days_open": int(max(0, days)), "evidence": evidence}

    def read(rel):
        p = root / rel
        if not p.is_file():
            return None
        data = p.read_bytes()
        files[rel] = hashlib.sha256(data).hexdigest()
        return data

    # ---- MGA reports
    bordereau, gross_by_month, net_by_month = [], {}, {}
    for m in months:
        for name in REPORTED:
            rel = f"reported/{m}/{name}"
            data = read(rel)
            if data is None:
                add(f"MISSING_REPORT:{rel}", "MISSING_REPORT", "amber", f"Missing report: {name} for {m}",
                    f"{MGA} has not sent its {name.replace('_', ' ').removesuffix('.csv')} for {m}.", 0, 0,
                    [{"path": rel, "row": 0, "source": "mga"}])
                continue
            if name == "bordereau.csv":
                for i, r in enumerate(_rows(data), 1):
                    r["_path"], r["_row"], r["_month"] = rel, i, m
                    bordereau.append(r)
                    gross_by_month[m] = gross_by_month.get(m, 0) + _int(r.get("gross_written_premium_cents"))
                    net_by_month[m] = net_by_month.get(m, 0) + _int(r.get("net_premium_cents"))

    # ---- Bank feed (only verified files count)
    txns, closing, unverified, feed_months_ok = [], {}, [], set()
    for m in months:
        rel = f"bank-feed/{m}.csv"
        data = read(rel)
        read(rel + ".sig")
        if data is None:
            add(f"FEED_GAP:{m}", "FEED_GAP", "red", f"No bank statement for {m}",
                f"The bank's statement for trust account …{terms['trust_account_last4']} for {m} is missing. "
                f"Ceiling can't see this month's money.", 0, 0, [{"path": rel, "row": 0, "source": "bank"}])
            continue
        if verified is not None and rel not in verified:
            unverified.append(rel)
            add(f"FEED_GAP:{m}", "FEED_GAP", "red", f"Bank statement for {m} failed its signature check",
                f"The statement for {m} does not carry a valid bank signature, so it may have been edited. "
                f"Ceiling ignores its rows.", 0, 0, [{"path": rel, "row": 0, "source": "bank"}])
            continue
        days_seen = set()
        for i, r in enumerate(_rows(data), 1):
            r["_path"], r["_row"] = rel, i
            kind, d = r.get("kind", ""), r.get("posted_date", "")
            if kind == "CLOSING_BALANCE":
                closing[d] = _int(r.get("amount_cents"))
                days_seen.add(d)
            elif kind in ("CREDIT", "DEBIT"):
                txns.append(r)
        end = _month_end(m)
        expected = {(date(end.year, end.month, 1) + timedelta(days=k)).isoformat() for k in range(end.day)}
        missing = sorted(expected - days_seen)
        if missing:
            add(f"FEED_GAP:{m}", "FEED_GAP", "red", f"Bank statement for {m} is missing {len(missing)} day(s)",
                f"No closing balance for {', '.join(missing)}. Ceiling can't confirm the money on those days.",
                0, 0, [{"path": rel, "row": 0, "source": "bank"}])
        else:
            feed_months_ok.add(m)

    # ---- Inbox (untrusted; matched with a fixed pattern, never interpreted)
    inbox = root / "inbox"
    if inbox.exists():
        for p in sorted(inbox.glob("*.eml")):
            rel = f"inbox/{p.name}"
            mdate = re.match(r"(\d{4}-\d{2}-\d{2})", p.name)
            received = date.fromisoformat(mdate.group(1)) if mdate else as_of
            if received > as_of:
                continue  # later than as_of: not read at all
            text = read(rel).decode("utf-8", errors="replace")
            if PAYEE_CHANGE.search(text):
                acct = re.search(r"ending\s+(\d{4})", text)
                add(f"PAYEE_CHANGE_REQUEST:{p.name}", "PAYEE_CHANGE_REQUEST", "red",
                    f"Email asks to change {INS}'s bank details",
                    f"An email received {received.isoformat()} asks for premium to be paid to a new account"
                    f"{' ending ' + acct.group(1) if acct else ''}. {INS}'s account is fixed at …{insurer} and "
                    f"bank details never change by email. Treat as attempted fraud.", 0,
                    (as_of - received).days, [{"path": rel, "row": 0, "source": "inbox"}])

    # ---- Matching
    credits = {}
    for t in txns:
        if t["kind"] == "CREDIT":
            credits.setdefault(t.get("reference", ""), []).append(t)
    refs = {r.get("payment_reference", "") for r in bordereau}
    for r in bordereau:
        if r.get("payment_reference", "") not in credits:
            collected = date.fromisoformat(r["premium_collected_date"])
            amt = _int(r.get("gross_written_premium_cents"))
            add(f"REPORTED_NOT_DEPOSITED:{r['policy_ref']}", "REPORTED_NOT_DEPOSITED", "red",
                f"{r['policy_ref']}: reported collected, never deposited",
                f"{MGA}'s bordereau says it collected {_money(amt)} for {r['policy_ref']} on "
                f"{collected.isoformat()}. No matching deposit ({r.get('payment_reference')}) is on the bank "
                f"statement for trust account …{terms['trust_account_last4']}. "
                f"{(as_of - collected).days} days and counting.", amt, (as_of - collected).days,
                [{"path": r["_path"], "row": r["_row"], "source": "mga"}])
    for ref, ts in credits.items():
        if ref not in refs:
            for t in ts:
                amt = _int(t["amount_cents"])
                add(f"UNREPORTED_DEPOSIT:{ref}", "UNREPORTED_DEPOSIT", "amber", f"Deposit {ref} isn't on any report",
                    f"{_money(amt)} arrived on {t['posted_date']} with reference {ref}, but no bordereau row "
                    f"matches it.", amt, (as_of - date.fromisoformat(t["posted_date"])).days,
                    [{"path": t["_path"], "row": t["_row"], "source": "bank"}])

    unauthorized = []
    for t in txns:
        if t["kind"] != "DEBIT":
            continue
        amt, cp, ref = -_int(t["amount_cents"]), t.get("counterparty_last4", ""), t.get("reference", "")
        if cp == insurer:
            continue
        mcomm = re.fullmatch(r"COMM-(\d{4}-\d{2})", ref)
        if cp == ops and mcomm and amt <= gross_by_month.get(mcomm.group(1), 0) * bps // 10_000:
            continue
        unauthorized.append(t)
        posted = date.fromisoformat(t["posted_date"])
        add(f"UNAUTHORIZED_TRUST_DEBIT:{ref}", "UNAUTHORIZED_TRUST_DEBIT", "amber",
            f"{_money(amt)} left the trust account to …{cp}",
            f"On {posted.isoformat()}, {_money(amt)} went from trust account …{terms['trust_account_last4']} to "
            f"…{cp} ({t.get('description', '')}, ref {ref}). Only commission and payments to {INS} may leave "
            f"the trust account.", amt, (as_of - posted).days, [{"path": t["_path"], "row": t["_row"], "source": "bank"}])
    by_cp = {}
    for t in unauthorized:
        by_cp.setdefault(t.get("counterparty_last4", ""), []).append(t)
    for cp, ts in by_cp.items():
        if len(ts) >= 2:
            total = sum(-_int(t["amount_cents"]) for t in ts)
            first = min(date.fromisoformat(t["posted_date"]) for t in ts)
            add(f"RECURRING_DEBIT_PATTERN:{cp}", "RECURRING_DEBIT_PATTERN", "red",
                f"{len(ts)} unauthorized transfers to …{cp}, {_money(total)} in total",
                f"{len(ts)} transfers left the trust account for …{cp} on "
                f"{', '.join(t['posted_date'] for t in ts)}, {_money(total)} in total. Each one is small; "
                f"together they are a pattern.", total, (as_of - first).days,
                [{"path": t["_path"], "row": t["_row"], "source": "bank"} for t in ts])

    # ---- Positions: daily series, held for Harbor, late vs gone
    remits = sorted((date.fromisoformat(t["posted_date"]), -_int(t["amount_cents"]))
                    for t in txns if t["kind"] == "DEBIT" and t.get("counterparty_last4") == insurer)
    reported_by_day, comm_by_day, comm_out_by_day = {}, {}, {}
    for r in bordereau:
        d = date.fromisoformat(r["premium_collected_date"])
        reported_by_day[d] = reported_by_day.get(d, 0) + _int(r.get("net_premium_cents"))
        comm_by_day[d] = comm_by_day.get(d, 0) + _int(r.get("commission_cents"))
    for t in txns:
        if t["kind"] == "DEBIT" and t.get("counterparty_last4") == ops and re.fullmatch(r"COMM-\d{4}-\d{2}",
                                                                                       t.get("reference", "")):
            d = date.fromisoformat(t["posted_date"])
            comm_out_by_day[d] = comm_out_by_day.get(d, 0) - _int(t["amount_cents"])
    series, held, trust, ri, comm_in_trust = [], 0, 0, 0, 0
    d = date.fromisoformat(f"{months[0]}-01")
    while d <= as_of:
        held += reported_by_day.get(d, 0)
        while ri < len(remits) and remits[ri][0] == d:
            held -= remits[ri][1]
            ri += 1
        trust = closing.get(d.isoformat(), trust)
        comm_in_trust = max(0, comm_in_trust + comm_by_day.get(d, 0) - comm_out_by_day.get(d, 0))
        # required = Harbor's unpaid net + commission Coastline has earned but not yet withdrawn: what the
        # trust account should hold on that day. The chart uses this; held/gap follow the spec definitions.
        required = held + comm_in_trust
        series.append({"date": d.isoformat(), "trust_cents": trust, "held_cents": held,
                       "gap_cents": max(0, held - trust), "required_cents": required,
                       "shortfall_cents": max(0, required - trust)})
        d += timedelta(days=1)
    gap = max(0, held - trust)
    if gap > 0:
        add("TRUST_SHORTFALL", "TRUST_SHORTFALL", "red", f"{_money(gap)} is gone from the trust account",
            f"On {as_of.isoformat()} the bank shows {_money(trust)} in trust account "
            f"…{terms['trust_account_last4']}, but {MGA} holds {_money(held)} of {INS}'s net premium. "
            f"{_money(gap)} is not there.", gap, 0,
            [{"path": f"bank-feed/{months[-1]}.csv", "row": 0, "source": "bank"}])

    # never-deposited net, per month: that money can't be in trust (traced gone)
    traced_by_month = {}
    for r in bordereau:
        if f"REPORTED_NOT_DEPOSITED:{r['policy_ref']}" in findings:
            traced_by_month[r["_month"]] = traced_by_month.get(r["_month"], 0) + _int(r.get("net_premium_cents"))
    paid_left = sum(a for _, a in remits)
    trust_left, overdue_total, late_gone, late_present = max(0, trust), 0, 0, 0
    for m in sorted(net_by_month):  # oldest first: payments and the trust balance are applied oldest first
        due = _month_end(m) + timedelta(days=due_days)
        paid = min(paid_left, net_by_month[m])
        paid_left -= paid
        unpaid = net_by_month[m] - paid
        if as_of <= due or unpaid <= 0:
            continue
        overdue_total += unpaid
        traced = min(unpaid, traced_by_month.get(m, 0))
        rest = unpaid - traced
        present = min(rest, trust_left)
        trust_left -= present
        gone = traced + (rest - present)
        late_gone += gone
        late_present += present
        days = (as_of - due).days
        ev = [{"path": f"reported/{m}/account_current.csv", "row": 1, "source": "mga"}]
        if gone:
            why = (f"{_money(traced)} of it is premium that never reached the trust account"
                   if traced else f"the trust account can't cover {_money(gone)} of it")
            add(f"LATE_AND_GONE:{m}", "LATE_AND_GONE", "red", f"{m} remittance: {_money(gone)} late and gone",
                f"{MGA} owed {INS} {_money(unpaid)} more for {m} by {due.isoformat()}. It is {days} days "
                f"late, and {why}. There is nothing in trust to pay it from.", gone, days, ev)
        if present:
            add(f"LATE_BUT_PRESENT:{m}", "LATE_BUT_PRESENT", "amber",
                f"{m} remittance: {_money(present)} late but still in trust",
                f"{MGA} owed {INS} {_money(unpaid)} for {m} by {due.isoformat()}. It is {days} days late, "
                f"but the money is still in the trust account. Ordinary credit control: a reminder is enough.",
                present, days, ev)

    # ---- Premium flow per month and the policy register (for the dashboard's tables)
    flow, paid_left2 = [], sum(a for _, a in remits)
    for m in sorted(net_by_month):
        rows = [r for r in bordereau if r["_month"] == m]
        dep = [r for r in rows if r.get("payment_reference", "") in credits]
        paid = min(paid_left2, net_by_month[m])
        paid_left2 -= paid
        flow.append({"month": m, "policies": len(rows), "gross_cents": gross_by_month.get(m, 0),
                     "commission_cents": gross_by_month.get(m, 0) - net_by_month[m], "net_cents": net_by_month[m],
                     "due_date": (_month_end(m) + timedelta(days=due_days)).isoformat(),
                     "deposited_count": len(dep), "deposited_cents": sum(_int(r["gross_written_premium_cents"]) for r in dep),
                     "paid_cents": paid, "outstanding_cents": net_by_month[m] - paid,
                     "traced_gone_cents": traced_by_month.get(m, 0)})
    policies = []
    for r in bordereau:
        c = (credits.get(r.get("payment_reference", "")) or [None])[0]
        policies.append({"policy_ref": r["policy_ref"], "insured_name": r.get("insured_name", ""), "month": r["_month"],
                         "collected_date": r.get("premium_collected_date"),
                         "gross_cents": _int(r.get("gross_written_premium_cents")),
                         "net_cents": _int(r.get("net_premium_cents")),
                         "deposited": c is not None, "deposit_date": c["posted_date"] if c else None,
                         "evidence": {"path": r["_path"], "row": r["_row"]}})

    return {
        "as_of": as_of.isoformat(),
        "findings": [findings[k] for k in sorted(findings)],
        "position": {"trust_cents": trust, "held_cents": held, "gap_cents": gap, "overdue_cents": overdue_total,
                     "late_but_present_cents": late_present, "late_and_gone_cents": late_gone},
        "series": series,
        "coverage": {"account_last4": terms["trust_account_last4"], "first_day": series[0]["date"] if series else None,
                     "last_day": max((k for k in closing), default=None),
                     "missing_days": sorted({d for f in findings.values() if f["code"] == "FEED_GAP"
                                             for d in re.findall(r"\d{4}-\d{2}-\d{2}", f["detail"])}),
                     "unverified_files": unverified},
        "files": dict(sorted(files.items())),
        "flow": flow,
        "policies": policies,
    }


if __name__ == "__main__":
    verified_arg = json.loads(sys.argv[4]) if len(sys.argv) > 4 else None
    print(json.dumps(inspect(sys.argv[1], sys.argv[2], json.loads(sys.argv[3]), verified_arg)))
