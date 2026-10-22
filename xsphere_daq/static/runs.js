/* xsphere-daq runs page — review, approve and follow run lists.
 *
 * Run lists are written by a person or by the AI (through agent_mcp.py) and
 * submitted to /experiment/api/runs. Nothing they ask for touches hardware
 * until it is approved here — or until the operator HANDS OVER, opening a
 * time-limited window in which the AI's run lists are approved on arrival.
 *
 * Everything an AI wrote (title, rationale, notes) is rendered as text, never
 * as HTML.
 */
"use strict";

// The panel may sit behind a path prefix, and the page may be opened as
// /experiment or /experiment/ — so anchor on the mount name, not on a slash.
const API = location.pathname.replace(/\/experiment(\/.*)?$/, "") + "/experiment/api";
const $ = id => document.getElementById(id);
let selected = null;             // the run list in the detail pane
let selectedObs = null;          // or the burst / watch in it (bench.js)
let view = "journal";            // which list the left column shows
let lastRuns = [];
let detailSeq = 0;
let shownSig = "";               // the run record the detail pane is showing
let shownStatus = "";

// ----------------------------------------------------------------- utils --
function el(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === "class") e.className = v;
    else if (k === "text") e.textContent = v;
    else if (k.startsWith("on")) e[k] = v;
    else if (v !== undefined && v !== null && v !== false) e.setAttribute(k, v);
  }
  for (const k of kids.flat()) {
    if (k === null || k === undefined || k === false) continue;
    e.appendChild(typeof k === "string" || typeof k === "number"
                  ? document.createTextNode(String(k)) : k);
  }
  return e;
}
function toast(msg) {
  const t = $("toast");
  t.textContent = msg;
  t.style.display = "block";
  clearTimeout(t._h);
  t._h = setTimeout(() => { t.style.display = "none"; }, 4000);
}
// The operator key (experiment.py): operator-only actions (arming AI bursts,
// approving run lists, your own bursts) need it. Asked for once, kept in this
// browser. Without it the panel treats the caller as the AI.
const KEY_STORE = "xsphere.operator.key";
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
async function call(method, path, body, retried) {
  const init = { method, headers: { "Accept": "application/json" } };
  const key = opKey();
  if (key) init.headers["X-Operator-Key"] = key;
  if (body !== undefined) {
    init.headers["Content-Type"] = "application/json";
    init.body = JSON.stringify(body);
  }
  let r;
  try { r = await fetch(API + path, init); }
  catch (e) { return { ok: false, status: 0, j: { detail: "no reply from the panel" } }; }
  let j = {};
  try { j = await r.json(); } catch (e) { }
  if (r.status === 401 && !retried
      && askKey(key ? "That operator key was not accepted." : "This is an operator action.")) {
    return call(method, path, body, true);
  }
  return { ok: r.ok, status: r.status, j: j || {} };
}
const errText = r => (r.j && r.j.detail) ? String(r.j.detail)
                   : r.status ? `error ${r.status}` : "no reply from the panel";
const fmt = (v, d = 2) => (v === null || v === undefined || v === "") ? "—"
                         : (typeof v === "number" ? v.toFixed(d) : String(v));
const sgn = (v, d = 2) => (typeof v === "number") ? (v >= 0 ? "+" : "") + v.toFixed(d) : "—";
function setStatus(msg, err) {
  $("status").textContent = msg;
  $("status").classList.toggle("err", !!err);
}
function heat(superheat) {
  if (typeof superheat !== "number") return "";
  return superheat > 0.5 ? "hot" : superheat < -0.5 ? "cold" : "ok";
}
const ago = iso => {
  if (!iso) return "";
  const s = (Date.now() - Date.parse(iso)) / 1000;
  return s < 90 ? `${Math.round(s)} s ago` : s < 5400 ? `${Math.round(s / 60)} min ago`
       : `${(s / 3600).toFixed(1)} h ago`;
};

