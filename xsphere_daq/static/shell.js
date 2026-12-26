/* xsphere-daq panel shell — a persistent left rail over the mounted subsystems.
 *
 * Home is native HTML (camera grid: live thumbnails, connect/disconnect, open,
 * pop out). Every other entry is an <iframe> onto a subsystem already mounted by
 * the panel — the camera dock at /cameras and droplab at /analysis — so this
 * shell composes those apps instead of reimplementing them.
 *
 * Panes are created LAZILY on first activation and then kept in the DOM, so
 * switching entries preserves each subsystem's state (control values, analysis
 * parameters, scroll position). To keep that cheap, only the visible pane
 * streams video: hiding a pane suspends its MJPEG and showing it resumes.
 *
 * The rail lists the configured ROSTER, not just what is connected: a camera
 * that drops keeps its place, its pane and everything typed into it, and simply
 * goes grey. (It used to be a tab bar whose camera tabs were destroyed on
 * disconnect, which threw away the operator's work surface — typed ROI,
 * recording limits, timelapse folder — on a transient hiccup.) A camera that has
 * never been reachable shows a native placeholder with a connect button rather
 * than an iframe onto a page that cannot work.
 *
 * A popped-out window outlives its rail entry and is re-adopted if the entry is
 * rebuilt, so a camera is never streamed into two places at once.
 */
"use strict";

const ROOT = location.pathname.replace(/\/+$/, "");   // "" when served at /
const CAM_BASE = ROOT + "/cameras";                   // mounted camera dock
const CAM_LIST = CAM_BASE + "/cameras";               // its camera-list endpoint
const ANALYSIS_URL = ROOT + "/analysis/";
const RIGOL_URL = ROOT + "/rigol/";                   // mounted DG822 generator
const SCOPE_URL = ROOT + "/scope/";                   // mounted PicoScope 4824A
const DASH_URL = ROOT + "/static/dashboard.html";     // every camera + generator
const RUNS_URL = ROOT + "/experiment/";              // run lists: plan, approve, run
const CHOPPER_URL = ROOT + "/chopper/";               // mounted MC2000B optical chopper
const LASER_URL = ROOT + "/laserpower/";              // laser power: DG1022Z current (green + IR) + IR waveplate
const WFG_URL = ROOT + "/wfg/";                       // Rigol DG1022Z: arbitrary waveforms
const KCUBE_URL = ROOT + "/kcube/";                   // Thorlabs KPA101 K-Cubes (QPD aligners)
const TIMELAPSE_URL = ROOT + "/static/timelapse.html"; // archive, timelapse all, record all
const TIPTILT_URL = ROOT + "/tiptilt/";               // KC1-PZ tip-tilt: MDT693A + generators + QPD
const POLL_MS = 2000;
const RAIL_KEY = "xsphere.rail.collapsed";

const $ = id => document.getElementById(id);
const rail = $("rail"), railwrap = $("railwrap"), panes = $("panes");

const entries = new Map();    // id -> entry
const cards = {};             // camera name -> home-grid card
const popups = new Map();     // id -> popped-out window (outlives its entry)
let activeId = null;
let pendingHash = null;       // deep link to an entry that does not exist yet
let refreshSeq = 0;           // discards out-of-order /cameras responses
let lastList = [];            // most recent roster, for stop-all
let pollFails = 0;            // consecutive /cameras failures
let stale = false;            // lost contact: values shown are last-known
let shuttingDown = false;     // we asked it to stop — losing contact is expected

function toast(msg) {
  const t = $("toast");
  t.textContent = msg;
  t.style.display = "block";
  clearTimeout(t._h);
  t._h = setTimeout(() => { t.style.display = "none"; }, 3500);
}
function status(msg, isErr) {
  $("status").textContent = msg;
  $("status").classList.toggle("err", !!isErr);
}
const camUrl = name => `${CAM_BASE}/cam/${encodeURIComponent(name)}`;
// Each camera stream holds one of the browser's six connections to a host, so
// on this PC every stream gets a .localhost host name of its own, and from
// another machine a port of its own when the panel serves extra ones (the
// dashboard's streamUrl and findStreamPorts explain it; the two must agree).
const STREAM_SHARD = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
let streamPorts = [];
const streamSlot = new Map();
function streamUrl(name) {
  if (STREAM_SHARD) {
    const label = String(name).toLowerCase().replace(/[^a-z0-9-]+/g, "-").replace(/^-+|-+$/g, "") || "cam";
    return `${location.protocol}//${label}.localhost${location.port ? ":" + location.port : ""}${camUrl(name)}/stream`;
  }
  if (!streamPorts.length) return `${camUrl(name)}/stream`;
  if (!streamSlot.has(name)) streamSlot.set(name, streamSlot.size);
  const p = streamPorts[streamSlot.get(name) % streamPorts.length];
  return `${location.protocol}//${location.hostname}:${p}${camUrl(name)}/stream`;
}
async function findStreamPorts() {
  if (STREAM_SHARD) return false;
  let ports = [];
  try {
    const r = await fetch(`${ROOT}/streamports`, { cache: "no-store" });
    if (r.ok) ports = ((await r.json()) || {}).ports || [];
  } catch (e) { return false; }
  if (!ports.length) return false;
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), 2500);
  try {
    await fetch(`${location.protocol}//${location.hostname}:${ports[0]}${ROOT}/streamports`,
                { mode: "no-cors", cache: "no-store", signal: ctl.signal });
    streamPorts = ports;
    return true;
  } catch (e) {
    return false;
  } finally {
    clearTimeout(timer);
  }
}

function livePopup(id) {
  const w = popups.get(id);
  if (w && !w.closed) return w;
  if (w) popups.delete(id);
  return null;
}
// For the dashboard, which must not stream a camera that already streams in a
// popped-out window: every MJPEG holds one of the browser's six connections
// to this host, and a seventh stream starves every poll and button behind it.
window.shellPopped = id => !!livePopup(id);
window.shellFocusPopup = id => { const w = livePopup(id); if (w) w.focus(); };

// -------------------------------------------------------------- the rail --
/* Group order is fixed here, not by the order entries happen to be created:
   Analysis is added at boot and cameras only after the first poll, so building
   headers on demand put Subsystems above Cameras. Each group owns a container,
   so items always land inside their own section. */
const GROUPS = ["Rig", "Cameras", "Subsystems"];

function railGroup(title) {
  const key = "group-" + title.toLowerCase();
  let box = $(key);
  if (!box) {
    box = document.createElement("div");
    box.id = key;
    box.className = "railgroup";
    const head = document.createElement("div");
    head.className = "railhead";
    head.textContent = title;
    box.appendChild(head);
    rail.appendChild(box);
  }
  return box;
}
GROUPS.forEach(railGroup);          // reserve the sections, in order

function addEntry({ id, kind, group, label, url, icon }) {
  if (entries.has(id)) return entries.get(id);
  const box = railGroup(group);

  const pane = id === "home" ? $("pane-home") : document.createElement("section");
  if (id !== "home") {
    pane.className = "pane";
    pane.id = "pane-" + id.replace(/\W+/g, "-");
    pane.setAttribute("role", "tabpanel");
    pane.setAttribute("aria-label", label);
    panes.appendChild(pane);
  }

  const el = document.createElement("div");
  el.className = "railitem";
  el.dataset.entry = id;            // lets keyboard order follow VISUAL order
  el.setAttribute("role", "tab");
  el.setAttribute("tabindex", "-1");
  el.setAttribute("aria-selected", "false");
  el.setAttribute("aria-controls", pane.id);
  el.innerHTML =
    // Cameras get a status dot; everything else gets an icon in the same slot,
    // so the collapsed (icon-only) rail is not a column of blank rows.
    (kind === "cam" ? '<span class="dot"></span>'
                    : `<span class="icon">${icon || "&#9679;"}</span>`) +
    '<span class="txt"><span class="label"></span><span class="sub"></span></span>' +
    // Only for entries that have somewhere to go: Home is native (url === null),
    // and window.open(null) stringifies to a request for "/null" — a 404.
    (url ? '<span class="pop" title="open in a separate window" role="button" '
           + 'aria-label="open in a separate window">&#10697;</span>' : "");
  el.querySelector(".label").textContent = label;
  el.title = label;
  el.onclick = ev => {
    if (ev.target.classList.contains("pop")) { popOut(entries.get(id)); return; }
    activate(id);
  };
  box.appendChild(el);

  const e = { id, kind, group, label, url, el, pane, iframe: null, popup: null,
              popTimer: null, streamWatch: null, wantStream: false,
              ok: null, info: null };
  entries.set(id, e);
  // A window popped out before this entry existed still owns this subsystem —
  // adopt it instead of double-opening.
  const existing = livePopup(id);
  if (existing) { e.popup = existing; watchPopup(e); }
  paintRail();
  return e;
}

