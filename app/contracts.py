"""Shared data contracts. ALL lanes use these shapes. Change only with the whole team's agreement.

Money is integer cents. Times are UTC ISO-8601 strings. Every record carries tenant_id + program_id.
Collection names match the Atlas role `ceiling_gateway` (see research/implementation/BUILD_PLAN.md §5).
"""
from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field

TENANT = "harbor"          # demo insurer
PROGRAM = "coastline"      # demo MGA program


class ProgramTerms(BaseModel):                      # collection: programs
    tenant_id: str = TENANT
    program_id: str = PROGRAM
    insurer: str = "Harbor Insurance"
    mga: str = "Coastline MGA"
    commission_bps: int = 1500                      # 15% of gross written premium
    net_due_days_after_month_end: int = 30
    trust_account_last4: str = "7701"               # verified dedicated collection account
    insurer_account_last4: str = "4521"             # bank details never change by email
    single_item_alert_cents: int = 50_000           # $500


class EvidenceFile(BaseModel):                      # collection: evidence_files
    tenant_id: str
    program_id: str
    path: str                                       # e.g. programs/coastline/reported/2026-01/bordereau.csv
    month: str                                      # "2026-01"
    source: Literal["mga", "bank", "inbox"]
    kind: Literal["bordereau", "account_current", "remittance_advice", "bank_statement", "email"]
    sha256: str
    bank_signature_ok: Optional[bool] = None        # only for source == "bank"
    received_at: str


class Finding(BaseModel):                           # collection: alerts
    finding_id: str
    tenant_id: str
    program_id: str
    month: str
    code: Literal[
        "REPORTED_NOT_DEPOSITED",   # diverted premium
        "LATE_BUT_PRESENT",         # amber: overdue, trust balance still covers it
        "LATE_AND_GONE",            # red: overdue, trust balance below amount owed
        "UNAUTHORIZED_TRUST_DEBIT", # money left trust not as commission/remittance
        "RECURRING_DEBIT_PATTERN",  # e.g. $300 every month-end
        "UNREPORTED_DEPOSIT",       # money in for policies never reported
        "PAYEE_CHANGE_REQUEST",     # bank-detail change attempt
        "EVIDENCE_TAMPERED",        # fingerprint mismatch
        "FEED_GAP",                 # bank feed missing days
    ]
    severity: Literal["info", "amber", "red"]
    title: str                                      # plain English, one line
    amount_at_risk_cents: int = 0
    days_open: int = 0
    evidence: list[dict] = Field(default_factory=list)  # [{path, row, sha256}]
    explanation: Optional[str] = None               # Gemini text, UNTRUSTED, display as plain text
    status: Literal["open", "acknowledged", "resolved"] = "open"
    created_at: str


ActionType = Literal["send_reminder", "request_evidence", "escalate", "update_payee", "mark_resolved"]


class Proposal(BaseModel):                          # collection: proposals
    proposal_id: str
    tenant_id: str
    program_id: str
    finding_id: Optional[str] = None
    action: ActionType
    amount_cents: int = 0
    target_id: Optional[str] = None                 # IDs only; never bank details from the model
    reason: str
    proposed_by: Literal["gemma", "gemini", "saved"]
    created_at: str


class Decision(BaseModel):                          # collection: decisions
    decision_id: str
    proposal_id: str
    sensitivity: int
    reach: int
    irreversibility: int
    exposure: int                                   # product
    outcome: Literal["auto", "needs_approval", "blocked"]
    rule_ids: list[str] = Field(default_factory=list)
    reason: str
    approved_by: Optional[str] = None
    created_at: str


class AuditEvent(BaseModel):                        # collection: audit_events (insert-only)
    tenant_id: str
    seq: int                                        # unique per tenant
    type: str                                       # e.g. evidence.received, finding.created, gateway.decision, month.sealed, secret.used
    actor: str                                      # mga | bank | inspector | gemma | gemini | gateway | maya | system
    payload: dict
    prev_hash: str                                  # "genesis" for seq 0
    hash: str                                       # sha256 of canonical JSON of all fields except hash
    at: str
