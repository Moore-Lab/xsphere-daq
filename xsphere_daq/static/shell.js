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

function livePopup(id) {
  const w = popups.get(id);
  if (w && !w.closed) return w;
  if (w) popups.delete(id);
  return null;
}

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
    streamUrl: camUrl(name) + "/stream",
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
  pill.hidden = !(rec.length || enc.length);
  pill.classList.toggle("encoding", !rec.length && !!enc.length);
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
  }
  // The tab title is the only surface a backgrounded window shows, so the
  // no-contact case has to reach it. Note we never CLEAR recording state on a
  // failed poll: "I cannot see the dock" is not evidence that a file closed,
  // and under-reporting REC is the dangerous direction.
  document.title = stale ? `⚠ no contact — ${t}`
                 : rec.length ? `● REC — ${t}`
                 : enc.length ? `finalizing — ${t}`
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
    }
    status(stale ? "camera dock unreachable — showing last known state"
                 : "camera dock unreachable", true);
    return;
  }
  if (seq !== refreshSeq) return;       // a newer poll already landed
  pollFails = 0;
  if (stale) { stale = false; document.body.classList.remove("stale"); }
  lastList = list;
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
addEntry({ id: "analysis", kind: "analysis", group: "Subsystems",
           label: "Droplet analysis", url: ANALYSIS_URL, icon: "&#9673;" });

window.addEventListener("hashchange", () => {
  const id = location.hash.slice(1);
  if (!id || id === activeId) return;
  if (!activate(id)) pendingHash = id;      // a camera entry may not exist yet
});

const initial = location.hash.slice(1);
if (!initial || !activate(initial)) {
  activate("home");
  // set AFTER activate(), which clears pendingHash on every explicit navigation
  pendingHash = initial && initial !== "home" ? initial : null;
}
refresh();
setInterval(refresh, POLL_MS);