/** Dot colour + sub-label. This is the only place entry state is rendered. */
function paintEntry(e) {
  const popped = !!(e.popup && !e.popup.closed);
  e.el.querySelector(".label").textContent = popped ? e.label + " ⧉" : e.label;
  const dot = e.el.querySelector(".dot");
  const sub = e.el.querySelector(".sub");
  if (e.kind !== "cam") { if (sub) sub.textContent = ""; return; }

  const c = e.info || {};
  const recording = c.rec_state === "recording";
  if (dot) {
    dot.classList.toggle("off", !c.ok);
    dot.classList.toggle("err", !c.ok && !!c.error);
    dot.classList.toggle("rec", !!recording && !e.stalled);
    dot.classList.toggle("warn", !!e.stalled);
  }
  let text;
  // A connected camera that has stopped delivering frames must not paint as
  // healthy. `ok` is only ever written by connect/disconnect — the acquisition
  // thread has no watchdog — so a wedged grab leaves ok=true and freezes
  // acquisition_fps at its last good value. The rising error count is the
  // signal, and nothing else in the product reads it.
  if (e.stalled) text = e.stallText;
  else if (!c.ok) text = c.error ? "unavailable" : "disconnected";
  else if (recording) text = "RECORDING";
  else if (c.rec_state === "encoding") text = "encoding…";
  else if (c.timelapse_running) text = "TIMELAPSE";
  else text = `${c.model || "camera"} · ${(c.acquisition_fps || 0).toFixed(0)} fps`;
  sub.textContent = text;
  e.el.title = c.ok ? `${e.label} — ${text}` : `${e.label} — ${c.error || "disconnected"}`;
}

function paintRail() {
  for (const e of entries.values()) {
    e.el.classList.toggle("active", e.id === activeId);
    e.el.setAttribute("aria-selected", e.id === activeId ? "true" : "false");
    e.el.setAttribute("tabindex", e.id === activeId ? "0" : "-1");
    paintEntry(e);
  }
}

function activate(id) {
  if (!entries.has(id)) return false;
  pendingHash = null;               // an explicit navigation wins over a deep link
  if (activeId && activeId !== id && entries.has(activeId)) suspend(entries.get(activeId));
  activeId = id;
  for (const e of entries.values()) e.pane.classList.toggle("active", e.id === id);
  mountPane(entries.get(id));
  paintRail();
  if (location.hash.slice(1) !== id) location.hash = id;
  return true;
}

// ---------------------------------------------------------------- panes --
function mountPane(e) {
  if (e.kind === "home") { resumeHomeStreams(); return; }
  if (e.popup && !e.popup.closed) { renderPopped(e); return; }
  // A camera that has never been reachable gets a native placeholder: an iframe
  // onto its page would only render the dock's own failure, one level deeper.
  if (e.kind === "cam" && !e.iframe && !(e.info && e.info.ok)) {
    renderPlaceholder(e);
    return;
  }
  if (!e.iframe) {
    e.pane.innerHTML = "";
    const f = document.createElement("iframe");
    f.title = e.label;
    // A pane switched away from before its page finished loading would start
    // streaming while hidden — re-apply the rule once the page is up. (The
    // load event alone is not enough: the dock sets the stream src a beat
    // later, at the end of its async boot — hence the watcher in suspend.)
    f.onload = () => { if (activeId !== e.id) suspendCamStream(e); };
    f.src = e.url;
    e.pane.appendChild(f);
    e.iframe = f;
  }
  resumeCamStream(e);
}

function renderPlaceholder(e) {
  const c = e.info || {};
  e.pane.innerHTML =
    `<div class="placeholder">
       <div class="big">${e.label} is not connected</div>
       <div class="why"></div>
       <div class="bar"><button class="conn">connect</button></div>
     </div>`;
  e.pane.querySelector(".why").textContent = c.error || "";
  const btn = e.pane.querySelector(".conn");
  btn.onclick = async () => {
    btn.disabled = true;
    btn.textContent = "connecting…";
    try {
      const r = await fetch(`${camUrl(e.label)}/connect`, { method: "POST" });
      if (!r.ok) {
        const j = await r.json().catch(() => ({}));
        e.pane.querySelector(".why").textContent = j.detail || `error ${r.status}`;
      }
    } catch (err) {
      e.pane.querySelector(".why").textContent = "request failed";
    } finally {
      btn.disabled = false;
      btn.textContent = "connect";
      refresh();
    }
  };
}

function suspend(e) {
  if (e.kind === "home") { suspendHomeStreams(); return; }
  suspendCamStream(e);
}

function destroyIframe(e) {
  stopStreamWatch(e);
  if (e.iframe) { e.iframe.remove(); e.iframe = null; }
}

/** Where the pane actually is now — subsystems navigate inside their iframe
 *  (droplab: recordings index -> lab page), and popping out must follow. */
function liveUrl(e) {
  try {
    const w = e.iframe && e.iframe.contentWindow;
    if (w && w.location && w.location.href && w.location.href !== "about:blank") {
      return w.location.href;
    }
  } catch (err) { }
  return e.url;
}

function renderPopped(e) {
  e.pane.innerHTML =
    `<div class="popped">
       <div class="big">&#10697; ${e.label} is open in a separate window</div>
       <div class="bar">
         <button class="focus">focus window</button>
         <button class="back ghost">bring back here</button>
       </div>
     </div>`;
  e.pane.querySelector(".focus").onclick = () => { if (e.popup) e.popup.focus(); };
  e.pane.querySelector(".back").onclick = () => {
    if (e.popup) {
      try { e.url = e.popup.location.href || e.url; } catch (err) { }  // follow it back
      try { e.popup.close(); } catch (err) { }
    }
    popups.delete(e.id);
    e.popup = null;
    if (e.popTimer) { clearInterval(e.popTimer); e.popTimer = null; }
    mountPane(e);
    paintRail();
  };
}

function watchPopup(e) {
  if (e.popTimer) clearInterval(e.popTimer);
  e.popTimer = setInterval(() => {
    if (!entries.has(e.id)) { clearInterval(e.popTimer); e.popTimer = null; return; }
    if (e.popup && !e.popup.closed) {
      try { e.url = e.popup.location.href || e.url; } catch (err) { }  // track navigation
      return;
    }
    clearInterval(e.popTimer);
    e.popTimer = null;
    e.popup = null;
    popups.delete(e.id);
    if (activeId === e.id) mountPane(e);
    paintRail();
  }, 1000);
}

function popOut(e) {
  if (!e || !e.url) return;                  // Home is native — nothing to pop
  if (e.popup && !e.popup.closed) { e.popup.focus(); return; }
  const url = liveUrl(e);                    // pop out what is on screen now
  if (!url) return;
  const w = window.open(url, "xsphere-" + e.id.replace(/\W+/g, "-"),
                        "width=1320,height=900");
  if (!w) { toast("popup blocked — allow popups for this page"); return; }
  e.url = url;
  e.popup = w;
  popups.set(e.id, w);
  destroyIframe(e);                          // never stream the same camera twice
  if (activeId === e.id) mountPane(e);
  paintRail();
  watchPopup(e);
}

