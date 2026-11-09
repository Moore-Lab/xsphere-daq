/* xsphere-daq Timelapse & archive page.
 *
 * Everything the cameras keep, in one place:
 *   - the always-on archive (camera_dock/archive.py): every camera at 1 Hz onto
 *     the data drive, reduced to 1 frame / 100 s after 14 days. On/off, rate,
 *     size and per-camera choice are the dock's config (saved on D:);
 *   - timelapse all and record all (camera_dock webapp.AllCameras): manual,
 *     into captures\ and recordings\, never reduced. A manual timelapse
 *     supersedes the archive on its camera while it runs;
 *   - storage: the drive, each day folder's frames and size, reduced or not
 *     (REDUCED.json, written by xsphere_daq/archive_reduce.py), and the
 *     reducer's next scheduled run.
 *
 * Served from /static/ while the panel runs, so it can be newer than the
 * server: a 404 from the dock's /all/status means a panel started before these
 * routes existed, and the page says to restart it instead of failing.
 */
"use strict";

const ROOT = location.pathname.replace(/\/static\/timelapse\.html$/, "");
const CAM = ROOT + "/cameras";
const ALL = CAM + "/all";
const ARCH = CAM + "/archive";
const POLL_MS = 2000, DAYS_MS = 15000;
const TL_PRESETS = [[1, "1 Hz"], [5, "0.2 Hz"], [10, "0.1 Hz"], [60, "1/min"], [600, "1/10 min"]];

const $ = id => document.getElementById(id);
let S = null;                 // last /all/status
let roster = [];              // last /cameras
let tlDetail = {};            // camera -> /timelapse/status, for timelapses not ours
let days = null;              // last /archive/days
let up = null;                // the routes exist (null: not asked yet)
let lost = false;             // the last poll got no reply
let polledAt = 0;
let tlPick = 1;               // the chosen timelapse interval, s
let suspended = false, timer = null, daysTimer = null, tick = 0;

// ----------------------------------------------------------------- utils --
function toast(msg) {
  const t = $("toast");
  t.textContent = msg;
  t.style.display = "block";
  clearTimeout(t._h);
  t._h = setTimeout(() => { t.style.display = "none"; }, 4000);
}
async function call(url, method) {
  let r;
  try { r = await fetch(url, { method: method || "GET", headers: { "Accept": "application/json" } }); }
  catch (e) { return { ok: false, status: 0, j: { detail: "no reply from the panel" } }; }
  let j = {};
  try { j = await r.json(); } catch (e) { }
  return { ok: r.ok, status: r.status, j: j || {} };
}
const post = url => call(url, "POST");
const errOf = r => (r.j && r.j.detail) ? String(r.j.detail)
                 : r.status ? `error ${r.status}` : "no reply from the panel";
const camUrl = n => `${CAM}/cam/${encodeURIComponent(n)}`;
function esc(s) {
  return String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}
function fmtBytes(b) {
  if (b == null) return "—";
  if (b >= 1e12) return (b / 1e12).toFixed(2) + " TB";
  if (b >= 1e9) return (b / 1e9).toFixed(1) + " GB";
  if (b >= 1e6) return (b / 1e6).toFixed(0) + " MB";
  return Math.round(b / 1e3) + " kB";
}
const fmtGB = gb => gb == null ? "—" : fmtBytes(gb * 1e9);
const fmtN = n => n == null ? "—" : Number(n).toLocaleString("en-US");
function fmtEvery(s) {
  if (s >= 3600 && s % 3600 === 0) return `every ${s / 3600} h`;
  if (s >= 60 && s % 60 === 0) return s === 60 ? "1/min" : `every ${s / 60} min`;
  if (s <= 1) return "1 Hz";
  return `every ${+s.toFixed(2)} s`;
}
function fmtHz(hz) {
  return hz >= 0.999 ? `${+hz.toFixed(3)} Hz` : fmtEvery(+(1 / hz).toFixed(3));
}
function fmtClock(s) {
  s = Math.max(0, Math.floor(s));
  const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, x = s % 60;
  const p = n => String(n).padStart(2, "0");
  return h ? `${h}:${p(m)}:${p(x)}` : `${m}:${p(x)}`;
}
function parseEvery(txt) {
  const m = /^\s*([0-9]*\.?[0-9]+)\s*(s|sec|m|min|h|hz)?\s*$/i.exec(txt || "");
  if (!m) return NaN;
  const v = parseFloat(m[1]), u = (m[2] || "s").toLowerCase();
  if (u === "hz") return v > 0 ? 1 / v : NaN;
  return v * (u === "h" ? 3600 : u === "m" || u === "min" ? 60 : 1);
}
const stCls = s => "st-" + String(s || "").split(" ")[0];
function setStatus(msg, isErr) {
  $("status").textContent = msg;
  $("status").classList.toggle("err", !!isErr);
}
function setEnabled(on) {
  for (const el of document.querySelectorAll("button, input, select")) {
    if (!el.dataset.busy) el.disabled = !on;
  }
}

