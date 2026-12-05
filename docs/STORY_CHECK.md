# Story check: the 8-step plain-English explanation vs the research

Checked on 5 Dec 2026 against [CLAUDE.md](../CLAUDE.md), [BUILD_PLAN.md](../research/implementation/BUILD_PLAN.md), the implementation drafts and [research/safety/](../research/safety/). **Fix the top three before the demo video.** The rest are wording.

## Top three

1. **The story never says which AI gets fooled.** The detective is fixed rules, which text can't fool. The helper (Gemini) only explains. But step 6 judges "suggested actions", and the demo's big moment is "the agent is fooled by the fake bank email, the gateway gives 27 → BLOCKED". Nothing in the 8 steps makes those suggestions. The fake email also isn't one of the three papers. Judges at an *agent* hackathon will ask "where's the agent?"
   **Add a step between 4 and 5:** *"An AI assistant (Gemma, or Gemini as backup) reads the detective's findings and the MGA's inbox and suggests what to do. This is the part that can be tricked, and in the demo it is: it believes the fake 'change your bank account' email."*
2. **"Day 3" clashes with "every month".** Step 1 says the MGA uploads papers monthly, so a problem is found after month-end, not on day 3. The demo also opens with "oldest unexplained item: 64 days", which a judge will read as "found after 64 days". Day 3 is only true with a daily bank feed: the pitch's trade-off #2 already says production needs one, and `rules_agent.md` assumes daily receipts.
   **Fix:** say *"within days of the papers arriving, not at next year's audit"*. Or keep "day 3" and say *"with a daily bank feed, which is the production version"*. On each problem card, show **"detected on"** next to the age.
3. **"A diary nobody can secretly edit" is an overclaim.** It breaks the CLAUDE.md rule: say *tamper-evident*, not immutable.
   - The app can't edit or delete pages: the gateway user has INSERT and FIND only.
   - An Atlas admin can. They can rewrite every page and recompute every fingerprint, and the chain still verifies.
   - The "latest page" fingerprint (`audit_heads`) sits in the same database, so tearing out the last pages and rewinding it isn't caught either.

   **Fix:** *"Nobody can change it without the Verify button showing it."* Also keep a copy of the latest fingerprint **outside MongoDB**: on the dashboard, emailed to the insurer, or committed to this repo. Then even a full rewrite is caught.

## Step by step

| Step | Verdict | What to change |
|---|---|---|
| 1 Shared box | Holds, with one caveat | A fingerprint proves *what was submitted*, not that it's *true*: the MGA uploads its own bank statements (pitch trade-off #2; Vesttoo used forged letters of credit). "Nobody can say I sent something different" needs the MGA to see the same fingerprint as a receipt. Also, the insurer can check "what it paid the insurer" against **its own** bank receipts, so it doesn't have to trust the MGA's paper. |
| 2 Fingerprint | Holds | SHA-256 changes completely if one character changes. It catches a swap *after* upload, not a forged original. Hash on arrival (the backend hashes the bytes it reads from Archil). |
| 3 Locked glass room | Mostly holds | **(a)** Archil's network rules depend on the plan. Free uses a managed allowlist that blocks other traffic. On Developer and above, a sandbox with no policy has *open* internet ([sponsors/archil.md](../research/sponsors/archil.md)). Re-test on the plan used for the demo. **(b)** The one phone line, to Gemini, is the way out. If raw papers are sent to Gemini from inside the room, a booby-trapped paper reaches Gemini, and the Gemini key sits next to the booby-trapped files. [archil.md](../research/implementation/archil.md) says to keep the model out of the room and send Gemini only a redacted summary, from outside. **(c)** A fooled detective can't damage anything, but it could *miss* something. That's why detection must be fixed rules (step 4). Say so. |
| 4 Notebook | Holds, but undersells the rules | Rule R5 flags **any** trust withdrawal with no matching remittance, refund or commission. So the first $300 is caught on Jan 31 on its own, and "$300 once looks like nothing" isn't true of our own rules. Better: *"The first $300 is flagged as unexplained. The notebook shows it's the third time: $900, a pattern."* The notebook should be **computed by rules from MongoDB, never written by an AI.** An AI-written memory can be poisoned by a booby-trapped paper. The evidence disk is read-only, so the notebook can't live there anyway. |
| 5 Helper (Gemini) | Holds | Matches `rules_agent.md`: Gemini gets alert summaries and a small redacted excerpt, and can't suppress or set alerts. Data leaves for Google, so say "redacted". Pair "64 days" with the detection date (see top three, #2). |
| 6 Gateway | Holds | Matches the action catalogue: chase notice 1 (auto), remit or release commission 8 (approval), bank change 27 plus hard rule R6 (always blocked). Say *"a reminder is **drafted** automatically"*, because a human sends it. "Can't be talked out of anything" is true, but rules can be gamed by staying under limits. That's what the notebook's running totals are for, so say it. **Repo inconsistency:** `data_demo.md` scores the P-001 escalation 2×2×2 = 8 (approval), but the catalogue says `escalate` = 1×1×2 = 2 (auto). Pick one before rehearsing. |
| 7 Diary | Overclaim | See top three, #3. **Repo inconsistency:** CLAUDE.md says the `audit_events` collection with INSERT+FIND, while `mongodb.md` says `audit_log` plus UPDATE on `audit_heads`. Pick one name and role. |
| 8 Dashboard | Holds if #2 is fixed | "Money in the bank vs money owed" is the strongest visual and matches `mongodb.md`'s daily view. |

## Suggested one-sentence version

*The MGA's papers go in a shared box and get fingerprinted. Fixed rules check them in a locked room and keep running totals. An AI assistant suggests what to do, and it can be fooled. A strict rule-checker decides. Gemini explains in plain English. Every step goes in a diary that can't be changed without the Verify button showing it.*
