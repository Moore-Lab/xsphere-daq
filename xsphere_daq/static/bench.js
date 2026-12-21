/* xsphere-daq experiment page — the bench: AI bursts, your bursts, the journal.
 *
 * The everyday mode (bench.py): you run the experiment, and the AI is an extra
 * pair of eyes. It fires short nebulizer bursts while every camera is sampled,
 * but only while you have ARMED it here, within the per-burst maximum and the
 * total budget you choose (nebulizing too long puts xenon on the walls). Every
 * burst and watch, yours or the AI's, is filed in the journal with the
 * conditions it was taken at, and notes from either of you sit beside them.
 *
 * Loaded after runs.js and uses its helpers (el, call, toast, fmt, sgn, heat)
 * and its selection state (selected / selectedObs / view). Everything the AI
 * wrote is rendered as text, never as HTML.
 */
"use strict";

let journalRows = [];
let journalSig = "";
let armFilled = false;
let obsShownSig = "";

const hhmmss = iso => (iso || "").slice(11, 19);

// ------------------------------------------------------------------ arming --
function paintBench(b) {
  const armed = !!b.armed;
  const inst = b.mode === "instrument";      // Instrument On/Off (instrument.py) sets the arm
  $("c-arm").classList.toggle("armed", armed);
  $("arm-state").textContent = inst
    ? (armed
      ? `ARMED while the instrument is on (by ${b.by || "?"}) · up to ${b.max_burst_s} s each · `
        + `${b.budget_left_s} of ${b.budget_s} s left in any 24 h · ${b.bursts} burst(s) in 24 h`
      : `Not armed: ${b.why_not || "the instrument does not allow AI bursts"}. `
        + "Set it on the Instrument page (/instrument/).")
    : armed
    ? `ARMED for ${b.minutes_left} min more · up to ${b.max_burst_s} s each · `
      + `${b.budget_left_s} of ${b.budget_s} s left · ${b.bursts} burst(s) so far`
    : "Not armed: the AI cannot nebulize. It can still watch, and read your bursts.";
  $("arm-form").hidden = armed || inst;
  $("arm-off").hidden = !armed || inst;
  if (!armFilled && b.defaults) {
    $("arm-min").value = b.defaults.minutes;
    $("arm-max").value = b.defaults.max_burst_s;
    $("arm-budget").value = b.defaults.budget_s;
    $("arm-gap").value = b.defaults.min_gap_s;
    armFilled = true;
  }
  $("op-burst").disabled = $("op-watch").disabled = !!b.capturing;
}

$("arm-on").onclick = async () => {
  const body = { minutes: Number($("arm-min").value), max_burst_s: Number($("arm-max").value),
                 budget_s: Number($("arm-budget").value), min_gap_s: Number($("arm-gap").value),
                 by: "operator" };
  if (!confirm(`Let the AI nebulize for the next ${body.minutes} min: up to `
               + `${body.max_burst_s} s per burst, ${body.budget_s} s in all, `
               + `${body.min_gap_s} s apart?`)) return;
  const r = await call("POST", "/arm", body);
  toast(r.ok ? "armed" : errText(r));
  pollState();
  pollJournal();
};
$("arm-off").onclick = async () => {
  const r = await call("POST", "/arm", { minutes: 0, by: "operator" });
  toast(r.ok ? "disarmed: the AI can no longer nebulize" : errText(r));
  pollState();
  pollJournal();
};

// ------------------------------------------------------------- readiness --
function paintReady(rd, flags) {
  const box = $("c-ready").querySelector(".body");
  const ready = !!rd.ready;
  $("c-ready").classList.toggle("ready", ready);
  $("c-ready").classList.toggle("notready", !ready);
  const list = el("div", { class: "ritems" },
    (rd.items || []).map(i => el("div", { class: "ritem " + (i.ok === true ? "ok" : i.ok === false ? "hot" : "unset") },
      el("span", { class: "rmark" }, i.ok === true ? "✓" : i.ok === false ? "✗" : "?"),
      el("span", { class: "rid" }, i.id), el("span", { class: "rmsg" }, i.msg))));
  const fl = (flags || []).filter(f => f.severity !== "block");   // blocking ones are in "plausible"
  box.replaceChildren(
    el("div", { class: "big " + (ready ? "ok" : "hot") }, ready ? "READY" : "NOT READY"),
    list,
    fl.length ? el("div", { class: "summary" }, el("b", {}, "Also doubtful: "),
                   fl.map(f => f.msg).join(" · ")) : "");
}