/* Rows are updated in place, never rebuilt: a table redrawn every poll would
   swap a checkbox or a stop button out from under a click. */
function rowFor(tb, key, ncols, init) {
  tb._rows = tb._rows || new Map();
  let tr = tb._rows.get(key);
  if (!tr) {
    tr = document.createElement("tr");
    for (let i = 0; i < ncols; i++) tr.appendChild(document.createElement("td"));
    if (init) init(tr);
    tb._rows.set(key, tr);
  }
  return tr;
}
function keepRows(tb, keys) {
  const rows = tb._rows || new Map();
  for (const [k, tr] of [...rows]) if (!keys.includes(k)) { tr.remove(); rows.delete(k); }
  keys.forEach((k, i) => {
    const tr = rows.get(k);
    if (tr && tb.children[i] !== tr) tb.insertBefore(tr, tb.children[i] || null);
  });
}
function cell(td, html, cls, title) {
  if (td._h !== html) { td.innerHTML = html; td._h = html; }
  if (cls !== undefined) td.className = cls;
  if (title !== undefined) td.title = title;
}

// --------------------------------------------------------------- archive --
async function setArchive(params, what) {
  const r = await post(`${ARCH}/config?${new URLSearchParams(params)}`);
  if (!r.ok) { toast(`${what}: ${errOf(r)}`); }
  else if (r.j.saved === false) toast(`${what}: ${r.j.error || "applied, not saved"}`);
  else toast(`${what}: saved`);
  poll();
}

$("a-toggle").onclick = () => {
  const a = S && S.archive;
  if (!a || !a.available) return;
  if (a.enabled && !confirm("Switch the always-on archive OFF on every camera?\n\n"
                            + "Nothing is recorded while it is off. The setting is saved "
                            + "and survives a panel restart.")) return;
  setArchive({ enabled: !a.enabled }, a.enabled ? "archive off" : "archive on");
};
$("a-rate").onchange = () => {
  const v = parseFloat($("a-rate").value);
  delete $("a-rate").dataset.dirty;
  setArchive({ rate_hz: v }, `archive rate ${fmtHz(v)}`);
};
$("a-res").onchange = () => setArchive({ resolution: $("a-res").value }, `archive size ${$("a-res").value}`);

