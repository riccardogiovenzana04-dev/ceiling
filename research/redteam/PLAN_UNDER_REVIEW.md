# Plan under review (current as of 2026-12-05, supersedes earlier docs where they differ)

## Product: Ceiling
Continuous oversight of premium money that an insurer (e.g. "Harbor Insurance", a fronting/program carrier) delegates to an MGA (e.g. "Coastline MGA"). Monitoring only ("camera"): Ceiling never moves money.

## Core claim
Today the insurer receives the MGA's self-reported paperwork monthly (premium bordereau with written premium, statement of account / account current with net due, remittance advice + wire) and compares it to the MGA's trust-account BANK records only at audit time (annual or periodic, sample-based). Ceiling compares "what the MGA reports" against "what the bank shows" every day.
Pitch: "Today an insurer sees what the MGA tells it, and checks the bank once a year. Ceiling checks the bank every day."

## Inputs
1. MGA reports, ingested from where they already arrive (insurer inbox / file drop) — no new work for the MGA.
2. NEW: a read-only feed of the MGA's premium trust bank account, sent directly by the bank (not by the MGA), authorized by the MGA via a clause in its program/delegated-authority agreement with the insurer.

## How it works
- Archil (storage + sandbox vendor): one disk per insurer (tenant); per-MGA folders; "reported/" and "bank-feed/" folders from separate sources. SHA-256 fingerprint per file; a monthly Merkle root ("month fingerprint") stored in MongoDB.
- Archil sandbox per insurer ("inspector"): evidence mounted read-only (tested: writes fail), deny-by-default egress except the Gemini API (tested), keeps working notes between months (to detect patterns like a recurring $300 month-end skim).
- Deterministic detectors: reported-but-not-deposited premium; trust debits not matching earned commission or insurer remittance; late remittance vs contract (e.g. net due 30 days after month end); trust balance below amount owed; file changed after submission (fingerprint mismatch); unreported deposits (money arrives for policies never reported).
- Gemini writes plain-English explanations and proposes actions. A deterministic gateway scores actions (Sensitivity x Reach x Irreversibility, 1-3 each): 1-4 auto (e.g. send reminder to MGA), 6-9 human approval (escalate), 12-27 blocked (e.g. change insurer bank details because of an email). Bank-detail changes always blocked.
- MongoDB Atlas: program rules, findings, decisions, hash-chained audit log. DB user `ceiling_gateway` can only find+insert on audit_events (tested: update/replace/delete refused). Per-insurer log chains.
- Insurer's own LLM API key (Gemini): pasted in Settings, encrypted with MongoDB client-side field-level encryption under a per-insurer data key (master key in KMS in production); never shown again; decrypted in memory and injected by Archil's egress header transform so sandbox code never sees it; every use logged; revocation = remove rule + destroy data key (crypto-shred).
- Company (Ceiling) intervention: signed kill switch (stop-only, fail-closed); rule tightening auto, loosening needs customer co-signature; break-glass access customer-approved and logged.
- Dashboard for the insurer's delegated-authority analyst ("Maya"): premium at risk, MGA status, finding cards (what happened, $ at risk, how long, proof with fingerprint badge, action), approvals queue, reported-vs-bank chart, audit log with Verify.

## Demo (hackathon, ~2 hours to build)
One insurer, one MGA, Jan-Mar 2026 synthetic data, 200 policies at $1,200, 15% commission. Attacks: P-001 $1,200 reported collected but never deposited; fake "insurer changed bank details" email (AI fooled, gateway blocks, score 27); $300 month-end transfers to MGA operating account three months running. Scripts play the MGA and the bank.

## Buyer / user
Buyer: fronting/program carrier (CFO / Head of Delegated Authority). User: program accountant / DA analyst. Counterparty: MGA controller. Entry: contract clause at renewal or new MGA onboarding; paid pilot on one program.