// --------------------------------------------------- stream suspension ---
// Only the visible pane streams. Camera panes are the dock's own page, so we
// reach into the iframe (same origin) and use its resetStream() to restore —
// if that entry point is ever missing we leave the stream alone rather than
// suspending something we cannot bring back.
function camWindow(e) {
  try { return e.iframe ? e.iframe.contentWindow : null; } catch (err) { return null; }
}
function stopStreamWatch(e) {
  if (e.streamWatch) {
    try { e.streamWatch.disconnect(); } catch (err) { }
    e.streamWatch = null;
  }
}
function suspendCamStream(e) {
  e.wantStream = false;
  const w = camWindow(e);
  // A page that streams several cameras (the dashboard) owns its streams and
  // only needs telling: it exports paneSuspend/paneResume for exactly this.
  try {
    if (w && typeof w.paneSuspend === "function") { w.paneSuspend(); return; }
  } catch (err) { }
  if (!w || typeof w.resetStream !== "function") return;   // cannot restore -> don't touch
  try {
    const img = w.document.getElementById("stream");
    if (!img) return;
    img.removeAttribute("src");
    stopStreamWatch(e);
    // The dock connects its stream at the END of an async boot, after the
    // iframe's load event — so a fast switch would otherwise start a stream
    // into a hidden pane and leave it running. Keep watching the attribute
    // until this pane is wanted again.
    const MO = w.MutationObserver || window.MutationObserver;
    const obs = new MO(() => {
      if (!e.wantStream && img.getAttribute("src")) img.removeAttribute("src");
    });
    obs.observe(img, { attributes: true, attributeFilter: ["src"] });
    e.streamWatch = obs;
  } catch (err) { }
}
function resumeCamStream(e) {
  e.wantStream = true;
  stopStreamWatch(e);
  const w = camWindow(e);
  if (!w) return;
  try {
    if (typeof w.paneResume === "function") { w.paneResume(); return; }
    // Re-arm unconditionally: a stalled MJPEG keeps its src, so the old
    // "only if src is missing" test never fired for the case that needed it.
    if (typeof w.resetStream === "function") w.resetStream();
  } catch (err) { }
}
function suspendHomeStreams() {
  for (const c of Object.values(cards)) {
    const img = c.slot.querySelector("img");
    if (img) img.removeAttribute("src");
  }
}
function resumeHomeStreams() {
  if (document.hidden) return;              // nothing to show; don't pay for it
  for (const c of Object.values(cards)) {
    const img = c.slot.querySelector("img");
    if (img && c.streamUrl) img.src = c.streamUrl + "?e=" + Date.now();
  }
}

// ----------------------------------------------------------- home grid --
function openCam(name) {
  const id = "cam/" + name;
  if (entries.has(id)) activate(id);
}

function makeCard(name) {
  const root = document.createElement("div");
  root.className = "card tile";
  root.innerHTML =
    `<h3></h3>
     <span class="imgslot"></span>
     <div class="bar">
       <button class="conn"></button>
       <button class="open ghost">open &#9654;</button>
       <button class="pop ghost">&#10697; pop out</button>
     </div>
     <div class="statusline"></div>`;
  root.querySelector("h3").textContent = name;
  const card = {
    root,
    slot: root.querySelector(".imgslot"),
    statusEl: root.querySelector(".statusline"),
    conn: root.querySelector(".conn"),
    open: root.querySelector(".open"),
    popBtn: root.querySelector(".pop"),
    ok: null,               // unknown -> first update always redraws
    streamUrl: streamUrl(name),
    errUntil: 0,
  };
  card.conn.onclick = async () => {
    card.conn.disabled = true;
    card.statusEl.classList.remove("err");
    card.statusEl.textContent = card.ok ? "disconnecting…" : "connecting…";
    try {
      const r = await fetch(`${camUrl(name)}/${card.ok ? "disconnect" : "connect"}`,
                            { method: "POST" });
      if (!r.ok) {
        const j = await r.json().catch(() => ({}));
        card.statusEl.classList.add("err");
        card.statusEl.textContent = j.detail || `error ${r.status}`;
        card.errUntil = Date.now() + 4000;      // hold the message across polls
      }
    } catch (err) {
      card.statusEl.classList.add("err");
      card.statusEl.textContent = "request failed";
      card.errUntil = Date.now() + 4000;
    } finally {
      card.conn.disabled = false;
      refresh();
    }
  };
  card.open.onclick = () => openCam(name);
  card.popBtn.onclick = () => {
    const e = entries.get("cam/" + name);
    if (e) popOut(e);
  };
  return card;
}

function updateCard(card, c) {
  // Swap the <img> only when connectivity changes — rebuilding it every poll
  // would reconnect the MJPEG stream each time.
  if (card.ok !== c.ok) {
    card.ok = c.ok;
    card.slot.innerHTML = c.ok
      ? `<img class="thumb" title="open ${c.name}">`
      : `<div class="noimg">disconnected</div>`;
    const img = card.slot.querySelector("img");
    if (img) {
      img.onclick = () => openCam(c.name);
      if (activeId === "home" && !document.hidden) {
        img.src = card.streamUrl + "?e=" + Date.now();
      }
    }
    card.conn.textContent = c.ok ? "disconnect" : "connect";
    card.open.disabled = !c.ok;
    card.popBtn.disabled = !c.ok;
  }
  card.root.classList.toggle("recording", c.rec_state === "recording");
  if (Date.now() < card.errUntil) return;      // let a click error be read
  if (c.ok) {
    const parts = [];
    if (c.model) parts.push(`${c.model} s/n ${c.serial}`);
    if (c.width) parts.push(`${c.width}×${c.height}`);
    parts.push(`acq ${(c.acquisition_fps || 0).toFixed(1)} fps`);
    if (c.rec_state && c.rec_state !== "idle") parts.push(c.rec_state.toUpperCase());
    if (c.timelapse_running) parts.push("TIMELAPSE");
    card.statusEl.classList.remove("err");
    card.statusEl.textContent = parts.join(" · ");
  } else {
    card.statusEl.classList.toggle("err", !!c.error);
    card.statusEl.textContent = c.error || "disconnected";
  }
}

// ------------------------------------------------------ recording banner --
/* Recording is the state that costs data if it goes unnoticed, and until now it
   appeared only as grey text on a Home card — invisible from every other pane,
   and from a backgrounded window entirely. */
function paintRecording(list) {
  const rec = list.filter(c => c.rec_state === "recording");
  const enc = list.filter(c => c.rec_state === "encoding");
  const pill = $("rec");
  const t = "xsphere-daq";

  // Encoding matters as much as recording: the frames are captured but the file
  // is not written yet, so this is exactly the window in which killing the
  // process costs the run. Show it — calmly, since nothing is being lost.
  // A timelapse run is unattended by design, so it has to be visible from
  // every pane too — quieter than REC (a restart costs one frame, not a file),
  // and always yielding the pill to a real recording.
  const tl = list.filter(c => c.timelapse_running);
  const acqOnly = !rec.length && !enc.length && !!tl.length;

  pill.hidden = !(rec.length || enc.length || tl.length);
  pill.classList.toggle("encoding", !rec.length && !!enc.length);
  pill.classList.toggle("acq", acqOnly);
  // Nothing to stop if we cannot reach the dock, or if it is only encoding.
  $("stopall").hidden = !rec.length || stale;

  // A recording camera that is delivering no frames is still "recording" as far
  // as rec_state is concerned — say so rather than implying a healthy capture.
  const blind = rec.filter(c => {
    const e = entries.get("cam/" + c.name);
    return e && e.stalled;
  });
  const caveat = stale ? " — no contact" : (blind.length ? " — NO FRAMES" : "");

  if (rec.length) {
    pill.querySelector(".reclabel").textContent =
      (rec.length === 1 ? `REC ${rec[0].name}` : `REC ${rec.length} cameras`) + caveat;
  } else if (enc.length) {
    pill.querySelector(".reclabel").textContent =
      (enc.length === 1 ? `finalizing ${enc[0].name}…`
                        : `finalizing ${enc.length} recordings…`) + caveat;
  } else if (tl.length) {
    pill.querySelector(".reclabel").textContent =
      (tl.length === 1 ? `timelapse ${tl[0].name}`
                       : `timelapse ${tl.length} cameras`) + caveat;
  }
  // The tab title is the only surface a backgrounded window shows, so the
  // no-contact case has to reach it. Note we never CLEAR recording state on a
  // failed poll: "I cannot see the dock" is not evidence that a file closed,
  // and under-reporting REC is the dangerous direction.
  document.title = stale ? `⚠ no contact — ${t}`
                 : rec.length ? `● REC — ${t}`
                 : enc.length ? `finalizing — ${t}`
                 : tl.length ? `◴ timelapse — ${t}`
                 : t;
}