function paintArchive() {
  const a = S && S.archive;
  const card = $("arch"), line = $("a-line"), why = $("a-why");
  if (!a || !a.available) {
    line.textContent = a ? "The archive is off in this server." : "";
    return;
  }
  const ok = a.running && a.enabled && !a.paused;
  card.classList.toggle("on", ok);
  card.classList.toggle("paused", a.running && a.enabled && !!a.paused);
  const tg = $("a-toggle");
  tg.textContent = a.enabled ? "■ switch off" : "● switch on";
  tg.className = "tiny " + (a.enabled ? "warn" : "");
  // Selects follow the server unless the operator is in one.
  const rate = $("a-rate");
  if (document.activeElement !== rate) {
    let opt = [...rate.options].find(o => Math.abs(parseFloat(o.value) - a.rate_hz) < 1e-6);
    if (!opt) {
      opt = document.createElement("option");
      opt.value = String(a.rate_hz);
      opt.textContent = fmtHz(a.rate_hz);
      opt.dataset.custom = "1";
      rate.appendChild(opt);
    }
    rate.value = opt.value;
  }
  if (document.activeElement !== $("a-res")) $("a-res").value = a.resolution;
  const perDay = Math.round(86400 * a.rate_hz);
  $("a-rateinfo").textContent = `= ${fmtN(perDay)} frames/day per camera`
    + (a.gb_per_day != null ? ` · writing ~${a.gb_per_day} GB/day now` : "");

  const c = a.counts || {};
  const bits = [];
  if (!a.running) bits.push(`not running: ${a.paused || "stopped"}`);
  else if (!a.enabled) bits.push("switched off");
  else {
    bits.push(`archiving ${c.archiving || 0} of ${(a.cameras || []).length} cameras at ${fmtHz(a.rate_hz)}`);
    if (c.superseded) bits.push(`${c.superseded} superseded by a manual timelapse`);
  }
  bits.push(`${a.resolution} size, 8-bit`);
  if (a.queue) bits.push(`${a.queue} queued`);
  bits.push(`→ ${a.dir}`);
  if (a.root_source === "env") bits.push("(XSPHERE_DATA_ROOT)");
  line.textContent = bits.join(" · ");
  const problems = [];
  if (a.running && a.paused) problems.push(`PAUSED: ${a.paused}`);
  if (a.error) problems.push(`archive loop: ${a.error}`);
  if (a.config_error) problems.push(a.config_error);
  why.hidden = !problems.length;
  why.textContent = problems.join(" · ");

  const today = days && days.days && days.days.find(d => d.date === localDay());
  const tb = $("a-cams").tBodies[0];
  const names = (a.cameras || []).map(c => c.name);
  for (const cam of a.cameras || []) {
    const tr = rowFor(tb, cam.name, 11, tr => {
      const box = document.createElement("input");
      box.type = "checkbox";
      box.setAttribute("aria-label", `archive ${cam.name}`);
      box.onchange = () => {
        box.dataset.busy = "1";                 // the next poll shows the server's answer
        setArchive({ camera: cam.name, camera_enabled: box.checked },
                   `archive ${cam.name} ${box.checked ? "on" : "off"}`)
          .finally(() => { delete box.dataset.busy; });
      };
      tr.children[2].appendChild(box);
    });
    const td = tr.children;
    const tday = today && today.measured && today.cameras && today.cameras[cam.name];
    const last = cam.last_time
      ? `${cam.last_time}${cam.last_size ? " · " + cam.last_size.join("×") : ""}`
        + (cam.last_age_s != null && cam.last_age_s > 5 / Math.max(a.rate_hz, 0.01) ? ` (${Math.round(cam.last_age_s)} s ago)` : "")
      : "—";
    cell(td[0], esc(cam.name), "mono");
    cell(td[1], esc(cam.role || ""));
    const box = td[2].firstChild;
    if (!box.dataset.busy) box.checked = !!cam.enabled;
    cell(td[3], `<span class="${stCls(cam.state)}">${esc(cam.state)}</span>`);
    cell(td[4], tday ? fmtN(tday.frames) : (cam.today_taken ? "≥" + fmtN(cam.today_taken) : "—"), "n");
    cell(td[5], fmtN(cam.taken), "n");
    cell(td[6], fmtN(cam.stale), "n");
    cell(td[7], fmtN(cam.dropped), "n");
    cell(td[8], fmtN(cam.superseded), "n");
    cell(td[9], fmtN(cam.errors), "n" + (cam.errors ? " err" : ""), cam.last_error || "");
    cell(td[10], esc(last), "mono", cam.last_file || "");
  }
  keepRows(tb, names);
}
function localDay() {
  const d = new Date(), p = n => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}