// The operator's own actions need the key; without it the panel would treat
// this page as the AI (and answer "not armed" rather than ask for the key).
async function ensureOperator() {
  for (let tries = 0; tries < 2; tries++) {
    const r = await call("GET", "/operator");
    if (r.ok && r.j.unlocked) return true;
    if (!askKey(opKey() ? "That operator key was not accepted." : "This is an operator action.")) return false;
  }
  const r = await call("GET", "/operator");
  return !!(r.ok && r.j.unlocked);
}

async function capture(path, body, what) {
  if (!(await ensureOperator())) { toast("operator key needed"); return; }
  $("op-burst").disabled = $("op-watch").disabled = true;
  toast(`${what}… results in ~${Math.round((body.nebulize_s || 0) + (body.seconds || 13.5))} s`);
  let r = await call("POST", path, body);
  if (r.status === 409 && r.j && r.j.readiness) {
    const why = (r.j.readiness.items || []).filter(i => i.ok !== true)
      .map(i => `• ${i.id}: ${i.msg}`).join("\n");
    if (confirm(`The rig is NOT READY to nebulize:\n\n${why}\n\nBurst anyway? `
                + `(The override is recorded in the journal.)`)) {
      r = await call("POST", path, { ...body, override: true });
    } else {
      toast("not fired");
      pollState();
      return;
    }
  }
  if (!r.ok) toast(`${what}: ${errText(r)}`);
  else {
    toast(`${what} filed as ${r.j.id}`);
    await pollJournal();
    selectObs(r.j.id);
  }
  pollState();
}
$("op-burst").onclick = () => {
  const s = Number($("op-neb").value);
  if (!(s > 0)) { toast("burst for how many seconds?"); return; }
  capture("/burst", { nebulize_s: s, record: true }, `burst ${s} s`);
};
$("op-watch").onclick = () => capture("/watch", { seconds: 10 }, "watch 10 s");
$("stop").onclick = async () => {
  const r = await call("POST", "/stop?by=operator");
  toast(r.ok ? ((r.j.stopped || []).length ? `stopped ${r.j.stopped.join(", ")}` : "nothing running; nebulizer off")
             : errText(r));
  pollState();
};

// ------------------------------------------------------------------- tabs --
function showView(v) {
  view = v;
  $("journal-panel").hidden = v !== "journal";
  $("runs-panel").hidden = v !== "runs";
  $("tab-journal").classList.toggle("on", v === "journal");
  $("tab-runs").classList.toggle("on", v === "runs");
}
$("tab-journal").onclick = () => showView("journal");
$("tab-runs").onclick = () => { showView("runs"); pollRuns(); };

// ---------------------------------------------------------------- journal --
function wallsLine(c) {
  const w = Object.values((c && c.walls) || {}).map(w => sgn(w.superheat_k, 1)).join(" / ");
  if (!c || c.p_mbar == null) return "conditions unavailable";
  if (c.liquid_possible === false) return `P ${fmt(c.p_mbar, 0)} mbar · no liquid xenon possible`;
  return `P ${fmt(c.p_mbar, 0)} mbar · dew point ${fmt(c.tsat_k, 2)} K · walls ${w} K`;
}
function metricsLine(m) {
  return Object.entries(m || {}).map(([role, v]) => !v.seen ? `${role}: not seen`
    : `${role}: 1/e ${v.t_decay_1e == null ? "> end" : v.t_decay_1e.toFixed(2) + " s"}, `
      + `clear ${v.t_clear == null ? "> end" : v.t_clear.toFixed(2) + " s"}`
      + (v.persisting ? " PERSISTING" : "")).join(" · ");
}
function who(by) { return by === "ai" ? "AI" : by || "?"; }