$("stopall").onclick = async ev => {
  ev.stopPropagation();
  const rec = lastList.filter(c => c.rec_state === "recording");
  if (!rec.length) return;
  const names = rec.map(c => c.name).join(", ");
  if (!confirm(`Stop recording on ${names}?\n\nEach file is finalized (encoded) as it stops.`))
    return;
  for (const c of rec) {
    try {
      const r = await fetch(`${camUrl(c.name)}/record/stop`, { method: "POST" });
      if (!r.ok) toast(`${c.name}: could not stop (${r.status})`);
    } catch (err) { toast(`${c.name}: request failed`); }
  }
  refresh();
};

// ------------------------------------------------- timelapse (all cams) ---
/* One rate, every camera, one run folder — for long unattended acquisitions
   (a frame a minute for a week, say).

   This drives the dock's EXISTING per-camera timelapse rather than adding a
   second capture path. That engine already has everything a multi-day run
   needs: it schedules against t0 + k*interval so the cadence never drifts,
   samples the acquisition engine's latest frame (so it costs the camera
   nothing and coexists with live streaming and with a normal recording),
   counts missed and stale ticks, and runs server-side — closing this page
   does not stop the run.

   The shell owns only the part the dock has no concept of: that these N
   per-camera timelapses are ONE acquisition, sharing a rate and a run folder.
   That definition is kept in localStorage so a reload can still describe and
   stop the run; live truth always comes from the poll, never from here. */
const ACQ_KEY = "xsphere.acq.run";
const ACQ_REJOIN_MS = 10000;    // don't hammer a camera that refuses to restart
let acqRun = null;              // {dir, intervalS, fmt, endsAt, cameras, started}
let acqDetail = {};             // camera -> its last /timelapse/status
let acqDropped = new Set();     // run cameras seen disconnected (rejoin on return)
let acqSeen = new Set();        // run cameras actually observed capturing HERE
let acqRejoinAt = {};           // camera -> next allowed rejoin attempt
let acqTick = 0;
let acqPendingAdopt = false;    // a restored record still has to prove it is live

function acqLoad() {
  try {
    const raw = localStorage.getItem(ACQ_KEY);
    acqRun = raw ? JSON.parse(raw) : null;
    if (acqRun && !Array.isArray(acqRun.cameras)) acqRun = null;
  } catch (err) { acqRun = null; }
}
function acqSave() {
  try {
    if (acqRun) localStorage.setItem(ACQ_KEY, JSON.stringify(acqRun));
    else localStorage.removeItem(ACQ_KEY);
  } catch (err) { }
}

function acqIntervalS() {
  const n = parseFloat($("acq-every").value);
  const u = parseFloat($("acq-unit").value);
  return (isFinite(n) && n > 0 && isFinite(u)) ? n * u : NaN;
}
function fmtEvery(s) {
  if (s >= 3600 && s % 3600 === 0) return (s / 3600) + (s === 3600 ? " hour" : " hours");
  if (s >= 60 && s % 60 === 0) return (s / 60) + (s === 60 ? " min" : " min");
  return s + " s";
}
function fmtDur(s) {
  if (s >= 86400) return (s / 86400).toFixed(1) + " d";
  if (s >= 3600) return (s / 3600).toFixed(1) + " h";
  if (s >= 60) return Math.round(s / 60) + " min";
  return Math.round(s) + " s";
}
function acqStamp() {
  const d = new Date(), p = n => String(n).padStart(2, "0");
  return `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}`
       + `_${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}`;
}

/* The cadence in units an operator plans in — a rate typed as "1 minute" is
   really "1440 frames per camera per day", and that is the number that decides
   whether the disk survives the weekend. */
function paintRate() {
  const s = acqIntervalS();
  const el = $("acq-rate");
  if (!isFinite(s) || s < 1) {
    el.textContent = "at least 1 second";
    el.classList.add("err");
    return;
  }
  el.classList.remove("err");
  const perDay = 86400 / s;
  const parts = [`${perDay >= 10 ? Math.round(perDay) : perDay.toFixed(1)} frames/day`];
  const h = parseFloat($("acq-hours").value);
  // +1: the dock fires at t=0 and again at t=duration, so a 18 s run at 2 s
  // yields 10 frames, not 9. This is the number that has to size the disk.
  if (isFinite(h) && h > 0) parts.push(`${Math.floor(h * 3600 / s) + 1} frames total`);
  el.textContent = "= " + parts.join(" · ") + " per camera";
}
$("acq-every").addEventListener("input", paintRate);
$("acq-unit").addEventListener("change", paintRate);
$("acq-hours").addEventListener("input", paintRate);

$("acq-start").onclick = async () => {
  const intervalS = acqIntervalS();
  if (!isFinite(intervalS) || intervalS < 1) {
    toast("the interval must be at least 1 second"); return;
  }
  const h = parseFloat($("acq-hours").value);
  const hours = isFinite(h) && h > 0 ? h : 0;      // 0 = until stopped
  const fmt = $("acq-fmt").value;
  // Default "view": a sensor shallower than its container (the Zelux is 10-bit
  // in uint16) writes into the bottom 1/64 of a 16-bit file, so a raw still
  // looks ~64x darker than the live view it was sampled from. See _scale_frame
  // in camera_dock/webapp.py.
  const scale = $("acq-scale").value;
  const resolution = $("acq-res").value;
  const live = lastList.filter(c => c.ok);
  if (!live.length) { toast("no cameras are connected"); return; }

  // Distinct from the dock's own single-camera folders (which carry a camera
  // slug): this one holds a subfolder per camera.
  const dir = "captures/timelapse_" + acqStamp();
  const btn = $("acq-start");
  btn.disabled = true;
  const started = [], already = [], failed = [], failedNames = [];
  for (const c of live) {
    const q = `interval=${intervalS}&hours=${hours}&scale=${scale}`
            + `&resolution=${resolution}`
            + `&dir=${encodeURIComponent(dir + "/" + c.name)}&fmt=${fmt}`;
    try {
      const r = await fetch(`${camUrl(c.name)}/timelapse/start?${q}`, { method: "POST" });
      const j = await r.json().catch(() => ({}));
      if (!r.ok) { failed.push(`${c.name}: ${j.detail || r.status}`); failedNames.push(c.name); }
      // A timelapse started from the camera's own page keeps ITS settings and
      // folder — the dock will not restart it. Say so rather than folding it
      // into this run and misreporting its rate.
      else if (j.already_running) already.push(c.name);
      else started.push(c.name);
    } catch (err) { failed.push(`${c.name}: request failed`); failedNames.push(c.name); }
  }
  btn.disabled = false;

  if (started.length) {
    // A camera that failed the initial start stays IN the run: the button said
    // "all cameras", so it has to keep a visible row and be picked up by the
    // rejoin machinery — otherwise a camera lost to a 2 s race against the poll
    // is written out of a multi-day dataset with only a 3.5 s toast to say so.
    acqRun = { dir, intervalS, fmt, scale, resolution, hours,
               endsAt: hours ? Date.now() + hours * 3600e3 : null,
               cameras: started.concat(failedNames), started: Date.now() };
    acqSave();
    acqDropped = new Set(failedNames);
    acqSeen = new Set(started);
    acqRejoinAt = {};
  } else if (acqRun) {
    // Nothing started — don't leave the PREVIOUS run's folder and rate on the
    // card as though they described this click.
    acqRun = null;
    acqSave();
  }
  if (already.length) toast(`${already.join(", ")}: already running a timelapse of its own — left alone`);
  if (failed.length) toast(failed.join(" · "));
  refresh();
};