// ------------------------------------------------------------ conditions --
function paintConditions(st) {
  const sat = st.saturation || {};
  const sig = (st.slow && st.slow.signals) || {};
  const val = k => (sig[k] || {}).value;
  const fresh = k => (sig[k] || {}).freshness === "fresh";

  const sb = $("c-sat").querySelector(".body");
  sb.replaceChildren(
    sat.ok ? el("div", {},
      el("div", { class: "big" }, `${fmt(sat.p_mbar, 1)} mbar`),
      el("div", { class: "kv" },
        el("span", { class: "k" }, "dew point"), el("span", { class: "v" }, `${fmt(sat.tsat_k, 2)} K`), el("span"),
        el("span", { class: "k" }, "wall spread"), el("span", { class: "v" }, `${fmt(sat.spread_k, 2)} K`), el("span"),
        el("span", { class: "k" }, "worst P/Psat"), el("span", { class: "v" }, fmt(sat.min_ratio, 3)), el("span")),
      el("div", { class: "summary" }, sat.summary || ""))
    : el("div", { class: "muted" }, `unknown: ${sat.reason || "no slow-control data"}`));

  const wb = $("c-walls").querySelector(".body");
  const kv = el("div", { class: "kv" });
  for (const [name, w] of Object.entries(sat.walls || {})) {
    kv.append(el("span", { class: "k" }, name),
              el("span", { class: "v" }, w.t_k == null ? "—" : `${w.t_k.toFixed(2)} K`),
              el("span", { class: "v " + heat(w.superheat_k),
                           title: "wall temperature minus the dew point" },
                 w.superheat_k == null ? "" : `${sgn(w.superheat_k)} K`));
  }
  wb.replaceChildren(kv, el("div", { class: "summary muted" },
    "+ above the dew point (evaporating) · − below it (condensing)"));

  const gb = $("c-grad").querySelector(".body");
  const g = el("div", { class: "kv" });
  const row = (k, a, b, cls) => g.append(el("span", { class: "k" }, k),
                                         el("span", { class: "v " + (cls || "") }, a),
                                         el("span", { class: "v muted" }, b));
  row("mode", fmt(val("gradient_mode")), "");
  row("base (top)", `${fmt(val("gradient_base"), 2)} K`, "");
  row("ΔT vertical", `${fmt(val("gradient_dv"), 2)} K`, `meas ${fmt(val("dt_vertical_meas"), 2)}`);
  row("ΔT long.", `${fmt(val("gradient_dl"), 2)} K`, `meas ${fmt(val("dt_longitudinal_meas"), 2)}`);
  const errs = ["top", "bottom", "nozzle"].map(z => val(`pid_${z}_error`));
  row("PID |err| max", errs.every(e => typeof e === "number")
      ? `${Math.max(...errs.map(Math.abs)).toFixed(2)} K` : "—", "");
  gb.replaceChildren(g, st.slow && !st.slow.ok
    ? el("div", { class: "summary hot" }, `slow control: ${st.slow.error || "not ok"}`) : "");
  gb.classList.toggle("stale", !fresh("gradient_base"));

  const nb = $("c-neb").querySelector(".body");
  const n = st.nebulizer || {};
  const cams = el("div", { class: "kv" });
  for (const c of st.cameras || []) {
    const ok = c.present && c.ok;
    cams.append(el("span", { class: "k" }, c.role),
                el("span", { class: "v " + (ok ? "" : "hot") },
                   !c.present ? "absent" : ok ? `${fmt(c.fps, 1)} fps` : "down"),
                el("span", { class: "v muted" }, c.rec_state && c.rec_state !== "idle" ? c.rec_state : ""));
  }
  nb.replaceChildren(
    el("div", { class: n.output ? "hot" : "" },
       !n.available ? `unavailable ${n.error || ""}`
       : `${n.output ? "ON" : "off"} · ${fmt(n.frequency / 1000, 1)} kHz · ${fmt(n.amplitude, 1)} Vpp${n.sim ? " · SIM" : ""}`),
    cams);

  const ho = st.handover || {};
  $("hand-state").textContent = ho.active
    ? `Hand-over: the AI's run lists run on arrival — ${ho.minutes_left} min left`
    : "Hand-over off: you approve each run list";
  $("hand-state").classList.toggle("hot", !!ho.active);
  $("hand-on").hidden = !!ho.active;
  $("hand-min").hidden = !!ho.active;
  $("hand-off").hidden = !ho.active;

  if (typeof paintBench === "function") paintBench(st.bench || {});
  if (typeof paintReady === "function") paintReady(st.readiness || {}, st.flags || []);

  const run = st.run;
  const pend = (st.pending || []).length;
  const cap = st.bench && st.bench.capturing;
  setStatus((cap ? `capturing: ${cap}` : run
             ? `running: ${run.title} (step ${(run.step ?? 0) + 1}/${run.n_steps})` : "idle")
            + (pend ? ` · ${pend} run list(s) awaiting approval` : ""), false);
}

