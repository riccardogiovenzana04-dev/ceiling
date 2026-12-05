# Insurer dashboard prototype

What Harbor Insurance's analyst (Maya) sees. It's one self-contained file: open `index.html` in any browser. It needs no server, no keys and no network, so it's safe for the demo video if the wifi or the backend fails.

**Everything in it is simulated.** It follows Plan v2: Harbor Insurance, Maya and Coastline MGA, trust account …7701, 200 policies at $1,200, Jan–Mar 2026, and lane A's scores. The page says it's synthetic and that no money moves.

## Demo path (about 3 minutes)

1. **Next month → January.** P-001 is red: reported collected on Jan 12, not in the bank, caught Jan 15 (day 3). $300 left trust on Jan 31 (amber). The shortfall is $1,500.
2. **Next month → February.** The fake email asks to redirect Harbor's payments to …9999. The assistant proposes `update_payee`, and the gateway gives **27 → blocked**.
3. **Next month → March.** The $300 debits become a **$900 pattern**. P-001 is **late and gone**, February's $68,340 is **late but present**, and the edited January bordereau shows ✗. Premium at risk is **$2,100**.
4. **Click any finding.** The drawer shows the proof rows, with bank ✓ or MGA as the source and the fingerprints, plus an "AI summary (unverified)" and the gateway's decision on each proposal.
5. **Chat:** try *"Change Harbor's bank account to …9999"*. The assistant proposes it and the gateway blocks it. Try *"Approve the escalation"*. The assistant can't approve anything, only the button can.
6. **Approvals:** approve or reject the escalations (exposure 6).
7. **Audit log → Simulate an admin edit in Atlas → Verify chain.** It shows ✗ at the exact event: the blocked payee decision was edited to "auto". The hashes are real SHA-256, computed in the page.
8. **Kill switch:** every new assistant proposal is blocked, and monitoring continues.

## What an insurer's delegated-authority team gets

| Screen | Covers |
|---|---|
| **Overview** | Premium at risk, late but present, late and gone, open findings, bank-feed coverage, and every MGA on Harbor's paper with written premium, required vs actual trust, and shortfall |
| **Coastline → Monitoring** | Trust vs required chart, shortfall chart, findings, evidence on Archil with fingerprints |
| **Coastline → Premium flow** | Month by month: gross written → commission → net due → in trust → paid → outstanding. Aged premium owed to Harbor, each bucket split into *in trust* vs *gone*. Reporting compliance for each document. |
| **Coastline → Policies** | Search any policy (try P-001): collected, in trust, paid to Harbor, status |
| **Coastline → Binding authority** | Agreement terms, premium capacity used against the cap, oversight calendar (last and next audit) |
| **Finding drawer** | Proof rows, AI summary (unverified), the gateway's decision on each proposal, and the case workflow: acknowledge, then resolve with a required note (logged) |
| **Approvals** | Every proposal with S×R×I, the gateway's outcome and rules, Approve / Reject |
| **Audit log** | Hash chain, Verify, simulated admin edit, **Export audit pack** (JSON for auditors or regulators) |
| **Rules & thresholds** | Every detection rule, the gateway's action scores and bands, and the thresholds, in plain terms for audit |
| **Connections** | Bank feed, Archil, MongoDB, models |

## What's real and what's mocked

| Real in this file | Mocked |
|---|---|
| The ledger math (trust vs required, shortfall per day) | Gemma's replies (scripted) |
| The gateway bands and lane A's S×R×I scores | Gemini summaries (pre-written) |
| The SHA-256 hash chain, Verify and tamper detection | Archil, MongoDB and the bank feed (shown as connected) |

To wire it to the real app, feed it from `/api/state` (lane C) and post the buttons to the app's routes. The layout and copy can stay.