$("acq-stop").onclick = async () => {
  const names = new Set((acqRun && acqRun.cameras) || []);
  for (const c of lastList) if (c.timelapse_running) names.add(c.name);
  if (!names.size) { acqRun = null; acqSave(); paintAcq(lastList); return; }
  if (!confirm(`Stop the timelapse on ${[...names].join(", ")}?\n\n`
             + "Frames already saved are kept.")) return;
  for (const name of names) {
    try {
      const r = await fetch(`${camUrl(name)}/timelapse/stop`, { method: "POST" });
      if (!r.ok) toast(`${name}: could not stop (${r.status})`);
    } catch (err) { toast(`${name}: request failed`); }
  }
  acqRun = null;
  acqSave();
  acqDropped.clear();
  refresh();
};

/** A record restored from localStorage describes a run that may be long over —
 *  the panel could have been restarted days ago. Make it prove it is still
 *  live on the first poll, or retire it. Without this, a camera that merely
 *  failed to come up at boot looks like a mid-run dropout and gets "rejoined"
 *  into a finished folder, indefinitely. */
function acqAdopt(list) {
  if (!acqPendingAdopt) return;
  acqPendingAdopt = false;
  if (!acqRun) return;
  if (!list.some(c => acqRun.cameras.includes(c.name) && c.timelapse_running)) {
    acqRun = null;
    acqSave();
    acqDropped.clear();
  }
}

/** Keep a long run alive across a camera hiccup, and retire it when it ends. */
async function acqMaintain(list) {
  if (!acqRun) return;
  const now = Date.now();
  // The server stops each camera on its own duration; clear the run definition
  // once that moment has passed so the card stops claiming an active run.
  if (acqRun.endsAt && now > acqRun.endsAt + 5000) {
    acqRun = null; acqSave(); acqDropped.clear();
    return;
  }
  const byName = {};
  for (const c of list) byName[c.name] = c;
  for (const name of acqRun.cameras) {
    const c = byName[name];
    if (!c) continue;
    // Only a camera this page has actually watched capturing can have
    // "dropped out" of the run. One that was already absent when the record
    // was adopted is not a dropout — it is evidence the run is over.
    if (!c.ok) { if (acqSeen.has(name)) acqDropped.add(name); continue; }
    if (c.timelapse_running) { acqDropped.delete(name); continue; }
    // Only a camera that actually DROPPED is restarted. One the operator
    // stopped by hand from its own page must stay stopped.
    if (!acqDropped.has(name)) continue;
    if ((acqRejoinAt[name] || 0) > now) continue;
    acqRejoinAt[name] = now + ACQ_REJOIN_MS;
    const remainH = acqRun.endsAt ? (acqRun.endsAt - now) / 3600e3 : 0;
    if (acqRun.endsAt && remainH <= 0) continue;
    const q = `interval=${acqRun.intervalS}&hours=${remainH}`
            // A rejoin must match what the run ACTUALLY started with, not
            // today's defaults — otherwise one folder ends up half 16-bit raw
            // and half 8-bit, or half full-size. A record saved before these
            // options existed was captured with the dock's own defaults.
            + `&scale=${acqRun.scale || "raw"}`
            + `&resolution=${acqRun.resolution || "full"}`
            + `&dir=${encodeURIComponent(acqRun.dir + "/" + name)}&fmt=${acqRun.fmt}`;
    try {
      const r = await fetch(`${camUrl(name)}/timelapse/start?${q}`, { method: "POST" });
      if (r.ok) { acqDropped.delete(name); toast(`${name} rejoined the acquisition`); }
    } catch (err) { }
  }
}

/** Per-camera timelapse detail, only while something is capturing. */
async function acqFetchDetail(list) {
  const running = list.filter(c => c.timelapse_running).map(c => c.name);
  if (!running.length) { acqDetail = {}; return false; }
  if (acqTick++ % 2) return false;            // every other poll (~4 s) is plenty
  const next = {};
  await Promise.all(running.map(async name => {
    try {
      const r = await fetch(`${camUrl(name)}/timelapse/status`);
      if (r.ok) next[name] = await r.json();
    } catch (err) { }
  }));
  acqDetail = next;
  return true;
}

const ACQ_INPUTS = ["acq-every", "acq-unit", "acq-hours", "acq-fmt",
                    "acq-scale", "acq-res"];

/** Split an interval in seconds into the value+unit the card shows. */
function acqUnitFor(s) {
  if (s >= 3600 && s % 3600 === 0) return 3600;
  if (s >= 60 && s % 60 === 0) return 60;
  return 1;
}

/** Make the frozen controls state the RUN's settings, not whatever this
 *  browser happened to boot with. Without this a reload — or a second browser
 *  with no localStorage record — renders a confident, wrong "1440 frames/day"
 *  over a run that is actually something else entirely. */
function acqShowSettings(s) {
  const u = acqUnitFor(s.interval_s);
  $("acq-every").value = String(s.interval_s / u);
  $("acq-unit").value = String(u);
  $("acq-hours").value = s.duration_s ? String(+(s.duration_s / 3600).toFixed(3)) : "";
  if (s.fmt) $("acq-fmt").value = s.fmt;
  if (s.scale) $("acq-scale").value = s.scale;
  if (s.resolution) $("acq-res").value = s.resolution;
  paintRate();
}

function paintAcq(list) {
  const running = list.filter(c => c.timelapse_running);
  for (const c of running) acqSeen.add(c.name);   // eligible to be "dropped" later
  const card = $("acqcard");
  const line = $("acq-status");
  const detail = $("acq-detail");
  card.classList.toggle("running", running.length > 0);
  $("acq-stop").hidden = !running.length && !acqRun;
  // Starting a second run while one is going would scatter one acquisition
  // across two folders at two rates. Stop first.
  $("acq-start").disabled = running.length > 0 || stale;
  // Freeze the settings while capturing: a running timelapse keeps the values
  // it started with, so leaving the controls live would let the card show one
  // thing while the rig does another.
  for (const id of ACQ_INPUTS) $(id).disabled = running.length > 0;
  // …and make them TRUE, from the server, not from this page's defaults.
  const sample = running.map(c => acqDetail[c.name]).find(Boolean);
  if (sample) acqShowSettings(sample);

  if (!running.length && !acqRun) {
    line.classList.remove("err");
    line.textContent = "Captures one frame from every connected camera at the "
                     + "chosen rate, into captures/timelapse_<time>/<camera>/.";
    detail.textContent = "";
    return;
  }

  const parts = [];
  // "N of M" whenever some of the run's cameras are not capturing — a partial
  // start or a dropout must not read as a healthy run.
  const total = acqRun ? acqRun.cameras.length : running.length;
  const partial = running.length && total > running.length;
  parts.push(running.length
    ? `capturing on ${running.length}${partial ? " of " + total : ""} `
      + `camera${(partial ? total : running.length) === 1 ? "" : "s"}`
    : "acquisition set up, no camera capturing");
  // Fall back to the server's own numbers so a browser without the run record
  // still reports the real cadence and destination.
  const intervalS = acqRun ? acqRun.intervalS : (sample && sample.interval_s);
  if (intervalS) parts.push(`every ${fmtEvery(intervalS)}`);
  const taken = Object.values(acqDetail).map(s => s.taken || 0);
  if (taken.length) {
    const lo = Math.min(...taken), hi = Math.max(...taken);
    parts.push(`${lo === hi ? lo : lo + "–" + hi} frames each`);
  }
  if (acqRun && acqRun.endsAt) {
    const left = (acqRun.endsAt - Date.now()) / 1000;
    parts.push(left > 0 ? `${fmtDur(left)} left` : "finishing");
  }
  // Cameras in one run must agree; if they do not, say so rather than showing
  // one camera's settings as the run's.
  const sigs = new Set(running.map(c => acqDetail[c.name]).filter(Boolean)
    .map(s => `${s.interval_s}|${s.scale}|${s.resolution}|${s.fmt}`));
  if (sigs.size > 1) parts.push("cameras disagree on settings");
  const dir = acqRun ? acqRun.dir
            : (sample && sample.dir ? sample.dir.replace(/[\\/][^\\/]+$/, "") : null);
  if (dir) parts.push("→ " + dir + "/");
  line.classList.toggle("err", !!((acqRun && !running.length) || partial || sigs.size > 1));
  line.textContent = parts.join(" · ");

  // Per-camera lines: an unattended run is only trustworthy if a camera that
  // stopped delivering is visible as such rather than averaged away.
  const names = acqRun ? acqRun.cameras.slice() : running.map(c => c.name);
  for (const c of running) if (!names.includes(c.name)) names.push(c.name);
  detail.innerHTML = "";
  for (const name of names) {
    const s = acqDetail[name];
    const cam = list.find(c => c.name === name);
    const row = document.createElement("div");
    let txt, cls = "";
    if (!cam || !cam.ok) { txt = "disconnected — will rejoin when it returns"; cls = "warn"; }
    else if (!cam.timelapse_running) { txt = "not capturing"; cls = "warn"; }
    else if (!s) txt = "capturing…";
    else {
      const bits = [`${s.taken} frames`];
      // The actual saved size, so "medium"/"low" is a number rather than a word.
      if (s.saved_size) bits.push(`${s.saved_size[0]}×${s.saved_size[1]}`);
      if (s.next_in_s != null) bits.push(`next in ${Math.max(0, Math.round(s.next_in_s))}s`);
      if (s.missed) bits.push(`${s.missed} missed`);
      if (s.stale) bits.push(`${s.stale} stale`);
      if (s.error) { bits.push(s.error); cls = "err"; }
      else if (s.missed || s.stale) cls = "warn";
      txt = bits.join(" · ");
    }
    row.className = cls;
    row.textContent = `${name.padEnd(10, " ")} ${txt}`;
    detail.appendChild(row);
  }
}

