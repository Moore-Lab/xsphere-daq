// The operator's one "AI access" button (experiment.py /api/access).
//
// Mount it anywhere on a panel page with
//     <span id="ai-access"></span>   (or any element with data-ai-access)
//     <script src="/experiment/static/access.js" defer></script>
// It renders into every such element and keeps itself current.
//
// ON (operator key, asked once per browser and shared with the Experiment tab):
// the AI may fire nebulizer bursts within the default limits (experiment.json
// "bench"), and the operator vouches for any readiness threshold they have not
// set. Thresholds they did set, and the built-in checks, still bind. It expires
// by itself. OFF: one click, no key, from any page.
//
// On a panel with Instrument On/Off (instrument.py, 2026-12-20) the button
// shows the instrument instead (ON or OFF, what the AI may use in its tooltip)
// and opens the Instrument page, where a signed-in person turns it on or off.
// A panel started before that answers 404 there, and the button stays the old one.
(function () {
  "use strict";
  const me = document.currentScript;
  const API = new URL("../api/access", me ? me.src : location.href).href;
  const INST_API = new URL("../../instrument/api/state", me ? me.src : location.href).href;
  const INST_PAGE = new URL("../../instrument/", me ? me.src : location.href).href;
  let instMode = null;               // null: not yet asked; true/false once known
  const KEY_STORE = "xsphere.operator.key";            // same as runs.js
  const POLL_MS = 5000;

  function opKey() {
    try { return localStorage.getItem(KEY_STORE) || ""; } catch (e) { return ""; }
  }
  function askKey(reason) {
    const k = prompt((reason ? reason + "\n\n" : "")
      + "Enter the operator key: open %USERPROFILE%\\.xsphere\\operator.key on the DAQ "
      + "PC (the panel's console names the file and shows the key's fingerprint).");
    if (!k) return false;
    try { localStorage.setItem(KEY_STORE, k.trim()); } catch (e) { }
    return true;
  }
  async function call(method, body) {
    const init = { method, headers: { "Accept": "application/json" } };
    const key = opKey();
    if (key) init.headers["X-Operator-Key"] = key;
    if (body !== undefined) {
      init.headers["Content-Type"] = "application/json";
      init.body = JSON.stringify(body);
    }
    try {
      const r = await fetch(API, init);
      let j = {};
      try { j = await r.json(); } catch (e) { }
      return { ok: r.ok, status: r.status, j };
    } catch (e) {
      return { ok: false, status: 0, j: { detail: "no reply from the panel" } };
    }
  }

  const css = `
.xs-ai-access { font: inherit; font-size: .85em; font-weight: 600; cursor: pointer;
  border-radius: 999px; padding: .2em .75em; white-space: nowrap; line-height: 1.5;
  border: 1px solid rgba(128,128,128,.55); background: transparent; color: inherit; }
.xs-ai-access:hover { border-color: currentColor; }
.xs-ai-access.on { background: #b45309; border-color: #b45309; color: #fff; }
.xs-ai-access.on.blocked { background: #6b4a1f; border-color: #b45309; }
.xs-ai-access:disabled { opacity: .6; cursor: progress; }`;
  if (!document.getElementById("xs-ai-access-css")) {
    const s = document.createElement("style");
    s.id = "xs-ai-access-css";
    s.textContent = css;
    document.head.appendChild(s);
  }

  let last = null;
  const buttons = [];

  function mount() {
    for (const host of document.querySelectorAll("#ai-access, [data-ai-access]")) {
      if (host.querySelector(".xs-ai-access")) continue;
      const b = document.createElement("button");
      b.type = "button";
      b.className = "xs-ai-access";
      b.textContent = "AI access …";
      b.addEventListener("click", toggle);
      host.appendChild(b);
      buttons.push(b);
    }
  }

  function paint(a) {
    last = a;
    for (const b of buttons) {
      if (!a) {
        b.textContent = "AI access ?";
        b.className = "xs-ai-access";
        b.title = "the panel did not answer";
        b.setAttribute("aria-pressed", "false");
        continue;
      }
      const v = a.ai_burst || {};
      b.className = "xs-ai-access" + (a.on ? " on" : "") + (a.on && !v.allowed ? " blocked" : "");
      b.setAttribute("aria-pressed", a.on ? "true" : "false");
      b.textContent = a.on
        ? `AI access ON · ${fmtMin(a.minutes_left)} · ${fmtS(a.budget_left_s)} left`
        : "AI access off";
      const lim = a.on ? a : (a.defaults || {});
      b.title = (a.on
        ? `On (by ${a.by || "operator"}). Click to turn it off.\n`
        : "Off: the AI can look and watch, but not nebulize. Click to turn it on "
          + "(operator key).\n")
        + `Bursts up to ${lim.max_burst_s} s each, ${fmtS(lim.budget_s)} in all, `
        + `${lim.min_gap_s} s apart.\n`
        + `AI burst now: ${v.allowed ? "allowed" : "no"} (${v.why || "?"})`;
    }
  }

  // 1440 min reads as "24 h", 8640 s as "2 h 24 min": the 11-26 defaults are long.
  function fmtMin(m) {
    m = Math.ceil(Number(m) || 0);
    if (m < 120) return `${m} min`;
    const h = Math.floor(m / 60), r = m % 60;
    return r ? `${h} h ${r} min` : `${h} h`;
  }
  function fmtS(s) {
    s = Number(s) || 0;
    if (s < 120) return `${Math.round(s * 10) / 10} s`;
    return fmtMin(s / 60);
  }

  function paintInstrument(s) {
    for (const b of buttons) {
      const daq = (s.daq_groups || []).filter(g => ((s.permissions || {}).daq || {})[g.key])
        .map(g => g.label);
      b.className = "xs-ai-access" + (s.on ? " on" : "");
      b.setAttribute("aria-pressed", s.on ? "true" : "false");
      b.textContent = s.on ? "Instrument ON" : "Instrument OFF";
      b.title = (s.on
        ? `On since ${new Date(s.since * 1000).toLocaleString()} (${(s.by && s.by.name) || "?"}).\n`
          + `The AI may use: ${daq.join(", ") || "nothing"} (and the slow-control boxes ticked).\n`
        : "Off: the AI may look but change nothing.\n")
        + "Click to open the Instrument page (sign in to turn it on or off).";
    }
  }

  async function refresh() {
    if (instMode !== false) {
      try {
        const r = await fetch(INST_API, { headers: { "Accept": "application/json" },
                                          credentials: "same-origin" });
        if (r.status === 404) instMode = false;
        else if (r.ok) { instMode = true; paintInstrument(await r.json()); return; }
      } catch (e) { }
      if (instMode) { paint(null); return; }
    }
    const r = await call("GET");
    paint(r.ok ? r.j : null);
  }

  async function toggle() {
    if (instMode) {
      window.open(INST_PAGE, "xsphere-instrument");
      return;
    }
    for (const b of buttons) b.disabled = true;
    try {
      if (last && last.on) {
        await call("POST", { on: false });
        return;
      }
      const d = (last && last.defaults) || {};
      if (!confirm(`Give the AI access for ${fmtMin(d.minutes || 60)}?\n\n`
          + `It may fire nebulizer bursts: up to ${d.max_burst_s} s each, `
          + `${fmtS(d.budget_s)} in all, ${d.min_gap_s} s apart.\n`
          + "Readiness thresholds you have not set will not block it (you vouch "
          + "for them); the thresholds you set and the built-in checks still do.\n"
          + "Slow control stays read-only. Turn it off any time with this button.")) return;
      if (!opKey() && !askKey("Turning on AI access is the operator's to do.")) return;
      let r = await call("POST", { on: true });
      if (r.status === 401 && askKey("That operator key was not accepted.")) {
        r = await call("POST", { on: true });
      }
      if (!r.ok) alert("AI access: " + ((r.j && r.j.detail) || `HTTP ${r.status}`));
    } finally {
      for (const b of buttons) b.disabled = false;
      refresh();
    }
  }

  let timer = null;
  function start() {
    mount();
    if (!buttons.length) return;                     // nothing on this page to drive
    if (timer) { paint(last); refresh(); return; }   // a host added later: paint it now
    refresh();
    timer = setInterval(refresh, POLL_MS);
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden) refresh();
    });
  }
  // A page that builds its header after load calls xsAiAccess.mount() once the
  // #ai-access element exists.
  window.xsAiAccess = { mount: start, refresh };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
