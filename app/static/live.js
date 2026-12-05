/* Ceiling live mode: wires prototype/index.html to the real backend (docs/UI_WIRING.md).
   Loaded after the page script when the app serves the page at "/". If the API isn't reachable
   (the file opened on its own), nothing changes and the page stays a scripted prototype. */
(async function () {
  const api = async (path, opts) => {
    const r = await fetch(path, { headers: { "Content-Type": "application/json" }, ...opts });
    if (!r.ok) throw new Error(path + " " + r.status);
    return r.json();
  };
  const post = (path, body) => api(path, { method: "POST", body: body ? JSON.stringify(body) : undefined });
  let ST;
  try { ST = await api("/api/state"); } catch (e) { return; } // no backend: stay scripted

  window.CEILING_LIVE = true;
  const dayIdx = d => Math.round((Date.parse(d + "T00:00:00Z") - D0) / 864e5);
  const monthIdx = m => ["2026-01", "2026-02", "2026-03"].indexOf(m) + 1;
  const OUTCOME = { auto: "auto", approval: "needs_approval", blocked: "blocked" };
  const PSTATUS = { pending: "open", done: "auto", blocked: "blocked", approved: "approved", rejected: "rejected" };
  const AMOUNT_LABEL = { PAYEE_CHANGE_REQUEST: "All future remittances", EVIDENCE_TAMPERED: "Evidence",
                         FEED_GAP: "Bank feed", MISSING_REPORT: "Report" };
  let lastSig = "", lastMsgMonth = -1;

  /* ---------- map /api/state onto the page's data ---------- */
  function apply(st) {
    ST = st;
    S.step = st.month_index;
    S.kill = st.kill;
    S.busy = st.busy;
    S.stage = st.stage;
    const asof = ASOF[S.step] || 0;

    series.length = 0;
    (st.series || []).forEach((p, i) => series.push({ d: i, trust: p.trust_cents, required: p.required_cents ?? p.held_cents,
                                                       gap: p.shortfall_cents ?? p.gap_cents }));
    const tampered = new Set(st.findings.filter(f => f.code === "EVIDENCE_TAMPERED").map(f => f.finding_id.split(":").slice(1).join(":")));
    F.length = 0;
    st.findings.forEach(f => {
      const step = f.first_seen_month ? monthIdx(f.first_seen_month) : S.step;
      const detected = Math.max(0, asof - (f.days_open || 0));
      F.push({
        id: f.finding_id, step: step || S.step, code: f.code, sev: f.severity, amount: f.amount_cents,
        amountLabel: AMOUNT_LABEL[f.code] || "", detected, detectedLabel: fmtDay(detected),
        title: f.title, what: f.detail, status: f.status, note: f.note,
        ev: (f.evidence || []).map(e => ({
          src: e.source, path: e.path, row: e.row ? "row " + e.row : "whole file",
          text: e.source === "bank" ? "From the bank's signed statement for trust …7701"
              : e.source === "inbox" ? "Email from outside: untrusted, shown as data only"
              : "From Coastline's own report",
          fp: !tampered.has(e.path) })),
        ai: f.ai_summary || "No AI summary: no model key is set. The rule text under \"What happened\" is the authoritative version.",
      });
    });
    S.proposals = st.proposals.slice().reverse().map(p => {
      const d = p.decision || {}, sc = d.score || {};
      if (!F.find(f => f.id === p.finding_id))  // proposal pointing at no finding (the gateway blocked it): keep the page whole
        F.push({ id: p.finding_id || "(none)", step: 99, code: "NO_FINDING", sev: "amber", amount: 0, amountLabel: "", detected: asof,
                 detectedLabel: "", title: "No such finding", what: "The agent pointed at a finding that doesn't exist. The gateway blocked it.", ev: [], ai: "" });
      return { id: p.id, step: monthIdx(p.month) || S.step, finding: p.finding_id || "(none)", action: p.action,
               target: p.target_id || "Coastline MGA", reason: p.reason, status: PSTATUS[p.status] || p.status, by: p.model,
               amount: p.amount_cents, dec: { s: sc.sensitivity, r: sc.reach, i: sc.irreversibility, exp: sc.exposure,
               outcome: OUTCOME[d.outcome] || d.outcome, rules: (d.hard_rules || []).map(h => h.split(":")[0]).concat(d.hard_rules && d.hard_rules.length ? [] : [d.outcome === "auto" ? "BAND_1_4" : d.outcome === "approval" ? "BAND_5_11" : "BAND_12_27"]),
               reason: d.reason } };
    });
    MFLOW.length = 0;
    (st.flow || []).forEach(m => {
      const dueIdx = dayIdx(m.due_date);
      MFLOW.push({ n: m.policies, gross: m.gross_cents, comm: m.commission_cents, net: m.net_cents,
                   due: fmtDay(dueIdx), dueIdx, dep: m.deposited_cents, depN: m.deposited_count,
                   remit: m.paid_cents ? { step: 1, amt: m.paid_cents, date: "paid" } : null, gone: m.traced_gone_cents });
    });
    S.log = st.log.slice().reverse().map(e => ({ seq: e.seq, at: (e.at || "").slice(0, 10), type: e.type, actor: e.actor,
                                                 payload: e.payload || {}, prev_hash: e.prev_hash, hash: e.hash }));
    S.anchors = [];
  }

  async function loadPolicies() {
    const rows = await api("/api/policies");
    policies.length = 0;
    rows.forEach((p, i) => policies.push({ id: p.policy_ref, day: dayIdx(p.collected_date), month: monthIdx(p.month) - 1,
                                           insured: p.insured_name, form: i % 4 === 3 ? "HO-5" : "HO-3" }));
  }

  async function refresh(force) {
    const st = await api("/api/state");
    const sig = [st.program_id, st.month_index, st.busy, st.stage, st.kill, st.log[0] && st.log[0].hash].join("|");
    if (!force && sig === lastSig) return st;
    lastSig = sig;
    const monthChanged = st.month_index !== S.step;
    apply(st);
    if (monthChanged) await loadPolicies();
    const open = S.open;
    render();
    if (open && F.find(f => f.id === open)) openFinding(open);
    return st;
  }

  /* ---------- the page's functions, pointed at the backend ---------- */
  window.status = f => (f.status === "resolved" ? "resolved" : f.status === "acknowledged" ? "acknowledged" : "open");

  window.kpis = function () {
    const h = ST.headline;
    return `<div class="grid kpis">
     <div class="card kpi ${h.gone_cents ? "red" : ""}"><div class="label">Missing from trust</div><div class="val num">${usd(h.gone_cents)}</div><div class="note">Trust below what's owed · bank-verified</div></div>
     <div class="card kpi ${h.late_but_present_cents ? "amber" : ""}"><div class="label"><span class="sw-dot" style="background:#e7a33c"></span>Late but present</div><div class="val num">${usd(h.late_but_present_cents)}</div><div class="note">Overdue, money still in trust</div></div>
     <div class="card kpi ${h.late_and_gone_cents ? "red" : ""}"><div class="label"><span class="sw-dot" style="background:var(--red)"></span>Late and gone</div><div class="val num">${usd(h.late_and_gone_cents)}</div><div class="note">Overdue, money not in trust</div></div>
     <div class="card kpi"><div class="label">Open findings</div><div class="val num">${openF().length}</div><div class="note">${openF().filter(f => f.sev === "red").length} red · ${openF().filter(f => f.sev === "amber").length} amber</div></div>
    </div>`;
  };

  const WHERE = { "archil-sandbox": "Archil sandbox · read-only · no network", "archil-disk": "Archil disk exec", local: "local (Archil offline)" };
  window.coverage = function () {
    const c = ST.coverage || {};
    if (!S.step) return `<div class="coverage">Verified collection account <b>…7701</b> · bank feed key registered <span class="ok">✓</span> · waiting for the first statement</div>`;
    const sigOk = ST.evidence.filter(e => e.source === "bank").every(e => e.bank_signature_ok);
    const gaps = (c.missing_days || []).length + (c.unverified_files || []).length;
    return `<div class="coverage"><span>Verified collection account <b>…${esc(c.account_last4 || "7701")}</b></span><span>Bank feed signed ${sigOk ? '<span class="ok">✓</span>' : '<b style="color:var(--red)">✗</b>'}</span><span>Statements through ${c.last_day ? fmtDay(dayIdx(c.last_day)) : "—"}</span><span>${gaps} gap${gaps === 1 ? "" : "s"}</span><span>${ST.evidence.length} files fingerprinted</span><span>Inspected in ${esc(WHERE[ST.inspector] || ST.inspector)}</span></div>`;
  };

  window.evidenceList = function () {
    if (!ST.evidence.length) return `<div class="faint">Nothing received yet.</div>`;
    const bad = new Set(ST.findings.filter(f => f.code === "EVIDENCE_TAMPERED").map(f => f.finding_id.split(":").slice(1).join(":")));
    return ST.evidence.map(e => {
      const label = e.source === "bank" ? (e.bank_signature_ok ? "Bank ✓ signed" : "Bank ✗ signature") : e.source === "inbox" ? "Inbox · untrusted" : "MGA";
      return `<div class="ev"><span class="src ${e.source}">${label}</span><span><div class="mono">${esc(e.path || e.key)}</div><div class="hash">${short(e.sha256)}</div></span><span class="fp ${bad.has(e.path || e.key) ? "bad" : "ok"}">${bad.has(e.path || e.key) ? "✗ changed" : "✓"}</span></div>`;
    }).join("");
  };

  window.nextMonth = async function () {
    if (S.busy || S.step >= 3) return;
    const before = S.step;
    S.busy = true; S.stage = "Starting…"; renderTimebar();
    await post("/api/run");
    for (let i = 0; i < 240; i++) {
      await new Promise(r => setTimeout(r, 700));
      const st = await refresh();
      if (st.month_index > before && !st.busy) break;
    }
    if (S.step > before && lastMsgMonth !== S.step) {
      lastMsgMonth = S.step;
      botSay(ST.agent_message || "Month inspected.", S.proposals.filter(p => p.step === S.step));
    }
  };

  window.decideHuman = async function (id, ok) {
    const r = await post(`/api/proposals/${id}/${ok ? "approve" : "reject"}`);
    if (r && r.ok === false) sysSay("Not done: " + r.reason + ".");
    await refresh(true);
  };

  window.setFStatus = async function (id, st, note) {
    const r = await post(`/api/findings/${encodeURIComponent(id)}/status`, { status: st, note: note || "" });
    if (r && r.ok === false) sysSay("Not done: " + r.reason + ".");
    await refresh(true);
    if (F.find(f => f.id === id)) openFinding(id);
  };

  window.verifyChain = function () {};  // replaced by the button handler below
  async function verifyLive() {
    const r = await post("/api/verify-chain");
    await refresh(true);
    S.verify = r.ok ? { ok: true } : { ok: false, seq: r.broken_seq };
    render();
  }
  async function tamperLive() {
    await post("/api/tamper");
    const v = await post("/api/verify-evidence");
    await refresh(true);
    sysSay(v.changed.length ? `Coastline edited ${v.changed.join(", ")} on Archil after submitting it. Verify evidence caught it: the fingerprint no longer matches the log.` : "Nothing changed.");
  }

  const origViewLog = window.viewLog;
  window.viewLog = function () {
    return origViewLog()
      .replace("the head matches the month root anchored on Archil", "recomputed in MongoDB Atlas with the app's insert-only login")
      .replace("Simulate an admin edit in Atlas", "Simulate Coastline editing a file on Archil");
  };

  const origTimebar = window.renderTimebar;
  window.renderTimebar = function () {
    origTimebar();
    if (S.step && ST.as_of) {
      const a = document.querySelector("#timebar .asof");
      if (a) a.innerHTML = `Statements through <b>${fmtDay(dayIdx(ST.as_of))}</b> · inspected in ${esc(WHERE[ST.inspector] || ST.inspector)}`;
    }
    const rb = $("resetBtn");
    if (rb) rb.onclick = async () => { await post("/api/reset"); lastMsgMonth = -1; await refresh(true); greet(); };
  };

  window.viewConn = function () {
    const k = ST.llm_key || {};
    return `${killBanner()}<h1>Connections</h1><p class="sub">What Ceiling is plugged into for Harbor. Keys are stored encrypted and never shown in full.</p>
    <div class="conn">
     <div class="card"><div class="card-h"><h2>Bank feed · Coastline trust …7701</h2><span class="right sev ok"><span class="d"></span>Simulated, signed</span></div><div class="card-b">
      <div><span class="muted">Source</span><span>Bank, direct, read-only (simulated)</span></div><div><span class="muted">Signature</span><span style="color:var(--ok)">Bank key ✓ (the MGA doesn't hold it)</span></div><div><span class="muted">Statements</span><span>${ST.evidence.filter(e => e.source === "bank").length} received</span></div></div></div>
     <div class="card"><div class="card-h"><h2>Archil · evidence and sandbox</h2><span class="right sev ${ST.archil ? "ok" : "amber"}"><span class="d"></span>${ST.archil ? "Connected" : "Offline"}</span></div><div class="card-b">
      <div><span class="muted">Inspection runs in</span><span>${esc(WHERE[ST.inspector] || ST.inspector)}</span></div><div><span class="muted">Sandbox mount</span><span>This program's folder only, read-only</span></div><div><span class="muted">Network</span><span>None: deny-by-default egress</span></div>${ST.inspector_note ? `<div><span class="muted">Note</span><span>${esc(ST.inspector_note)}</span></div>` : ""}</div></div>
     <div class="card"><div class="card-h"><h2>MongoDB Atlas · record and audit log</h2><span class="right sev ok"><span class="d"></span>Connected</span></div><div class="card-b">
      <div><span class="muted">App login</span><span>INSERT + FIND on <span class="mono">audit_events</span>, no delete anywhere</span></div><div><span class="muted">Run</span><span class="mono">${esc(ST.program_id)}</span></div><div><span class="muted">Chain</span><span>${S.log.length} events shown</span></div></div></div>
     <div class="card"><div class="card-h"><h2>Model · Harbor's own key</h2><span class="right sev ${k.set ? "ok" : "amber"}"><span class="d"></span>${k.set ? "Key stored" : "No key"}</span></div><div class="card-b">
      <div><span class="muted">Assistant</span><span class="mono">${esc(ST.model)}</span></div>
      <div><span class="muted">Stored key</span><span>${k.set ? `<span class="mono">•••• ${esc(k.last4)}</span> · fingerprint <span class="mono">${esc(k.fingerprint)}</span> · AES-256-GCM` : "none (uses the server's key if set)"}</span></div>
      <div><span class="muted">Paste a key</span><span style="display:flex;gap:6px"><input id="llmKeyIn" type="password" autocomplete="off" placeholder="Gemini API key" style="flex:1;min-width:0"><button class="btn sm ok" id="llmKeyBtn">Save</button></span></div>
      <div><span class="muted">Decides anything?</span><span><b>No.</b> Fixed rules and Maya do.</span></div></div></div>
    </div>`;
  };

  const origRender = window.render;
  window.render = function () {
    origRender();
    const vb = $("verifyBtn"); if (vb) vb.onclick = verifyLive;
    const tb = $("tamperBtn"); if (tb) { tb.disabled = !S.step; tb.onclick = tamperLive; }
    const kb = $("llmKeyBtn");
    if (kb) kb.onclick = async () => {
      const v = $("llmKeyIn").value.trim(); $("llmKeyIn").value = "";
      const r = await fetch("/api/settings/llm-key", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ api_key: v }) });
      sysSay(r.ok ? "Key saved, encrypted. Ceiling will only ever show its last 4 characters." : "Key not saved: " + (await r.json()).detail);
      await refresh(true);
    };
  };

  $("killBtn").onclick = async () => {
    await post(`/api/kill/${S.kill ? "off" : "on"}`);
    await refresh(true);
    sysSay(S.kill ? "Kill switch on. The assistant's proposals are now all blocked." : "Kill switch off.");
  };

  window.ask = async function (q) {
    if (!q.trim()) return;
    pushMsg({ who: "me", text: q });
    const t = { who: "bot", typing: true }; pushMsg(t);
    try {
      const r = await post("/api/chat", { message: q });
      await refresh(true);
      const ids = new Set(r.proposals.map(p => p.id));
      Object.assign(t, { typing: false, text: r.message || "(no reply)", props: S.proposals.filter(p => ids.has(p.id)) });
    } catch (e) {
      Object.assign(t, { typing: false, text: "The assistant is unavailable right now. Monitoring and the gateway keep running." });
    }
    renderChat();
  };

  window.greet = function () {
    S.chat = [];
    sysSay(`Live · MongoDB Atlas + Archil · model ${ST.model}`);
    botSay("Hi Maya. I watch Coastline MGA's premium trust account (…7701) for Harbor. Each month I read what the fixed-rule inspection found, explain it, and propose follow-ups. I can't move money, change bank details or approve anything. Click Next month to bring in January.");
  };

  const foot = document.querySelector(".chat-foot");
  if (foot) foot.textContent = "The assistant can't approve or move anything. Every proposal goes through the gateway. Live: replies come from the model on Harbor's key.";

  apply(ST);
  if (S.step) await loadPolicies();
  lastSig = "";
  await refresh(true);
  greet();
  setInterval(() => { if (!S.busy) refresh().catch(() => {}); }, 3000);
})();