async function pollState() {
  const r = await call("GET", "/state");
  if (r.ok) paintConditions(r.j);
  else setStatus(errText(r), true);
}

$("hand-on").onclick = async () => {
  const minutes = Number($("hand-min").value);
  if (!confirm(`Hand over for ${minutes} min? Run lists the AI submits will be approved `
               + `and run as they arrive, within the limits in experiment.json.`)) return;
  const r = await call("POST", "/handover", { minutes, by: "operator" });
  toast(r.ok ? `handed over for ${minutes} min` : errText(r));
  pollState();
};
$("hand-off").onclick = async () => {
  const r = await call("POST", "/handover", { minutes: 0 });
  toast(r.ok ? "taken back: the AI's run lists wait for approval again" : errText(r));
  pollState();
};

// ------------------------------------------------------------------ list --
function chip(status) { return el("span", { class: "chip " + status }, status); }

function paintList(runs) {
  const box = $("runs");
  const order = { running: 0, pending: 1, approved: 2 };
  runs = [...runs].sort((a, b) => (order[a.status] ?? 3) - (order[b.status] ?? 3)
                                  || (b.created || "").localeCompare(a.created || ""));
  box.replaceChildren(...runs.map(r => el("div", {
      class: "runitem" + (r.id === selected ? " sel" : ""),
      onclick: () => select(r.id) },
    el("div", { class: "t" }, chip(r.status),
       r.source === "ai" ? el("span", { class: "chip ai" }, "AI") : "", r.title || r.id),
    el("div", { class: "m" }, `${r.n_steps} steps · ${r.author || r.source} · ${ago(r.created)}`
       + (r.status === "running" && r.step != null ? ` · step ${r.step + 1}` : "")
       + (r.error ? ` · ${r.error}` : "")))));
  if (!runs.length) box.replaceChildren(el("p", { class: "muted" },
    "No run lists yet. The AI submits them with submit_run_list, or paste one above."));
}

async function pollRuns() {
  const r = await call("GET", "/runs?limit=100");
  if (!r.ok) return;
  lastRuns = r.j;
  paintList(lastRuns);
  if (!selected && !selectedObs && view === "runs" && lastRuns.length) {
    const first = lastRuns.find(x => x.status === "pending" || x.status === "running");
    if (first) select(first.id);
  }
}

// ---------------------------------------------------------------- detail --
function select(id) {
  selected = id;
  selectedObs = null;
  shownSig = "";
  paintList(lastRuns);
  loadDetail();
}

function stepText(s) {
  switch (s.do) {
    case "set": return `${s.control}: ${fmt(s.from, 3)} → ${fmt(s.value, 3)} ${s.unit || ""}`;
    case "settle": return `|PID error| ≤ ${s.tol_k} K for ${s.hold_s} s (timeout ${s.timeout_s} s, then ${s.on_timeout})`;
    case "wait": return `${s.seconds} s`;
    case "shot": return `${s.label}: pre ${s.pre_s} s · nebulize ${s.nebulize_s} s · post ${s.post_s} s · `
                      + `${(s.cameras || []).join(", ")}${s.record ? " · recorded" : ""}`;
    case "snapshot": return `${s.label}: ${(s.cameras || []).join(", ")}`;
    case "note": return s.text || "";
    default: return JSON.stringify(s);
  }
}

function fileUrl(run, dir, f) {
  return `${API}/runs/${encodeURIComponent(run.id)}/files/${encodeURIComponent(dir)}/${encodeURIComponent(f)}`;
}