function journalItem(e) {
  if (e.kind === "burst" || e.kind === "watch") {
    return el("div", { class: "jitem obs" + (e.obs === selectedObs ? " sel" : ""),
                       onclick: () => selectObs(e.obs) },
      el("div", { class: "h" }, `${hhmmss(e.t)} ${e.kind} · ${who(e.by)}`
         + (e.nebulize_s ? ` · ${e.nebulize_s} s` : "") + (e.aborted ? " · aborted" : ""),
         e.readiness && e.readiness.override
           ? el("span", { class: "hot" }, ` · OVERRIDE: not ready (${(e.readiness.failing || []).join(", ")})`)
           : e.readiness && e.readiness.vouched
             ? el("span", { class: "hot" }, ` · AI access: you vouched for unset ${(e.readiness.unset || []).join(", ")}`)
             : ""),
      el("div", { class: "c" }, wallsLine(e.conditions)),
      el("div", { class: "m" }, metricsLine(e.metrics)),
      e.text ? el("div", { class: "n" }, e.text) : "");
  }
  if (e.kind === "note") {
    return el("div", { class: "jitem note" + (e.by === "ai" ? " ai" : "") },
      el("div", { class: "h" }, `${hhmmss(e.t)} ${who(e.by)} note`
         + (e.obs ? ` on ${e.obs}` : "")),
      el("div", { class: "n" }, e.text || ""));
  }
  return el("div", { class: "jitem arm" }, `${hhmmss(e.t)} ${e.text || e.kind}`);
}

function paintJournal() {
  const rows = [...journalRows].reverse();
  $("journal").replaceChildren(...rows.map(journalItem));
  if (!rows.length) $("journal").replaceChildren(el("p", { class: "muted" },
    "Nothing yet. Bursts and watches (yours or the AI's) and notes appear here, "
    + "with the conditions they were taken at."));
}

async function pollJournal() {
  const r = await call("GET", "/journal?limit=300");
  if (!r.ok) return;
  const sig = JSON.stringify(r.j);
  if (sig === journalSig) return;
  journalSig = sig;
  journalRows = r.j;
  paintJournal();
  if (selectedObs) loadObs();                     // a new note may belong to it
}

$("j-add").onclick = async () => {
  const text = $("j-note").value.trim();
  if (!text) return;
  const r = await call("POST", "/journal", { text, by: "operator" });
  if (r.ok) { $("j-note").value = ""; pollJournal(); } else toast(errText(r));
};
$("j-note").onkeydown = ev => { if (ev.key === "Enter") $("j-add").click(); };

// ------------------------------------------------------- one observation --
function selectObs(id) {
  selectedObs = id;
  selected = null;
  obsShownSig = "";
  if (view !== "journal") showView("journal");
  paintJournal();
  paintList(lastRuns);
  loadObs();
}

function obsUrl(id, f) {
  return `${API}/obs/${encodeURIComponent(id)}/files/${f.split("/").map(encodeURIComponent).join("/")}`;
}

