// The Instrument page (xsphere_daq/instrument.py): sign in, On/Off, the AI's
// tick boxes for the DAQ and slow control, who is signed in, the status email.
(function () {
  "use strict";
  const API = new URL("api/", location.href.replace(/[?#].*$/, "").replace(/[^/]*$/, "")).href;
  const KEY_STORE = "xsphere.operator.key";            // the other pages' key, if this browser has it
  const $ = (id) => document.getElementById(id);
  let S = null;                                         // the last state
  let busy = false;

  async function call(method, path, body) {
    const init = { method, headers: { "Accept": "application/json" }, credentials: "same-origin" };
    if (body !== undefined) {
      init.headers["Content-Type"] = "application/json";
      init.body = JSON.stringify(body);
    }
    try {
      const r = await fetch(API + path, init);
      let j = {};
      try { j = await r.json(); } catch (e) { }
      return { ok: r.ok, status: r.status, j };
    } catch (e) {
      return { ok: false, status: 0, j: { detail: "no reply from the panel" } };
    }
  }
  const errOf = (r) => (r.j && (typeof r.j.detail === "string" ? r.j.detail : JSON.stringify(r.j.detail)))
    || `HTTP ${r.status}`;
  function show(id, yes) { $(id).classList.toggle("hidden", !yes); }
  // Redraw only what changed: replacing a table under the pointer every 5 s
  // would swallow a click that lands mid-redraw.
  function setHTML(el, html) { if (el.dataset.html !== html) { el.innerHTML = html; el.dataset.html = html; } }
  function msg(id, text, ok) { const e = $(id); e.textContent = text || ""; e.classList.toggle("ok", !!ok); }
  function clock(t) {
    if (!t) return "?";
    const d = new Date(t * 1000);
    return d.toLocaleString([], { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
  }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }

  function paint(s) {
    S = s;
    const me = s.me;
    const pill = $("pill");
    pill.textContent = s.on ? "INSTRUMENT ON" : "INSTRUMENT OFF";
    pill.className = "pill " + (s.on ? "on" : "off");
    $("since").textContent = s.on
      ? `since ${clock(s.since)}, turned on by ${(s.by && s.by.name) || "?"}`
      : (s.off_reason ? `(${s.off_reason})` : "");
    $("who").textContent = me ? `Signed in as ${me.name}` : "Not signed in: look only";
    show("signout", !!me);
    show("signin-box", !me);
    show("signup-box", !me);
    for (const id of ["power-box", "people-box", "me-box", "status-box"]) show(id, !!me);
    show("daq-box", true);
    show("slow-box", true);

    // On / off
    $("btn-on").disabled = !me || s.on;
    $("btn-off").disabled = !me || !s.on;
    const names = (s.signed_in || []).map(p => p.name);
    $("power-note").textContent = s.on
      ? `Signed in: ${names.join(", ") || "nobody"}. ` + (s.next_status ? `Next status email ${clock(s.next_status)}.` : "")
      : "Turning it on gives the AI the boxes ticked below, with no time limit, and emails everyone signed in.";
    const em = s.email || {};
    show("email-warn", !em.configured);
    $("email-warn").textContent = em.configured ? "" :
      "Status emails are not being sent: " + (em.why || "email is not set up")
      + ". See docs/instrument.md (notify.json).";
    if (s.last_mail && s.last_mail.what) {
      $("status-sub").textContent = `last: ${s.last_mail.what}, ${clock(s.last_mail.t)}, `
        + (s.last_mail.sent ? `sent to ${(s.last_mail.to || []).join(", ")}` : `NOT sent (${s.last_mail.why || "?"})`);
    }

    // Ticks
    paintTicks("daq-ticks", "daq", s.daq_groups || [], (s.permissions || {}).daq || {}, !!me, null);
    const slowGroups = s.slow_groups || [];
    $("slow-sub").textContent = slowGroups.length && slowGroups[0].from_pi ? "(slow control's own list)"
      : "(slow control has not published its list yet: these are the expected groups)";
    paintTicks("slow-ticks", "slow", slowGroups, (s.permissions || {}).slow || {}, !!me, piInForce);
    $("daq-sub").textContent = me ? "" : "(sign in to change)";

    // People
    if (me) {
      setHTML($("sessions"), (s.sessions || []).map(x =>
        `<tr><td>${esc(x.name)}</td><td>${esc(clock(x.since))}</td><td>${esc(x.address)}</td>`
        + `<td><button class="tiny" data-sid="${esc(x.id)}">sign out</button></td></tr>`).join("")
        || `<tr><td colspan="4" class="k">nobody</td></tr>`);
      setHTML($("people"), (s.people || []).map(p =>
        `<tr><td>${esc(p.name)}</td><td>${esc(p.email)}</td><td>${esc(p.phone)}</td><td>${esc(clock(p.created))}</td></tr>`).join(""));
      if (!$("me-form").dataset.filled) {
        $("me-name").value = me.name; $("me-email").value = me.email; $("me-phone").value = me.phone;
        $("me-mail").checked = (me.notify || []).includes("email");
        $("me-form").dataset.filled = "1";
      }
    } else {
      delete $("me-form").dataset.filled;
    }
  }

  let piInForce = null;          // what slow control says it has in force, by group
  function paintTicks(hostId, side, groups, perms, editable, live) {
    const host = $(hostId);
    setHTML(host, groups.map(g => {
      let tag = "";
      if (live && g.key in live) {
        tag = `<span class="live ${live[g.key] ? "yes" : "no"}">${live[g.key] ? "in force on the Pi" : "not in force on the Pi"}</span>`;
      }
      return `<label class="tick"><input type="checkbox" data-side="${side}" data-key="${esc(g.key)}"`
        + `${perms[g.key] ? " checked" : ""}${editable ? "" : " disabled"}>`
        + `<span><span class="l">${esc(g.label)}</span>${tag}<br><span class="w">${esc(g.what || "")}</span></span></label>`;
    }).join(""));
  }

  async function refresh() {
    if (busy) return;
    const r = await call("GET", "state");
    if (r.ok) paint(r.j);
    else $("pill").textContent = "panel not answering";
  }

  async function refreshPi() {
    const r = await call("GET", "pi");
    const v = r.ok ? r.j : {};
    const el = $("pi-view");
    if (!v || v.available === false) {
      piInForce = null;
      el.textContent = "Slow control: " + ((v && v.why) || "no answer")
        + ". Until it is updated, its AI arms are still set on the Pi's Control page.";
      return;
    }
    piInForce = v.in_force || null;
    el.textContent = `Slow control sees the instrument ${v.on ? "ON" : "OFF"}`
      + (v.grant_age_s != null ? `, from a grant ${Math.round(v.grant_age_s)} s old` : "")
      + (v.why ? ` (${v.why})` : "") + ".";
  }

  // ---- actions --------------------------------------------------------------
  $("signin-form").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    msg("si-msg", "");
    const r = await call("POST", "signin", { email: $("si-email").value, password: $("si-password").value });
    if (!r.ok) return msg("si-msg", errOf(r));
    $("si-password").value = "";
    await afterSignIn();
  });

  $("signup-form").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    msg("su-msg", "");
    if ($("su-password").value !== $("su-password2").value) return msg("su-msg", "the two passwords differ");
    const r = await call("POST", "signup", {
      name: $("su-name").value, email: $("su-email").value, phone: $("su-phone").value,
      password: $("su-password").value, operator_key: $("su-key").value.trim(),
    });
    if (!r.ok) return msg("su-msg", errOf(r));
    for (const id of ["su-password", "su-password2", "su-key"]) $(id).value = "";
    await afterSignIn();
  });

  async function afterSignIn() {
    await refresh();
    // Signing in on the way to slow control (instrument.py /handoff): go back there.
    const to = new URLSearchParams(location.search).get("handoff");
    if (to) location.href = "handoff?to=" + encodeURIComponent(to);
  }

  $("signout").addEventListener("click", async () => {
    const last = S && (S.sessions || []).length <= 1 && S.on;
    if (last && !confirm("You are the last person signed in: signing out turns the instrument OFF. Sign out?")) return;
    await call("POST", "signout");
    refresh();
  });

  $("btn-on").addEventListener("click", async () => {
    const daq = (S.daq_groups || []).filter(g => (S.permissions.daq || {})[g.key]).map(g => g.label);
    const slow = (S.slow_groups || []).filter(g => (S.permissions.slow || {})[g.key]).map(g => g.label);
    if (!confirm("Turn the instrument ON?\n\nThe AI may then use, with no time limit:\n"
      + `  DAQ: ${daq.join(", ") || "nothing"}\n  Slow control: ${slow.join(", ") || "nothing"}\n\n`
      + "Everyone signed in gets a status email now and every 12 h.")) return;
    msg("power-msg", "");
    const r = await call("POST", "on", {});
    if (!r.ok) msg("power-msg", errOf(r));
    refresh();
  });

  $("btn-off").addEventListener("click", async () => {
    const reason = prompt("Turn the instrument OFF: the AI may then change nothing. Reason (optional):", "");
    if (reason === null) return;
    const r = await call("POST", "off", { reason });
    if (!r.ok) msg("power-msg", errOf(r));
    refresh();
  });

  document.addEventListener("change", async (ev) => {
    const t = ev.target;
    if (!t.matches || !t.matches("input[type=checkbox][data-side]")) return;
    const side = t.dataset.side, key = t.dataset.key;
    busy = true;
    const r = await call("POST", "permissions", { permissions: { [side]: { [key]: t.checked } } });
    busy = false;
    if (!r.ok) { alert(errOf(r)); t.checked = !t.checked; }
    refresh();
  });

  $("sessions").addEventListener("click", async (ev) => {
    const b = ev.target.closest("button[data-sid]");
    if (!b) return;
    if (!confirm("Sign this browser out?")) return;
    const r = await call("POST", `sessions/${b.dataset.sid}/signout`, {});
    if (!r.ok) alert(errOf(r));
    refresh();
  });

  $("me-form").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const body = { name: $("me-name").value, email: $("me-email").value, phone: $("me-phone").value,
                   notify: $("me-mail").checked ? ["email"] : [] };
    if ($("me-password").value) body.password = $("me-password").value;
    const r = await call("POST", "account", body);
    msg("me-msg", r.ok ? "saved" : errOf(r), r.ok);
    $("me-password").value = "";
    delete $("me-form").dataset.filled;
    refresh();
  });

  $("btn-test").addEventListener("click", async () => {
    msg("me-msg", "sending…", true);
    const r = await call("POST", "notify/test", {});
    msg("me-msg", r.ok ? `sent to ${(r.j.to || []).join(", ")}` : errOf(r), r.ok);
  });

  $("btn-preview").addEventListener("click", async () => {
    const r = await call("GET", "status-text");
    $("status-text").textContent = r.ok ? r.j.text : errOf(r);
    show("status-text", true);
  });

  $("btn-send").addEventListener("click", async () => {
    const r = await call("POST", "notify/now", {});
    alert(r.ok ? `Sent to ${(r.j.to || []).join(", ")}` : errOf(r));
    refresh();
  });

  // Prefill the key for a browser that already has it (the Experiment tab's).
  try { const k = localStorage.getItem(KEY_STORE); if (k) $("su-key").value = k; } catch (e) { }

  refresh();
  refreshPi();
  setInterval(refresh, 5000);
  setInterval(refreshPi, 20000);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
})();