function shotResult(run, res) {
  const wrap = el("div", { class: "res" });
  const t = el("table", { class: "metrics" },
    el("tr", {}, el("th", {}, "camera"), el("th", {}, "seen"), el("th", {}, "rise"),
       el("th", {}, "peak"), el("th", {}, "1/e after off"), el("th", {}, "clear after off"),
       el("th", {}, "left at end")));
  const thumbs = el("div", { class: "thumbs" });
  for (const [role, c] of Object.entries(res.cameras || {})) {
    // Report whichever statistic saw more: the haze (diffuse) or a point (spot).
    const d = c.diffuse || {}, s = c.spot || {};
    const m = (s.contrast || 0) > 3 * (d.contrast || 0) ? s : d;
    t.append(el("tr", {},
      el("td", {}, role + (m === s ? " (spot)" : "")),
      el("td", { class: c.detected ? "ok" : "" }, c.detected ? "yes" : "no"),
      el("td", {}, m.t_rise == null ? "—" : `${m.t_rise.toFixed(2)} s`),
      el("td", {}, m.t_peak == null ? "—" : `${m.t_peak.toFixed(2)} s`),
      el("td", {}, m.t_decay_1e == null ? (c.detected ? "> end" : "—") : `${m.t_decay_1e.toFixed(2)} s`),
      el("td", {}, m.t_clear == null ? (c.detected ? "> end" : "—") : `${m.t_clear.toFixed(2)} s`),
      el("td", { class: c.persisting ? "ok" : "" },
         c.persisting ? "PERSISTING" : m.end_fraction == null ? "—" : `${(100 * m.end_fraction).toFixed(0)} %`)));
    for (const k of ["sheet", "diff"]) {
      const f = (c.files || {})[k];
      if (!f) continue;
      const u = fileUrl(run, res.dir, f);
      thumbs.append(el("a", { href: u, target: "_blank", title: `${role} ${k}` },
                       el("img", { src: u, alt: `${role} ${k}`, loading: "lazy" })));
    }
  }
  const sat = res.saturation_before || {};
  wrap.append(t, thumbs);
  if (sat.tsat_k != null) {
    wrap.append(el("div", {}, `at P ${fmt(sat.p_mbar, 1)} mbar, dew point ${fmt(sat.tsat_k, 2)} K, `
                + `wall superheat ${sgn(sat.min_superheat_k)}…${sgn(sat.max_superheat_k)} K`));
  }
  for (const w of res.warnings || []) wrap.append(el("div", { class: "w" }, w));
  return wrap;
}

function resultCell(run, s) {
  if (s.error) return el("div", { class: "res hot" }, s.error);
  const r = s.result;
  if (!r) return el("span");
  if (s.do === "shot") return shotResult(run, r);
  if (s.do === "set") return el("div", { class: "res" }, `read back ${fmt(r.readback, 3)}`);
  if (s.do === "settle") return el("div", { class: "res" }, r.settled === false
    ? `did not settle (worst ${fmt(r.worst_error_k, 3)} K)`
    : `settled in ${fmt(r.settled_after_s, 0)} s (worst ${fmt(r.worst_error_k, 3)} K)`);
  if (s.do === "snapshot") {
    const th = el("div", { class: "thumbs" });
    for (const [role, f] of Object.entries(r.files || {})) {
      const u = fileUrl(run, r.dir, f);
      th.append(el("a", { href: u, target: "_blank" }, el("img", { src: u, alt: role, loading: "lazy" })));
    }
    return th;
  }
  return el("span");
}

async function act(path, okMsg) {
  const r = await call("POST", path);
  if (r.ok) toast(okMsg);
  else {
    const v = r.j && r.j.validation;
    toast(v ? `refused: ${(v.errors || []).map(e => e.msg).join("; ")}` : errText(r));
  }
  await pollRuns();
  loadDetail();
  pollState();
}

