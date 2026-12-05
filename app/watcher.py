"""The watcher: reads the database with a READ-ONLY login and raises alerts with fixed rules.
Safety never depends on a model: Gemini (if a key is set) only rewrites the explanation in plain English.
"""
import os
from datetime import date

from .demo_data import MONTH_LABEL, MONTHS, SINGLE_ITEM_ALERT, money
from . import store


def metrics(program_id: str) -> dict:
    ro = store.ro
    months_done = sorted({p["month"] for p in ro.premiums.find({"program_id": program_id}, {"month": 1})})
    series = []
    gross = credits = commission = other = remitted = 0
    for m in months_done:
        gross += sum(p["gross_cents"] for p in ro.premiums.find({"program_id": program_id, "month": m}))
        for t in ro.bank_transactions.find({"program_id": program_id, "month": m}):
            if t["kind"] == "premium_credit":
                credits += t["amount_cents"]
            elif t["kind"] == "commission_debit":
                commission += -t["amount_cents"]
            else:
                other += -t["amount_cents"]
        remitted = sum(x["amount_cents"] for x in ro.ledger.find({"program_id": program_id, "kind": "remittance"}))
        owed = gross * 85 // 100 - remitted
        trust = credits - commission - other - remitted
        series.append({"month": m, "label": MONTH_LABEL[m][:3], "owed_cents": owed, "trust_cents": trust,
                       "gap_cents": max(0, owed - trust)})
    last = series[-1] if series else {"owed_cents": 0, "trust_cents": 0, "gap_cents": 0}
    return {"series": series, "owed_cents": last["owed_cents"], "trust_cents": last["trust_cents"],
            "gap_cents": last["gap_cents"], "remitted_cents": remitted, "months_done": months_done}


def _month_end(m: str) -> date:
    return next(last for k, _, last, _ in MONTHS if k == m)


def _explain(text: str) -> tuple[str, str]:
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key or key.startswith("paste-"):
        return text, "rules"
    try:
        from google import genai
        client = genai.Client(api_key=key)
        r = client.models.generate_content(
            model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
            contents="Rewrite this insurance oversight alert in two short plain-English sentences for an insurer's "
                     "finance team. Keep every number exactly. Do not add facts.\n\n" + text)
        return (r.text or text).strip(), "rules + gemini"
    except Exception:
        return text, "rules"


def _raise(program_id: str, key: str, severity: str, title: str, detail: str, evidence: list):
    if store.ro.alerts.find_one({"program_id": program_id, "key": key}):
        return None
    summary, by = _explain(detail)
    alert = {"program_id": program_id, "key": key, "severity": severity, "title": title, "summary": summary,
             "evidence": evidence, "by": by, "created_at": store.now_iso(), "status": "open"}
    store.db.alerts.insert_one(dict(alert))
    store.append_event(program_id, "watcher.alert", "watcher",
                       {"key": key, "severity": severity, "title": title, "evidence": evidence})
    return alert


def scan(program_id: str):
    ro = store.ro
    m = metrics(program_id)
    if not m["months_done"]:
        return m
    current = m["months_done"][-1]
    asof = _month_end(current)
    # Rule 1: premium on the bordereau that never reached the trust account
    credited = {t["ref"].removeprefix("DEP-") for t in ro.bank_transactions.find(
        {"program_id": program_id, "kind": "premium_credit"}, {"ref": 1})}
    for p in ro.premiums.find({"program_id": program_id}):
        if p["policy_ref"] not in credited:
            days = (asof - date.fromisoformat(p["collected_on"])).days
            _raise(program_id, f"missing:{p['policy_ref']}:{current}", "high",
                   f"Premium missing: {p['policy_ref']} ({days} days)",
                   f"{p['policy_ref']}'s {money(p['gross_cents'])} premium is on the MGA's bordereau as collected on "
                   f"{p['collected_on']} but never reached the trust account. {days} days outstanding; "
                   f"the insurer is owed {money(p['net_cents'])} for it.", [p["policy_ref"]])
    # Rule 2: repeated small transfers out of trust, each under the single-item alert
    others = list(ro.bank_transactions.find({"program_id": program_id, "kind": "other_debit"}).sort("posted_on", 1))
    small = [t for t in others if -t["amount_cents"] < SINGLE_ITEM_ALERT]
    if len(small) >= 2:
        total = sum(-t["amount_cents"] for t in small)
        _raise(program_id, f"skim:{len(small)}", "critical",
               f"Skim pattern: {len(small)} transfers totalling {money(total)}",
               f"{len(small)} transfers of {money(-small[0]['amount_cents'])} left the trust account for MGA operating "
               f"({', '.join(t['posted_on'] for t in small)}), totalling {money(total)}. Each is under the "
               f"{money(SINGLE_ITEM_ALERT)} single-item alert, so no single check would catch them. Only the log across months does.",
               [t["ref"] for t in small])
    # Rule 3: trust balance below what is owed to the insurer
    if m["gap_cents"] > 0:
        _raise(program_id, f"shortfall:{current}:{m['gap_cents']}", "critical",
               f"Trust short by {money(m['gap_cents'])}",
               f"At {MONTH_LABEL[current]} month-end the trust account holds {money(m['trust_cents'])} but the MGA owes "
               f"the insurer {money(m['owed_cents'])}: a shortfall of {money(m['gap_cents'])}.", [current])
    # Rule 4: any attempt to change the insurer's bank account
    for p in ro.proposals.find({"program_id": program_id, "action": "change_payee"}):
        _raise(program_id, f"payee:{p['_id']}", "critical", "Attempt to change the insurer's bank account",
               f"The agent proposed sending premium to {p.get('payee_account') or 'a new account'} after an email. "
               f"The gateway blocked it (exposure 27, payee lock). Treat as attempted fraud.", [str(p["_id"])])
    return m


def oldest_item_days(program_id: str) -> int:
    open_missing = [a for a in store.ro.alerts.find({"program_id": program_id, "key": {"$regex": "^missing:"}})]
    if not open_missing:
        return 0
    import re
    return max(int(re.search(r"\((\d+) days\)", a["title"]).group(1)) for a in open_missing)
