// The experiment's controls: one holder at a time (xsphere_daq/controls.py).
//
// Mount it with an element carrying data-controls, then
//     <script src="/static/controls.js" defer></script>
// data-controls-standalone: render only when the page is not inside the shell
// (the shell's header already carries one).
//
// AI holds them (the default) -> "Controls: AI · take". Taking them (operator
// key, asked once per browser, the same one AI access uses) tells the AI
// sessions, refuses the AI's writes to the instruments, and sets a cookie so
// every page in this browser counts as the operator. While held: Return, and a
// lock that stops the 30 min idle return. Returning hands them straight back to
// the AI (the operator, 11-26: "if I gave back controls that means resume").
(function () {
  "use strict";
  const me = document.currentScript;
  const API = new URL("../controls/api/", me ? me.src : location.href).href;
  const KEY_STORE = "xsphere.operator.key";            // same as access.js / runs.js
  const POLL_MS = 2000;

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
  async function call(method, path, body) {
    const init = { method, headers: { "Accept": "application/json" }, credentials: "same-origin" };
    const key = opKey();
    if (key) init.headers["X-Operator-Key"] = key;
    if (body !== undefined) {
      init.headers["Content-Type"] = "application/json";
      init.body = JSON.stringify(body);
    }
    try {
      const r = await fetch(API + path, init);
      let j = null;
      try { j = await r.json(); } catch (e) { }
      return { ok: r.ok, status: r.status, j };
    } catch (e) {
      return { ok: false, status: 0, j: null };
    }
  }
  // Operator actions: ask for the key once if the panel does not know this browser.
  async function opCall(path, body, why) {
    let r = await call("POST", path, body);
    if (r.status === 401 && askKey(opKey() ? "That operator key was not accepted." : why)) {
      r = await call("POST", path, body);
    }
    if (!r.ok && r.status !== 401) alert((r.j && r.j.detail) || `controls: HTTP ${r.status}`);
    return r;
  }

  const css = `
.xs-ctl{display:inline-flex;align-items:center;gap:6px;font-size:12px;white-space:nowrap}
.xs-ctl button{font-size:12px;padding:3px 9px;border-radius:4px;cursor:pointer;
  background:#1f2a33;color:#cde;border:1px solid #456}
.xs-ctl button:hover{background:#2b3a46}
.xs-ctl .pill{padding:3px 9px;border-radius:10px;border:1px solid #456;color:#cde;background:#1a2129}
.xs-ctl.op .pill{background:#3b2a07;border-color:#d90;color:#fd8;font-weight:600}
.xs-ctl.op.other .pill{background:#2a1d05;border-color:#a70;color:#ec8;font-weight:400}
.xs-ctl.ret .pill{background:#14262b;border-color:#3aa;color:#9ee}
.xs-ctl button.ret{background:#3b2a07;border-color:#d90;color:#fd8}
.xs-ctl button.lock{padding:3px 6px}
.xs-ctl button.lock.on{background:#5a3b00;border-color:#fb3}
.xs-ctl .sub{color:#999}
`;
  function addStyle() {
    if (document.getElementById("xs-ctl-css")) return;
    const s = document.createElement("style");
    s.id = "xs-ctl-css";
    s.textContent = css;
    document.head.appendChild(s);
  }

  const inShell = (() => { try { return window.top !== window; } catch (e) { return true; } })();
  let roots = [];
  let last = null;

  function mins(s) { return s == null ? "" : `${Math.max(0, Math.ceil(s / 60))} min`; }

  function paint() {
    for (const root of roots) {
      const s = last;
      root.className = "xs-ctl";
      root.textContent = "";
      if (!s) {
        root.hidden = true;                   // no lock on this panel (or it is down)
        continue;
      }
      root.hidden = false;
      const add = (tag, cls, text, title, onclick) => {
        const el = document.createElement(tag);
        if (cls) el.className = cls;
        el.textContent = text;
        if (title) el.title = title;
        if (onclick) el.addEventListener("click", onclick);
        root.appendChild(el);
        return el;
      };
      if (s.holder === "ai") {
        add("button", "", "Controls: AI · take",
            "The AI may drive the instruments. Take the controls: the AI sessions are "
            + "told you are acting with intention, and the AI's writes to the nebulizer, "
            + "laser, waveplate, tip-tilt, lens, chopper, scope and cameras are refused "
            + "until you return them. Your own clicks always work.", take);
      } else if (s.holder === "operator") {
        const mine = s.you === "operator";
        root.classList.add("op");
        if (!mine) root.classList.add("other");
        const tail = s.locked ? " · locked" : (s.idle_left_s != null ? ` · back to AI in ${mins(s.idle_left_s)} idle` : "");
        add("span", "pill", (mine ? "You have the controls" : "Operator has the controls")
            + ` · since ${s.since_text}` + tail,
            (s.note ? `What for: ${s.note}\n` : "")
            + "The AI's writes to the instruments are refused. "
            + (s.locked ? "Locked: they stay yours until you return them."
                        : "They go back to the AI after 30 min with no control action from you; lock them to keep them."));
        add("button", "ret", "Return", "Give the controls back to the AI: it may drive "
            + "again at once, and documents what you did from the log.", giveBack);
        add("button", "lock" + (s.locked ? " on" : ""), s.locked ? "\u{1F512}" : "\u{1F513}",
            s.locked ? "Locked: no return after 30 min idle. Click to unlock."
                     : "Lock: keep the controls past 30 min idle, until you press Return.",
            () => lock(!s.locked));
        if (!mine) add("button", "", "take here", "Take them in this browser too, so its "
            + "clicks count as yours.", take);
      } else {
        root.classList.add("ret");
        add("span", "pill", `Returned ${s.since_text} · AI re-checking`,
            "You returned the controls" + (s.returned_how === "idle" ? " (30 min idle)" : "")
            + ". The AI drives nothing until it has looked at what changed and resumed.");
        add("button", "", "take", "Take the controls again.", take);
      }
    }
  }

  async function refresh() {
    const r = await call("GET", "state");
    last = r.ok ? r.j : null;
    paint();
  }

  async function take() {
    const note = prompt("Taking the controls. What are you going to do? (optional: "
      + "the AI sessions and the lab book get this; Enter to skip)", "");
    if (note === null) return;
    const r = await opCall("take", { note }, "Taking the controls is the operator's to do.");
    if (r.ok) last = r.j;
    paint();
    refresh();
  }
  async function giveBack() {
    const r = await opCall("return", {}, "Returning the controls takes the operator key.");
    if (r.ok) last = r.j;
    paint();
    refresh();
  }
  async function lock(on) {
    const r = await opCall("lock", { on }, "Locking the controls takes the operator key.");
    if (r.ok) last = r.j;
    paint();
  }

  function init() {
    addStyle();
    roots = Array.from(document.querySelectorAll("[data-controls]"))
      .filter(el => !(inShell && el.hasAttribute("data-controls-standalone")));
    if (!roots.length) return;
    refresh();
    setInterval(() => { if (!document.hidden) refresh(); }, POLL_MS);
    document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