// ---------------------------------------------------------- timelapse all --
function buildPresets() {
  const box = $("t-presets");
  box.innerHTML = "";
  for (const [s, label] of TL_PRESETS) {
    const b = document.createElement("button");
    b.className = "ghost tiny";
    b.textContent = label;
    b.dataset.s = String(s);
    b.onclick = () => { tlPick = s; $("t-every").value = ""; paintPick(); };
    box.appendChild(b);
  }
}
function paintPick() {
  const custom = parseEvery($("t-every").value);
  const pick = custom >= 1 ? custom : tlPick;
  for (const b of $("t-presets").children) {
    b.classList.toggle("sel", !(custom >= 1) && Number(b.dataset.s) === tlPick);
  }
  $("t-start").textContent = `● start on all cameras · ${fmtEvery(pick)}`;
}
$("t-every").addEventListener("input", paintPick);

$("t-start").onclick = async () => {
  const custom = parseEvery($("t-every").value);
  const interval = $("t-every").value.trim() ? custom : tlPick;
  if (!(interval >= 1)) { toast("the interval must be at least 1 s (at most 1 Hz)"); return; }
  const h = parseFloat($("t-hours").value);
  const q = new URLSearchParams({ interval: String(interval), tag: $("t-tag").value.trim(),
                                  hours: String(isFinite(h) && h > 0 ? h : 0),
                                  resolution: $("t-res").value, fmt: "png", scale: "view" });
  const b = $("t-start");
  b.disabled = true; b.dataset.busy = "1";
  const r = await post(`${ALL}/timelapse/start?${q}`);
  delete b.dataset.busy;
  if (!r.ok) { toast(`timelapse: ${errOf(r)}`); poll(); return; }
  const j = r.j, bits = [`started on ${j.started.length} camera${j.started.length === 1 ? "" : "s"}`];
  if (j.already_running.length) bits.push(`${j.already_running.join(", ")}: own timelapse, left alone`);
  const f = Object.entries(j.failed || {});
  if (f.length) bits.push(f.map(([n, e]) => `${n}: ${e}`).join("; "));
  if (j.skipped.length) bits.push(`${j.skipped.join(", ")} not connected`);
  toast(bits.join(" · "));
  poll();
};
$("t-stop").onclick = async () => {
  const tl = S && S.timelapse;
  const n = tl ? tl.capturing.length : 0;
  if (!confirm(`Stop the timelapse-all on ${n} camera${n === 1 ? "" : "s"}?\n\nFrames already saved are kept.`)) return;
  const r = await post(`${ALL}/timelapse/stop`);
  toast(r.ok ? `stopped on ${Object.keys(r.j.stopped || {}).length} cameras` : `stop: ${errOf(r)}`);
  poll();
};

async function stopOne(name, own) {
  const msg = own
    ? `Stop ${name}'s timelapse?\n\nIt was started elsewhere (its own page, or a script such as `
      + "runs/cam_schedule.py, which may start it again). Frames already saved are kept."
    : `Stop ${name}'s part of the timelapse-all?\n\nFrames already saved are kept.`;
  if (!confirm(msg)) return;
  const r = await post(`${camUrl(name)}/timelapse/stop`);
  toast(r.ok ? `${name}: timelapse stopped (${r.j.taken || 0} frames)` : `${name}: ${errOf(r)}`);
  poll();
}