// --------------------------------------------------------------- polling --
function syncCameras(list) {
  for (const c of list) {
    const id = "cam/" + c.name;
    // The roster is the rail: an entry is created once and then kept, so a
    // camera that drops keeps its place and its pane instead of vanishing.
    const e = entries.get(id) || addCamEntry(c.name);
    const was = e.info && e.info.ok;
    // Liveness, before e.info is overwritten. Two independent signals that the
    // server is unhappy about a camera it still reports as ok:
    //   - acquisition_errors climbing (the grab is throwing, ~0.5/s on a
    //     2 s grab timeout), i.e. connected but delivering nothing;
    //   - a non-empty error string alongside ok:true (e.g. a wedged region).
    const prevErr = (e.info && e.info.acquisition_errors) || 0;
    const nowErr = c.acquisition_errors || 0;
    if (!c.ok) {
      e.stalled = false;
    } else if (nowErr > prevErr) {
      e.stalled = true;
      e.stallText = `no frames — ${nowErr} error${nowErr === 1 ? "" : "s"}`;
    } else if (c.error) {
      e.stalled = true;
      e.stallText = c.error;
    } else {
      e.stalled = false;
    }
    e.info = c;
    e.ok = c.ok;
    // First time this camera is actually reachable, swap its placeholder for
    // the real page (only if the operator is looking at it).
    if (c.ok && !was && !e.iframe && activeId === id) mountPane(e);
  }
  if (pendingHash && entries.has(pendingHash)) activate(pendingHash);
}

function addCamEntry(name) {
  return addEntry({ id: "cam/" + name, kind: "cam", group: "Cameras",
                    label: name, url: camUrl(name) });
}

/* A camera REMOVED from the roster (the dashboard's ✕) leaves the rail, its
   pane and the Home grid. This is the only way a camera entry goes: one that
   merely drops is still configured, so it keeps its place, greyed (see the
   header). Its popped-out window goes too — the page in it has nothing left to
   talk to, and a re-added camera would otherwise adopt a dead window. */
function dropCamEntry(name) {
  const id = "cam/" + name;
  const e = entries.get(id);
  if (e) {
    destroyIframe(e);
    if (e.popTimer) { clearInterval(e.popTimer); e.popTimer = null; }
    const w = livePopup(id);
    if (w) { try { w.close(); } catch (err) { } }
    popups.delete(id);
    e.el.remove();
    e.pane.remove();
    entries.delete(id);
    if (activeId === id) activate("home");
  }
  const card = cards[name];
  if (card) {
    card.root.querySelectorAll("img").forEach(img => img.removeAttribute("src"));
    card.root.remove();
    delete cards[name];
  }
}

async function refresh() {
  const seq = ++refreshSeq;
  let list;
  try {
    const r = await fetch(CAM_LIST);
    if (!r.ok) throw new Error(r.status);
    list = await r.json();
  } catch (err) {
    if (seq !== refreshSeq) return;     // a newer poll already landed
    if (shuttingDown) {                 // we asked for this — not an alarm
      status("server stopped", false);
      document.title = "stopped — xsphere-daq";
      return;
    }
    // Losing contact must neither look healthy nor look like "the recording
    // stopped". Keep every value, mark them as last-known, and stop the
    // animations — a blinking red dot is what sells "live". A couple of
    // missed polls is a blip; three is a problem worth showing.
    if (++pollFails >= 3 && !stale) {
      stale = true;
      document.body.classList.add("stale");
      paintRecording(lastList);
      paintRail();
      paintAcq(lastList);
    }
    status(stale ? "camera dock unreachable — showing last known state"
                 : "camera dock unreachable", true);
    return;
  }
  if (seq !== refreshSeq) return;       // a newer poll already landed
  pollFails = 0;
  if (stale) { stale = false; document.body.classList.remove("stale"); }
  lastList = list;
  // Only a successful poll gets here, so a camera missing from it has been
  // removed from the roster, not lost to a blip.
  const listed = new Set(list.map(c => c.name));
  for (const name of Object.keys(cards)) if (!listed.has(name)) dropCamEntry(name);
  for (const e of [...entries.values()]) {
    if (e.kind === "cam" && !listed.has(e.label)) dropCamEntry(e.label);
  }
  const grid = $("camgrid");
  if (grid.firstElementChild && grid.firstElementChild.classList.contains("muted")) {
    grid.innerHTML = "";
  }
  for (const c of list) {
    if (!cards[c.name]) {
      cards[c.name] = makeCard(c.name);
      grid.appendChild(cards[c.name].root);
    }
    updateCard(cards[c.name], c);
  }
  if (!list.length) grid.innerHTML = '<div class="muted">no cameras configured</div>';
  const nOk = list.filter(c => c.ok).length;
  status(`${nOk}/${list.length} camera${list.length === 1 ? "" : "s"} connected`);
  syncCameras(list);
  paintRecording(list);
  paintRail();
  acqAdopt(list);                       // retire a run record that outlived its run
  paintAcq(list);                       // from the poll: immediate and authoritative
  acqMaintain(list);                    // rejoin a camera that dropped and came back
  acqFetchDetail(list).then(got => { if (got) paintAcq(list); });
}

// ------------------------------------------------------- rail collapse --
function setCollapsed(on, remember) {
  railwrap.classList.toggle("collapsed", on);
  railwrap.classList.add("pinned");     // an explicit choice beats the media query
  $("railtoggle").setAttribute("aria-expanded", on ? "false" : "true");
  if (remember) {
    try { localStorage.setItem(RAIL_KEY, on ? "1" : "0"); } catch (err) { }
  }
}
$("railtoggle").onclick = () => setCollapsed(!railwrap.classList.contains("collapsed"), true);
try {
  const saved = localStorage.getItem(RAIL_KEY);
  if (saved !== null) {
    setCollapsed(saved === "1", false);
  } else if (matchMedia("(max-width: 900px)").matches) {
    // Narrow and unpinned: the media query already renders it collapsed, but
    // without the class the first toggle computes !contains("collapsed") ===
    // true and "collapses" an already-collapsed rail — a dead first click.
    // Add the class only (not .pinned), so the choice is still unmade.
    railwrap.classList.add("collapsed");
  }
} catch (err) { }