async function loadDetail() {
  if (!selected || selectedObs) return;
  const seq = ++detailSeq;
  const r = await call("GET", `/runs/${encodeURIComponent(selected)}`);
  if (seq !== detailSeq) return;
  const box = $("detail");
  if (!r.ok) {
    shownSig = "";
    box.replaceChildren(el("p", { class: "muted pad" }, errText(r)));
    return;
  }
  const run = r.j;
  // Repaint only when the record changed: a repaint replaces the buttons, and
  // one landing between press and release swallows the operator's click.
  const sig = JSON.stringify(run);
  shownStatus = run.status;
  if (sig === shownSig) return;
  shownSig = sig;
  const v = run.validation || {};
  const id = encodeURIComponent(run.id);
  const buttons = el("div", { class: "row" });
  if (run.status === "pending") {
    buttons.append(
      el("button", { onclick: () => act(`/runs/${id}/approve?by=operator`, "approved: queued to run") },
         "Approve and run"),
      el("button", { class: "ghost", onclick: () => {
          const why = prompt("Reason for rejecting (optional; the AI sees it):", "");
          if (why === null) return;
          act(`/runs/${id}/reject?by=operator&reason=${encodeURIComponent(why)}`, "rejected");
        } }, "Reject"));
  }
  if (run.status === "running" || run.status === "approved") {
    buttons.append(el("button", { class: "warn", onclick: () => {
      if (confirm("Abort this run? The nebulizer is switched off; setpoints stay where they are."))
        act(`/runs/${id}/abort?by=operator`, "abort requested");
    } }, run.status === "running" ? "Abort" : "Cancel"));
  }
  const msgs = el("div", { class: "msgs" },
    (v.errors || []).map(e => el("div", { class: "e" }, `✗ ${e.step != null ? `step ${e.step}: ` : ""}${e.msg}`)),
    (v.warnings || []).map(w => el("div", { class: "w" }, `! ${w.step != null ? `step ${w.step}: ` : ""}${w.msg}`)));
  const table = el("table", { class: "steps" },
    el("tr", {}, el("th", {}, "#"), el("th", {}, "step"), el("th", {}, "what"),
       el("th", {}, "state"), el("th", {}, "result")));
  (run.steps || []).forEach((s, i) => table.append(el("tr", { class: s.state },
    el("td", {}, i), el("td", {}, s.do), el("td", {}, stepText(s)),
    el("td", {}, chip(s.state || "pending")), el("td", {}, resultCell(run, s)))));
  box.replaceChildren(
    el("h2", {}, run.title || run.id),
    el("div", {}, chip(run.status), run.source === "ai" ? el("span", { class: "chip ai" }, "AI") : "",
       el("span", { class: "muted" },
          ` ${run.id} · by ${run.author || run.source} · ${ago(run.created)} · at least `
          + `${((v.estimate_s || 0) / 60).toFixed(1)} min`
          + (run.approved_by ? ` · approved by ${run.approved_by}` : ""))),
    run.rationale ? el("div", { class: "rationale" }, run.rationale) : "",
    run.error ? el("div", { class: "msgs" }, el("div", { class: "e" }, run.error)) : "",
    msgs, buttons, table,
    el("div", { class: "events" }, (run.events || []).map(e => `${e.t}  ${e.msg}`).join("\n")));
}

// ----------------------------------------------------------------- paste --
$("paste-toggle").onclick = () => { $("paste").hidden = !$("paste").hidden; };
function pastedPlan() {
  try { return JSON.parse($("paste-text").value); }
  catch (e) { $("paste-out").textContent = `not JSON: ${e.message}`; return null; }
}
$("paste-check").onclick = async () => {
  const plan = pastedPlan();
  if (!plan) return;
  const r = await call("POST", "/validate", plan);
  if (!r.ok) { $("paste-out").textContent = errText(r); return; }
  const v = r.j;
  $("paste-out").textContent = (v.ok ? "valid" : "INVALID")
    + ` · at least ${((v.estimate_s || 0) / 60).toFixed(1)} min\n`
    + (v.errors || []).map(e => `✗ step ${e.step}: ${e.msg}`).join("\n")
    + (v.warnings || []).map(w => `\n! step ${w.step}: ${w.msg}`).join("");
};
$("paste-submit").onclick = async () => {
  const plan = pastedPlan();
  if (!plan) return;
  const r = await call("POST", "/runs?source=operator", plan);
  if (!r.ok) {
    const v = r.j && r.j.validation;
    $("paste-out").textContent = v ? (v.errors || []).map(e => `✗ step ${e.step}: ${e.msg}`).join("\n")
                                   : errText(r);
    return;
  }
  $("paste-out").textContent = `submitted as ${r.j.id}; approve it to run`;
  await pollRuns();
  select(r.j.id);
};

// ------------------------------------------------------------------ boot --
pollState();
pollRuns();
setInterval(() => { if (!document.hidden) pollState(); }, 2000);
setInterval(() => { if (!document.hidden) pollRuns(); }, 3000);
setInterval(() => {
  if (document.hidden || !selected || selectedObs) return;
  const r = lastRuns.find(x => x.id === selected);
  // Follow a live run, and catch the poll that sees it finish.
  if (r && (["running", "approved"].includes(r.status) || r.status !== shownStatus)) loadDetail();
}, 2000);