function paintTimelapse() {
  const tl = S && S.timelapse;
  if (!tl) return;
  const run = tl.run;
  $("tl").classList.toggle("on", !!tl.running);
  $("t-stop").hidden = !tl.running;
  $("t-start").disabled = !!tl.running || !up;
  for (const id of ["t-every", "t-tag", "t-hours", "t-res"]) $(id).disabled = !!tl.running || !up;
  for (const b of $("t-presets").children) b.disabled = !!tl.running || !up;
  if (tl.running && run) {
    tlPick = run.interval_s;
    for (const b of $("t-presets").children) b.classList.toggle("sel", Number(b.dataset.s) === run.interval_s);
  }
  const line = $("t-line");
  if (tl.running) {
    const total = Object.keys(tl.cameras || {}).length;
    const bits = [`capturing on ${tl.capturing.length}${total > tl.capturing.length ? " of " + total : ""} cameras`,
                  fmtEvery(run.interval_s)];
    if (run.hours) {
      const left = run.started_unix + run.hours * 3600 - Date.now() / 1000;
      bits.push(left > 0 ? `${fmtClock(left)} left` : "finishing");
    }
    bits.push(`since ${run.started.slice(11)}`, `→ ${run.dir}`);
    line.textContent = bits.join(" · ");
    line.className = "statusline" + (total > tl.capturing.length ? " warn" : "");
  } else {
    line.textContent = "One frame from every connected camera at the chosen rate, into "
                     + "captures\\timelapse_<date>_<time>_<tag>\\<role>_<camera>\\. "
                     + "A camera already in a timelapse of its own is left alone.";
    line.className = "statusline";
  }
  // Every camera, ours or not: a timelapse started anywhere supersedes the archive.
  const tb = $("t-cams").tBodies[0];
  const ours = (tl.cameras) || {};
  for (const c of roster) {
    const mine = tl.running && tl.capturing.includes(c.name);
    const own = !mine && c.timelapse_running;
    const st = mine ? ours[c.name] : own ? tlDetail[c.name] : null;
    let state = mine ? "capturing" : own ? "own timelapse" : (ours[c.name] && tl.running ? ours[c.name].state : "—");
    if (!c.ok) state = "disconnected";
    const tr = rowFor(tb, c.name, 8, tr => {
      const b = document.createElement("button");
      b.className = "ghost tiny";
      b.textContent = "stop";
      b.onclick = () => stopOne(c.name, b.dataset.own === "1");
      tr.children[7].appendChild(b);
    });
    const td = tr.children;
    cell(td[0], esc(c.name), "mono");
    cell(td[1], `<span class="${mine ? "st-capturing" : own ? "st-superseded" : stCls(state)}">${esc(state)}</span>`);
    cell(td[2], st && st.interval_s ? esc(fmtEvery(st.interval_s)) : "—", "n");
    cell(td[3], st ? fmtN(st.taken) : "—", "n");
    cell(td[4], st ? fmtN(st.missed) : "—", "n");
    cell(td[5], st ? fmtN(st.stale) : "—", "n");
    cell(td[6], (st ? esc(st.dir || "") : "")
                + (st && st.error ? ` <span class="st-err">${esc(st.error)}</span>` : ""), "path");
    const b = td[7].firstChild;
    b.hidden = !(mine || own);
    b.dataset.own = own ? "1" : "0";
  }
  keepRows(tb, roster.map(c => c.name));
}

// ------------------------------------------------------------- record all --
function fillQualities(rec) {
  const sel = $("r-quality");
  if (sel.options.length || !rec || !rec.qualities) return;
  for (const [k, label] of Object.entries(rec.qualities)) {
    const o = document.createElement("option");
    o.value = k;
    o.textContent = label;
    sel.appendChild(o);
  }
  sel.value = rec.default_quality || sel.options[0].value;
}
$("r-start").onclick = async () => {
  const m = parseFloat($("r-max").value);
  const q = new URLSearchParams({ quality: $("r-quality").value || "high",
                                  max_seconds: String(isFinite(m) && m > 0 ? m : 0) });
  const b = $("r-start");
  b.disabled = true; b.dataset.busy = "1";
  const r = await post(`${ALL}/record/start?${q}`);
  delete b.dataset.busy;
  if (!r.ok) toast(`record: ${errOf(r)}`);
  else {
    const j = r.j, bits = [`recording ${j.started.length} camera${j.started.length === 1 ? "" : "s"}`];
    const busy = Object.keys(j.busy || {}), f = Object.entries(j.failed || {});
    if (busy.length) bits.push(`${busy.join(", ")} busy`);
    if (f.length) bits.push(f.map(([n, e]) => `${n}: ${e}`).join("; "));
    toast(bits.join(" · "));
  }
  poll();
};
$("r-stop").onclick = async () => {
  const rec = S && S.record;
  const n = rec ? rec.recording.length : 0;
  if (!confirm(`Stop recording on ${n} camera${n === 1 ? "" : "s"}?\n\nEach file is finalized as it stops.`)) return;
  const r = await post(`${ALL}/record/stop`);
  toast(r.ok ? `stopped ${Object.keys(r.j.stopped || {}).length} recordings; finalizing` : `stop: ${errOf(r)}`);
  poll();
};