// ---------------------------------------------------------- shut down ----
/* Ctrl+C in the server window is an instant kill that discards a running
   recording (deliberately — the rig must always come down promptly). This is
   the path that finalizes the files first. */
$("shutdown").onclick = async () => {
  const rec = lastList.filter(c => c.rec_state === "recording").map(c => c.name);
  const msg = rec.length
    ? `Shut down xsphere-daq?\n\nThis finalizes the recording on ${rec.join(", ")} `
      + `(encoding may take a while), releases the cameras, and stops the server.`
    : "Shut down xsphere-daq?\n\nThis releases the cameras and stops the server.\n"
      + "You will need to start it again from the desktop icon.";
  if (!confirm(msg)) return;
  try {
    const r = await fetch(ROOT + "/shutdown", { method: "POST" });
    if (!r.ok) { toast(`shutdown failed (${r.status})`); return; }
    const j = await r.json().catch(() => ({}));
    shuttingDown = true;
    // stop_all provably kills every timelapse, so the run record is now spent.
    acqRun = null;
    acqSave();
    document.body.classList.add("shutting-down");
    $("shutmsg").textContent = (j.finalizing || []).length
      ? `finalizing ${j.finalizing.join(", ")}… do not close this window until it finishes`
      : "releasing cameras and stopping the server…";
    $("shutveil").hidden = false;
  } catch (err) { toast("shutdown request failed"); }
};

// ---------------------------------------------------------- keyboard ----
// Visual order, not creation order: cameras appear after the first poll but sit
// above Subsystems in the rail, so Alt+2 must mean the second row on screen.
const order = () => [...rail.querySelectorAll(".railitem")].map(el => el.dataset.entry);

/* Keyboard selection is idempotent; clicking is NOT, deliberately.
   activate() re-arms the pane's stream unconditionally, which is the operator's
   in-shell recovery gesture for a stalled MJPEG (a stalled stream keeps its
   src, so a "reconnect only if missing" test never fires for the case that
   needs it). Re-selecting the current row by keyboard shouldn't reconnect N
   thumbnails or restart a healthy stream, so the keyboard paths skip a
   self-activation and just move focus. Clicking the row still reconnects. */
function select(id) {
  if (!id) return;
  if (id !== activeId) activate(id);
  const e = entries.get(id);
  if (e) e.el.focus();
}

rail.addEventListener("keydown", ev => {
  const ids = order();
  const i = ids.indexOf(activeId);
  let j = null;
  if (ev.key === "ArrowDown") j = Math.min(i + 1, ids.length - 1);
  else if (ev.key === "ArrowUp") j = Math.max(i - 1, 0);
  else if (ev.key === "Home") j = 0;
  else if (ev.key === "End") j = ids.length - 1;
  else if (ev.key === "Enter" || ev.key === " ") { j = i; }
  else return;
  ev.preventDefault();
  if (j != null) select(ids[j]);
});

window.addEventListener("keydown", ev => {
  const inField = /^(INPUT|TEXTAREA|SELECT)$/.test((ev.target || {}).tagName || "")
    || (ev.target && ev.target.isContentEditable);
  // Alt+1..9, not Ctrl — Ctrl+1..9 is the browser's own tab switcher.
  // Match ev.code, not ev.key: Option composes characters on macOS (¡™£¢) and
  // AZERTY's unshifted top row is &é"'(-è_ç, so ev.key never sees a digit.
  // Numpad included, which ev.key === "1" used to accept.
  const digit = /^(?:Digit|Numpad)([1-9])$/.exec(ev.code || "");
  if (digit && ev.altKey && !ev.ctrlKey && !ev.metaKey && !inField) {
    const id = order()[Number(digit[1]) - 1];
    if (id) { ev.preventDefault(); select(id); }   // preventDefault also eats the composed char
    return;
  }
  if (ev.key === "\\" && !ev.ctrlKey && !ev.metaKey && !ev.altKey && !inField) {
    ev.preventDefault();
    setCollapsed(!rail.classList.contains("collapsed"), true);
  }
});

// A minimised or backgrounded window should not keep every camera encoding
// JPEGs on the machine that is acquiring and recording.
document.addEventListener("visibilitychange", () => {
  if (document.hidden) {
    if (activeId === "home") suspendHomeStreams();
  } else if (activeId === "home") {
    resumeHomeStreams();
  }
});

// ------------------------------------------------------------------ boot --
addEntry({ id: "home", kind: "home", group: "Rig", label: "Home", url: null,
           icon: "&#8962;" });
// The running view: every camera plus the generator, packed to fit. It sits
// with Home because it is rig-wide, which moves each camera's Alt+digit down
// by one. Pop it out to give it a whole monitor.
addEntry({ id: "dashboard", kind: "dashboard", group: "Rig", label: "Dashboard",
           url: DASH_URL, icon: "&#8862;" });
addEntry({ id: "analysis", kind: "analysis", group: "Subsystems",
           label: "Droplet analysis", url: ANALYSIS_URL, icon: "&#9673;" });
// After Droplet analysis, not before: Alt+digit follows visual order, so
// inserting above it would silently renumber a shortcut the operator has learnt.
// The glyph is a sine wave, one-stroke like the others so it still reads at the
// collapsed rail's 12px.
addEntry({ id: "rigol", kind: "rigol", group: "Subsystems",
           label: "Rigol DG822", url: RIGOL_URL, icon: "&#8767;" });
// Last for the same reason the Rigol went after analysis: Alt+digit follows
// visual order, so anything inserted above renumbers a learnt shortcut. The
// glyph is a square pulse — one stroke like the sine beside it, and checked to
// render rather than tofu at the collapsed rail's 12px.
addEntry({ id: "scope", kind: "scope", group: "Subsystems",
           label: "PicoScope 4824A", url: SCOPE_URL, icon: "&#9101;" });
// The experiment: the cube's saturation picture, nebulizer bursts (yours, or
// the AI's while you have armed it) filed with their conditions in a journal,
// and run lists. Last, so no learnt Alt+digit moves.
addEntry({ id: "runs", kind: "runs", group: "Subsystems",
           label: "Experiment", url: RUNS_URL, icon: "&#9776;" });
// Last, for the reason every entry above was added last: Alt+digit follows
// visual order. The glyph is a half-filled disc, a blade half across a beam.
addEntry({ id: "chopper", kind: "chopper", group: "Subsystems",
           label: "Chopper MC2000B", url: CHOPPER_URL, icon: "&#9680;" });
// The laser's power, both knobs (xsphere_daq/laserpower.py, since 2026-11-21):
// the pump current on the DG1022Z's CH1 into MOD IN (green and IR together)
// and the IR waveplate before the PBS (IR alone). It replaced the old /laser
// page of the DG822 that drove the laser until 11-03 (still mounted, unlisted).
addEntry({ id: "laser", kind: "laser", group: "Subsystems",
           label: "Laser power", url: LASER_URL, icon: "&#9788;" });
// The DG1022Z: DC, sine, Dirac combs and band-limited noise. The same CH1 the
// laser card drives, seen as volts and waveforms rather than amps.
addEntry({ id: "wfg", kind: "wfg", group: "Subsystems",
           label: "Waveforms DG1022Z", url: WFG_URL, icon: "&#8767;" });
// Band-limited noise for both AWGs (xsphere_daq/awgnoise.py, 2026-12-03):
// build, preview and upload to the DG1022Z or the X/Y DG822. Under the
// waveform tab, where Lucas asked for it; that is past Alt+9, so no learnt
// shortcut moves. The glyph is "almost equal", two wavy strokes.
const awgEntry = addEntry({ id: "awgnoise", kind: "awgnoise", group: "Subsystems",
                            label: "AWG noise", url: ROOT + "/awgnoise/", icon: "&#8776;" });