async function loadObs() {
  const id = selectedObs;
  if (!id) return;
  const r = await call("GET", `/obs/${encodeURIComponent(id)}`);
  if (id !== selectedObs) return;
  const box = $("detail");
  if (!r.ok) { box.replaceChildren(el("p", { class: "muted pad" }, errText(r))); return; }
  const rec = r.j;
  const notes = journalRows.filter(e => e.kind === "note" && e.obs === id);
  const sig = JSON.stringify([rec.id, notes]);
  if (sig === obsShownSig) return;                // keep focus in the note box
  obsShownSig = sig;

  const spec = rec.spec || {};
  const n = rec.nebulizer || {};
  const sat = (rec.conditions_before || {}).saturation || {};
  const sig2 = (rec.conditions_before || {}).signals || {};
  const tl = rec.timeline_s || {};

  const cond = el("div", { class: "kv" });
  if (sat.ok) {
    cond.append(el("span", { class: "k" }, "pressure"), el("span", { class: "v" }, `${fmt(sat.p_mbar, 1)} mbar`), el("span"),
                el("span", { class: "k" }, "dew point"), el("span", { class: "v" }, `${fmt(sat.tsat_k, 2)} K`), el("span"));
    for (const [name, w] of Object.entries(sat.walls || {})) {
      cond.append(el("span", { class: "k" }, name),
                  el("span", { class: "v" }, w.t_k == null ? "—" : `${w.t_k.toFixed(2)} K`),
                  el("span", { class: "v " + heat(w.superheat_k) }, w.superheat_k == null ? "" : `${sgn(w.superheat_k)} K`));
    }
    cond.append(el("span", { class: "k" }, "gradient"),
                el("span", { class: "v" }, `base ${fmt(sig2.gradient_base, 1)} · dv ${fmt(sig2.gradient_dv, 1)} · dl ${fmt(sig2.gradient_dl, 1)}`),
                el("span"));
  }

  const t = el("table", { class: "metrics" },
    el("tr", {}, el("th", {}, "camera"), el("th", {}, "seen"), el("th", {}, "rise"),
       el("th", {}, "peak"), el("th", {}, spec.nebulize_s ? "1/e after off" : "1/e"),
       el("th", {}, spec.nebulize_s ? "clear after off" : "clear"), el("th", {}, "left at end")));
  const sheets = el("div", { class: "sheets" });
  for (const [role, c] of Object.entries(rec.cameras || {})) {
    const d = c.diffuse || {}, s = c.spot || {};
    const m = (s.contrast || 0) > 3 * (d.contrast || 0) ? s : d;
    const seen = !!(d.detected || s.detected), persist = !!(d.persisting || s.persisting);
    t.append(el("tr", {},
      el("td", {}, role + (m === s ? " (spot)" : "")),
      el("td", { class: seen ? "ok" : "" }, seen ? "yes" : "no"),
      el("td", {}, m.t_rise == null ? "—" : `${m.t_rise.toFixed(2)} s`),
      el("td", {}, m.t_peak == null ? "—" : `${m.t_peak.toFixed(2)} s`),
      el("td", {}, m.t_decay_1e == null ? (seen ? "> end" : "—") : `${m.t_decay_1e.toFixed(2)} s`),
      el("td", {}, m.t_clear == null ? (seen ? "> end" : "—") : `${m.t_clear.toFixed(2)} s`),
      el("td", { class: persist ? "ok" : "" },
         persist ? "PERSISTING" : m.end_fraction == null ? "—" : `${(100 * m.end_fraction).toFixed(0)} %`)));
    const f = c.files || {};
    const pair = el("div", { class: "pair" });
    for (const k of ["sheet", "diff"]) {
      if (!f[k]) continue;
      const u = obsUrl(id, f[k]);
      pair.append(el("a", { href: u, target: "_blank", title: `${role} ${k}` },
                     el("img", { src: u, alt: `${role} ${k === "sheet" ? "frames" : "difference"}`, loading: "lazy" })));
    }
    if (pair.childNodes.length) sheets.append(el("h3", {}, role), pair);
  }

  const noteInput = el("input", { type: "text", placeholder: "note on this capture…",
                                  "aria-label": "add a note on this capture" });
  const addNote = async () => {
    const text = noteInput.value.trim();
    if (!text) return;
    const r2 = await call("POST", "/journal", { text, by: "operator", obs: id });
    if (r2.ok) { noteInput.value = ""; await pollJournal(); } else toast(errText(r2));
  };
  noteInput.onkeydown = ev => { if (ev.key === "Enter") addNote(); };

  box.replaceChildren(
    el("h2", {}, rec.id),
    el("div", { class: "muted" },
       `${rec.kind} by ${who(rec.by)} · ${rec.started || ""}`
       + (spec.nebulize_s ? ` · nebulized ${spec.nebulize_s} s at ${fmt((n.frequency || 0) / 1000, 1)} kHz, ${fmt(n.amplitude, 1)} Vpp`
                          : " · nothing fired")
       + ` · on ${fmt(tl.nebulizer_on, 2)} s, off ${fmt(tl.nebulizer_off, 2)} s, end ${fmt(tl.end, 1)} s`
       + (rec.aborted ? " · ABORTED" : "")),
    rec.note ? el("div", { class: "rationale" }, rec.note) : "",
    el("div", { class: "row", style: "align-items:flex-start; gap:24px" },
       el("div", {}, el("h3", {}, "Conditions at the burst"), cond,
          el("div", { class: "summary" }, sat.summary || "")),
       el("div", {}, el("h3", {}, "Mist"), t)),
    el("div", { class: "msgs" }, (rec.warnings || []).map(w => el("div", { class: "w" }, `! ${w}`))),
    el("h3", {}, "Notes"),
    el("div", { class: "obsnotes" }, notes.length ? notes.map(journalItem)
       : el("div", { class: "muted" }, "none yet")),
    el("div", { class: "row notebox" }, noteInput,
       el("button", { class: "ghost tiny", onclick: addNote }, "add")),
    sheets);
}

// ------------------------------------------------------------------- boot --
showView("journal");
pollJournal();
setInterval(() => { if (!document.hidden) pollJournal(); }, 3000);