function paintRecClock() {
  const rec = S && S.record;
  $("r-clock").textContent = rec && rec.running
    ? "● " + fmtClock((rec.elapsed_s || 0) + (Date.now() - polledAt) / 1000) : "";
}
function paintRecord() {
  const rec = S && S.record;
  if (!rec) return;
  fillQualities(rec);
  $("rec").classList.toggle("recording", !!rec.running);
  $("r-stop").hidden = !rec.running;
  $("r-start").disabled = !!rec.running || !up;
  paintRecClock();
  const bits = [];
  if (rec.running) bits.push(`recording ${rec.recording.join(", ")}`,
                             `${rec.run.quality}`, `since ${rec.run.started.slice(11)}`);
  else bits.push("Records every connected camera with its own recorder (the camera pages' "
                 + "record button, all at once), into recordings\\.");
  if (rec.others.length) bits.push(`also recording, not from here: ${rec.others.join(", ")}`);
  $("r-line").textContent = bits.join(" · ");
  const tb = $("r-cams").tBodies[0];
  tb.innerHTML = "";
  for (const [name, st] of Object.entries(rec.cameras || {})) {
    const tr = document.createElement("tr");
    const path = st.path || (st.stats && st.stats.path) || "";
    // A finished file reports from its stats: frames written, length, why it ended.
    const done = st.rec_state === "idle" && st.stats ? st.stats : null;
    let state = st.rec_state;
    if (done) state = done.ok === false ? "failed" : "saved";
    const secs = st.elapsed_s != null ? st.elapsed_s : done ? done.capture_seconds : null;
    const frames = st.captured != null ? st.captured : done ? done.encoded : null;
    const dropped = st.dropped != null ? st.dropped : done ? done.dropped : null;
    tr.innerHTML =
      `<td class="mono">${esc(name)}</td>`
      + `<td><span class="${done ? (done.ok === false ? "st-err" : "st-archiving") : stCls(state)}">${esc(state)}</span>`
      + `${done && done.ok === false ? ` <span class="st-err">${esc(done.error || "")}</span>` : ""}`
      + `${done && done.stop_reason ? ` <span class="st-off">${esc(done.stop_reason)}</span>` : ""}</td>`
      + `<td class="n">${secs != null ? fmtClock(secs) : "—"}</td>`
      + `<td class="n">${frames != null ? fmtN(frames) : "—"}</td>`
      + `<td class="n">${dropped != null ? fmtN(dropped) : "—"}</td>`
      + `<td class="path">${esc(path)}</td>`;
    tb.appendChild(tr);
  }
}

// ---------------------------------------------------------------- storage --
function paintStorage() {
  if (!days) return;
  const disk = days.disk;
  const drive = (days.root || "").slice(0, 2);
  const bits = [];
  if (disk) bits.push(`${drive} ${fmtGB(disk.free_gb)} free of ${fmtGB(disk.total_gb)}`
                      + ` (the archive pauses below ${disk.min_free_gb} GB)`);
  else bits.push(`data root ${days.root} not reachable`);
  bits.push(`archive ${fmtBytes(days.archive_bytes)} in ${days.days.length} day folder${days.days.length === 1 ? "" : "s"}`
            + (days.complete ? "" : " (still measuring…)"));
  $("s-line").textContent = bits.join(" · ");
  const t = days.reducer;
  $("s-reducer").textContent = !t ? ""
    // 267011 = 0x41303, "the task has not yet run" (its last run reads 1999).
    : t.found ? `reducer (“${t.name}”): next run ${t.next_run || "?"} · `
                + (t.last_result === "267011" ? "not run yet"
                   : `last run ${t.last_run || "?"}` + (t.last_result ? ` (result ${t.last_result})` : ""))
                + (t.status ? ` · ${t.status}` : "")
    : `reducer: the scheduled task “${t.name}” is not registered yet — nothing is reduced until it is`;
  $("s-reducer").className = "statusline" + (t && !t.found ? " warn" : "");
  const tb = $("s-days").tBodies[0];
  tb.innerHTML = "";
  const now = Date.now();
  for (const d of days.days) {
    const tr = document.createElement("tr");
    const cams = d.measured && d.cameras
      ? Object.entries(d.cameras).map(([c, v]) => `${esc(c)} ${fmtN(v.frames)} · ${fmtBytes(v.bytes)}`).join("<br>")
      : '<span class="st-off">measuring…</span>';
    let red;
    if (d.reduced) {
      const r = d.reduced;
      red = r.error ? `<span class="st-err">${esc(r.error)}</span>`
          : `<span class="st-archiving">reduced</span> ${esc(String(r.when || "").replace("T", " ").slice(0, 16))}`;
    } else {
      // A day folder is due once the day ended more than 14 days ago.
      const end = new Date(d.date + "T00:00:00").getTime() + 86400e3;
      const dueIn = (end + days.reduce_after_days * 86400e3 - now) / 86400e3;
      red = dueIn > 0 ? `full · reduced in ${Math.ceil(dueIn)} d` : '<span class="st-warn">full · due</span>';
    }
    tr.innerHTML = `<td class="mono">${esc(d.date)}</td>`
      + `<td class="n">${d.measured ? fmtN(d.frames) : "—"}</td>`
      + `<td class="n">${d.measured ? fmtBytes(d.bytes) : "—"}</td>`
      + `<td class="mono">${cams}</td><td>${red}</td>`;
    tb.appendChild(tr);
  }
}

