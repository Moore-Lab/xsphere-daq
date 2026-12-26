// The sign-in button at the top right of the shell (Lucas 12-21: "put a button
// to sign in in the top right that if I click I get a popup"). It talks to
// /instrument (xsphere_daq/instrument.py): sign in or out, and turn the
// instrument on or off. Making an account, the AI's tick boxes and the email
// stay on the Instrument On/Off page, which the popup links to.
// A panel without /instrument (404) shows no button.
(function () {
  const ROOT = location.pathname.replace(/\/+$/, "");
  const API = ROOT + "/instrument/api/";
  const header = document.querySelector("header");
  if (!header) return;

  const wrap = document.createElement("span");
  wrap.className = "acct";
  wrap.hidden = true;
  wrap.innerHTML = `
    <button id="acctbtn" class="ghost acctbtn" aria-haspopup="dialog" aria-expanded="false">
      <span class="acctdot"></span><span class="accttxt">sign in</span></button>
    <div id="acctpop" class="acctpop" role="dialog" aria-label="sign in" hidden></div>`;
  header.appendChild(wrap);
  const btn = wrap.querySelector("#acctbtn");
  const pop = wrap.querySelector("#acctpop");
  let st = null, msg = "", busy = false;

  const esc = s => String(s ?? "").replace(/[&<>"']/g,
    c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  async function call(path, body) {
    const r = await fetch(API + path, {
      method: body === undefined ? "GET" : "POST", cache: "no-store",
      credentials: "same-origin",
      headers: body === undefined ? {} : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    let j = null;
    try { j = await r.json(); } catch (e) { /* not JSON */ }
    if (!r.ok) {
      const d = j && j.detail;
      throw new Error(typeof d === "string" ? d : (d && d.detail) || `HTTP ${r.status}`);
    }
    return j;
  }

  async function refresh() {
    try {
      const r = await fetch(API + "state", { cache: "no-store", credentials: "same-origin" });
      if (r.status === 404) { wrap.remove(); clearInterval(timer); return; }
      st = await r.json();
      wrap.hidden = false;
    } catch (e) { return; }
    paintButton();
    if (!pop.hidden && !pop.contains(document.activeElement)) paintPop();
  }

  function paintButton() {
    const me = st && st.me;
    btn.querySelector(".accttxt").textContent = me ? me.name : "sign in";
    btn.querySelector(".acctdot").className = "acctdot " + (st && st.on ? "on" : "off");
    btn.title = (st && st.on ? "Instrument ON" : "Instrument OFF") +
      (me ? ` - signed in as ${me.name}` : " - not signed in");
  }

  function paintPop() {
    const me = st && st.me, on = st && st.on;
    const state = `<div class="acctstate ${on ? "on" : "off"}">Instrument
      <b>${on ? "ON" : "OFF"}</b>${on && st.by ? ` <span class="dim">(by ${esc(st.by.name)})</span>` : ""}</div>`;
    const note = msg ? `<div class="acctmsg">${esc(msg)}</div>` : "";
    if (!me) {
      pop.innerHTML = `${state}
        <form id="acctform">
          <label>Email <input name="email" type="email" autocomplete="username" required></label>
          <label>Password <input name="password" type="password" autocomplete="current-password" required></label>
          ${note}
          <div class="acctrow"><button type="submit" ${busy ? "disabled" : ""}>Sign in</button>
          <a href="#" data-open>Make an account&hellip;</a></div>
        </form>`;
      pop.querySelector("#acctform").addEventListener("submit", async ev => {
        ev.preventDefault();
        const f = new FormData(ev.target);
        await act(() => call("signin", { email: f.get("email"), password: f.get("password") }));
      });
      setTimeout(() => { const i = pop.querySelector("input[name=email]"); if (i) i.focus(); }, 0);
    } else {
      pop.innerHTML = `${state}
        <div class="acctwho">Signed in as <b>${esc(me.name)}</b><br><span class="dim">${esc(me.email)}</span></div>
        ${note}
        <div class="acctrow">
          ${on ? `<button class="warn" data-off ${busy ? "disabled" : ""}>Turn off</button>`
               : `<button data-on ${busy ? "disabled" : ""}>Turn on</button>`}
          <button class="ghost" data-signout ${busy ? "disabled" : ""}>Sign out</button>
        </div>
        <div class="acctrow"><a href="#" data-open>Instrument page (AI boxes, email)&hellip;</a></div>`;
      const b = sel => pop.querySelector(sel);
      if (b("[data-on]")) b("[data-on]").onclick = () => act(() => call("on", {}));
      if (b("[data-off]")) b("[data-off]").onclick = () => act(() => call("off", {}));
      b("[data-signout]").onclick = () => {
        const last = st.on && (st.signed_in === 1 ||
                               (Array.isArray(st.signed_in) && st.signed_in.length === 1));
        if (last && !confirm("You are the last one signed in: signing out turns the instrument OFF. Sign out?")) return;
        act(() => call("signout", {}));
      };
    }
    const o = pop.querySelector("[data-open]");
    if (o) o.onclick = ev => {
      ev.preventDefault(); close();
      if (typeof activate === "function") activate("instrument");
      else location.href = ROOT + "/instrument/";
    };
  }

  async function act(fn) {
    busy = true; msg = ""; paintPop();
    try { await fn(); } catch (e) { msg = e.message; }
    busy = false;
    await refresh();
    paintPop();
  }

  function open() {
    msg = ""; pop.hidden = false; btn.setAttribute("aria-expanded", "true"); paintPop();
  }
  function close() { pop.hidden = true; btn.setAttribute("aria-expanded", "false"); }

  btn.addEventListener("click", ev => { ev.stopPropagation(); pop.hidden ? open() : close(); });
  pop.addEventListener("click", ev => ev.stopPropagation());
  document.addEventListener("click", () => { if (!pop.hidden) close(); });
  document.addEventListener("keydown", ev => { if (ev.key === "Escape" && !pop.hidden) close(); });

  refresh();
  const timer = setInterval(refresh, 10000);
})();