// This file is read from disk per request, so it reaches a panel started before
// /awgnoise existed: there the entry would open a bare "Not Found". Drop it
// until that panel is restarted.
fetch(ROOT + "/awgnoise/", { cache: "no-store" }).then(r => {
  if (r.status !== 404) return;
  if (activeId === "awgnoise") activate("home");
  awgEntry.el.remove();
  awgEntry.pane.remove();
  entries.delete("awgnoise");
  paintRail();
}).catch(() => {});
// The KPA101 K-Cubes, one card per quadrant diode. Last, so no learnt Alt+digit
// moves. The glyph is a circled plus: a detector cut into four quadrants.
addEntry({ id: "kcube", kind: "kcube", group: "Subsystems",
           label: "K-Cube KPA101", url: KCUBE_URL, icon: "&#8853;" });
// The cameras' long record: the always-on archive (every camera at 1 Hz onto
// D:), timelapse all, record all, and the storage they fill. Rig-wide, but
// last, so no learnt Alt+digit moves. The glyph is the timelapse pill's clock.
addEntry({ id: "timelapse", kind: "timelapse", group: "Subsystems",
           label: "Timelapse & archive", url: TIMELAPSE_URL, icon: "&#9716;" });
// The tip-tilt mirror (KC1-PZ on the MDT693A): DC levels, sines and offsets on
// X/Y (DG822) and Z (DG1022Z CH2), and the pickoff QPD's pointing. Last, so no
// learnt Alt+digit moves. The glyph is a target: where the beam points.
// Since 2026-11-24 the same tab carries the lens Z stage (xsphere_daq/lens.py).
addEntry({ id: "tiptilt", kind: "tiptilt", group: "Subsystems",
           label: "Tip-tilt & lens", url: TIPTILT_URL, icon: "&#8982;" });
// The tip-tilt's instruments, each as a bare front panel: the second DG822
// (X/Y modulation) and the MDT693A piezo controller (the DC levels).
addEntry({ id: "rigol2", kind: "rigol2", group: "Subsystems",
           label: "Rigol DG822 #2", url: ROOT + "/rigol2/", icon: "&#8767;" });
addEntry({ id: "piezo", kind: "piezo", group: "Subsystems",
           label: "Piezo MDT693A", url: ROOT + "/piezo/", icon: "&#8645;" });
// The waveplate's K-Cube as a bare front panel (KDC101 + PRM1-Z8), under the
// Laser power tab that uses it. The glyph is a clockwise arrow: a rotation stage.
addEntry({ id: "kdc101", kind: "kdc101", group: "Subsystems",
           label: "Waveplate KDC101", url: ROOT + "/laserpower/waveplate/", icon: "&#8635;" });
// Instrument On / Off (xsphere_daq/instrument.py, 2026-12-20): sign in, turn
// the instrument on or off, tick what the AI may use on the DAQ and on slow
// control. Last, so no learnt Alt+digit moves. The glyph is the power symbol.
// A panel started before /instrument existed drops the entry (as AWG noise).
const instEntry = addEntry({ id: "instrument", kind: "instrument", group: "Subsystems",
                             label: "Instrument On/Off", url: ROOT + "/instrument/", icon: "&#9211;" });
fetch(ROOT + "/instrument/api/state", { cache: "no-store" }).then(r => {
  if (r.status !== 404) return;
  if (activeId === "instrument") activate("home");
  instEntry.el.remove();
  instEntry.pane.remove();
  entries.delete("instrument");
  paintRail();
}).catch(() => {});

// Gas handling on its P&ID (xsphere_daq/gasnet/web.py, 2026-12-20): every
// register on the netlist's drawing, hand valves set by clicking, what-ifs from
// the live state, and a Demo of the gas model. It never writes to the rig. Last,
// so no learnt Alt+digit moves. The glyph is a valve's bowtie. A panel started
// before /gasnet existed drops the entry (as AWG noise).
const gasEntry = addEntry({ id: "gasnet", kind: "gasnet", group: "Subsystems",
                            label: "Gas handling", url: ROOT + "/gasnet/", icon: "&#8904;" });
fetch(ROOT + "/gasnet/api/presets", { cache: "no-store" }).then(r => {
  if (r.status !== 404) return;
  if (activeId === "gasnet") activate("home");
  gasEntry.el.remove();
  gasEntry.pane.remove();
  entries.delete("gasnet");
  paintRail();
}).catch(() => {});

// The cryostat's thermal model on its CAD (xsphere_daq/thermal/web.py,
// 2026-12-20): every cold part painted with the model's temperatures, the RTDs
// and heaters on it, the model kept beside the rig against the RTDs, the trap,
// where the walls settle, what-ifs, setpoint controls (through /slow, signed-in
// people only) and a Demo of the model. Last, so no learnt Alt+digit moves. The
// glyph is the Kelvin sign. A panel started before /thermal existed drops the
// entry (as AWG noise).
const thermEntry = addEntry({ id: "thermal", kind: "thermal", group: "Subsystems",
                              label: "Thermal", url: ROOT + "/thermal/", icon: "&#8490;" });
fetch(ROOT + "/thermal/api/presets", { cache: "no-store" }).then(r => {
  if (r.status !== 404) return;
  if (activeId === "thermal") activate("home");
  thermEntry.el.remove();
  thermEntry.pane.remove();
  entries.delete("thermal");
  paintRail();
}).catch(() => {});

// The SRS RGA200 residual gas analyzer (srs-rga, 2026-12-20): scans, trends, the
// ionizer and multiplier behind the vac_ghs interlock, stored parameters, peak
// tuning and a terminal. Last, so no learnt Alt+digit moves. The glyph is a
// square of bars: a spectrum. A panel started before /rga existed drops the entry
// (as AWG noise); --rga off still serves a page there that says so.
const rgaEntry = addEntry({ id: "rga", kind: "rga", group: "Subsystems",
                            label: "RGA200", url: ROOT + "/rga/", icon: "&#9636;" });
fetch(ROOT + "/rga/", { cache: "no-store" }).then(r => {
  if (r.status !== 404) return;
  if (activeId === "rga") activate("home");
  rgaEntry.el.remove();
  rgaEntry.pane.remove();
  entries.delete("rga");
  paintRail();
}).catch(() => {});

// The laser table (xsphere_daq/optics/web.py, 2026-12-26): its netlist drawn with
// the laser, waveplate, mirror and QPD readings on it against what the model
// expects, and a Demo of the light and the push on a droplet. It never writes to
// the rig. Last, so no learnt Alt+digit moves. The glyph is a lens. A panel
// started before /optics existed drops the entry (as AWG noise).
const opticsEntry = addEntry({ id: "optics", kind: "optics", group: "Subsystems",
                               label: "Optics", url: ROOT + "/optics/", icon: "&#11054;" });
fetch(ROOT + "/optics/api/presets", { cache: "no-store" }).then(r => {
  if (r.status !== 404) return;
  if (activeId === "optics") activate("home");
  opticsEntry.el.remove();
  opticsEntry.pane.remove();
  entries.delete("optics");
  paintRail();
}).catch(() => {});

window.addEventListener("hashchange", () => {
  const id = location.hash.slice(1);
  if (!id || id === activeId) return;
  if (!activate(id)) pendingHash = id;      // a camera entry may not exist yet
});

acqLoad();            // a run started before this page loaded is still ours…
acqPendingAdopt = !!acqRun;   // …if the first poll finds it actually capturing
paintRate();
paintAcq([]);

const initial = location.hash.slice(1);
if (!initial || !activate(initial)) {
  activate("home");
  // set AFTER activate(), which clears pendingHash on every explicit navigation
  pendingHash = initial && initial !== "home" ? initial : null;
}
refresh();
setInterval(refresh, POLL_MS);
// From another machine: once the extra stream ports answer, move the Home
// grid's streams onto them (a card made earlier kept the page's port).
findStreamPorts().then(moved => {
  if (!moved) return;
  for (const [name, c] of Object.entries(cards)) {
    c.streamUrl = streamUrl(name);
    const img = c.slot.querySelector("img");
    if (img && img.getAttribute("src")) img.src = c.streamUrl + "?e=" + Date.now();
  }
});