// ---------------------------------------------------------------- polling --
async function poll() {
  const [r, c] = await Promise.all([call(`${ALL}/status`), call(`${CAM}/cameras`)]);
  if (r.status === 404) {
    up = false;
    $("restart").hidden = false;
    setEnabled(false);
    setStatus("restart the panel for this page", true);
    return;
  }
  if (!r.ok) {
    // Keep the last picture, lock the controls: a button must not act on it.
    setStatus(`no reply from the camera dock (${errOf(r)}) — last known state`, true);
    setEnabled(false);
    lost = true;
    return;
  }
  if (up !== true || lost) { up = true; lost = false; $("restart").hidden = true; setEnabled(true); }
  S = r.j;
  polledAt = Date.now();
  if (c.ok && Array.isArray(c.j)) roster = c.j;
  // Detail of timelapses started elsewhere, every other poll.
  const theirs = roster.filter(x => x.timelapse_running && !(S.timelapse.capturing || []).includes(x.name));
  if (theirs.length && !(tick++ % 2)) {
    const got = await Promise.all(theirs.map(x => call(`${camUrl(x.name)}/timelapse/status`)));
    tlDetail = {};
    theirs.forEach((x, i) => { if (got[i].ok) tlDetail[x.name] = got[i].j; });
  }
  const nOk = roster.filter(x => x.ok).length;
  setStatus(`${nOk}/${roster.length} cameras connected`);
  paintArchive();
  paintTimelapse();
  paintRecord();
}
async function pollDays() {
  if (up === false) return;
  const r = await call(`${ARCH}/days`);
  if (r.ok && r.j && r.j.days) { days = r.j; paintStorage(); paintArchive(); }
  // Faster while the first walk of the folders is still going.
  return r.ok && r.j && !r.j.complete ? 3000 : DAYS_MS;
}

function loop() {
  clearTimeout(timer);
  if (suspended || document.hidden) return;
  // A panel without the routes is asked again only slowly: it needs a restart.
  poll().finally(() => { timer = setTimeout(loop, up === false ? 30000 : POLL_MS); });
}
function loopDays() {
  clearTimeout(daysTimer);
  if (suspended || document.hidden) return;
  pollDays().then(ms => { daysTimer = setTimeout(loopDays, ms || DAYS_MS); },
                  () => { daysTimer = setTimeout(loopDays, DAYS_MS); });
}
function resume() { loop(); loopDays(); }
// The shell calls these when this pane is hidden or shown.
window.paneSuspend = () => { suspended = true; clearTimeout(timer); clearTimeout(daysTimer); };
window.paneResume = () => { suspended = false; resume(); };
document.addEventListener("visibilitychange", () => { if (!document.hidden) resume(); });
setInterval(() => { if (!suspended && !document.hidden) paintRecClock(); }, 1000);

buildPresets();
paintPick();
resume();
