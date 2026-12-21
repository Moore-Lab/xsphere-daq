/* xsphere-daq dashboard — the cameras, and the controls used while running, on
 * one screen.
 *
 * The rest of the panel gives each subsystem a full page, which is right for
 * setting one up and wasteful for running the experiment: a camera page is a
 * stream plus a tall control column, the generator page is two tall cards, and
 * watching them together meant four windows tiled by hand with most of each one
 * empty. This page is the running view. It composes the same mounted APIs the
 * subsystem pages use (camera dock at /cameras, DG822 at /rigol, PicoScope at
 * /scope) plus the panel's slow-control proxy at /slow (slowpanel.py), which
 * carries a short list of the Pi's controls: the LN2 and pneumatic valves, the
 * chamber turbo, and each heater zone's setpoint and PV.
 *
 * Cameras are packed as JUSTIFIED ROWS: every tile in a row shares a height and
 * takes a width in proportion to its own aspect ratio, so a portrait camera next
 * to landscape ones carries no letterbox bars. layout() tries every way to break
 * the operator's tile order into rows, keeps the one with the largest tiles
 * (sum of sqrt-areas, so no camera is starved to feed another), and hands
 * whatever width the cameras cannot use to the controls column — or moves the
 * controls into a band beneath the cameras when they are width-limited and that
 * makes them clearly bigger.
 *
 * Camera controls float over the bottom of each image — on hover, or pinned with
 * the gear — so watching costs no screen. The side column carries compact
 * cards: generator CH1 (the nebulizer), the PicoScope as the DAQ (runs of N
 * acquisitions to HDF5), the optical chopper (with CH2, its reference), the
 * five pressures, and the slow-control cards.
 * Everything else (ROI, recording limits, arbitrary waveforms, the bench
 * scope, streaming, PID gains, interlocks, the sequencer) stays on the full
 * pages, one click away.
 *
 * Streams follow the shell's rule that only what is on screen streams: the shell
 * calls paneSuspend()/paneResume() when this pane is hidden or shown, and a
 * window hidden for more than a few seconds lets its streams go.
 */
"use strict";

const ROOT = location.pathname.replace(/\/static\/dashboard\.html$/, "");   // "" at the root
const CAM_BASE = ROOT + "/cameras";
const CAM_LIST = CAM_BASE + "/cameras";
const RIGOL_API = ROOT + "/rigol/api";
const SCOPE_API = ROOT + "/scope/api";
const SLOW_API = ROOT + "/slow/api";   // the panel's proxy to slow control (slowpanel.py)
const SCOPE_STATUS_MS = 2000;    // channels, and whether another mode holds it
const SLOW_POLL_MS = 1500;       // slow control's own GUIs refresh at ~1.5 s
const POLL_MS = 2000;            // camera roster — the shell's cadence
const RIGOL_POLL_MS = 1000;      // the generator page's own cadence
const CHOPPER_API = ROOT + "/chopper/api";
const CHOPPER_POLL_MS = 1500;    // a refresh is ~16 serial queries; 1 s would keep it busy
const CAPS_MS = 3000;            // control values, while a tile's controls show
const HIDE_GRACE_MS = 5000;      // a quick alt-tab must not cycle every stream
const LAYOUT_KEY = "xsphere.dash.layout";

// Geometry the packer must know. TBAR matches .tbar's height in dashboard.css,
// BORDER the tile's 1px border on each side; GAP is the space between tiles.
const GAP = 6, TBAR = 22, BORDER = 2;
const SIDE_MIN = 320, SIDE_MAX = 720, SIDE_SHUT = 28;

const EMBEDDED = window.parent !== window;
const $ = id => document.getElementById(id);
const stage = $("stage"), side = $("side"), panelsEl = $("panels");

const tiles = new Map();         // "cam:<name>" -> camera tile
const panels = new Map();        // "rigol:<n>"  -> generator channel card
let pref = loadPref();           // {order, hidden, sideShut}
let focusId = null;              // one camera filling the stage (double-click)
let arranging = false;
let suspended = false;           // the shell is showing another pane
let pageHidden = false;          // window hidden past the grace period
let hideTimer = null;
let refreshSeq = 0, pollFails = 0, stale = false;
let rosterSeen = false;          // a /cameras poll has answered at least once

// ----------------------------------------------------------------- utils --
function toast(msg) {
  const t = $("toast");
  t.textContent = msg;
  t.style.display = "block";
  clearTimeout(t._h);
  t._h = setTimeout(() => { t.style.display = "none"; }, 3500);
}
function setStatus(msg, isErr) {
  $("status").textContent = msg;
  $("status").classList.toggle("err", !!isErr);
}
const camUrl = name => `${CAM_BASE}/cam/${encodeURIComponent(name)}`;

/* A browser keeps at most six connections to one host, and every camera stream
   holds one for as long as it runs. With six cameras (2026-11-18) the streams
   took all six and every poll and page load queued behind them: "the web app
   is quite slow". Opened on this PC, each camera's stream therefore goes to a
   host name of its own under .localhost, which Chrome, Edge and Firefox send
   to this machine, so it draws on a pool of its own. From another machine a
   .localhost name would point at THAT machine; there the panel serves the same
   app on a few extra ports (GET /streamports, only when it listens beyond this
   PC), and since browsers pool connections per host AND port, each camera's
   stream takes a port of its own. The ports are tried once: if a firewall
   drops them, streams stay on the page's port. */
const STREAM_SHARD = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
let streamPorts = [];               // reachable extra ports (remote viewing only)
const streamSlot = new Map();       // camera -> its index into streamPorts
function streamUrl(name) {
  if (STREAM_SHARD) {
    const label = String(name).toLowerCase().replace(/[^a-z0-9-]+/g, "-").replace(/^-+|-+$/g, "") || "cam";
    const port = location.port ? ":" + location.port : "";
    return `${location.protocol}//${label}.localhost${port}${camUrl(name)}/stream`;
  }
  if (!streamPorts.length) return `${camUrl(name)}/stream`;
  if (!streamSlot.has(name)) streamSlot.set(name, streamSlot.size);
  const p = streamPorts[streamSlot.get(name) % streamPorts.length];
  return `${location.protocol}//${location.hostname}:${p}${camUrl(name)}/stream`;
}
/** Look up the extra stream ports and check the first answers; resolves to
 *  true when streams should move onto them. Never rejects. */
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
    // no-cors: an opaque answer is enough to show the port is reachable
    await fetch(`${location.protocol}//${location.hostname}:${ports[0]}${ROOT}/streamports`,
                { mode: "no-cors", cache: "no-store", signal: ctl.signal });
    streamPorts = ports;
    return true;
  } catch (e) {
    return false;                   // blocked or not listening: keep the page's port
  } finally {
    clearTimeout(timer);
  }
}

async function request(url, body) {
  const init = { method: "POST" };
  if (body !== undefined) {
    init.headers = { "Content-Type": "application/json" };
    init.body = JSON.stringify(body);
  }
  let r;
  try { r = await fetch(url, init); }
  catch (e) { return { ok: false, status: 0, j: { detail: "no reply from the panel" } }; }
  let j = {};
  try { j = await r.json(); } catch (e) { }
  return { ok: r.ok, status: r.status, j: j || {} };
}
async function getJSON(url) {
  let r;
  try { r = await fetch(url, { headers: { "Accept": "application/json" } }); }
  catch (e) { return { ok: false, status: 0, j: { detail: "no reply from the panel" } }; }
  let j = {};
  try { j = await r.json(); } catch (e) { }
  return { ok: r.ok, status: r.status, j: j || {} };
}
const errOf = r => (r.j && r.j.detail) ? String(r.j.detail)
                 : r.status ? `error ${r.status}` : "no reply from the panel";

/** The shell window this page lives in or was popped out of, if any. */
function shellWindow() {
  for (const w of [EMBEDDED ? window.parent : null, window.opener]) {
    try {
      if (w && !w.closed && w.document.getElementById("rail")) return w;
    } catch (e) { }                     // another origin — not ours
  }
  return null;
}
/** Show a subsystem's full page: in the shell when there is one, else a window. */
function openFull(hash, url) {
  const w = shellWindow();
  if (w) {
    w.location.hash = hash;
    if (w !== window.parent) w.focus();
    return;
  }
  window.open(url, "xsphere-" + hash.replace(/\W+/g, "-"));
}

// ---------------------------------------------------- saved arrangement --
function loadPref() {
  try {
    const j = JSON.parse(localStorage.getItem(LAYOUT_KEY) || "null");
    if (j && Array.isArray(j.order) && Array.isArray(j.hidden)) {
      return { order: j.order, hidden: j.hidden, sideShut: !!j.sideShut };
    }
  } catch (e) { }
  return { order: [], hidden: [], sideShut: false };
}
function savePref() {
  try { localStorage.setItem(LAYOUT_KEY, JSON.stringify(pref)); } catch (e) { }
}
/** Every known id in the operator's order; new ones join at the end. */
function ordered(ids) {
  const known = pref.order.filter(id => ids.includes(id));
  return known.concat(ids.filter(id => !known.includes(id)));
}
const isHidden = id => pref.hidden.includes(id);

function moveId(id, delta, pool) {
  const ids = ordered(pool);
  const i = ids.indexOf(id), j = i + delta;
  if (i < 0 || j < 0 || j >= ids.length) return;
  [ids[i], ids[j]] = [ids[j], ids[i]];
  // Keep ids from the other pool (cameras vs. panels) where they were.
  pref.order = ids.concat(pref.order.filter(x => !ids.includes(x)));
  savePref();
  relayoutAll();
}
function hideId(id) {
  if (!isHidden(id)) pref.hidden.push(id);
  if (focusId === id) focusId = null;
  savePref();
  relayoutAll();
}
function showId(id) {
  pref.hidden = pref.hidden.filter(x => x !== id);
  savePref();
  relayoutAll();
}
function relayoutAll() {
  placePanels();
  paintHiddenList();
  layout();
}

function paintHiddenList() {
  const box = $("hiddenlist");
  box.innerHTML = "";
  const all = [...tiles.keys(), ...panels.keys()];
  for (const id of all.filter(isHidden)) {
    const b = document.createElement("button");
    b.className = "ghost tiny";
    b.textContent = "+ " + labelOf(id);
    b.title = `show ${labelOf(id)} again`;
    b.onclick = () => showId(id);
    box.appendChild(b);
  }
}
function labelOf(id) {
  if (id.startsWith("cam:")) return id.slice(4);
  if (id.startsWith("rigol:")) return "Rigol CH" + id.slice(6);
  return (panels.get(id) && panels.get(id).label) || id;
}

$("arrange").onclick = () => {
  arranging = !arranging;
  document.body.classList.toggle("arranging", arranging);
  $("arrange").classList.toggle("on", arranging);
  $("arrange").textContent = arranging ? "done" : "arrange";
  $("arrangehelp").hidden = !arranging;
  if (arranging && pref.sideShut) setSideShut(false);
  paintHiddenList();
};

function setSideShut(on) {
  pref.sideShut = on;
  savePref();
  side.classList.toggle("collapsed", on);
  $("sidetoggle").innerHTML = on ? "&laquo;" : "&raquo;";
  $("sidetoggle").title = on ? "show the controls column" : "hide the controls column";
  $("sidetoggle").setAttribute("aria-label", $("sidetoggle").title);
  layout();
}
$("sidetoggle").onclick = () => setSideShut(!pref.sideShut);

// ---------------------------------------------------------------- layout --
/** Justified rows for one break-up of the tiles. Every row spans the same width
 *  w, so the block is a clean rectangle; w is the largest width (<= W) whose
 *  rows still fit in H. Returns null if any tile would be uselessly small. */
function fitRows(rows, a, W, H) {
  const A = rows.map(r => r.reduce((s, i) => s + a[i], 0));
  const R = rows.length;
  // Row k's image height is h_k = (w - n_k*BORDER - GAP*(n_k-1)) / A_k, and the
  // block is sum(h_k) + R*(TBAR+BORDER) + GAP*(R-1) tall — linear in w.
  let inv = 0, credit = 0;
  rows.forEach((r, k) => {
    inv += 1 / A[k];
    credit += (r.length * BORDER + GAP * (r.length - 1)) / A[k];
  });
  const fixed = R * (TBAR + BORDER) + GAP * (R - 1);
  const w = Math.min(W, (H - fixed + credit) / inv);
  let score = 0, height = fixed;
  const hs = [];
  for (let k = 0; k < R; k++) {
    const h = (w - rows[k].length * BORDER - GAP * (rows[k].length - 1)) / A[k];
    if (!(h >= 40)) return null;
    hs.push(h);
    height += h;
    // Sum of sqrt(area): rewards filling the screen, while a tile's share
    // still shrinks faster than its pixels — so one big camera beside three
    // postage stamps loses to four even ones. (Sum of log-area weighted
    // evenness so hard that three cameras went in one short row with half
    // the screen empty beneath them.)
    for (const i of rows[k]) score += h * Math.sqrt(a[i]);
  }
  return { rows, w, h: height, hs, score };
}

/** Best justified-row packing of tiles with aspect ratios a[] into W x H. */
function pack(a, W, H) {
  const n = a.length;
  if (!n || W <= 0 || H <= 0) return null;
  let best = null;
  if (n <= 12) {
    // Every way to cut the ordered list into consecutive rows: 2^(n-1) of them,
    // 8 for four cameras. Order is the operator's, so it is never permuted.
    for (let mask = 0; mask < (1 << (n - 1)); mask++) {
      const rows = [];
      let cur = [0];
      for (let i = 1; i < n; i++) {
        if (mask & (1 << (i - 1))) { rows.push(cur); cur = [i]; } else cur.push(i);
      }
      rows.push(cur);
      const fit = fitRows(rows, a, W, H);
      if (fit && (!best || fit.score > best.score)) best = fit;
    }
  }
  if (!best) {
    // Too many tiles to enumerate, or none fit: a plain near-square grid.
    const cols = Math.ceil(Math.sqrt(n));
    const rows = [];
    for (let i = 0; i < n; i += cols) rows.push([...Array(Math.min(cols, n - i)).keys()].map(k => k + i));
    best = fitRows(rows, a, W, H) || { rows, w: W, h: H, hs: rows.map(() => 40), score: 0 };
  }
  return best;
}

/** Where the controls sit: a column on the right (at its minimum width until
 *  layout() widens it), a band under the cameras, a collapsed strip, or — on a
 *  narrow screen — wherever the stylesheet stacks them. */
function sideMode(mode) {
  $("dash").classList.toggle("bottom", mode === "bottom");
  side.classList.toggle("collapsed", mode === "shut");
  side.style.width = mode === "right" ? SIDE_MIN + "px"
                   : mode === "shut" ? SIDE_SHUT + "px" : "";
  // Undo any hugging from the last layout, or the next one would measure the
  // stage at the cameras' old height and shrink it a little more every time.
  stage.style.flex = "";
  stage.style.height = "";
  side.style.maxHeight = "";
}

function layout() {
  const camIds = ordered([...tiles.keys()]);
  if (focusId && (!tiles.has(focusId) || isHidden(focusId))) focusId = null;
  const show = focusId ? [focusId] : camIds.filter(id => !isHidden(id));
  for (const [id, t] of tiles) t.el.hidden = !show.includes(id);

  const aspects = show.map(id => tiles.get(id).aspect);
  const packHere = () => pack(aspects, stage.clientWidth - 2 * GAP,
                              stage.clientHeight - 2 * GAP);
  let best;
  if (matchMedia("(max-width: 700px)").matches) {
    sideMode("narrow");                  // CSS stacks it; the page scrolls
    best = packHere();
    if (best) stage.style.height = Math.ceil(best.h + 2 * GAP) + "px";
  } else if (pref.sideShut) {
    sideMode("shut");
    best = packHere();
  } else {
    // The controls go beside the cameras by default, at the column's minimum
    // so the stage is as wide as it can be…
    sideMode("right");
    const right = packHere();
    const W = stage.clientWidth - 2 * GAP;
    best = right;
    // …or in a band beneath them, when the cameras are width-limited and the
    // band buys clearly bigger tiles (two cameras side by side, say, leave
    // half the height empty beside a column). The margin keeps a small resize
    // from flipping the whole page between the two.
    if (show.length) {
      sideMode("bottom");
      const bottom = packHere();
      if (bottom && (!right || bottom.score > right.score * 1.08)) {
        best = bottom;
        // Hug the cameras: the band sits right under them and any spare
        // height pools below the controls, not between them and the images.
        stage.style.flex = `0 0 ${Math.ceil(bottom.h + 2 * GAP)}px`;
        side.style.maxHeight = "none";
      } else sideMode("right");
    }
    // In the column, it takes whatever width the cameras did not need.
    if (best === right && right) {
      side.style.width = Math.min(SIDE_MAX, SIDE_MIN + Math.max(0, W - right.w)) + "px";
    }
  }

  const empty = $("empty");
  empty.hidden = show.length > 0;
  if (!show.length) {
    empty.textContent = tiles.size
      ? "every camera is hidden — use arrange to bring one back"
      : stale ? "cannot reach the camera dock"
      : rosterSeen ? "no cameras in the panel — add one with + camera"
      : "looking for cameras…";
  }
  if (best) {
    const SW = stage.clientWidth;
    // Centred across, top-aligned down: spare height pools at the bottom
    // rather than splitting into two bands.
    const x0 = Math.max(GAP, Math.round((SW - best.w) / 2));
    let y = GAP;
    best.rows.forEach((row, k) => {
      const h = best.hs[k];
      let x = x0;
      row.forEach((i, j) => {
        const t = tiles.get(show[i]);
        // The last tile in a row runs to the block's edge, so rounding never
        // leaves a ragged right side.
        const right = j === row.length - 1 ? x0 + best.w : x + h * t.aspect + BORDER;
        Object.assign(t.el.style, {
          left: Math.round(x) + "px", top: Math.round(y) + "px",
          width: Math.round(right) - Math.round(x) + "px",
          height: Math.round(h + TBAR + BORDER) + "px",
        });
        x = right + GAP;
      });
      y += h + TBAR + BORDER + GAP;
    });
  }
  syncStreams();
}

new ResizeObserver(() => layout()).observe($("dash"));

document.addEventListener("keydown", ev => {
  if (ev.key !== "Escape") return;
  if (focusId) { focusId = null; layout(); }
  else if (arranging) $("arrange").click();
});

// --------------------------------------------------------------- streams --
// Only what is on screen streams. A tile streams while it is laid out, its
// camera is up, the shell is showing this pane and the window is not hidden.
function syncStream(t) {
  // A camera the shell has popped out already streams in that window. A second
  // stream would cost another of the browser's six connections to this host,
  // and with four tiles plus two pop-outs nothing else could get through.
  const popped = poppedOut(t);
  if (popped !== t.popped) { t.popped = popped; t.popNote.hidden = !popped; }
  const want = !suspended && !pageHidden && !popped && !t.el.hidden
            && !!(t.info && t.info.ok);
  if (want) {
    const w = streamWidth(t);
    if (w === null || (t.streaming && w === t.streamW)) return;
    t.streamW = w;
    t.img.src = `${streamUrl(t.name)}?e=${++t.epoch}` + (w ? `&w=${w}` : "");
    t.streaming = true;
  } else if (t.streaming) {
    t.img.removeAttribute("src");
    t.streaming = false;
  }
}
// A tile shows its camera at a fraction of the sensor's width, so it asks the
// dock for a frame no wider than it is drawn (?w=, device pixels) and the dock
// shrinks it before encoding: a 480 px frame is a ninth of the pixels of the
// full 1440 to convert, encode and send. Widths come in buckets so a
// resize reconnects only when it crosses one; focus mode lands in a bigger one.
// Past the top bucket, or when the frame is no wider than its bucket, the tile
// takes the plain full-frame stream — what every other page gets.
const STREAM_WIDTHS = [480, 720, 960, 1440];
/** The ?w= for a tile's stream (0: the full frame), or null before layout()
 *  has placed the tile — a stream started then would reconnect straight away. */
function streamWidth(t) {
  if (!t.el.style.width) return null;
  const v = t.view;
  const shown = Math.min(v.clientWidth, v.clientHeight * t.aspect)
              * (window.devicePixelRatio || 1);
  if (!shown) return null;
  let i = STREAM_WIDTHS.findIndex(b => b >= shown);
  if (i < 0) i = STREAM_WIDTHS.length;
  // Growing reconnects at once, since the picture would look soft; shrinking
  // waits until the tile is clearly inside the smaller bucket, so a resize
  // hovering at a bucket's edge does not reconnect back and forth.
  if (t.streaming && i < STREAM_WIDTHS.length && shown > 0.9 * STREAM_WIDTHS[i]
      && (t.streamW === 0 || t.streamW > STREAM_WIDTHS[i])) i++;
  const w = STREAM_WIDTHS[i] || 0;
  const native = t.info && t.info.width;
  return native && w >= native ? 0 : w;
}
function syncStreams() { for (const t of tiles.values()) syncStream(t); }
function poppedOut(t) {
  const w = shellWindow();
  try { return !!(w && typeof w.shellPopped === "function" && w.shellPopped("cam/" + t.name)); }
  catch (e) { return false; }
}
/** Fresh connections all round — an <img> never reconnects a stalled MJPEG by
 *  itself, so showing the pane again is also the recovery gesture. */
function rearmStreams() {
  for (const t of tiles.values()) {
    if (t.streaming) { t.img.removeAttribute("src"); t.streaming = false; }
  }
  syncStreams();
}

// Called by the shell (shell.js suspendCamStream / resumeCamStream).
window.paneSuspend = () => {
  suspended = true;
  syncStreams();
  stopAllPolls();
};
window.paneResume = () => {
  suspended = false;
  rearmStreams();
  refresh();
  syncPolls();
};

document.addEventListener("visibilitychange", () => {
  clearTimeout(hideTimer);
  if (document.hidden) {
    hideTimer = setTimeout(() => { pageHidden = true; syncStreams(); }, HIDE_GRACE_MS);
    stopAllPolls();
  } else {
    if (pageHidden) { pageHidden = false; syncStreams(); }
    refresh();
    syncPolls();
  }
});

// ---------------------------------------------------------- camera tiles --
function makeTile(name) {
  const id = "cam:" + name;
  const el = document.createElement("div");
  el.className = "tile";
  el.dataset.id = id;
  el.hidden = true;                     // layout() decides
  el.innerHTML = `
    <div class="tbar">
      <span class="dot off"></span><span class="name"></span><span class="tstat"></span>
      <button class="t-rec" title="start recording (limits are on the camera page)">&#9679; rec</button>
      <button class="t-pin icon" title="keep the controls open">&#9881;</button>
      <button class="t-open icon" title="open the full camera page">&#8599;</button>
      <button class="t-del icon" title="remove this camera from the panel">&#10005;</button>
      <span class="arr">
        <button class="icon a-prev" title="move earlier">&#9664;</button>
        <button class="icon a-next" title="move later">&#9654;</button>
        <button class="icon a-hide"
                title="hide from this dashboard (it stays in the panel)">&#8722;</button>
      </span>
    </div>
    <div class="view" title="double-click to fill the dashboard with this camera">
      <img alt="" draggable="false">
      <div class="noimg"><div class="big">connecting…</div><div class="why"></div>
        <button class="conn" hidden>connect</button></div>
      <div class="noimg popnote" hidden><div class="big">open in a separate window</div>
        <div class="small">it streams there, not here as well</div>
        <button class="p-focus ghost tiny">show that window</button></div>
      <div class="ctl">
        <div class="ctlrows"></div>
        <div class="ctlbtns">
          <button class="c-auto ghost tiny">auto-exposure</button>
          <button class="c-snap ghost tiny">snapshot</button>
          <select class="c-fmt" aria-label="snapshot format">
            <option>tiff</option><option>png</option><option>npy</option></select>
          <span class="cmsg"></span>
        </div>
      </div>
      <!-- Inline, not confirm(): a native dialog inside the shell's iframe
           freezes every pane's polling until it is answered. -->
      <div class="noimg confirm" hidden role="alertdialog">
        <div class="big">remove <span class="cname"></span> from the panel?</div>
        <div class="small">It is released, so another program can open it, and
          its tile leaves every page. Bring it back with <b>+ camera</b>.</div>
        <div class="why"></div>
        <div class="cbtns"><button class="warn d-yes">remove</button>
          <button class="ghost d-no">keep</button></div>
      </div>
    </div>`;
  const q = s => el.querySelector(s);
  q(".name").textContent = name;
  q(".cname").textContent = name;
  // Four tiles carry identical buttons; name the camera for a screen reader.
  q(".t-pin").setAttribute("aria-label", `${name}: keep the controls open`);
  q(".t-open").setAttribute("aria-label", `${name}: open the full camera page`);
  q(".t-del").setAttribute("aria-label", `remove ${name} from the panel`);
  q(".a-prev").setAttribute("aria-label", `move ${name} earlier`);
  q(".a-next").setAttribute("aria-label", `move ${name} later`);
  q(".a-hide").setAttribute("aria-label", `hide ${name} from this dashboard`);
  const t = {
    id, name, el, img: q("img"), dot: q(".dot"), stat: q(".tstat"),
    recBtn: q(".t-rec"), pinBtn: q(".t-pin"), delBtn: q(".t-del"),
    noimg: q(".noimg:not(.popnote):not(.confirm)"), confirm: q(".confirm"),
    popNote: q(".popnote"), rows: q(".ctlrows"), msg: q(".cmsg"),
    info: null, caps: null, capsAt: 0, ctlSig: "", ctl: {},
    aspect: 4 / 3, streaming: false, streamW: 0, epoch: 0, hover: false,
    stalled: false, popped: false, view: q(".view"),
  };
  q(".p-focus").onclick = () => {
    const w = shellWindow();
    try { if (w && w.shellFocusPopup) w.shellFocusPopup("cam/" + name); } catch (e) { }
  };

  t.recBtn.onclick = () => toggleRecord(t);
  t.pinBtn.onclick = () => {
    el.classList.toggle("pinned");
    t.pinBtn.classList.toggle("on", el.classList.contains("pinned"));
    if (el.classList.contains("pinned")) maybeLoadCaps(t);
  };
  q(".t-open").onclick = () => openFull("cam/" + name, camUrl(name));
  q(".a-prev").onclick = () => moveId(id, -1, [...tiles.keys()]);
  q(".a-next").onclick = () => moveId(id, +1, [...tiles.keys()]);
  q(".a-hide").onclick = () => hideId(id);
  t.delBtn.onclick = () => askRemove(t, true);
  q(".d-no").onclick = () => askRemove(t, false);
  q(".d-yes").onclick = () => removeCamera(t);
  q(".view").ondblclick = ev => {
    if (ev.target.closest(".ctl, .noimg")) return;
    focusId = focusId === id ? null : id;
    layout();
  };
  el.addEventListener("mouseenter", () => { t.hover = true; maybeLoadCaps(t); });
  el.addEventListener("mouseleave", () => { t.hover = false; });
  q(".conn").onclick = async ev => {
    const b = ev.currentTarget;
    b.disabled = true;
    b.textContent = "connecting…";
    const r = await request(`${camUrl(name)}/connect`);
    if (!r.ok) q(".why").textContent = errOf(r);
    b.disabled = false;
    b.textContent = "connect";
    refresh();
  };
  q(".c-auto").onclick = async () => {
    say(t, "auto-exposing…");
    const r = await request(`${camUrl(name)}/auto_exposure`);
    say(t, r.ok ? `exposure → ${(r.j.exposure / 1000).toFixed(2)} ms`
                : `auto-exposure: ${errOf(r)}`, !r.ok);
    loadCaps(t);
  };
  q(".c-snap").onclick = async () => {
    const r = await request(`${camUrl(name)}/snapshot/save?fmt=${q(".c-fmt").value}`);
    if (r.ok) {
      say(t, "saved " + String(r.j.path || "").split(/[\\/]/).pop());
      t.msg.title = r.j.path || "";
    } else say(t, `snapshot: ${errOf(r)}`, true);
  };

  stage.appendChild(el);
  tiles.set(id, t);
  return t;
}

function say(t, msg, isErr) {
  t.msg.textContent = msg;
  t.msg.title = msg;
  t.msg.style.color = isErr ? "#c77" : "";
}

// ------------------------------------------------- the panel's roster ---
// Removing and adding change the PANEL's camera list (camera_dock.webapp's
// roster endpoints): every page loses or gains the camera, and with --roster a
// restart keeps the change. Hiding a tile under "arrange" only changes this
// browser's view, hence the different glyphs (✕ here, − there).

function askRemove(t, open) {
  t.confirm.hidden = !open;
  t.confirm.querySelector(".why").textContent = "";
  if (open) t.confirm.querySelector(".d-no").focus();   // the safe answer under Enter
}

async function removeCamera(t) {
  const yes = t.confirm.querySelector(".d-yes");
  yes.disabled = true;
  yes.textContent = "removing…";
  const r = await request(`${camUrl(t.name)}/remove`);
  yes.disabled = false;
  yes.textContent = "remove";
  if (!r.ok) {
    // 409 is the useful one: recording, timelapse, or a capture using it.
    t.confirm.querySelector(".why").textContent = errOf(r);
    return;
  }
  toast(r.j.saved === true ? `${t.name} removed`
      : r.j.saved === false ? `${t.name} removed, but NOT saved: a restart brings it back (${r.j.save_error})`
      : `${t.name} removed until the panel restarts`);
  dropTile(t);
  relayoutAll();
  refresh();
}

/** Forget a tile whose camera left the roster (here or on another page). */
function dropTile(t) {
  if (t.streaming) { t.img.removeAttribute("src"); t.streaming = false; }
  t.el.remove();
  tiles.delete(t.id);
  if (focusId === t.id) focusId = null;
  // A camera added back later should arrive visible, not inherit a hide.
  pref.order = pref.order.filter(x => x !== t.id);
  pref.hidden = pref.hidden.filter(x => x !== t.id);
  savePref();
}

// This page is read from disk per request, so it reaches a panel started before
// the roster could change. That panel has no add / remove endpoints, and
// buttons that can only fail would look like a broken rig: show them once the
// dock answers /drivers (driver names only, no hardware), and look again now
// and then, so they appear after the restart that brings the endpoints in.
let rosterApi = false, rosterProbeAt = 0;
async function probeRosterApi() {
  rosterProbeAt = Date.now();
  const r = await getJSON(`${CAM_BASE}/drivers`);
  rosterApi = r.ok;
  document.body.classList.toggle("roster", rosterApi);
  if (!rosterApi && !addBox.hidden) openAdd(false);
}
function maybeProbeRosterApi() {
  if (!rosterApi && Date.now() - rosterProbeAt > 30000) probeRosterApi();
}

const addBox = $("addcam"), addTok = $("addtok"), addMsg = $("addmsg");

function addSay(msg, isErr) {
  addMsg.textContent = msg;
  addMsg.classList.toggle("err", !!isErr);
}

async function openAdd(open) {
  addBox.hidden = !open;
  $("addcambtn").classList.toggle("on", open);
  if (!open) return;
  if (pref.sideShut) setSideShut(false);
  addSay("");
  addTok.focus();
  // Driver names only: cheap, and touches no hardware. Attached units are
  // the scan button's job.
  const r = await getJSON(`${CAM_BASE}/drivers`);
  if (r.ok) {
    $("addtoks").innerHTML = "";
    for (const d of r.j.drivers || []) {
      const o = document.createElement("option");
      o.value = d === "sim" ? "sim" : d + ":";
      $("addtoks").appendChild(o);
    }
  }
}
$("addcambtn").onclick = () => openAdd(addBox.hidden);

async function scanCameras() {
  const b = $("addscan"), box = $("addfound");
  b.disabled = true;
  b.textContent = "scanning…";
  addSay("");
  const r = await getJSON(`${CAM_BASE}/drivers?scan=1`);
  b.disabled = false;
  b.textContent = "scan";
  box.innerHTML = "";
  if (!r.ok) { addSay(`scan: ${errOf(r)}`, true); return; }
  const found = r.j.detected || [];
  if (!found.length) {
    addSay("no cameras found on this PC (a camera another program holds may not show)");
    return;
  }
  for (const d of found) {
    const btn = document.createElement("button");
    btn.className = "ghost tiny";
    btn.textContent = `${d.token} · ${d.model}`;
    if (d.in_panel) {
      btn.disabled = true;
      btn.textContent += " · in the panel";
    } else if (d.in_use) {
      btn.textContent += " · in use elsewhere";
      btn.title = "another program has it open; close that program first";
    } else {
      btn.title = `add ${d.token}`;
    }
    btn.onclick = () => { addTok.value = d.token; addCamera(); };
    box.appendChild(btn);
  }
}
$("addscan").onclick = scanCameras;

async function addCamera() {
  const token = addTok.value.trim();
  if (!token) { addSay("name a camera, e.g. zelux:32943", true); addTok.focus(); return; }
  const go = $("addgo");
  go.disabled = true;
  addSay(`adding ${token}… (connecting takes a few seconds)`);
  const r = await request(`${CAM_BASE}/cameras/add?token=${encodeURIComponent(token)}`);
  go.disabled = false;
  if (!r.ok) { addSay(errOf(r), true); return; }
  const c = r.j;
  let msg = c.ok ? `added ${c.name}` : `added ${c.name}, but it is not connected: ${c.error}`;
  if (c.saved === false) msg += ` (NOT saved: ${c.save_error})`;
  else if (c.saved === undefined) msg += " (until the panel restarts)";
  addSay(msg, !c.ok || c.saved === false);
  toast(msg);
  addTok.value = "";
  $("addfound").innerHTML = "";
  await refresh();
}
$("addgo").onclick = addCamera;
addTok.addEventListener("keydown", ev => {
  if (ev.key === "Enter") { ev.preventDefault(); addCamera(); }
  else if (ev.key === "Escape") openAdd(false);
});

/** Apply one roster entry to its tile. Returns true if the layout must change. */
function updateTile(t, c) {
  const was = t.info;
  const wasOk = !!(was && was.ok);
  // Liveness, as the shell judges it: a connected camera whose error count is
  // climbing, or that reports an error while "ok", is not delivering frames.
  const prevErr = (was && was.acquisition_errors) || 0;
  const nowErr = c.acquisition_errors || 0;
  if (!c.ok) t.stalled = false;
  else if (nowErr > prevErr) { t.stalled = true; t.stallText = `no frames — ${nowErr} errors`; }
  else if (c.error) { t.stalled = true; t.stallText = c.error; }
  else t.stalled = false;
  t.info = c;

  let relayout = false;
  if (c.ok && c.width && c.height) {
    const a = c.width / c.height;           // as delivered: already rotated
    if (Math.abs(a - t.aspect) > 1e-3) { t.aspect = a; relayout = true; }
  }

  const rec = c.rec_state === "recording", enc = c.rec_state === "encoding";
  t.el.classList.toggle("ok", !!c.ok);
  t.el.classList.toggle("recording", rec);
  t.el.classList.toggle("stalled", t.stalled);
  t.dot.className = "dot" + (!c.ok ? (c.error ? " err" : " off")
                             : t.stalled ? " warn" : rec ? " rec" : "");
  let text;
  if (t.stalled) text = t.stallText;
  else if (!c.ok) text = c.error ? "unavailable" : "disconnected";
  else if (rec) text = "RECORDING";
  else if (enc) text = "encoding…";
  else {
    text = `${(c.acquisition_fps || 0).toFixed(0)} fps`;
    if (c.timelapse_running) text += " · timelapse";
    if (c.model) text = `${c.model} · ${text}`;
  }
  t.stat.textContent = text;
  t.stat.title = c.ok ? text : (c.error || "disconnected");

  t.recBtn.disabled = !c.ok || enc;
  t.recBtn.classList.toggle("on", rec);
  t.recBtn.innerHTML = rec ? "&#9632; stop" : enc ? "encoding" : "&#9679; rec";
  t.recBtn.title = rec ? "stop recording (the file is finalized)"
                 : "start recording (limits are on the camera page)";
  t.recBtn.setAttribute("aria-label", `${t.name}: ${rec ? "stop" : "start"} recording`);

  // The server refuses these too (409); saying so on the button is kinder.
  const busy = rec ? "stop recording before removing this camera"
             : enc ? "finishing its recording…"
             : c.timelapse_running ? "stop the timelapse before removing this camera" : "";
  t.delBtn.disabled = !!busy;
  t.delBtn.title = busy || "remove this camera from the panel";
  if (busy && !t.confirm.hidden) askRemove(t, false);

  t.noimg.hidden = !!c.ok;
  if (!c.ok) {
    t.noimg.querySelector(".big").textContent = c.error ? "unavailable" : "disconnected";
    t.noimg.querySelector(".why").textContent = c.error || "";
    t.noimg.querySelector(".conn").hidden = false;
  }
  if (c.ok !== wasOk) {
    // Up: a fresh stream, and the controls it now has. Down: let the stream go.
    if (t.streaming) { t.img.removeAttribute("src"); t.streaming = false; }
    if (c.ok) loadCaps(t);
    else { t.caps = null; t.ctlSig = ""; t.rows.innerHTML = ""; }
  }
  syncStream(t);
  return relayout;
}

async function toggleRecord(t) {
  const st = t.info && t.info.rec_state;
  t.recBtn.disabled = true;
  let r;
  if (st === "recording") {
    r = await request(`${camUrl(t.name)}/record/stop`);
    if (r.ok) toast(`${t.name}: stopped — encoding ${String(r.j.path || "").split(/[\\/]/).pop()}`);
  } else {
    r = await request(`${camUrl(t.name)}/record/start?max_seconds=0&max_frames=0`);
    if (r.ok) toast(`${t.name}: recording → ${String(r.j.path || "").split(/[\\/]/).pop()}`);
  }
  if (!r.ok) toast(`${t.name}: ${errOf(r)}`);
  refresh();
}

// ------------------------------------------------------- camera controls --
// Built from the camera's own capabilities document, like the camera page: no
// per-control code. Exposure and gain lead, since they are what gets touched
// mid-run.
const CTL_FIRST = ["exposure", "gain"];
const isDb = s => !!(s.display && s.display.db_hi > 0 && s.hi > s.lo);

function toShown(s, v) {
  if (v == null || !isFinite(v)) return null;
  const d = s.display || {};
  if (isDb(s)) return d.db_lo + (v - s.lo) / (s.hi - s.lo) * (d.db_hi - d.db_lo);
  return d.unit_scale ? v * d.unit_scale : v;
}
function fromShown(s, x) {
  const d = s.display || {};
  const v = isDb(s) ? s.lo + (x - d.db_lo) / (d.db_hi - d.db_lo) * (s.hi - s.lo)
          : d.unit_scale ? x / d.unit_scale : x;
  return s.kind === "int" ? Math.round(v) : v;
}
function fmtShown(s, x) {
  if (x == null || !isFinite(x)) return "";
  if (isDb(s)) return x.toFixed(1);
  if (s.kind === "int" && !(s.display && s.display.unit_scale)) return String(Math.round(x));
  const a = Math.abs(x);
  return a >= 1000 ? x.toFixed(0) : a >= 100 ? x.toFixed(1) : x.toFixed(2);
}
function unitOf(s) {
  if (isDb(s)) return "dB";
  return (s.display && s.display.unit_display) || s.units || "";
}

function maybeLoadCaps(t) {
  if (t.info && t.info.ok && Date.now() - t.capsAt > CAPS_MS) loadCaps(t);
}
async function loadCaps(t) {
  t.capsAt = Date.now();
  const r = await getJSON(`${camUrl(t.name)}/capabilities`);
  if (r.ok && r.j && r.j.controls) adoptCaps(t, r.j);
}

function adoptCaps(t, caps) {
  t.caps = caps;
  const names = Object.keys(caps.controls);
  const order = CTL_FIRST.filter(n => names.includes(n))
    .concat(names.filter(n => !CTL_FIRST.includes(n)));
  const sig = order.join(",");
  if (sig !== t.ctlSig) {
    t.ctlSig = sig;
    t.rows.innerHTML = "";
    t.ctl = {};
    for (const name of order) t.ctl[name] = makeCtlRow(t, name);
  }
  for (const name of order) paintCtl(t, name, caps.controls[name], false);
}

function makeCtlRow(t, name) {
  const row = document.createElement("div");
  row.className = "ctlrow";
  row.innerHTML = `<label></label><input type="range" min="0" max="1000">
                   <input type="text" spellcheck="false">`;
  t.rows.appendChild(row);
  const c = { row, label: row.querySelector("label"),
              slider: row.querySelector("input[type=range]"),
              box: row.querySelector("input[type=text]"),
              spec: null, busyUntil: 0, timer: null };
  const busy = () => { c.busyUntil = Date.now() + 1500; };

  c.slider.oninput = () => {
    busy();
    clearTimeout(c.timer);
    c.timer = setTimeout(() =>
      sendCtl(t, name, `value=${c.slider.value / 1000}&normalized=true`), 80);
  };
  c.box.oninput = busy;
  c.box.onkeydown = ev => { if (ev.key === "Enter") { ev.preventDefault(); c.box.blur(); } };
  c.box.onchange = () => {
    const x = Number(c.box.value.trim());
    if (!c.spec || c.box.value.trim() === "" || !isFinite(x)) {
      say(t, `${name}: "${c.box.value}" is not a number`, true);
      paintCtl(t, name, c.spec, true);
      return;
    }
    sendCtl(t, name, `value=${fromShown(c.spec, x)}`);
  };
  return c;
}

/** Paint one control. A row the operator is dragging or typing in is left
 *  alone unless `force` — a poll must never yank a slider out from under them. */
function paintCtl(t, name, spec, force) {
  const c = t.ctl[name];
  if (!c || !spec) return;
  c.spec = spec;
  const label = (spec.display && spec.display.label) || name;
  const unit = unitOf(spec);
  c.label.textContent = unit && !label.includes(unit) ? `${label} (${unit})` : label;
  c.label.title = c.label.textContent;
  c.slider.setAttribute("aria-label", `${t.name} ${c.label.textContent}`);
  c.box.setAttribute("aria-label", `${t.name} ${c.label.textContent} value`);
  if (!force && (Date.now() < c.busyUntil || document.activeElement === c.box
                 || document.activeElement === c.slider)) return;
  c.slider.value = Math.round((spec.normalized || 0) * 1000);
  c.box.value = fmtShown(spec, toShown(spec, spec.value));
  const shown = toShown(spec, spec.value);
  c.box.title = `${shown == null ? "—" : fmtShown(spec, shown)} ${unit}`
              + (spec.units && spec.units !== unit ? ` · native ${spec.value} ${spec.units}` : "");
}

async function sendCtl(t, name, query) {
  const r = await request(`${camUrl(t.name)}/control/${name}?${query}`);
  const c = t.ctl[name];
  if (!r.ok) {
    say(t, `${name}: ${errOf(r)}`, true);
    if (c) paintCtl(t, name, c.spec, true);
    return;
  }
  if (c && c.spec) {
    const spec = Object.assign({}, c.spec, { value: r.j.value, normalized: r.j.normalized });
    paintCtl(t, name, spec, true);
  }
  say(t, r.j.warning || "", !!r.j.warning);
  if (r.j.side_effects && Object.keys(r.j.side_effects).length) loadCaps(t);
}

// Keep open controls true to the camera: another page may have moved them.
setInterval(() => {
  if (suspended || document.hidden) return;
  for (const t of tiles.values()) {
    if ((t.hover || t.el.classList.contains("pinned")) && !t.el.hidden) maybeLoadCaps(t);
  }
}, 1000);

// --------------------------------------------------------------- polling --
async function refresh() {
  const seq = ++refreshSeq;
  let list;
  try {
    const r = await fetch(CAM_LIST);
    if (!r.ok) throw new Error(String(r.status));
    list = await r.json();
  } catch (err) {
    if (seq !== refreshSeq) return;
    // Keep every value as last-known rather than clearing it: "I cannot see the
    // dock" is not evidence that a recording stopped.
    if (++pollFails >= 3 && !stale) {
      stale = true;
      document.body.classList.add("stale");
      layout();
    }
    setStatus(stale ? "no contact — last known state" : "camera dock unreachable", true);
    return;
  }
  if (seq !== refreshSeq) return;
  pollFails = 0;
  if (stale) { stale = false; document.body.classList.remove("stale"); }
  let relayout = false;
  // The first answer turns "looking for cameras" into what is really there,
  // which for an empty roster is a message only layout() writes.
  if (!rosterSeen) { rosterSeen = true; relayout = true; }
  // A successful poll that no longer lists a camera means it left the roster
  // (removed here or on another page), not that it dropped: a dropped camera
  // is still listed, as unavailable.
  const listed = new Set(list.map(c => "cam:" + c.name));
  for (const t of [...tiles.values()]) {
    if (!listed.has(t.id)) { dropTile(t); relayout = true; }
  }
  for (const c of list) {
    let t = tiles.get("cam:" + c.name);
    if (!t) { t = makeTile(c.name); relayout = true; }
    if (updateTile(t, c)) relayout = true;
  }
  if (relayout) { paintHiddenList(); layout(); }
  maybeProbeRosterApi();
  const nOk = list.filter(c => c.ok).length;
  const nRec = list.filter(c => c.rec_state === "recording").length;
  setStatus(`${nOk}/${list.length} cameras` + (nRec ? ` · ${nRec} recording` : ""));
}
setInterval(() => { if (!suspended && !document.hidden) refresh(); }, POLL_MS);

// ---------------------------------------------------- signal generator ----
// One compact card per DG822 channel. Same contract as the generator page
// (rigol.js): a field being edited is never overwritten by a poll, an edit not
// yet applied stays until it is applied or reverted, Enter applies just that
// field, and everything ships disabled until the instrument has answered.
const FREQ_UNITS = { "Hz": 1, "kHz": 1e3, "MHz": 1e6 };
const PW_UNITS = { "ns": 1e-9, "µs": 1e-6, "ms": 1e-3, "s": 1 };
const WAVEFORMS = [
  ["sine", "Sine"], ["square", "Square"], ["pulse", "Pulse"], ["ramp", "Ramp"],
  ["noise", "Noise"], ["dc", "DC"], ["arbitrary", "Arbitrary"],
];
let rigolUp = false;             // the last /state said connected
let rigolWhy = null;             // what the cards currently say about it
let rigolSim = false;            // the panel is driving the simulator

// %.6g, minus trailing zeros (rigol.js sig).
function sig(v, d) {
  if (v == null || !isFinite(v)) return "—";
  if (v === 0) return "0";
  let s = Number(v).toPrecision(d || 6);
  if (s.indexOf("e") < 0 && s.indexOf(".") >= 0) s = s.replace(/0+$/, "").replace(/\.$/, "");
  return s;
}
function fmtFreq(hz) {
  if (hz == null || !isFinite(hz)) return "—";
  const a = Math.abs(hz);
  if (a >= 1e6) return sig(hz / 1e6) + " MHz";
  if (a >= 1e3) return sig(hz / 1e3) + " kHz";
  return sig(hz) + " Hz";
}
function fmtDur(s) {
  s = Math.max(0, Math.round(s));
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
  return (h ? h + "h " : "") + (h || m ? m + "m " : "") + (s % 60) + "s";
}
function bestUnit(seconds, units) {
  const names = Object.keys(units);
  for (const n of names) {
    const v = Math.abs(seconds) / units[n];
    if (v >= 1 && v < 1000) return n;
  }
  let best = names[names.length - 1];
  for (const n of names) if (Math.abs(seconds) / units[n] >= 1) best = n;
  return best;
}
function normWave(f) {
  const s = String(f == null ? "" : f).trim().toUpperCase();
  if (!s) return "";
  if (s.startsWith("SIN")) return "sine";
  if (s.startsWith("SQU")) return "square";
  if (s.startsWith("PULS")) return "pulse";
  if (s.startsWith("RAMP")) return "ramp";
  if (s.startsWith("NOIS")) return "noise";
  if (s.startsWith("DC")) return "dc";
  if (s.startsWith("ARB") || s.startsWith("USER") || s.startsWith("SEQ")) return "arbitrary";
  return s.toLowerCase();
}
function isHighZ(imp) {
  if (imp == null) return true;
  if (typeof imp === "number") return imp >= 1e5;
  return /high|inf/i.test(String(imp));
}
function truthy(v) {
  if (typeof v === "string") return /^(1|on|true|yes|inv|inverted)$/i.test(v.trim());
  return !!v;
}

/* The frequency box takes arithmetic ("1/0.1" = 10), exactly as the generator
   page does — the same four-operator parser, never eval(). parseFloat would
   read "1/0.1" as 1 without complaint, which is how a typo reaches a coil. */
function parseExpr(src) {
  const s = String(src == null ? "" : src);
  let i = 0;
  const skip = () => { while (i < s.length && /\s/.test(s[i])) i++; };
  function primary() {
    skip();
    if (s[i] === "(") {
      i++;
      const v = expr();
      skip();
      if (s[i] !== ")") throw new Error("missing )");
      i++;
      return v;
    }
    if (s[i] === "+") { i++; return primary(); }
    if (s[i] === "-") { i++; return -primary(); }
    const m = /^(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?/.exec(s.slice(i));
    if (!m) throw new Error(s[i] ? "unexpected '" + s[i] + "'" : "expected a number");
    i += m[0].length;
    return parseFloat(m[0]);
  }
  function term() {
    let v = primary();
    for (; ;) {
      skip();
      if (s[i] === "*") { i++; v *= primary(); }
      else if (s[i] === "/") { i++; v /= primary(); }
      else return v;
    }
  }
  function expr() {
    let v = term();
    for (; ;) {
      skip();
      if (s[i] === "+") { i++; v += term(); }
      else if (s[i] === "-") { i++; v -= term(); }
      else return v;
    }
  }
  if (!s.trim()) throw new Error("empty");
  const v = expr();
  skip();
  if (i !== s.length) throw new Error("unexpected '" + s[i] + "'");
  if (!isFinite(v)) throw new Error("not a finite number");
  return v;
}
/** A plain number, strictly: "5V" is refused rather than read as 5. */
function num(el, label) {
  const s = el.value.trim();
  const v = s === "" ? NaN : Number(s);
  if (!isFinite(v)) throw new Error(`${label}: "${el.value}" is not a number`);
  return v;
}

function watch(el) {
  const mark = () => { el.dataset.dirty = "1"; };
  el.addEventListener("input", mark);
  el.addEventListener("change", mark);
}
const clean = el => { delete el.dataset.dirty; };
function fill(el, v) {
  if (el === document.activeElement || el.dataset.dirty) return;
  const s = v == null ? "" : String(v);
  if (el.value !== s) el.value = s;
}

function makeRigolPanel(n) {
  const id = "rigol:" + n;
  const el = document.createElement("section");
  el.className = "panel";
  el.dataset.id = id;
  el.innerHTML = `
    <div class="phead">
      <span class="dot off"></span><b>CH${n}</b>
      <span class="pmeta">Rigol DG822</span>
      <button class="revert ghost tiny" disabled>revert</button>
      <button class="apply tiny" disabled>apply</button>
      <button class="out warn" disabled>output on</button>
      <span class="arr">
        <button class="icon a-prev" title="move earlier">&#9650;</button>
        <button class="icon a-next" title="move later">&#9660;</button>
        <button class="icon a-hide" title="hide this channel">&#10005;</button>
      </span>
    </div>
    <div class="pgrid">
      <label>wave</label>
      <select class="wave" aria-label="CH${n} waveform">${WAVEFORMS.map(([v, l]) => `<option value="${v}">${l}</option>`).join("")}</select>
      <label class="r-time">phase</label>
      <span class="pair r-time"><input type="text" class="phase" aria-label="CH${n} phase, degrees"><span class="u">°</span></span>
      <label class="r-time">freq</label>
      <span class="pair r-time"><input type="text" class="freq" aria-label="CH${n} frequency"
        title="expressions accepted: 1/0.1 = 10">
        <select class="frequnit" aria-label="CH${n} frequency unit">${Object.keys(FREQ_UNITS).map(u => `<option>${u}</option>`).join("")}</select></span>
      <span class="eq r-time"></span>
      <label>amp</label>
      <span class="pair"><input type="text" class="amp" aria-label="CH${n} amplitude, Vpp"><span class="u">Vpp</span></span>
      <label>offset</label>
      <span class="pair"><input type="text" class="off" aria-label="CH${n} offset, volts"><span class="u">V</span></span>
      <label class="r-duty">duty</label>
      <span class="pair r-duty"><input type="text" class="duty" aria-label="CH${n} duty cycle, percent"><span class="u">%</span></span>
      <label class="r-symm">symmetry</label>
      <span class="pair r-symm"><input type="text" class="symm" aria-label="CH${n} symmetry, percent"><span class="u">%</span></span>
      <label class="r-pw">width</label>
      <span class="pair r-pw"><input type="text" class="pw" aria-label="CH${n} pulse width">
        <select class="pwunit" aria-label="CH${n} pulse width unit">${Object.keys(PW_UNITS).map(u => `<option>${u}</option>`).join("")}</select></span>
    </div>
    <div class="pfoot"><span class="pstat"></span></div>
    <div class="pwarn" hidden></div>
    <div class="pnote" hidden></div>`;
  const q = s => el.querySelector(s);
  const p = {
    id, n, el, kind: "rigol", dot: q(".dot"), meta: q(".pmeta"), out: q(".out"),
    wave: q(".wave"), freq: q(".freq"), frequnit: q(".frequnit"), eq: q(".eq"),
    // input.off, not .off: the status dot carries class "off" while the
    // generator is down, and comes first in the card.
    amp: q(".amp"), off: q("input.off"), phase: q(".phase"), duty: q(".duty"),
    symm: q(".symm"), pw: q(".pw"), pwunit: q(".pwunit"),
    applyBtn: q(".apply"), revertBtn: q(".revert"), stat: q(".pstat"),
    warn: q(".pwarn"), note: q(".pnote"), last: null, holdUntil: 0, offAt: null,
  };
  p.fields = [p.wave, p.freq, p.frequnit, p.amp, p.off, p.phase, p.duty, p.symm,
              p.pw, p.pwunit];
  p.fields.forEach(watch);

  p.freqHz = () => parseExpr(p.freq.value) * FREQ_UNITS[p.frequnit.value];
  p.showFreq = () => {
    try {
      p.eq.textContent = "= " + fmtFreq(p.freqHz());
      p.eq.classList.remove("err");
    } catch (e) {
      p.eq.textContent = "— " + e.message;
      p.eq.classList.add("err");
    }
  };
  p.showExtras = () => {
    const w = p.wave.value;
    for (const x of el.querySelectorAll(".r-duty")) x.hidden = w !== "square";
    for (const x of el.querySelectorAll(".r-symm")) x.hidden = w !== "ramp";
    for (const x of el.querySelectorAll(".r-pw")) x.hidden = w !== "pulse";
    for (const x of el.querySelectorAll(".r-time")) x.hidden = w === "noise" || w === "dc";
  };
  p.line = (msg, isErr, hold) => {
    if (!hold && Date.now() < p.holdUntil) return;
    p.stat.textContent = msg || "";
    p.stat.title = msg || "";
    p.stat.classList.toggle("err", !!isErr);
    if (hold) p.holdUntil = Date.now() + 4000;
  };

  p.wave.onchange = p.showExtras;
  for (const el2 of [p.freq, p.frequnit]) {
    el2.addEventListener("input", p.showFreq);
    el2.addEventListener("change", p.showFreq);
  }

  p.applyBtn.onclick = () => rigolApply(p);
  p.out.onclick = () => rigolOutput(p);
  p.revertBtn.onclick = () => {
    p.fields.forEach(clean);
    if (p.last) paintChannel(p, p.last, true);
    p.line("showing the instrument's values", false, true);
  };
  // Enter applies the focused field alone: the operator asked for that one
  // change, and pushing the whole card would carry other edits in flight.
  const enterMap = [
    [p.freq, "frequency", () => p.freqHz(), "frequency"],
    [p.amp, "amplitude", () => num(p.amp, "amplitude"), "amplitude"],
    [p.off, "offset", () => num(p.off, "offset"), "offset"],
    [p.phase, "phase", () => num(p.phase, "phase"), "phase"],
    [p.duty, "duty_cycle", () => num(p.duty, "duty cycle"), "duty cycle"],
    [p.symm, "symmetry", () => num(p.symm, "symmetry"), "symmetry"],
    [p.pw, "pulse_width", () => num(p.pw, "pulse width") * PW_UNITS[p.pwunit.value], "pulse width"],
  ];
  for (const [box, param, read, label] of enterMap) {
    box.addEventListener("keydown", async ev => {
      if (ev.key !== "Enter" || box.disabled) return;
      ev.preventDefault();
      let v;
      try { v = read(); } catch (e) { p.line(e.message, true, true); return; }
      const r = await request(`${RIGOL_API}/ch/${n}/set`, { [param]: v });
      if (!r.ok) { p.line(`${label}: ${errOf(r)}`, true, true); return; }
      // Only the field that was sent is now the instrument's; the others keep
      // whatever the operator has typed but not applied.
      clean(box);
      if (box === p.freq) clean(p.frequnit);
      if (box === p.pw) clean(p.pwunit);
      paintChannel(p, r.j, false);
      p.line(`${label} → ${param === "frequency" ? fmtFreq(v) : sig(v)}`, false, true);
    });
  }

  q(".a-prev").onclick = () => moveId(id, -1, [...panels.keys()]);
  q(".a-next").onclick = () => moveId(id, +1, [...panels.keys()]);
  q(".a-hide").onclick = () => hideId(id);

  p.showExtras();
  panels.set(id, p);
  return p;
}

function placePanels() {
  for (const id of ordered([...panels.keys()])) {
    const p = panels.get(id);
    p.el.hidden = isHidden(id);
    panelsEl.appendChild(p.el);          // re-appending reorders
  }
  syncPolls();
}
const panelsOf = kind => [...panels.values()].filter(p => p.kind === kind);
const shownKind = kind => panelsOf(kind).some(p => !p.el.hidden);

/* One poll loop per kind of card, each running only while a card of its kind
   is shown, the shell is showing this pane and the window is visible. */
function syncPolls() {
  const live = !suspended && !document.hidden;
  if (live && shownKind("rigol")) startRigolPoll(); else stopRigolPoll();
  if (live && shownKind("scope")) startScopePoll(); else stopScopePoll();
  if (live && shownKind("slow")) startSlowPoll(); else stopSlowPoll();
  if (live && shownKind("chopper")) startChopperPoll(); else stopChopperPoll();
  if (live && shownKind("laser")) startLaserPoll(); else stopLaserPoll();
  if (live && shownKind("wlaser")) { startWfgLaserPoll(); startWpPoll(); }
  else { stopWfgLaserPoll(); stopWpPoll(); }
  if (live && shownKind("acq")) startAcqPoll(); else stopAcqPoll();
  if (live && shownKind("tiptilt")) startTiptiltPoll(); else stopTiptiltPoll();
  if (live && shownKind("imgqpd")) startImgQpdPoll(); else stopImgQpdPoll();
}
function stopAllPolls() { stopRigolPoll(); stopScopePoll(); stopSlowPoll(); stopChopperPoll(); stopLaserPoll(); stopWfgLaserPoll(); stopWpPoll(); stopAcqPoll(); stopTiptiltPoll(); stopImgQpdPoll(); }

/** Wrap a loop body as a chained poll (never setInterval: a slow reply must
 *  not stack polls up). start() is a no-op while it runs; stop() ends it. */
function pollLoop(body) {
  let gen = 0, running = false;
  return {
    start() {
      if (running) return;
      running = true;
      const my = ++gen;
      (async function tick() {
        if (my !== gen) return;
        let wait;
        try { wait = await body(() => my !== gen); } catch (e) { wait = 2000; }
        if (my !== gen) return;
        setTimeout(tick, wait);
      })();
    },
    stop() { running = false; gen++; },
    kick() { if (running) { this.stop(); this.start(); } },   // poll now
  };
}

async function rigolApply(p) {
  let body;
  try {
    const w = p.wave.value;
    body = { waveform: w, amplitude: num(p.amp, "amplitude"), offset: num(p.off, "offset") };
    // Noise and DC have no frequency or phase; the instrument discards them, so
    // a stale value in a hidden box is not worth failing the apply over.
    if (w !== "noise" && w !== "dc") {
      body.frequency = p.freqHz();
      body.phase = num(p.phase, "phase");
    }
    if (w === "square") body.duty_cycle = num(p.duty, "duty cycle");
    if (w === "ramp") body.symmetry = num(p.symm, "symmetry");
    if (w === "pulse") body.pulse_width = num(p.pw, "pulse width") * PW_UNITS[p.pwunit.value];
  } catch (e) { p.line(e.message, true, true); return; }
  p.applyBtn.disabled = true;
  p.applyBtn.dataset.busy = "1";
  const r = await request(`${RIGOL_API}/ch/${p.n}/apply`, body);
  delete p.applyBtn.dataset.busy;
  p.applyBtn.disabled = !rigolUp;
  if (!r.ok) { p.line("apply: " + errOf(r), true, true); return; }
  p.fields.forEach(clean);
  paintChannel(p, r.j, true);
  p.line("applied" + (body.frequency ? " · " + fmtFreq(body.frequency) : "")
         + ` · ${sig(body.amplitude, 4)} Vpp`, false, true);
}

async function rigolOutput(p) {
  const on = !(p.last && truthy(p.last.output));
  p.out.disabled = true;
  p.out.dataset.busy = "1";        // a poll landing mid-request must not re-arm it
  const r = await request(`${RIGOL_API}/ch/${p.n}/output`, { on });
  delete p.out.dataset.busy;
  p.out.disabled = !rigolUp;
  if (!r.ok) { p.line("output: " + errOf(r), true, true); return; }
  paintChannel(p, r.j, false);
  p.line(on ? "output on" : "output off", false, true);
}

/** Paint one channel from the instrument. Fields the operator owns are kept
 *  (see fill) unless `force`, which follows an apply of the whole card. */
function paintChannel(p, ch, force) {
  if (!ch) return;
  p.last = ch;
  if (force) p.fields.forEach(clean);
  const w = normWave(ch.function);
  if (w && WAVEFORMS.some(x => x[0] === w) && p.wave !== document.activeElement
      && !p.wave.dataset.dirty && p.wave.value !== w) {
    p.wave.value = w;
  }
  if (typeof ch.frequency === "number" && p.freq !== document.activeElement
      && !p.freq.dataset.dirty && !p.frequnit.dataset.dirty) {
    const a = Math.abs(ch.frequency);
    const u = a >= 1e6 ? "MHz" : a >= 1e3 ? "kHz" : "Hz";
    p.frequnit.value = u;
    p.freq.value = sig(ch.frequency / FREQ_UNITS[u], 6);
  }
  fill(p.amp, ch.amplitude == null ? "" : sig(ch.amplitude, 6));
  fill(p.off, ch.offset == null ? "" : sig(ch.offset, 6));
  fill(p.phase, ch.phase == null ? "" : sig(ch.phase, 6));
  fill(p.duty, ch.duty_cycle == null ? "" : sig(ch.duty_cycle, 6));
  fill(p.symm, ch.symmetry == null ? "" : sig(ch.symmetry, 6));
  if (typeof ch.pulse_width === "number" && p.pw !== document.activeElement
      && !p.pw.dataset.dirty && !p.pwunit.dataset.dirty) {
    const u = bestUnit(ch.pulse_width, PW_UNITS);
    p.pwunit.value = u;
    p.pw.value = sig(ch.pulse_width / PW_UNITS[u], 6);
  }
  p.showExtras();
  p.showFreq();

  const on = truthy(ch.output);
  p.el.classList.toggle("on", on);
  p.out.classList.toggle("on", on);
  p.out.textContent = on ? "output off" : "output on";
  p.dot.className = "dot" + (!rigolUp ? " off" : on ? " rec" : "");
  p.offAt = typeof ch.off_at === "number" ? ch.off_at : null;
  paintMeta(p);

  // What the DG822 cannot honour about the current settings — shown for as long
  // as it is true, never behind a dirty flag (rigol.js does the same).
  const lw = (ch.warnings || []).filter(Boolean);
  p.warn.textContent = lw.join("\n");
  p.warn.hidden = !lw.length;
}

function paintMeta(p) {
  const ch = p.last || {};
  const bits = [isHighZ(ch.impedance) ? "High-Z" : sig(ch.impedance, 6) + " Ω"];
  if (rigolSim) bits.unshift("SIMULATED");
  if (truthy(ch.polarity)) bits.push("inverted");
  if (truthy(ch.sync)) bits.push("sync");
  if (normWave(ch.function) === "arbitrary" && ch.arb_name) bits.push(String(ch.arb_name));
  if (p.offAt != null) {
    const left = p.offAt - Date.now() / 1000;
    bits.push(left > 0 ? "off in " + fmtDur(left) : "switching off…");
  }
  p.meta.textContent = bits.join(" · ");
  p.meta.title = p.meta.textContent;
}

function setRigolEnabled(up, why) {
  // Every poll lands here; touch the controls only when something changed.
  if (up === rigolUp && why === rigolWhy) return;
  rigolUp = up;
  rigolWhy = why;
  for (const p of panelsOf("rigol")) {
    for (const el of p.el.querySelectorAll("input, select, button")) {
      if (el.closest(".arr") || el.dataset.busy) continue;
      el.disabled = !up;
    }
    if (!up) p.dot.className = "dot off";
    p.note.hidden = up;
    if (!up) {
      p.note.innerHTML = "";
      p.note.append(why + " — ");
      const a = document.createElement("a");
      a.href = ROOT + "/rigol/";
      a.textContent = "open the generator page";
      a.onclick = ev => { ev.preventDefault(); openFull("rigol", ROOT + "/rigol/"); };
      p.note.appendChild(a);
    }
  }
}

const rigolPoll = pollLoop(async stale => {
  const r = await getJSON(RIGOL_API + "/state");
  if (stale()) return 0;
  if (!r.ok || !r.j || !r.j.channels) {
    // A 404 here is the panel's stand-in page: generator off or unimportable.
    setRigolEnabled(false, r.status === 404 ? "generator not available in this panel"
                                            : "no reply from the generator");
  } else {
    const s = r.j;
    rigolSim = !!s.sim;
    setRigolEnabled(!!s.connected, s.connected ? "" :
      (s.error ? "not connected: " + s.error : "generator not connected"));
    for (const p of panelsOf("rigol")) paintChannel(p, s.channels[String(p.n)], false);
  }
  return RIGOL_POLL_MS;
});
function startRigolPoll() { rigolPoll.start(); }
function stopRigolPoll() { rigolPoll.stop(); }

// --------------------------------------------------------------- chopper --
// The MC2000B (thorlabs-mc2000b at /chopper): run/stop, the chopping
// frequency, the reference mode, what REF OUT carries to scope input E, and —
// in an external mode — generator CH2 as the reference it follows. Blade,
// harmonics, REF OUT mode and the rest are on the full page. Every write goes
// through /chopper/api, so the chopper's own checks (standby-only settings, the
// blade's range) and CH2's 0-5 V reservation apply here exactly as there.
let chopperUp = false;           // the last /state said connected
let chopperWhy = null;
let chopper = null;              // the card (id "chopper")

function makeChopperPanel() {
  const id = "chopper";
  const el = document.createElement("section");
  el.className = "panel";
  el.dataset.id = id;
  el.innerHTML = `
    <div class="phead">
      <span class="dot off"></span><b>Chopper</b>
      <span class="pmeta">Thorlabs MC2000B</span>
      <span class="ind">—</span>
      <button class="run tiny" disabled>start</button>
      <button class="icon c-open" title="open the chopper page"
              aria-label="open the chopper page">&#8599;</button>
      <span class="arr">
        <button class="icon a-prev" title="move earlier">&#9650;</button>
        <button class="icon a-next" title="move later">&#9660;</button>
        <button class="icon a-hide" title="hide the chopper">&#10005;</button>
      </span>
    </div>
    <div class="pgrid">
      <label>freq</label>
      <span class="pair"><input type="text" class="freq" aria-label="chopper frequency, Hz"
        title="the reference ring's frequency, whole Hz; Enter applies"><span class="u">Hz</span></span>
      <span class="eq rings"></span>
      <label>ref</label>
      <select class="ref" aria-label="chopper reference"></select>
      <span class="eq refout"></span>
      <label class="r-ext">CH2</label>
      <span class="pair r-ext"><input type="text" class="extf" aria-label="generator CH2 reference frequency, Hz"
        title="what CH2 puts on EXT REF IN: a 0-5 V square into High-Z; Enter applies"><span class="u">Hz</span></span>
      <span class="r-ext extrow"><button class="extbtn ghost tiny">CH2 on</button>
        <span class="eq extin"></span></span>
      <label>nudge</label>
      <span class="pair"><input type="text" class="nudges" value="0.2" aria-label="nudge duration, seconds"
        title="how long the motor runs, 0.15-2 s; the blade then coasts, so this sets a distance only roughly"><span class="u">s</span></span>
      <span class="eq"><button class="nudge ghost tiny" disabled
        title="run a STOPPED blade for a moment so it moves off where it sits (e.g. across the beam). The firmware has no position command: nudge, look, nudge again">nudge</button></span>
    </div>
    <div class="pfoot"><span class="pstat"></span></div>
    <div class="pnote" hidden></div>`;
  const q = s => el.querySelector(s);
  const p = {
    id, el, kind: "chopper", label: "Chopper", dot: q(".dot"), meta: q(".pmeta"),
    ind: q(".ind"), run: q(".run"), freq: q(".freq"), rings: q(".rings"), ref: q(".ref"),
    refout: q(".refout"), extf: q(".extf"), extbtn: q(".extbtn"), extin: q(".extin"),
    nudge: q(".nudge"), nudges: q(".nudges"),
    stat: q(".pstat"), note: q(".pnote"), last: null, ext: null, holdUntil: 0,
  };
  [p.freq, p.ref, p.extf].forEach(watch);
  p.line = (msg, isErr, hold) => {
    if (!hold && Date.now() < p.holdUntil) return;
    p.stat.textContent = msg || "";
    p.stat.title = msg || "";
    p.stat.classList.toggle("err", !!isErr);
    if (hold) p.holdUntil = Date.now() + 4000;
  };

  p.run.onclick = async () => {
    const st = p.last;
    if (!st) return;
    p.run.disabled = true;
    p.run.dataset.busy = "1";             // a poll landing mid-request must not re-arm it
    // No wait for lock here: the card shows SPINNING UP, then LOCKED, as it happens.
    const r = await request(`${CHOPPER_API}/${st.running ? "stop" : "start"}`, {});
    delete p.run.dataset.busy;
    p.run.disabled = !chopperUp;
    if (!r.ok) p.line(errOf(r), true, true);
    else { paintChopper(r.j, true); p.line(st.running ? "stopped" : "started", false, true); }
    chopperPoll.kick();
  };
  p.freq.addEventListener("keydown", async ev => {
    if (ev.key !== "Enter" || p.freq.disabled) return;
    ev.preventDefault();
    const v = Number(p.freq.value.trim());
    if (!Number.isInteger(v)) { p.line("frequency: whole Hz only (the MC2000B takes integers)", true, true); return; }
    const r = await request(`${CHOPPER_API}/settings`, { frequency: v });
    if (!r.ok) { p.line(`frequency: ${errOf(r)}`, true, true); return; }
    clean(p.freq);
    paintChopper(r.j, false);
    p.line(`frequency → ${v} Hz`, false, true);
  });
  p.ref.onchange = async () => {
    const name = p.ref.value;
    const r = await request(`${CHOPPER_API}/settings`, { reference: name });
    clean(p.ref);
    if (!r.ok) { p.line(`reference: ${errOf(r)}`, true, true); if (p.last) paintChopper(p.last, true); return; }
    paintChopper(r.j, false);
    p.line(`reference → ${name}`, false, true);
    chopperPoll.kick();
  };
  p.extf.addEventListener("keydown", async ev => {
    if (ev.key !== "Enter" || p.extf.disabled) return;
    ev.preventDefault();
    let v;
    try { v = parseExpr(p.extf.value); } catch (e) { p.line(e.message, true, true); return; }
    const r = await request(`${CHOPPER_API}/reference`, { frequency: v });
    if (!r.ok) { p.line(`CH2: ${errOf(r)}`, true, true); return; }
    clean(p.extf);
    paintExt(r.j, false);
    p.line(`CH2 → ${fmtFreq(v)}`, false, true);
  });
  p.extbtn.onclick = async () => {
    const on = !(p.ext && p.ext.on);
    p.extbtn.disabled = true;
    p.extbtn.dataset.busy = "1";
    const body = { on };
    if (on && p.extf.dataset.dirty) {
      try { body.frequency = parseExpr(p.extf.value); } catch (e) { }
    }
    const r = await request(`${CHOPPER_API}/reference`, body);
    delete p.extbtn.dataset.busy;
    p.extbtn.disabled = !chopperUp;
    if (!r.ok) { p.line(`CH2: ${errOf(r)}`, true, true); return; }
    clean(p.extf);
    paintExt(r.j, true);
    p.line(on ? "CH2 on: 0-5 V square into High-Z" : "CH2 off", false, true);
    chopperPoll.kick();
  };
  // The same nudge as the chopper page (POST /chopper/api/nudge): a short run
  // of a stopped blade, gentlest push. The controller refuses it on a running
  // blade, so the button is off then rather than offering a refusal.
  p.nudge.onclick = async () => {
    const st = p.last;
    if (!st || st.running) return;
    const s = Number(p.nudges.value.trim());
    if (!Number.isFinite(s) || s < 0.15 || s > 2) {
      p.line("nudge: 0.15-2 s (below 0.15 s the firmware would miss the stop)", true, true);
      return;
    }
    p.nudge.disabled = true;
    p.nudge.dataset.busy = "1";
    p.line("nudging…", false, true);
    const r = await request(`${CHOPPER_API}/nudge`, { seconds: s });
    delete p.nudge.dataset.busy;
    if (!r.ok) { p.line(`nudge: ${errOf(r)}`, true, true); }
    else {
      paintChopper(r.j, false);
      const said = (r.j.notes || []).find(n => String(n).startsWith("nudged"));
      p.line(said || `nudged ${s} s — check the beam`, false, true);
    }
    p.nudge.disabled = !chopperUp || !!(p.last && p.last.running);
    chopperPoll.kick();
  };
  q(".c-open").onclick = () => openFull("chopper", ROOT + "/chopper/");
  q(".a-prev").onclick = () => moveId(id, -1, [...panels.keys()]);
  q(".a-next").onclick = () => moveId(id, +1, [...panels.keys()]);
  q(".a-hide").onclick = () => hideId(id);
  for (const x of el.querySelectorAll(".r-ext")) x.hidden = true;
  chopper = p;
  panels.set(id, p);
  return p;
}

function fmtHz(v) {
  return v == null ? "—" : `${sig(Number(v), 4)} Hz`;
}

function paintChopper(st, force) {
  const p = chopper;
  if (!p || !st || !st.connected) return;
  p.last = st;
  const ref = st.reference || {}, out = st.output || {}, blade = st.blade || {};
  // Amber while it spins up: a running blade that has not locked is not yet
  // chopping at the frequency the card shows.
  p.dot.className = "dot" + (st.running ? (st.locked ? "" : " warn") : " off");
  p.ind.textContent = st.running ? (st.locked ? "LOCKED" : "SPINNING UP") : "STANDBY";
  p.ind.style.color = st.running ? (st.locked ? "#7d7" : "#fb3") : "#888";
  p.el.classList.toggle("on", !!st.running);
  p.meta.textContent = [st.simulated ? "SIMULATED" : "", "MC2000B", blade.model]
    .filter(Boolean).join(" · ");
  p.run.textContent = st.running ? "stop" : "start";
  p.run.classList.toggle("warn", !!st.running);
  if (!p.nudge.dataset.busy) p.nudge.disabled = !chopperUp || !!st.running;
  p.nudge.title = st.running
    ? "stop the blade to nudge it: a nudge moves a STOPPED blade"
    : "run the stopped blade for a moment so it moves off where it sits (e.g. across "
      + "the beam). The firmware has no position command: nudge, look, nudge again";
  if (force) { clean(p.freq); clean(p.ref); }
  fill(p.freq, st.frequency);
  const [lo, hi] = st.freq_range || [];
  p.freq.title = ref.external
    ? `set in an internal mode; in ${ref.name} the blade follows EXT REF IN (x N/D)`
    : `the ${ref.ring || "blade"}'s frequency, ${lo}-${hi} Hz, whole Hz; Enter applies`;
  p.freq.disabled = !chopperUp || !!ref.external;
  const rings = st.chop_hz || {};
  p.rings.textContent = Object.keys(rings).length > 1
    ? Object.entries(rings).map(([k, v]) => `${k} ${sig(v, 4)}`).join(" · ") + " Hz"
    : "";
  // The choices are the blade's; rebuild only when they change.
  const sigc = (ref.choices || []).join(",");
  if (p.ref.dataset.choices !== sigc) {
    p.ref.innerHTML = (ref.choices || []).map(c => `<option>${c}</option>`).join("");
    p.ref.dataset.choices = sigc;
  }
  fill(p.ref, ref.name);
  // The MC2000B changes its reference only in standby (user guide 5.2).
  p.ref.disabled = !chopperUp || !!st.running;
  p.ref.title = st.running ? "stop the blade to change the reference: the MC2000B "
                             + "changes it only in standby" : "the reference the blade locks to";
  p.refout.textContent = `REF OUT ${st.running ? fmtHz(st.refout_hz) : "—"} `
                         + `(${out.name || "?"}) → scope E`;
  // The side column is narrow: every readout carries its full text as a tooltip.
  p.refout.title = p.refout.textContent;
  p.rings.title = p.rings.textContent;
  for (const x of p.el.querySelectorAll(".r-ext")) x.hidden = !ref.external;
  if (ref.external) {
    const [elo, ehi] = st.freq_range || [];
    p.extin.textContent = `EXT IN ${fmtHz(st.ext_input_hz)}`;
    p.extin.title = `${p.extin.textContent}: what the chopper measures on EXT REF IN`;
    p.extf.title = `what CH2 puts on EXT REF IN; the blade follows ${elo}-${ehi} Hz here. Enter applies`;
  }
  p.line(st.summary || "");
}

function paintExt(ref, force) {
  const p = chopper;
  if (!p || !ref) return;
  p.ext = ref;
  if (force) clean(p.extf);
  if (ref.frequency != null) fill(p.extf, sig(ref.frequency, 6));
  p.extbtn.textContent = ref.on ? "CH2 off" : "CH2 on";
  p.extbtn.classList.toggle("on", !!ref.on);
  p.extbtn.title = ref.note || (ref.on ? "switch generator CH2 off" :
                   "switch generator CH2 on as a 0-5 V square into High-Z");
}

function setChopperEnabled(up, why) {
  if (up === chopperUp && why === chopperWhy) return;
  chopperUp = up;
  chopperWhy = why;
  const p = chopper;
  if (!p) return;
  for (const el of p.el.querySelectorAll("input, select, button")) {
    if (el.closest(".arr") || el.classList.contains("c-open") || el.dataset.busy) continue;
    el.disabled = !up;
  }
  if (!up) {
    p.dot.className = "dot off";
    p.ind.textContent = "—";
    p.ind.style.color = "#888";
    p.el.classList.remove("on");
  }
  p.note.hidden = up;
  if (!up) {
    p.note.innerHTML = "";
    p.note.append(why + " — ");
    const a = document.createElement("a");
    a.href = ROOT + "/chopper/";
    a.textContent = "open the chopper page";
    a.onclick = ev => { ev.preventDefault(); openFull("chopper", ROOT + "/chopper/"); };
    p.note.appendChild(a);
  }
}

const chopperPoll = pollLoop(async stale => {
  const r = await getJSON(CHOPPER_API + "/state");
  if (stale()) return 0;
  if (!r.ok || !r.j || r.j.connected === undefined) {
    // 404: a panel started before /chopper existed, or its "off" stand-in.
    setChopperEnabled(false, r.status === 404 ? "chopper not in this panel (restart it to mount /chopper)"
                                              : r.status === 503 ? "chopper not available in this panel"
                                              : "no reply from the chopper");
    return CHOPPER_POLL_MS;
  }
  const st = r.j;
  setChopperEnabled(!!st.connected, st.connected ? "" :
    (st.error ? "not connected: " + st.error : "chopper not connected"));
  paintChopper(st, false);
  if (st.connected && st.reference && st.reference.external) {
    const e = await getJSON(CHOPPER_API + "/reference");
    if (stale()) return 0;
    if (e.ok) paintExt(e.j, false);
  }
  return CHOPPER_POLL_MS;
});
function startChopperPoll() { chopperPoll.start(); }
function stopChopperPoll() { chopperPoll.stop(); }

// --------------------------------------------------------------- tip-tilt --
// The KC1-PZ tip-tilt on the MDT693A (xsphere_daq/tiptilt.py): the pickoff QPD
// (K-Cube 69254645) as a picture of where the IR points and how much there is,
// what each axis is doing, one stop, and the jog arrows (ttjog.js, the same
// as on the Tip-tilt tab) to steer it from here. Sines are on the tab.
const TIPTILT_API = ROOT + "/tiptilt/api";
const TT_QPD_MS = 400;            // the K-Cube polls at 5 Hz
const TT_STATE_MS = 2000;
const tt = { card: null, trace: [], lastT: 0, st: null, stateAt: 0 };

function makeTiptiltPanel() {
  const id = "tiptilt";
  const el = document.createElement("section");
  el.className = "panel";
  el.dataset.id = id;
  el.innerHTML = `
    <div class="phead">
      <span class="dot off"></span><b>Tip-tilt</b>
      <span class="pmeta">QPD 69254645</span>
      <span class="ind">—</span>
      <button class="stop warn tiny" disabled title="switch X, Y and Z modulation off: each piezo stays at its DC level">stop</button>
      <button class="icon t-open" title="open the tip-tilt page"
              aria-label="open the tip-tilt page">&#8599;</button>
      <span class="arr">
        <button class="icon a-prev" title="move earlier">&#9650;</button>
        <button class="icon a-next" title="move later">&#9660;</button>
        <button class="icon a-hide" title="hide the tip-tilt">&#10005;</button>
      </span>
    </div>
    <canvas class="tt-qpd" aria-label="QPD pointing and sum"></canvas>
    <div class="tt-axes"></div>
    <div class="tt-jog"></div>
    <div class="pfoot"><span class="pstat"></span>
      <button class="qcon ghost tiny" hidden>connect QPD</button></div>`;
  const q = s => el.querySelector(s);
  const p = { id, el, kind: "tiptilt", label: "Tip-tilt", dot: q(".dot"), meta: q(".pmeta"),
              ind: q(".ind"), stopBtn: q(".stop"), canvas: q(".tt-qpd"), axes: q(".tt-axes"),
              stat: q(".pstat"), qcon: q(".qcon") };
  p.stopBtn.onclick = async () => {
    const r = await request(`${TIPTILT_API}/stop`, {});
    p.stat.textContent = r.ok ? "modulation off on X, Y and Z" : errOf(r);
    p.stat.classList.toggle("err", !r.ok);
    if (r.ok) paintTiptilt(r.j);
  };
  p.qcon.onclick = async () => {
    const r = await request(`${TIPTILT_API}/qpd/connect`, {});
    p.stat.textContent = r.ok ? "QPD connected" : errOf(r);
    p.stat.classList.toggle("err", !r.ok);
  };
  p.jog = window.makeTtJog
    ? window.makeTtJog(q(".tt-jog"), { api: TIPTILT_API, onState: s => paintTiptilt(s) })
    : null;
  q(".t-open").onclick = () => openFull("tiptilt", ROOT + "/tiptilt/");
  q(".a-prev").onclick = () => moveId(id, -1, [...panels.keys()]);
  q(".a-next").onclick = () => moveId(id, +1, [...panels.keys()]);
  q(".a-hide").onclick = () => hideId(id);
  tt.card = p;
  panels.set(id, p);
  return p;
}

function paintTiptilt(s) {
  const p = tt.card;
  if (!p || !s || !s.axes) return;
  tt.st = s;
  const parts = [];
  let any = false;
  for (const a of ["x", "y", "z"]) {
    const ax = s.axes[a], d = ax.drive || {};
    let t = `${a.toUpperCase()} ${ax.bias == null ? "—" : sig(ax.bias, 3)} V`;
    if (d.mode === "sine") { t += ` ~${sig(d.amplitude, 2)} Vpp ${sig(d.frequency, 4)} Hz`; any = true; }
    else if (d.mode === "dc") { t += ` ${d.offset >= 0 ? "+" : ""}${sig(d.offset, 2)}`; any = true; }
    else if (d.mode !== "off") { t += ` ${d.mode}`; any = true; }
    parts.push(t);
  }
  p.axes.textContent = parts.join(" · ");
  p.axes.title = "each axis: its MDT693A DC level, then what the generator adds (piezo volts)";
  const m = s.mdt || {};
  p.ind.textContent = !m.connected ? "MDT693A OFF" : any ? "MODULATING" : "DC";
  p.ind.style.color = !m.connected ? "#c77" : any ? "#6cf" : "#888";
  p.dot.className = "dot" + (m.connected ? (any ? "" : " off") : " warn");
  p.stopBtn.disabled = false;
  if (p.jog) p.jog.paint(s);
}

const tiptiltPoll = pollLoop(async stale => {
  const p = tt.card;
  const r = await getJSON(`${TIPTILT_API}/qpd?since=${tt.lastT}`);
  if (stale()) return 0;
  if (!r.ok) {
    p.stat.textContent = r.status === 404 ? "tip-tilt not in this panel (restart it to mount /tiptilt)"
                       : r.status === 503 ? "tip-tilt not available in this panel" : errOf(r);
    p.stat.classList.add("err");
    p.stopBtn.disabled = true;
    return 3000;
  }
  const qd = r.j;
  p.meta.textContent = `QPD ${qd.serial}` + (qd.connected ? "" : " · not connected");
  p.qcon.hidden = !!qd.connected;
  if (qd.trace && qd.trace.length) {
    const lastT = qd.trace[qd.trace.length - 1][0];
    tt.trace = tt.trace.concat(qd.trace).filter(x => x[0] > lastT - 60);
    tt.lastT = lastT;
  }
  window.drawQpd && window.drawQpd(p.canvas, tt.trace,
                                   { trailS: 15, color: window.QPD_COLORS.ir, tag: "IR" });
  if (!qd.connected) { p.stat.textContent = qd.error || "QPD not connected"; p.stat.classList.add("err"); }
  else if (p.stat.classList.contains("err")) { p.stat.textContent = ""; p.stat.classList.remove("err"); }
  if (Date.now() - tt.stateAt > TT_STATE_MS) {
    tt.stateAt = Date.now();
    const s = await getJSON(`${TIPTILT_API}/state`);
    if (stale()) return 0;
    if (s.ok) paintTiptilt(s.j);
  }
  return TT_QPD_MS;
});
function startTiptiltPoll() { tiptiltPoll.start(); }
function stopTiptiltPoll() { tiptiltPoll.stop(); }

// ------------------------------------------------------------ imaging QPD --
// The imaging (green readout) beam's quadrant diode, K-Cube 69254669 (the one
// whose outputs go to scope F/G/H), drawn like the IR pickoff on the tip-tilt
// card but green. Read-only: the K-Cube page (/kcube) has its loop and outputs.
const KCUBE_API = ROOT + "/kcube/api";
const IMG_QPD_SERIAL = "69254669";
const IMG_QPD_MS = 400;            // the K-Cube polls at 5 Hz
const iq = { card: null, trace: [], lastT: 0, cubeId: "kpa-" + IMG_QPD_SERIAL };

function makeImgQpdPanel() {
  const id = "imgqpd";
  const el = document.createElement("section");
  el.className = "panel";
  el.dataset.id = id;
  el.innerHTML = `
    <div class="phead">
      <span class="dot off"></span><b>Imaging QPD</b>
      <span class="pmeta">K-Cube ${IMG_QPD_SERIAL}</span>
      <span class="ind">—</span>
      <button class="icon t-open" title="open the K-Cube page (loop, outputs)"
              aria-label="open the K-Cube page">&#8599;</button>
      <span class="arr">
        <button class="icon a-prev" title="move earlier">&#9650;</button>
        <button class="icon a-next" title="move later">&#9660;</button>
        <button class="icon a-hide" title="hide the imaging QPD">&#10005;</button>
      </span>
    </div>
    <canvas class="tt-qpd" aria-label="imaging QPD position and sum"
            title="the green imaging beam on its quadrant diode (scope F = sum, G ~ x, H ~ y)"></canvas>
    <div class="pfoot"><span class="pstat"></span>
      <button class="qcon ghost tiny" hidden>connect QPD</button></div>`;
  const q = s => el.querySelector(s);
  const p = { id, el, kind: "imgqpd", label: "Imaging QPD", dot: q(".dot"), meta: q(".pmeta"),
              ind: q(".ind"), canvas: q(".tt-qpd"), stat: q(".pstat"), qcon: q(".qcon") };
  p.qcon.onclick = async () => {
    const r = await request(`${KCUBE_API}/cubes/${iq.cubeId}/connect`, {});
    p.stat.textContent = r.ok ? "QPD connected" : errOf(r);
    p.stat.classList.toggle("err", !r.ok);
  };
  q(".t-open").onclick = () => openFull("kcube", ROOT + "/kcube/");
  q(".a-prev").onclick = () => moveId(id, -1, [...panels.keys()]);
  q(".a-next").onclick = () => moveId(id, +1, [...panels.keys()]);
  q(".a-hide").onclick = () => hideId(id);
  iq.card = p;
  panels.set(id, p);
  // A saved arrangement from before this card: put it right under the tip-tilt.
  if (pref.order.length && !pref.order.includes(id)) {
    const i = pref.order.indexOf("tiptilt");
    if (i >= 0) pref.order.splice(i + 1, 0, id); else pref.order.push(id);
  }
  return p;
}

const imgQpdPoll = pollLoop(async stale => {
  const p = iq.card;
  const r = await getJSON(`${KCUBE_API}/state?since=${iq.lastT}`);
  if (stale()) return 0;
  if (!r.ok) {
    p.stat.textContent = r.status === 404 || r.status === 503 ? "no K-Cubes in this panel" : errOf(r);
    p.stat.classList.add("err");
    p.dot.className = "dot warn";
    return 3000;
  }
  // Simulated cubes have their own serials: the tip-tilt takes the first, so
  // this card takes the last (as panel.py does for the tip-tilt in sim).
  const cubes = r.j.cubes || [];
  const c = cubes.find(x => String(x.serial) === IMG_QPD_SERIAL)
            || (r.j.simulated && cubes.length > 1 ? cubes[cubes.length - 1] : null);
  if (!c) {
    p.stat.textContent = `K-Cube ${IMG_QPD_SERIAL} is not on the panel's list`;
    p.stat.classList.add("err");
    p.dot.className = "dot warn";
    p.qcon.hidden = true;
    return 3000;
  }
  iq.cubeId = c.id || iq.cubeId;
  p.meta.textContent = `K-Cube ${c.serial}` + (c.label && c.label !== c.id ? ` (${c.label})` : "")
                       + (c.connected ? "" : " · not connected");
  p.qcon.hidden = !!c.connected;
  if (c.trace && c.trace.length) {
    const lastT = c.trace[c.trace.length - 1][0];
    iq.trace = iq.trace.concat(c.trace).filter(x => x[0] > lastT - 60);
    iq.lastT = lastT;
  }
  const d = window.drawQpd
    ? window.drawQpd(p.canvas, iq.trace, { trailS: 15, color: window.QPD_COLORS.imaging, tag: "imaging" })
    : null;
  const mode = c.mode_label || c.mode || "";
  p.ind.textContent = !c.connected ? "OFF" : mode || "—";
  p.ind.style.color = !c.connected ? "#c77" : /closed/i.test(mode) ? "#fb3" : "#888";
  p.ind.title = /closed/i.test(mode) ? "the K-Cube's loop is steering on this diode" : "";
  p.dot.className = "dot" + (!c.connected ? " warn" : d && d.beam ? "" : " off");
  if (!c.connected) { p.stat.textContent = c.error || "QPD not connected"; p.stat.classList.add("err"); }
  else if (p.stat.classList.contains("err")) { p.stat.textContent = ""; p.stat.classList.remove("err"); }
  return IMG_QPD_MS;
});
function startImgQpdPoll() { imgQpdPoll.start(); }
function stopImgQpdPoll() { imgQpdPoll.stop(); }

// -------------------------------------------------------------------- DAQ --
// The PicoScope as the experiment's DAQ: runs of N acquisitions of 2^bits
// samples, written as usphere-format HDF5 files (the scope's DAQ mode — the
// same calls its own page makes). Set the rate, the record length, how many
// acquisitions and the root name, optionally a trigger, and start; the card
// shows the plan (real rate, length, size, time) before, and progress and the
// last acquisition's amplitude spectrum, with the run's average, during.
// The bench-scope view, streaming and the file viewer stay on the scope page.
const SCOPE_CH = ["A", "B", "C", "D", "E", "F", "G", "H"];
const SCOPE_COLORS = ["#55ccff", "#ffdd66", "#ff8866", "#88ff88",
                      "#cc99ff", "#66cccc", "#ffaa88", "#aaaaff"];   // scope.js COLORS
const SCOPE_RANGES = ["R_10MV", "R_20MV", "R_50MV", "R_100MV", "R_200MV", "R_500MV",
                      "R_1V", "R_2V", "R_5V", "R_10V", "R_20V", "R_50V"];
const SCOPE_RANGE_LABEL = { R_10MV: "±10 mV", R_20MV: "±20 mV", R_50MV: "±50 mV",
  R_100MV: "±100 mV", R_200MV: "±200 mV", R_500MV: "±500 mV", R_1V: "±1 V",
  R_2V: "±2 V", R_5V: "±5 V", R_10V: "±10 V", R_20V: "±20 V", R_50V: "±50 V" };
const DAQ_KEY = "xsphere.dash.daq";           // the operator's last settings, per browser
const DAQ_DEFAULTS = { rate: "10000", bits: "20", files: "1", name: "run",
                       trigger: "off", source: "A", direction: "RISING", level: "0" };
const DAQ_RUN_MS = 1000, DAQ_IDLE_MS = 3000;
let scope = null;                             // the card (id "scope", as before)

function fmtVolt(v) {
  if (v == null || !isFinite(v)) return "—";
  return Math.abs(v) >= 1 ? sig(v, 3) + " V" : sig(v * 1e3, 3) + " mV";
}
function fmtBytes(b) {
  if (b == null || !isFinite(b)) return "—";
  if (b >= 1e9) return sig(b / 1e9, 3) + " GB";
  if (b >= 1e6) return sig(b / 1e6, 3) + " MB";
  return sig(b / 1e3, 3) + " kB";
}
function fmtRateHz(hz) {
  if (hz == null || !isFinite(hz)) return "—";
  if (hz >= 1e6) return sig(hz / 1e6, 4) + " MS/s";
  if (hz >= 1e3) return sig(hz / 1e3, 4) + " kS/s";
  return sig(hz, 4) + " S/s";
}
async function scopeCall(path, body) {
  const r = body === undefined ? await getJSON(SCOPE_API + path)
                               : await request(SCOPE_API + path, body);
  if (!r.ok && r.j && r.j.error && !r.j.detail) r.j.detail = r.j.error;
  return r;
}

function makeScopePanel() {
  const id = "scope";
  const el = document.createElement("section");
  el.className = "panel scope wide";   // a spectrum wants the width more than a form
  el.dataset.id = id;
  el.innerHTML = `
    <div class="phead">
      <span class="dot off"></span><b>PicoScope DAQ</b>
      <span class="pmeta"></span>
      <span class="ind">—</span>
      <button class="d-start tiny" title="start the run" disabled>start</button>
      <button class="d-stop warn tiny" title="stop after the acquisition in progress" disabled>stop</button>
      <button class="icon s-open" title="open the scope page"
              aria-label="open the scope page">&#8599;</button>
      <span class="arr">
        <button class="icon a-prev" title="move earlier" aria-label="move the DAQ earlier">&#9650;</button>
        <button class="icon a-next" title="move later" aria-label="move the DAQ later">&#9660;</button>
        <button class="icon a-hide" title="hide the DAQ" aria-label="hide the DAQ">&#10005;</button>
      </span>
    </div>
    <canvas class="scv" role="img" aria-label="amplitude spectrum of the last acquisition"></canvas>
    <div class="dgrid">
      <label>rate</label>
      <span class="pair"><input type="text" class="d-rate" aria-label="sample rate, hertz"
        title="samples per second per channel; the scope uses the nearest it can give">
        <span class="u">Hz</span></span>
      <label>length</label>
      <span class="pair"><span class="u">2^</span><input type="text" class="d-bits"
        aria-label="samples per acquisition, as a power of two" title="2^N samples per acquisition">
        <span class="u d-len"></span></span>
      <label>acquisitions</label>
      <span class="pair"><input type="text" class="d-files" aria-label="number of acquisitions"
        placeholder="0 = ∞" title="how many acquisitions; 0 runs until stopped"></span>
      <label>name</label>
      <input type="text" class="d-name" spellcheck="false" aria-label="root file name"
             title="files are <name>_0.h5, <name>_1.h5, … in a new folder per run">
      <label>trigger</label>
      <span class="pair span3">
        <select class="d-trig" aria-label="trigger">
          <option value="off" title="back to back, as the NI DAQ does">off</option>
          <option value="auto" title="wait for a trigger, record anyway after a second">auto</option>
          <option value="normal" title="wait for a trigger however long it takes">normal</option></select>
        <select class="d-src" aria-label="trigger source"></select>
        <select class="d-edge" aria-label="trigger edge">
          <option value="RISING">&#8593;</option><option value="FALLING">&#8595;</option>
          <option value="RISING_OR_FALLING">&#8597;</option></select>
        <input type="text" class="d-level" aria-label="trigger level, volts"><span class="u">V</span>
      </span>
    </div>
    <div class="dchans" role="group" aria-label="inputs to record"></div>
    <div class="hint d-plan"></div>
    <div class="pfoot"><span class="pstat"></span></div>
    <div class="pnote" hidden></div>`;
  const q = s => el.querySelector(s);
  scope = {
    id, el, kind: "scope", label: "PicoScope DAQ", dot: q(".dot"), meta: q(".pmeta"),
    ind: q(".ind"), start: q(".d-start"), stopBtn: q(".d-stop"), canvas: q(".scv"),
    rate: q(".d-rate"), bits: q(".d-bits"), len: q(".d-len"), files: q(".d-files"),
    name: q(".d-name"), trig: q(".d-trig"), src: q(".d-src"), edge: q(".d-edge"),
    level: q(".d-level"), chips: q(".dchans"), plan: q(".d-plan"),
    stat: q(".pstat"), note: q(".pnote"),
    up: false, busy: "", running: false, stopping: false, state: null, ch: {},
    chSig: "", prev: null, prevId: -1, epoch: null, statusAt: 0, holdUntil: 0, planSeq: 0,
  };
  scope.inputs = [scope.rate, scope.bits, scope.files, scope.name, scope.trig,
                  scope.src, scope.edge, scope.level];
  scope.line = (msg, isErr, hold) => {
    if (!hold && Date.now() < scope.holdUntil) return;
    scope.stat.textContent = msg || "";
    scope.stat.title = msg || "";
    scope.stat.classList.toggle("err", !!isErr);
    if (hold) scope.holdUntil = Date.now() + 5000;
  };

  // The last settings come back with the page; a running run's own settings
  // replace them on screen while it runs (daqShowRun).
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(DAQ_KEY) || "{}") || {}; } catch (e) { }
  const set = Object.assign({}, DAQ_DEFAULTS, saved);
  scope.rate.value = set.rate; scope.bits.value = set.bits; scope.files.value = set.files;
  scope.name.value = set.name; scope.trig.value = set.trigger;
  scope.edge.value = set.direction; scope.level.value = set.level;
  scope.savedSource = set.source;
  for (const inp of scope.inputs) {
    inp.addEventListener("input", daqEdited);
    inp.addEventListener("change", daqEdited);
  }

  scope.start.onclick = daqStart;
  scope.stopBtn.onclick = async () => {
    scope.stopBtn.disabled = true;
    const r = await scopeCall("/daq-stop", {});
    if (!r.ok) scope.line(`stop: ${errOf(r)}`, true, true);
    else { scope.stopping = true; scope.line("stopping after the acquisition in progress…", false, true); }
    scopePoll.kick();
  };
  q(".s-open").onclick = () => openFull("scope", ROOT + "/scope/");
  q(".a-prev").onclick = () => moveId(id, -1, [...panels.keys()]);
  q(".a-next").onclick = () => moveId(id, +1, [...panels.keys()]);
  q(".a-hide").onclick = () => hideId(id);
  new ResizeObserver(() => drawDaq()).observe(scope.canvas);
  panels.set(id, scope);
  daqLength();
  scopeEnable();
  return scope;
}

/** The settings as the API wants them, or an Error saying which is wrong. */
function daqSettings() {
  const rate = Number(scope.rate.value.trim());
  if (!(rate > 0)) throw new Error("rate: a positive number of Hz");
  const bits = Number(scope.bits.value.trim());
  if (!Number.isInteger(bits) || bits < 2 || bits > 25) throw new Error("length: 2^N with N from 2 to 25");
  const files = Number(scope.files.value.trim());
  if (!Number.isInteger(files) || files < 0) throw new Error("acquisitions: a whole number, 0 = until stopped");
  const name = scope.name.value.trim();
  if (!/^[A-Za-z0-9_.-]{1,64}$/.test(name)) throw new Error("name: letters, digits, _ . - only");
  const out = { rate, bits, files, name, trigger: scope.trig.value };
  if (out.trigger !== "off") {
    const level = Number(scope.level.value.trim());
    if (!isFinite(level) || scope.level.value.trim() === "") throw new Error("trigger level: a number of volts");
    Object.assign(out, { source: scope.src.value, direction: scope.edge.value, level });
  }
  return out;
}

function daqLength() {
  const bits = Number(scope.bits.value), rate = Number(scope.rate.value);
  if (Number.isInteger(bits) && bits >= 2 && bits <= 25) {
    const n = 2 ** bits;
    scope.len.textContent = `= ${n.toLocaleString("en-US")}`
      + (rate > 0 ? ` · ${fmtSec(n / rate)}` : "");
  } else scope.len.textContent = "";
}
function fmtSec(s) {
  if (s >= 3600) return fmtDur(s);
  if (s >= 60) return fmtDur(s);
  if (s >= 1) return sig(s, 3) + " s";
  return sig(s * 1e3, 3) + " ms";
}

function daqEdited() {
  daqLength();
  try {
    localStorage.setItem(DAQ_KEY, JSON.stringify({
      rate: scope.rate.value, bits: scope.bits.value, files: scope.files.value,
      name: scope.name.value, trigger: scope.trig.value, source: scope.src.value,
      direction: scope.edge.value, level: scope.level.value }));
  } catch (e) { }
  scope.src.disabled = scope.edge.disabled = scope.level.disabled =
    !scope.up || scope.running || scope.trig.value === "off";
  clearTimeout(scope.planTimer);
  scope.planTimer = setTimeout(daqPlan, 300);
}

/** Cost the run before it starts: the rate the scope will really use, the
 *  record's length, file sizes, total time, against the free disk. */
async function daqPlan() {
  if (!scope.up || scope.running) return;
  let s;
  try { s = daqSettings(); }
  catch (e) { scope.plan.textContent = e.message; scope.plan.classList.add("err"); return; }
  const seq = ++scope.planSeq;
  const qs = new URLSearchParams(Object.entries(s).map(([k, v]) => [k, String(v)]));
  const r = await scopeCall("/daq-plan?" + qs.toString());
  if (seq !== scope.planSeq) return;
  scope.plan.classList.toggle("err", !r.ok);
  if (!r.ok) { scope.plan.textContent = `plan: ${errOf(r)}`; return; }
  const pr = r.j.projection || {}, pl = pr.plan || {};
  const bits = [`${fmtRateHz(pl.actual_rate_hz)} on ${(pl.channels || []).join("") || "—"}`,
                `${fmtSec(pl.duration_s)} each`,
                `${fmtBytes(pr.bytes_per_file)} per file`];
  if (s.files > 1) bits.push(`${s.files} → ${fmtSec(pr.total_seconds)}, ${fmtBytes(pr.total_bytes)}`);
  if (s.files === 0) bits.push("until stopped");
  if (pr.free_bytes != null) bits.push(`${fmtBytes(pr.free_bytes)} free`);
  const warn = [...new Set([...(pr.warnings || []), pl.rails_note].filter(Boolean))];
  scope.plan.textContent = (warn.length ? "⚠ " : "") + bits.join(" · ")
    + (warn.length ? " — " + warn.join("; ") : "");
  scope.plan.title = scope.plan.textContent;
  scope.plan.classList.toggle("err", warn.length > 0);
}

async function daqStart() {
  let s;
  try { s = daqSettings(); } catch (e) { scope.line(e.message, true, true); return; }
  scope.start.disabled = true;
  scope.start.dataset.busy = "1";
  const r = await scopeCall("/daq-start", Object.assign({ preview: true }, s));
  delete scope.start.dataset.busy;
  if (!r.ok) scope.line(`start: ${errOf(r)}`, true, true);
  else { scope.stopping = false; scope.line("run started", false, true); }
  scope.statusAt = 0;
  scopePoll.kick();
}

/** Send one input's whole configuration: channel-set resets anything omitted
 *  (range to ±5 V, coupling to DC), so every field rides along. */
async function scopeChannel(ch, change) {
  const c = Object.assign({}, scope.ch[ch] || {}, change);
  const r = await scopeCall("/channel-set", {
    channel: ch, enabled: !!c.enabled, range: c.range || "R_5V",
    coupling: c.coupling || "DC", offset: c.analogue_offset || 0 });
  if (!r.ok) scope.line(`${ch}: ${errOf(r)}`, true, true);
  scope.statusAt = 0;
  scopePoll.kick();
  daqEdited();                         // the plan depends on the inputs switched on
}

/* The eight inputs side by side: each cell is the input's on/off (its letter),
   its range, and the last acquisition's rms. A switched-off input keeps its
   range box, so a range can be chosen before the input is switched on. */
function buildScopeChannels() {
  const sigNow = SCOPE_CH.map(ch => {
    const c = scope.ch[ch] || {};
    return `${ch}${c.enabled ? 1 : 0}${c.range}`;
  }).join(",");
  if (sigNow === scope.chSig) return;
  scope.chSig = sigNow;
  scope.chips.innerHTML = "";
  SCOPE_CH.forEach((ch, i) => {
    const c = scope.ch[ch] || {};
    const cell = document.createElement("div");
    cell.className = "dch" + (c.enabled ? " on" : "");
    cell.dataset.ch = ch;
    cell.style.setProperty("--cc", SCOPE_COLORS[i]);
    cell.innerHTML = `<button class="chip" aria-pressed="${c.enabled ? "true" : "false"}"
        title="${c.enabled ? "don't record" : "record"} input ${ch}">${ch}</button>
      <select aria-label="input ${ch} range">${SCOPE_RANGES.map(r =>
        `<option value="${r}">${SCOPE_RANGE_LABEL[r]}</option>`).join("")}</select>
      <span class="mv"></span>`;
    cell.querySelector(".chip").onclick = () => scopeChannel(ch, { enabled: !c.enabled });
    const sel = cell.querySelector("select");
    sel.value = c.range || "R_5V";
    sel.onchange = () => scopeChannel(ch, { range: sel.value });
    scope.chips.appendChild(cell);
  });
  const on = SCOPE_CH.filter(ch => scope.ch[ch] && scope.ch[ch].enabled);
  const cur = scope.src.value || scope.savedSource;
  scope.src.innerHTML = on.map(ch => `<option>${ch}</option>`).join("");
  if (cur && on.includes(cur)) scope.src.value = cur;
  paintDaqMeas();
  scopeEnable();
}

function scopeEnable() {
  const ok = scope.up && !scope.busy;
  setDisabled(scope.start, !ok || scope.running);
  scope.stopBtn.disabled = !scope.up || !scope.running || scope.stopping;
  for (const el of [...scope.inputs, ...scope.el.querySelectorAll(".dchans button, .dchans select")]) {
    el.disabled = !ok || scope.running;
  }
  if (ok && !scope.running && scope.trig.value === "off") {
    scope.src.disabled = scope.edge.disabled = scope.level.disabled = true;
  }
}

function scopeDown(why) {
  scope.up = false;
  scope.running = false;
  scope.dot.className = "dot off";
  scope.ind.textContent = "—";
  scope.ind.style.color = "";
  scope.el.classList.remove("recording");
  scope.note.hidden = false;
  scope.note.innerHTML = "";
  scope.note.append(why + " — ");
  const a = document.createElement("a");
  a.href = ROOT + "/scope/";
  a.textContent = "open the scope page";
  a.onclick = ev => { ev.preventDefault(); openFull("scope", ROOT + "/scope/"); };
  scope.note.appendChild(a);
  scopeEnable();
}

function scopeStatus(s) {
  if (!s.open) { scopeDown("the scope is not open"); return; }
  const wasUp = scope.up;
  scope.up = true;
  // Another mode owns the device: the scope page's bench view, its streaming,
  // or a recording. A DAQ run is refused then, so say so instead.
  scope.busy = (s.sweep && s.sweep.running) ? "running its bench view"
             : (s.stream && s.stream.running) ? "streaming"
             : (s.recorder && s.recorder.recording) ? "recording a stream" : "";
  scope.note.hidden = !scope.busy;
  if (scope.busy) {
    scope.note.textContent = `the scope is ${scope.busy} on its own page — stop that to run the DAQ`;
  }
  const idt = s.identity || {};
  scope.meta.textContent = s.simulated ? "SIMULATED" : (idt.variant || "4824A");
  scope.ch = {};
  for (const c of (s.device && s.device.channels) || []) scope.ch[c.channel] = c;
  buildScopeChannels();
  if (s.daq) daqState(s.daq);
  scopeEnable();
  if (!wasUp) daqEdited();             // first contact: cost the run on screen
}

/** While a run is going, the inputs show ITS settings, not this browser's. */
function daqShowRun(cfg) {
  if (!cfg) return;
  scope.rate.value = String(cfg.sample_rate);
  scope.bits.value = String(cfg.n_bits);
  scope.files.value = String(cfg.n_files);
  scope.name.value = cfg.basename || "";
  scope.trig.value = cfg.trigger || "off";
  if (cfg.source) scope.src.value = cfg.source;
  if (cfg.direction && [...scope.edge.options].some(o => o.value === cfg.direction)) {
    scope.edge.value = cfg.direction;
  }
  scope.level.value = cfg.level == null ? "" : String(cfg.level);
  daqLength();
}

function daqState(st) {
  const was = scope.running;
  scope.running = !!st.running;
  scope.state = st;
  if (!scope.running) scope.stopping = false;
  scope.el.classList.toggle("recording", scope.running);
  scope.dot.className = "dot" + (scope.running ? " rec" : scope.up ? "" : " off");
  const phase = st.phase || (scope.running ? "running" : "idle");
  scope.ind.textContent = scope.running ? phase.toUpperCase() : (st.error ? "ERROR" : "idle");
  scope.ind.style.color = scope.running ? "#f88" : st.error ? "#f99" : "#888";
  if (scope.running) daqShowRun(st.config);
  const folder = st.directory ? String(st.directory).split(/[\\/]/).pop() : "";
  const target = st.files_target || 0;
  if (scope.running) {
    const cap = st.capture || {};
    const n = (st.files_written || 0) + 1;
    scope.line(`acquisition ${n}${target ? " of " + target : ""}`
      + (cap.fraction != null ? ` · ${Math.round(Math.min(1, cap.fraction) * 100)}%` : "")
      + ` · ${st.files_written || 0} written` + (folder ? ` → ${folder}/` : "")
      + (scope.stopping ? " · stopping after this one" : ""));
    scope.plan.textContent = st.plan
      ? `${fmtRateHz(st.plan.actual_rate_hz)} on ${(st.plan.channels || []).join("")} · `
        + `${fmtSec(st.plan.duration_s)} each · ${fmtBytes(st.bytes_written)} written`
        + (st.free_gb != null ? ` · ${sig(st.free_gb, 3)} GB free` : "")
      : "";
    scope.plan.classList.remove("err");
  } else if (was) {
    // Just finished: say how it ended, and put this browser's settings back.
    const n = st.files_written || 0;
    scope.line(st.error ? `run failed: ${st.error}`
      : `run ${st.stopped_reason || `done: ${n} file${n === 1 ? "" : "s"}`}`
        + (folder ? ` → ${folder}/` : ""), !!st.error, true);
    daqEdited();
  } else if (st.error) {
    scope.line(`last run: ${st.error}`, true);
  }
  scopeEnable();
}

/** Inputs whose last acquisition reached its range limit: the ADC sat at full
 *  scale, so the record is clipped. Takes the driver's over-range flag when the
 *  scope server sends it, and compares min / max with the window the record was
 *  taken on: ±range about 0 V, less the analogue offset on a server whose volts
 *  are input volts (it sends the offsets; an older one sends ADC volts and none).
 *  `all`: no sample moved (vpp 0), e.g. an input pinned at one rail. */
function daqClipped(p) {
  const plan = (scope.state && scope.state.plan) || {};
  const ranges = (p && p.ranges) || plan.ranges || {};
  const offsets = (p && p.offsets) || plan.offsets || {};
  const out = {};
  for (const ch of (p && p.channels) || []) {
    const m = (p.measurements || {})[ch], r = ranges[ch], c = -(offsets[ch] || 0);
    if (!m || !(r > 0)) continue;
    if (m.overflow || m.max - c >= 0.995 * r || m.min - c <= -0.995 * r)
      out[ch] = { range: r, limit: daqWindow(r, c), all: !(m.vpp > 0) };
  }
  return out;
}

/** An input window as text: ±range, or its two ends when an offset moves it. */
function daqWindow(r, c) {
  return c ? `${fmtVolt(c - r)} to ${fmtVolt(c + r)}` : `±${fmtVolt(r)}`;
}

function paintDaqMeas() {
  const p = scope.prev, clip = daqClipped(p);
  for (const cell of scope.chips.querySelectorAll(".dch")) {
    const m = p && (p.measurements || {})[cell.dataset.ch], k = clip[cell.dataset.ch];
    const mv = cell.querySelector(".mv");
    cell.classList.toggle("clip", !!k);
    mv.textContent = k ? "clipped" : m ? fmtVolt(m.rms) : "";
    mv.title = !m ? "" : (k ? `${k.all ? "every sample at" : "reached"} the ${k.limit}`
                              + " limit: over-range, so pick a larger range\n" : "")
      + `last acquisition: rms ${fmtVolt(m.rms)} · Vpp ${fmtVolt(m.vpp)} · mean ${fmtVolt(m.mean)}`;
  }
}

/** The last acquisition's amplitude spectrum per input (solid), with the
 *  run's running average (dashed), log-log. */
function drawDaq() {
  if (!scope) return;
  const c = scope.canvas, dpr = window.devicePixelRatio || 1;
  const W = Math.round(c.clientWidth * dpr), H = Math.round(c.clientHeight * dpr);
  if (!W || !H) return;
  if (c.width !== W || c.height !== H) { c.width = W; c.height = H; }
  const g = c.getContext("2d");
  g.fillStyle = "#060606";
  g.fillRect(0, 0, W, H);
  const p = scope.prev;
  const font = `${10 * dpr}px system-ui, sans-serif`;
  g.font = font;
  const curves = [];
  for (const ch of (p && p.channels) || []) {
    for (const [src, dash] of [[p.average, true], [p.spectrum, false]]) {
      const s = src && src[ch];
      if (s && s.f && s.f.length) curves.push({ ch, dash, f: s.f, v: s.max || s.min });
    }
  }
  if (!curves.length) {
    g.fillStyle = "#555";
    g.fillText(scope.up ? "no acquisition yet — start a run" : "no scope", 8 * dpr, 16 * dpr);
    return;
  }
  let f0 = Infinity, f1 = 0, v0 = Infinity, v1 = 0;
  const drawn = new Set();
  for (const cv of curves) {
    cv.f.forEach((f, i) => {
      const v = cv.v[i];
      if (f > 0 && v > 0) {
        f0 = Math.min(f0, f); f1 = Math.max(f1, f); v0 = Math.min(v0, v); v1 = Math.max(v1, v);
        drawn.add(cv.ch);
      }
    });
  }
  // A clipped or dead input has a zero spectrum, which a log scale cannot
  // show: name it rather than leave its curve (or the whole plot) blank.
  const clip = daqClipped(p);
  const clipped = Object.keys(clip);
  const flat = p.channels.filter(ch => !drawn.has(ch) && !clip[ch]);
  const limits = [...new Set(clipped.map(ch => clip[ch].limit))].join(" / ");
  if (!(f1 > f0) || !(v1 > 0)) {
    g.fillStyle = "#fb3";
    const lines = clipped.length
      ? [`clipped: ${clipped.every(ch => clip[ch].all) ? "every sample" : "the signal"} of `
         + `${clipped.join(" ")} at its range limit (${limits}), so there is no spectrum to draw.`,
         "Pick a larger range and run again."
         + (flat.length ? ` ${flat.join(" ")}: no signal (flat).` : "")]
      : [`${flat.join(" ")}: a flat record (no signal), so the spectrum is zero everywhere.`];
    lines.forEach((t, i) => g.fillText(t, 8 * dpr, (16 + 13 * i) * dpr));
    return;
  }
  const lf0 = Math.log10(f0), lf1 = Math.log10(f1);
  const lv0 = Math.floor(Math.log10(v0)), lv1 = Math.ceil(Math.log10(v1)) + (v1 === v0 ? 1 : 0);
  const padL = 30 * dpr, padB = 13 * dpr;
  const x = f => padL + (Math.log10(f) - lf0) / (lf1 - lf0) * (W - padL - 4 * dpr);
  const y = v => (H - padB) - (Math.log10(v) - lv0) / (lv1 - lv0) * (H - padB - 4 * dpr);
  g.lineWidth = 1;
  g.fillStyle = "#666";
  for (let d = lv0; d <= lv1; d++) {                   // decades of amplitude
    const yy = Math.round(y(10 ** d)) + .5;
    g.strokeStyle = "#1c1c1c";
    g.beginPath(); g.moveTo(padL, yy); g.lineTo(W, yy); g.stroke();
    g.fillText(`1e${d}`, 2 * dpr, Math.min(H - padB, Math.max(9 * dpr, yy + 3 * dpr)));
  }
  for (let d = Math.ceil(lf0); d <= Math.floor(lf1); d++) {   // decades of frequency
    const xx = Math.round(x(10 ** d)) + .5;
    g.strokeStyle = "#1c1c1c";
    g.beginPath(); g.moveTo(xx, 0); g.lineTo(xx, H - padB); g.stroke();
    g.fillText(fmtFreq(10 ** d).replace(" ", ""), xx + 2 * dpr, H - 2 * dpr);
  }
  for (const cv of curves) {
    const col = SCOPE_COLORS[SCOPE_CH.indexOf(cv.ch)] || "#ccc";
    g.strokeStyle = cv.dash ? col + "aa" : col;
    g.lineWidth = Math.max(1, dpr) * (cv.dash ? 1 : 1.2);
    g.setLineDash(cv.dash ? [4 * dpr, 3 * dpr] : []);
    g.beginPath();
    let started = false;
    cv.f.forEach((f, i) => {
      const v = cv.v[i];
      if (!(f > 0 && v > 0)) return;
      if (started) g.lineTo(x(f), y(v)); else { g.moveTo(x(f), y(v)); started = true; }
    });
    g.stroke();
  }
  g.setLineDash([]);
  g.fillStyle = "#888";
  const avgN = p.average_n || 0;
  const legend = `ASD ${p.units || "V/√Hz"} · last acquisition` + (avgN > 1 ? ` · dashed: average of ${avgN}` : "");
  g.fillText(legend, W - g.measureText(legend).width - 4 * dpr, 11 * dpr);
  const warn = [clipped.length ? `clipped at ${limits}: ${clipped.join(" ")} (pick a larger range)` : "",
                flat.length ? `no signal: ${flat.join(" ")}` : ""].filter(Boolean).join(" · ");
  if (warn) {
    g.fillStyle = "#fb3";
    g.fillText(warn, W - g.measureText(warn).width - 4 * dpr, 23 * dpr);
  }
}

const scopePoll = pollLoop(async stale => {
  if (Date.now() - scope.statusAt > SCOPE_STATUS_MS) {
    scope.statusAt = Date.now();
    const r = await scopeCall("/status");
    if (stale()) return 0;
    if (!r.ok || !r.j || !r.j.device) {
      // A 404 or 503 page is the panel's stand-in: scope off or no driver.
      scopeDown(r.status === 404 || r.status === 503 ? "scope not available in this panel"
                                                     : `scope: ${errOf(r)}`);
      return SCOPE_STATUS_MS;
    }
    scopeStatus(r.j);
  }
  if (!scope.up) return SCOPE_STATUS_MS;
  const bins = Math.max(200, Math.min(1200, Math.round(scope.canvas.clientWidth || 400)));
  const r = await scopeCall(`/daq-preview?since=${scope.prevId}&max_points=${bins}&kind=asd`);
  if (stale()) return 0;
  if (r.ok && r.j) {
    // A restarted panel numbers its acquisitions from 1 again, under a new
    // epoch: the cursor and the file drawn belong to the process that is gone.
    // Drop both, also on the first epoch seen if something is held (it came
    // from a panel too old to send one), and ask the new one for its latest:
    // with the old cursor equal to its newest id, this answer carries none.
    const epoch = r.j.state && r.j.state.epoch;
    let again = false;
    if (epoch && epoch !== scope.epoch) {
      if (scope.prev || scope.prevId >= 0) {
        scope.prevId = -1; scope.prev = null; paintDaqMeas(); drawDaq();
        again = !r.j.preview;
      }
      scope.epoch = epoch;
    }
    if (r.j.state) daqState(r.j.state);
    if (r.j.preview) {
      scope.prev = r.j.preview;
      scope.prevId = r.j.preview.id;
      paintDaqMeas();
      drawDaq();
    }
    if (again) return 0;
  }
  return scope.running ? DAQ_RUN_MS : DAQ_IDLE_MS;
});
function startScopePoll() { scopePoll.start(); }
function stopScopePoll() { scopePoll.stop(); }

// ----------------------------------------------------------- slow control --
// Cards for the few slow-control controls used while running, through the
// panel's proxy (/slow, slowpanel.py) to the Pi's web API. The Pi's locks stay
// where they are: pneumatic open / close and turbo on / off act only while
// that control is enabled, and these buttons are disabled to match, exactly as
// on the Pi's own control page. A command is acknowledged by the next
// snapshot, not by its reply — the Pi publishes it and the driver acts.
const SLOW_LN2 = [["cryostat", "cryostat", "XV3 — cryostat LN₂ vessel"],
                  ["primary_xe", "primary Xe", "XV2 — primary Xe bottle"],
                  ["ballast", "ballast", "XV1 — ballast bottle"]];
const SLOW_GAS = [["ballast", "ballast", "normally open (Y105)"],
                  ["pump", "pump", "normally closed (Y106)"],
                  ["bottle", "bottle", "normally open (Y107)"]];
const SLOW_ZONES = ["top", "bottom", "nozzle"];
const slow = { up: false, why: "", states: {}, raw: {}, link: null, cards: {} };

const sv = id => slow.states[id] || null;
const known = rec => !!rec && rec.value !== null && rec.value !== undefined
                     && rec.freshness !== "invalid";
function slowNum(id, dp) {
  const r = sv(id);
  return known(r) && typeof r.value === "number" ? r.value.toFixed(dp) : "—";
}
function slowPageUrl() {
  const l = slow.link || {};
  return l.kind === "http" && l.url ? l.url + "/control" : null;
}

function makeSlowCard(id, label, title, body, gfKey) {
  const el = document.createElement("section");
  el.className = "panel slow";
  el.dataset.id = id;
  el.innerHTML = `
    <div class="phead">
      <span class="dot off"></span><b>${title}</b>
      <span class="pmeta"></span>
      <span class="phx"></span>
      <a class="icon gf" target="_blank" rel="noopener" hidden
         title="open in Grafana (the long record)" aria-label="open ${label} in Grafana">&#8599;</a>
      <span class="arr">
        <button class="icon a-prev" title="move earlier" aria-label="move ${label} earlier">&#9650;</button>
        <button class="icon a-next" title="move later" aria-label="move ${label} later">&#9660;</button>
        <button class="icon a-hide" title="hide" aria-label="hide ${label}">&#10005;</button>
      </span>
    </div>
    ${body}
    <div class="pfoot"><span class="pstat"></span></div>
    <div class="pnote" hidden></div>`;
  const q = s => el.querySelector(s);
  const card = { id, kind: "slow", label, el, q, dot: q(".dot"), meta: q(".pmeta"),
                 hx: q(".phx"), stat: q(".pstat"), note: q(".pnote"), holdUntil: 0,
                 gf: q(".gf"), gfKey };
  card.line = (msg, isErr, hold) => {
    if (!hold && Date.now() < card.holdUntil) return;
    card.stat.textContent = msg || "";
    card.stat.title = msg || "";
    card.stat.classList.toggle("err", !!isErr);
    if (hold) card.holdUntil = Date.now() + 5000;
  };
  q(".a-prev").onclick = () => moveId(id, -1, [...panels.keys()]);
  q(".a-next").onclick = () => moveId(id, +1, [...panels.keys()]);
  q(".a-hide").onclick = () => hideId(id);
  panels.set(id, card);
  slow.cards[id] = card;
  return card;
}

/** Ask the proxy to set one state. The button stays disabled until the reply,
 *  and a poll follows shortly so the card shows what the Pi actually did. */
async function slowSet(card, btn, sid, value, what) {
  if (btn) { btn.disabled = true; btn.dataset.busy = "1"; }
  card.line(`sending ${what}…`, false, true);
  const r = await request(SLOW_API + "/set", { id: sid, value });
  if (btn) delete btn.dataset.busy;
  if (!r.ok) card.line(`${what}: ${errOf(r)}`, true, true);
  else card.line(`sent: ${what}`, false, true);
  setTimeout(() => slowPoll.kick(), 400);
  paintSlow();
  return r.ok;
}

function valveRow(cls, sid, name, title, label, extra) {
  return `<div class="vrow ${cls}" data-sid="${sid}">
    <span class="vname" title="${title}">${name}</span>
    <span class="vst"><span class="vdot"></span><span class="vtxt">—</span></span>
    <span class="vbtns"><button class="tiny v-open" aria-label="open the ${label}">open</button><button
      class="tiny v-close" aria-label="close the ${label}">close</button></span>
    ${extra || "<span></span>"}
    <canvas class="vstrip plot" data-h="${sid}" role="img" aria-label="${label}, open over the last hour"></canvas>
  </div>`;
}

// The five gauges, read only: three Setra manometers, two PenningVAC.
const SLOW_GAUGES = [["p_xe_cube", "Xe cube"], ["p_primary_bottle", "primary bottle"],
                     ["p_backup_bottle", "backup bottle"], ["vac_ghs", "GHS vacuum"],
                     ["vac_outer", "outer vacuum"]];
function fmtPressure(v) {
  const a = Math.abs(v);
  if (a >= 100) return v.toFixed(1);
  if (a >= 1) return v.toFixed(2);
  if (a >= 0.01) return v.toFixed(3);
  return v.toExponential(2);
}
function makePressureCard() {
  makeSlowCard("slow:pressure", "pressures", "Pressures", `
    <div class="pgauges">${SLOW_GAUGES.map(([id, name]) => `
      <span class="gn" data-g="${id}">${name}</span>
      <span class="gv" data-g="${id}">—</span><span class="gu">mbar</span>
      <canvas class="spark plot" data-h="${id}" role="img" aria-label="${name}, last hour"></canvas>`).join("")}
    </div>
    <div class="hint g-hint" hidden>the other gauges need a panel restart (the /slow list is new)</div>`,
    "pressure");
}

function makeSlowPanels() {
  // Temperature: per zone, PV / SET / heater output, and the two expressions.
  const tcard = makeSlowCard("slow:temps", "temperature", "Temperature", `
    <div class="tgrid">
      <span class="th">zone</span>
      <span class="th r">PV K</span><span class="th r c-sp">SET K</span>
      <span class="th r c-out">out</span><span class="th">setpoint</span>
      <span class="th tpv" title="the expression each zone regulates on">PV <button class="tiny ghost t-def"
        title="PV sources back to the wiring: top ← rtd3, bottom ← rtd2, nozzle ← rtd1 (click twice)">defaults</button></span>
      <span class="th plot ptime" title="every plot on the dashboard shares this time base; PV solid, setpoint dashed"><span
        class="pt0">−60 min</span><span>now</span></span>
      ${SLOW_ZONES.map(z => `
        <span class="tz">${z}</span>
        <span class="r t-pv" data-z="${z}">—</span>
        <span class="r t-sp" data-z="${z}">—</span><span class="r t-out" data-z="${z}">—</span>
        <input type="text" class="t-spe" data-z="${z}" spellcheck="false"
               aria-label="${z} zone setpoint, kelvin or expression">
        <input type="text" class="t-pve" data-z="${z}" spellcheck="false"
               aria-label="${z} zone process variable expression">
        <canvas class="spark plot" data-h="pid_${z}" role="img" aria-label="${z} zone PV and setpoint, last hour"></canvas>`).join("")}
    </div>
  `, "temperature");
  tcard.el.classList.add("wide");      // seven columns: it takes a row to itself
  // PV sources back to how the RTDs are wired (the Pi's own labels since the
  // top / bottom swap of 2026-10-15: rtd3 is the top cube, rtd2 the bottom).
  // Three commands that move what each heater regulates on, so it asks twice.
  const PV_DEFAULTS = { top: "rtd3", bottom: "rtd2", nozzle: "rtd1" };
  const def = tcard.q(".t-def");
  const disarm = () => {
    clearTimeout(def._t);
    delete def.dataset.armed;
    def.textContent = "defaults";
    def.classList.remove("armed");
  };
  def.onclick = async () => {
    if (!def.dataset.armed) {
      def.dataset.armed = "1";
      def.textContent = "rtd3 · rtd2 · rtd1?";
      def.classList.add("armed");
      def._t = setTimeout(disarm, 3500);
      return;
    }
    disarm();
    let ok = true;
    for (const z of SLOW_ZONES) {
      ok = (await slowSet(tcard, null, `pid_${z}_pv_expr`, PV_DEFAULTS[z],
                          `${z} PV → ${PV_DEFAULTS[z]}`)) && ok;
    }
    if (ok) tcard.line("PV defaults sent: top rtd3 · bottom rtd2 · nozzle rtd1", false, true);
  };
  for (const inp of tcard.el.querySelectorAll(".t-spe, .t-pve")) {
    watch(inp);
    inp.addEventListener("keydown", async ev => {
      if (ev.key === "Escape") { inp.value = ""; clean(inp); return; }
      if (ev.key !== "Enter") return;
      ev.preventDefault();
      const v = inp.value.trim();
      if (!v) return;                    // an empty Enter never clears a zone
      const z = inp.dataset.z, isSp = inp.classList.contains("t-spe");
      const ok = await slowSet(tcard, inp, `pid_${z}_${isSp ? "setpoint_expr" : "pv_expr"}`,
                               v, `${z} ${isSp ? "setpoint" : "PV"} → ${v}`);
      if (ok) { inp.value = ""; clean(inp); }
    });
  }

  // Pneumatic (gas handling) valves, behind the PLC driver's lock.
  const gcard = makeSlowCard("slow:gas", "gas valves", "Gas valves", `
    ${SLOW_GAS.map(([v, name, sense]) => valveRow("gas", `pneumatic_${v}`, name, sense,
      `${name} gas valve`,
      `<span class="vrel" title="the relay behind the valve">—</span>`)).join("")}`, "valves");
  // LN2 solenoid valves, with the PLC ladder's autofill arming.
  const lcard = makeSlowCard("slow:ln2", "LN2 valves", "LN₂ valves", `
    ${SLOW_LN2.map(([v, name, full]) => valveRow("ln2", `valve_${v}`, name, full,
      `${name} LN₂ valve`,
      `<span class="vauto"><button class="tiny ghost v-ao" aria-label="${name} auto-open"
         title="auto-open (PLC autofill, lit = armed): opens when the level is low">AO</button><button
         class="tiny ghost v-ac" aria-label="${name} auto-close"
         title="auto-close (PLC autofill, lit = armed): closes when the level is high">AC</button></span>`)).join("")}
  `, "valves");
  // The lock sits in the header: the state in words and the one button.
  const lockInHeader = card => {
    card.hx.innerHTML = '<span class="lk-txt">—</span><button class="tiny ghost lk-btn">—</button>';
    card.hx.classList.add("lock");
  };
  lockInHeader(gcard);
  for (const card of [gcard, lcard]) {
    for (const row of card.el.querySelectorAll(".vrow")) {
      const sid = row.dataset.sid, name = row.querySelector(".vname").textContent;
      row.querySelector(".v-open").onclick = ev =>
        slowSet(card, ev.currentTarget, sid, true, `${name} → open`);
      row.querySelector(".v-close").onclick = ev =>
        slowSet(card, ev.currentTarget, sid, false, `${name} → close`);
      for (const [cls, suffix, word] of [[".v-ao", "_auto_open", "auto-open"],
                                         [".v-ac", "_auto_close", "auto-close"]]) {
        const b = row.querySelector(cls);
        if (!b) continue;
        b.onclick = ev => {
          const cur = sv(sid + suffix), on = !(known(cur) && cur.value === true);
          slowSet(card, ev.currentTarget, sid + suffix, on,
                  `${name} ${word} ${on ? "armed" : "disarmed"}`);
        };
      }
    }
  }
  gcard.q(".lk-btn").onclick = ev => {
    const on = !(known(sv("pneumatic_control_enabled")) && sv("pneumatic_control_enabled").value);
    slowSet(gcard, ev.currentTarget, "pneumatic_control_enabled", on,
            on ? "enable gas valve control" : "disable gas valve control");
  };

  // The chamber's turbo (GHS: gas handling + science chamber), behind its lock.
  const ucard = makeSlowCard("slow:turbo", "chamber turbo", "Chamber turbo", `
    <div class="trow tplot"><span class="tdot vdot"></span><span class="u-state">—</span>
      <span class="u-speed"></span><span class="spacer"></span>
      <canvas class="spark plot" data-h="turbo_ghs_frequency" role="img"
              aria-label="chamber turbo rotor frequency, last hour"></canvas></div>
    <div class="trow"><span class="u-mode">—</span><span class="spacer"></span>
      <button class="tiny u-on" aria-label="chamber turbo on">on</button><button
        class="tiny u-off" aria-label="chamber turbo off">off</button>
      <button class="tiny ghost u-local" title="hand the pump back to its stand (TURBOLAB / X1)">release</button></div>
    <div class="u-fault" hidden></div>`, "dashboard");
  lockInHeader(ucard);
  for (const [cls, mode] of [[".u-on", "on"], [".u-off", "off"], [".u-local", "local"]]) {
    ucard.q(cls).onclick = ev => slowSet(ucard, ev.currentTarget, "turbo_ghs_mode", mode,
                                         `chamber turbo → ${mode === "local" ? "release" : mode}`);
  }
  ucard.q(".lk-btn").onclick = ev => {
    const on = !(known(sv("turbo_control_enabled")) && sv("turbo_control_enabled").value);
    slowSet(ucard, ev.currentTarget, "turbo_control_enabled", on,
            on ? "enable turbo control" : "disable turbo control");
  };
  paintSlow();
}

function setDisabled(el, off) { if (!el.dataset.busy) el.disabled = off; }

function paintValveRows(card, gateOpen) {
  for (const row of card.el.querySelectorAll(".vrow")) {
    const sid = row.dataset.sid, act = sv(sid), des = sv(sid + "_desired");
    const k = known(act);
    row.querySelector(".vdot").className = "vdot" + (!k ? "" : act.value ? " open" : " shut");
    const txt = row.querySelector(".vtxt");
    txt.textContent = !k ? "?" : act.value ? "OPEN" : "CLOSED";
    txt.classList.toggle("stale", !!act && act.freshness === "stale");
    const dk = known(des);
    const bo = row.querySelector(".v-open"), bc = row.querySelector(".v-close");
    bo.classList.toggle("sel", dk && des.value === true);
    bc.classList.toggle("sel", dk && des.value === false);
    setDisabled(bo, !slow.up || !gateOpen);
    setDisabled(bc, !slow.up || !gateOpen);
    const rel = row.querySelector(".vrel");
    if (rel) {
      const r = sv(sid + "_relay");
      rel.textContent = known(r) ? (r.value ? "relay on" : "relay off") : "";
    }
    for (const [cls, suffix] of [[".v-ao", "_auto_open"], [".v-ac", "_auto_close"]]) {
      const b = row.querySelector(cls);
      if (!b) continue;
      const a = sv(sid + suffix);
      b.classList.toggle("on", known(a) && a.value === true);
      b.setAttribute("aria-pressed", known(a) && a.value === true ? "true" : "false");
      setDisabled(b, !slow.up);
    }
  }
}

/** A lock row: its state in words, and the one button that flips it. */
function paintLock(card, sid, what, allowed) {
  const rec = sv(sid), k = known(rec), on = k && rec.value === true;
  const txt = card.q(".lk-txt"), btn = card.q(".lk-btn");
  if (allowed === false) txt.textContent = `${what}: read-only on the Pi (allow_control is off)`;
  else if (!k) txt.textContent = `${what}: ? — no word from the Pi, locked`;
  else if (on) txt.textContent = `⚠ ${what} ENABLED`;
  else txt.textContent = `${what} locked`;
  txt.classList.toggle("warn", on);
  btn.textContent = on ? "disable" : "enable";
  btn.setAttribute("aria-label", `${on ? "disable" : "enable"} ${what}`);
  btn.classList.toggle("on", on);
  setDisabled(btn, !slow.up || allowed === false || !k);
  card.el.classList.toggle("armed", on);
  return on && allowed !== false;
}

function paintSlow() {
  const c = slow.cards;
  for (const card of Object.values(c)) {
    const gf = card.gfKey && (slow.grafana || {})[card.gfKey];
    card.gf.hidden = !gf;
    if (gf && card.gf.href !== gf) card.gf.href = gf;
    card.dot.className = "dot" + (slow.up ? "" : " off");
    card.note.hidden = slow.up;
    if (!slow.up) {
      card.note.innerHTML = "";
      card.note.append(slow.why || "waiting for slow control");
      const url = slowPageUrl();
      if (url) {
        card.note.append(" — ");
        const a = document.createElement("a");
        a.href = url;
        a.target = "_blank";
        a.rel = "noopener";
        a.textContent = "open the slow-control page";
        card.note.appendChild(a);
      }
    }
  }
  if (c["slow:gas"]) {
    const gate = paintLock(c["slow:gas"], "pneumatic_control_enabled", "valve control");
    paintValveRows(c["slow:gas"], gate);
  }
  if (c["slow:ln2"]) paintValveRows(c["slow:ln2"], true);

  const u = c["slow:turbo"];
  if (u) {
    const raw = slow.raw.turbo_control || {};
    const allowed = raw.control_allowed === false ? false : true;
    const gate = paintLock(u, "turbo_control_enabled", "turbo control",
                           raw.control_allowed === false ? false : undefined);
    const con = sv("turbo_ghs_connected"), up = known(con) && con.value === true;
    const st = sv("turbo_ghs_state"), live = up && known(st);
    const state = live ? String(st.value) : null;
    u.q(".tdot").className = "tdot vdot" + (state === "normal" ? " open"
                                             : state === "error" ? " bad" : state ? " warnd" : "");
    const se = u.q(".u-state");
    se.textContent = !known(con) ? "no data" : !up ? "⚠ NOT CONNECTED" : state ? state.toUpperCase() : "?";
    se.className = "u-state" + (state === "normal" ? " good" : state === "error" || (known(con) && !up) ? " bad" : "");
    const hz = sv("turbo_ghs_frequency"), w = sv("turbo_ghs_power");
    u.q(".u-speed").textContent = live && known(hz)
      ? `${Math.round(hz.value)} Hz` + (known(w) ? ` · ${Number(w.value).toFixed(1)} W` : "") : "";
    const mode = sv("turbo_ghs_mode"), mv = known(mode) ? mode.value : null;
    const since = (slow.raw.turbo_ghs || {}).mode_utc;
    const at = since ? " since " + new Date(since).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : "";
    u.q(".u-mode").textContent = mv === "on" ? "held ON" + at
      : mv === "off" ? "held OFF" + at : mv === "local" ? "released — its stand decides" : "mode ?";
    u.q(".u-mode").classList.toggle("warn", mv === "off");
    u.q(".u-on").classList.toggle("sel", mv === "on");
    u.q(".u-off").classList.toggle("sel", mv === "off");
    setDisabled(u.q(".u-on"), !(slow.up && allowed && gate && up));
    setDisabled(u.q(".u-off"), !(slow.up && allowed && gate && up));
    setDisabled(u.q(".u-local"), !(slow.up && allowed && gate && (mv === "on" || mv === "off")));
    const f = sv("turbo_ghs_fault"), wn = sv("turbo_ghs_warning"), le = sv("turbo_ghs_last_error");
    const bad = (known(f) && f.value) || (known(wn) && wn.value);
    const fe = u.q(".u-fault");
    fe.hidden = !bad;
    if (bad) fe.textContent = `${known(f) && f.value ? "error" : "warning"} active`
                              + (known(le) ? ` — last: ${le.value}` : "");
  }

  const pc = c["slow:pressure"];
  if (pc) {
    for (const [id] of SLOW_GAUGES) {
      const rec = sv(id), k = known(rec) && typeof rec.value === "number";
      const val = pc.el.querySelector(`.gv[data-g="${id}"]`);
      val.textContent = k ? fmtPressure(rec.value) : "—";
      val.classList.toggle("stale", !!rec && rec.freshness === "stale");
      const lab = rec && rec.label ? rec.label : "";
      pc.el.querySelector(`.gn[data-g="${id}"]`).title = lab;
      val.title = lab;
    }
    // A panel started before the gauges joined /slow's list passes only the cube.
    pc.el.querySelector(".g-hint").hidden = !(slow.up && !("vac_outer" in slow.states));
  }

  const t = c["slow:temps"];
  if (t) {
    const gm = sv("gradient_mode"), p = sv("p_xe_cube");
    t.meta.textContent = [known(gm) ? `${gm.value} mode`
                            + (gm.value === "gradient" ? " (overwrites setpoints)" : "") : "",
                          known(p) ? `Xe cube ${Number(p.value).toFixed(0)} mbar` : ""]
                         .filter(Boolean).join(" · ");
    t.meta.title = t.meta.textContent;
    for (const z of SLOW_ZONES) {
      const cell = cls => t.el.querySelector(`${cls}[data-z="${z}"]`);
      cell(".t-pv").textContent = slowNum(`pid_${z}_pv`, 2);
      cell(".t-sp").textContent = slowNum(`pid_${z}_setpoint`, 2);
      const out = sv(`pid_${z}_output`), mode = sv(`pid_${z}_mode`);
      cell(".t-out").textContent = (known(out) ? `${Number(out.value).toFixed(0)}%` : "—")
        + (known(mode) && mode.value === "manual" ? " M" : "");
      cell(".t-out").title = known(mode) ? `PID mode: ${mode.value}` : "";
      for (const [cls, ex, exv] of [[".t-spe", "setpoint_expr", "setpoint_expr_value"],
                                    [".t-pve", "pv_expr", "pv_expr_value"]]) {
        const inp = cell(cls), e = sv(`pid_${z}_${ex}`), ev = sv(`pid_${z}_${exv}`);
        if (document.activeElement !== inp && !inp.value) {
          inp.placeholder = known(e) && e.value !== "" ? String(e.value) : "—";
        }
        inp.title = (known(e) && e.value !== "" ? `now: ${e.value}` : "no expression")
          + (known(ev) && typeof ev.value === "number" ? ` = ${ev.value.toFixed(2)} K` : "")
          + " · type a new one (165, rtd3+3) and press Enter"
          + (known(gm) && gm.value === "gradient" && cls === ".t-spe"
             ? " · in gradient mode a gradient change overwrites it" : "");
        setDisabled(inp, !slow.up);
      }
    }
    setDisabled(t.q(".t-def"), !slow.up);
  }
}

function slowDown(why) {
  slow.up = false;
  slow.why = why;
}

// ------------------------------------------------------ last-hour plots ---
// Sparklines and valve strips from /slow/api/history: the panel's own record of
// the readings, binned (slowpanel.History). Mean per bin for a reading, max for
// a valve, so a brief opening still shows. Grafana keeps the long record.
const HIST_POLL_MS = 15000;
const SPARK_STYLE = {
  pid_pv: { color: "#7cf" }, pid_setpoint: { color: "#999", dash: true },
  pressure: { color: "#9ab" }, vacuum: { color: "#c9a" }, turbo: { color: "#8e8" },
};

function sparkLines(key) {
  if (key.startsWith("pid_")) {                        // pid_<zone>: PV and SET
    return [{ id: key + "_pv", ...SPARK_STYLE.pid_pv },
            { id: key + "_setpoint", ...SPARK_STYLE.pid_setpoint }];
  }
  if (key.startsWith("vac_")) return [{ id: key, ...SPARK_STYLE.vacuum, log: true }];
  if (key.startsWith("turbo_")) return [{ id: key, ...SPARK_STYLE.turbo }];
  return [{ id: key, ...SPARK_STYLE.pressure }];
}

/** Where the time ticks fall, as fractions across a plot. Every plot draws
 *  the same ones from the same window, so a tick is one moment all the way
 *  down the column: every 15 min across an hour, finer on a young record. */
function timeTicks(hist) {
  const span = (hist.t1 || 0) - (hist.t0 || 0);
  if (!(span > 0)) return [];
  const step = span >= 40 * 60 ? 900 : span >= 15 * 60 ? 300 : span >= 4 * 60 ? 60 : 30;
  const out = [];
  for (let t = hist.t1 - step; t > hist.t0; t -= step) out.push((t - hist.t0) / span);
  return out;
}
function drawTicks(g, W, H, hist, color) {
  g.fillStyle = color;
  for (const f of timeTicks(hist)) g.fillRect(Math.round(f * (W - 1)), 0, 1, H);
}

function fitCanvas(c) {
  const dpr = window.devicePixelRatio || 1;
  const W = Math.round(c.clientWidth * dpr), H = Math.round(c.clientHeight * dpr);
  if (!W || !H) return null;
  if (c.width !== W || c.height !== H) { c.width = W; c.height = H; }
  return { g: c.getContext("2d"), W, H, dpr };
}

/** One sparkline: every line on a shared y scale (log for a vacuum gauge),
 *  gaps where the record has none. */
function drawSpark(c, lines, hist) {
  const f = fitCanvas(c);
  if (!f) return;
  const { g, W, H, dpr } = f;
  g.clearRect(0, 0, W, H);
  drawTicks(g, W, H, hist, "#232323");
  const tf = v => (lines[0].log ? (v > 0 ? Math.log10(v) : null) : v);
  let lo = Infinity, hi = -Infinity;
  const data = lines.map(l => ((hist.series || {})[l.id] || []).map(v => (v == null ? null : tf(v))));
  for (const d of data) for (const v of d) if (v != null) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
  if (!isFinite(lo)) {
    g.fillStyle = "#333";
    g.fillRect(0, Math.round(H / 2), W, Math.max(1, dpr));
    c.title = "no record yet — it starts with the panel";
    return;
  }
  if (hi - lo < 1e-9) { lo -= 0.5; hi += 0.5; }
  const pad = (hi - lo) * 0.12;
  lo -= pad; hi += pad;
  lines.forEach((l, k) => {
    const d = data[k], n = d.length;
    if (!n) return;
    g.strokeStyle = l.color;
    g.lineWidth = Math.max(1, dpr * (l.dash ? 0.9 : 1.2));
    g.setLineDash(l.dash ? [3 * dpr, 2 * dpr] : []);
    const X = i => (n > 1 ? i * (W - 1) / (n - 1) : W - 1);
    const Y = v => H - 1 - (v - lo) / (hi - lo) * (H - 2);
    g.beginPath();
    let pen = false;
    d.forEach((v, i) => {
      if (v == null) { pen = false; return; }
      if (pen) g.lineTo(X(i), Y(v)); else { g.moveTo(X(i), Y(v)); pen = true; }
    });
    g.stroke();
    // A reading with a gap on both sides is a path of one point, which
    // strokes nothing: mark it as a dot instead.
    g.fillStyle = l.color;
    d.forEach((v, i) => {
      if (v != null && d[i - 1] == null && d[i + 1] == null) {
        g.fillRect(X(i) - dpr, Y(v) - dpr, 2 * dpr, 2 * dpr);
      }
    });
  });
  g.setLineDash([]);
  const first = data[0].filter(v => v != null);
  const shown = v => (lines[0].log ? (10 ** v).toExponential(2) : sig(v, 4));
  c.title = `last ${Math.round((hist.t1 - hist.t0) / 60)} min: `
          + `${shown(Math.min(...first))} … ${shown(Math.max(...first))}`;
}

/** A valve's last hour as a strip: green open, grey closed, dark no record. */
function drawStrip(c, sid, hist) {
  const f = fitCanvas(c);
  if (!f) return;
  const { g, W, H } = f;
  const d = (hist.series || {})[sid] || [], n = d.length;
  g.fillStyle = "#151515";
  g.fillRect(0, 0, W, H);
  let opens = 0;
  d.forEach((v, i) => {
    if (v == null) return;
    const x0 = Math.floor(i * W / n), x1 = Math.ceil((i + 1) * W / n);
    g.fillStyle = v ? "#3c9" : "#3a3a3a";
    g.fillRect(x0, 0, x1 - x0, H);
    if (v && (i === 0 || !d[i - 1])) opens++;
  });
  drawTicks(g, W, H, hist, "#0c0c0c");
  c.title = `last ${Math.round((hist.t1 - hist.t0) / 60)} min: `
          + (d.some(v => v != null) ? `opened ${opens} time${opens === 1 ? "" : "s"}` : "no record yet");
}

function paintSparks() {
  // A panel started before the recorder existed has no /history: an empty
  // record in every plot, saying why, rather than blank boxes.
  const hist = slow.hist || (slow.histMissing ? { t0: 0, t1: 0, t: [], series: {} } : null);
  if (!hist) return;
  const mins = Math.round((hist.t1 - hist.t0) / 60);
  for (const el of document.querySelectorAll(".ptime .pt0")) {
    el.textContent = mins > 0 ? `−${mins} min` : "−60 min";
  }
  for (const card of Object.values(slow.cards)) {
    if (card.el.hidden) continue;
    for (const c of card.el.querySelectorAll("canvas.spark")) drawSpark(c, sparkLines(c.dataset.h), hist);
    for (const c of card.el.querySelectorAll("canvas.vstrip")) drawStrip(c, c.dataset.h, hist);
  }
}

const histPoll = pollLoop(async stale => {
  const r = await getJSON(SLOW_API + "/history?minutes=60&points=180");
  if (stale()) return 0;
  if (r.ok && r.j && r.j.series) { slow.hist = r.j; slow.histMissing = false; paintSparks(); }
  else if (r.status === 404) {
    slow.histMissing = true;
    paintSparks();
    for (const c of document.querySelectorAll("#panels canvas.spark, #panels canvas.vstrip")) {
      c.title = "the last-hour plots start after a panel restart";
    }
  }
  return HIST_POLL_MS;
});

const slowPoll = pollLoop(async stale => {
  const r = await getJSON(SLOW_API + "/state");
  if (stale()) return 0;
  if (r.status === 404) {
    slowDown("the slow-control link is new: restart the panel to get it");
  } else if (!r.ok || !r.j || !r.j.states) {
    slowDown(r.status === 503 ? "slow control is not available in this panel" : errOf(r));
  } else {
    // Keep the last values on screen when the Pi goes quiet, but lock the
    // controls: a button must never act on a picture that may be stale.
    slow.states = r.j.states;
    slow.raw = r.j.raw || {};
    slow.link = r.j.link || null;
    slow.grafana = r.j.grafana || {};
    if (r.j.ok) { slow.up = true; slow.why = ""; }
    else slowDown((slow.link && slow.link.kind === "off") ? "slow control is off (--slow off)"
                  : `slow control: ${r.j.error || "unavailable"}`);
  }
  paintSlow();
  return SLOW_POLL_MS;
});
function startSlowPoll() { slowPoll.start(); histPoll.start(); }
function stopSlowPoll() { slowPoll.stop(); histPoll.stop(); }

// ------------------------------------------------------- laser power -----
// The Mephisto's pump current, on the SECOND DG822 (/laser), in amps.
//
// It is in amps and not volts because that is what the laser's own front panel
// reads and what the operator means; /laser owns the 0.1 A/V conversion and the
// slew limiting, so this card never computes a voltage it then commands.
//
// Two rules this card exists to make visible:
//   - OFF is always one click, never gated, and ramps to -10 V;
//   - raising power needs arming first, so a mis-click cannot add light.
// And one it must keep stating: with the dial at 1.000 A, MOD IN at 0 V is
// 1.0 A, so an output that STOPS turns the laser on. "Laser off" here means
// the generator is driving -10 V, not that it has stopped.
const LASER_API = ROOT + "/laser/api";
const LASER_POLL_MS = 700;
let laser = { up: false, why: "", s: {}, card: null };

function makeLaserCard() {
  const id = "laser";
  const el = document.createElement("section");
  el.className = "panel";
  el.dataset.id = id;
  el.innerHTML = `
    <div class="phead">
      <span class="dot off"></span><b>Laser power</b>
      <span class="pmeta">Mephisto &middot; DG822 #2</span>
      <span class="phx lock">
        <span class="lk-txt">laser control locked</span>
        <button class="lk-btn ghost tiny">enable</button>
      </span>
      <a class="icon" href="${ROOT}/laser/" target="_blank" rel="noopener"
         title="open the laser page" aria-label="open the laser page">&#8599;</a>
      <span class="arr">
        <button class="icon a-prev" title="move earlier" aria-label="move laser earlier">&#9650;</button>
        <button class="icon a-next" title="move later" aria-label="move laser later">&#9660;</button>
        <button class="icon a-hide" title="hide" aria-label="hide laser">&#10005;</button>
      </span>
    </div>
    <div class="lz">
      <div class="lz-read"><span class="lz-a">&mdash;</span><span class="lz-u">A</span>
        <span class="lz-v"></span></div>
      <div class="lz-bar"><div class="lz-fill"></div></div>
      <button class="lz-off warn">laser OFF</button>
      <div class="lz-row">
        <span class="pair"><input type="text" class="lz-in" aria-label="laser current, amps"
          title="current in amps; Enter to ramp"><span class="u">A</span></span>
        <button class="lz-go tiny">go</button>
      </div>
      <div class="lz-rails sub"></div>
    </div>
    <div class="pfoot"><span class="pstat"></span></div>
    <div class="pwarn" hidden></div>
    <div class="pnote" hidden></div>`;
  const q = s => el.querySelector(s);
  const card = {
    id, kind: "laser", el, q, dot: q(".dot"), meta: q(".pmeta"),
    stat: q(".pstat"), warn: q(".pwarn"), note: q(".pnote"),
    amps: q(".lz-a"), volts: q(".lz-v"), fill: q(".lz-fill"),
    offBtn: q(".lz-off"), lkTxt: q(".lk-txt"), lkBtn: q(".lk-btn"),
    input: q(".lz-in"), goBtn: q(".lz-go"), rails: q(".lz-rails"),
    holdUntil: 0,
  };
  card.line = (msg, isErr, hold) => {
    if (!hold && Date.now() < card.holdUntil) return;
    card.stat.textContent = msg || "";
    card.stat.title = msg || "";
    card.stat.classList.toggle("err", !!isErr);
    if (hold) card.holdUntil = Date.now() + 4000;
  };
  watch(card.input);
  card.offBtn.onclick = () => laserSend("off", {}, "laser off");
  card.lkBtn.onclick = () =>
    laserSend(laser.s.enabled ? "disable" : "enable", {},
              laser.s.enabled ? "lock laser control" : "enable laser control");
  const go = () => {
    const a = parseExpr(card.input.value);
    if (!isFinite(a)) { card.line("current must be a number", true, true); return; }
    laserSend("current", { amps: a, reason: "dashboard" }, `set ${a} A`);
  };
  card.goBtn.onclick = go;
  card.input.addEventListener("keydown", e => { if (e.key === "Enter") go(); });

  q(".a-prev").onclick = () => moveId(id, -1, [...panels.keys()]);
  q(".a-next").onclick = () => moveId(id, +1, [...panels.keys()]);
  q(".a-hide").onclick = () => hideId(id);
  panels.set(id, card);
  laser.card = card;
  return card;
}

// The laser's own POST, because enabling control, the guard rails and the dial
// reading are operator-only and need the key — the same one access.js and
// runs.js keep. Sending it is exactly what distinguishes this browser (the
// operator, sitting here) from a tool call (the AI, which needs the arm).
const LASER_KEY_STORE = "xsphere.operator.key";
function laserKey() {
  try { return localStorage.getItem(LASER_KEY_STORE) || ""; } catch (e) { return ""; }
}
async function laserRequest(path, body) {
  const init = { method: "POST", headers: { "Content-Type": "application/json" },
                 body: JSON.stringify(body || {}) };
  const k = laserKey();
  if (k) init.headers["X-Operator-Key"] = k;
  let r;
  try { r = await fetch(LASER_API + "/" + path, init); }
  catch (e) { return { ok: false, status: 0, j: { detail: "no reply from the panel" } }; }
  let j = {};
  try { j = await r.json(); } catch (e) { }
  return { ok: r.ok, status: r.status, j: j || {} };
}

async function laserSend(path, body, what) {
  const card = laser.card;
  if (!card) return;
  card.line(`${what}…`, false, true);
  let r = await laserRequest(path, body);
  if (!r.ok && /operator key/i.test(errOf(r))) {
    // No key in this browser yet, or a stale one. Ask once and retry, the way
    // the AI access button does.
    const k = prompt(errOf(r) + "\n\nEnter the operator key: open "
      + "%USERPROFILE%\\.xsphere\\operator.key on the DAQ PC.");
    if (k) {
      try { localStorage.setItem(LASER_KEY_STORE, k.trim()); } catch (e) { }
      r = await laserRequest(path, body);
    }
  }
  if (!r.ok) card.line(`${what}: ${errOf(r)}`, true, true);
  else {
    card.line(`sent: ${what}`, false, true);
    if (r.j) { laser.s = r.j; laser.up = true; paintLaser(); }
  }
  setTimeout(() => laserPoll.kick(), 300);
}

function paintLaser() {
  const card = laser.card;
  if (!card) return;
  const s = laser.s || {};
  const avail = laser.up && s.available !== false;
  const a = s.current_a, v = s.volts;
  const isOff = typeof a === "number" && a <= 1e-6;

  // Amber when the laser is emitting, grey when it is dark. Deliberately not
  // the default green: green reads as "all well", and a lit laser is a fact to
  // notice, not a reassurance.
  card.dot.className = "dot" + (avail && !isOff ? " lit" : " off");
  card.amps.textContent = typeof a === "number" ? a.toFixed(3) : "—";
  card.amps.classList.toggle("dim", !avail || isOff);
  card.volts.textContent = typeof v === "number"
    ? `${v >= 0 ? "+" : ""}${v.toFixed(2)} V` + (s.ramping ? " →" : "") : "";

  const lo = s.min_current_a ?? 0, hi = s.max_current_a ?? 2;
  const frac = typeof a === "number"
    ? Math.max(0, Math.min(1, (a - lo) / Math.max(1e-9, hi - lo))) : 0;
  card.fill.style.width = (frac * 100).toFixed(1) + "%";

  // The lock, worded and coloured like the gas valves' pneumatic_control_enabled:
  // an open lock is stated loudly, because it means the laser can be driven.
  const on = !!s.enabled;
  card.lkTxt.textContent = avail
    ? (on ? "⚠ laser control ENABLED" : "laser control locked")
    : "laser control: unavailable";
  // The header is narrow and this ellipsises; the tooltip carries the rest.
  card.lkTxt.title = avail
    ? (on ? "Laser control is ENABLED: levels can be commanded up to "
            + `${(s.limit_max_a ?? 2).toFixed(2)} A. Lock it again when done.`
          : "Laser control is locked: levels cannot be commanded. "
            + "Turning the laser OFF never needs this.")
    : (laser.why || "unavailable");
  card.lkBtn.textContent = on ? "lock" : "enable";
  card.lkBtn.setAttribute("aria-label",
    (on ? "lock" : "enable") + " laser control");
  card.lkBtn.classList.toggle("on", on);
  setDisabled(card.lkBtn, !avail);
  card.el.classList.toggle("armed", on && avail);

  card.offBtn.disabled = !avail;                  // off is never gated, ever
  // Everything that could RAISE the laser is behind the lock.
  card.goBtn.disabled = !avail || !on;
  card.input.disabled = !avail || !on;
  card.rails.textContent = avail
    ? `rails ${(s.limit_min_a ?? 0).toFixed(2)}–${(s.limit_max_a ?? 2).toFixed(2)} A`
      + ` · ${(s.slew_a_per_s ?? 2).toFixed(1)} A/s`
      + (on ? "" : " · locked")
    : "";
  if (card.input !== document.activeElement && !card.input.dataset.dirty) {
    card.input.placeholder = typeof a === "number" ? a.toFixed(2) : "1.00";
  }

  // The hazard line stays up whenever the output is not driving: that is the
  // state in which "laser off" silently means "laser at the dial".
  const out = s.output_on;
  if (avail && out === false) {
    card.warn.hidden = false;
    card.warn.textContent =
      `the generator's output is OFF, which puts MOD IN at 0 V — that is the `
      + `front-panel current (${(s.front_panel_a ?? 1).toFixed(3)} A), not laser off.`;
  } else card.warn.hidden = true;

  const notes = [...(s.notes || []), ...(avail ? [] : [laser.why || "unavailable"])];
  card.note.hidden = !notes.length;
  card.note.textContent = notes.join("  ");

  if (!avail) card.line(laser.why || "unavailable", true);
  else if (s.ramping) card.line(`ramping to ${(s.target_current_a ?? 0).toFixed(3)} A`);
  else if (isOff) card.line("off — holding −10 V");
  else card.line(`holding ${(a ?? 0).toFixed(3)} A`);

  card.meta.textContent = "Mephisto · DG822 #2";
}

const laserPoll = pollLoop(async stale => {
  const r = await getJSON(LASER_API + "/state");
  if (stale()) return 0;
  if (!r.ok || !r.j) {
    laser.up = false;
    // 404: a panel started before /laser existed. 503: it is mounted but has
    // no generator, which its own stand-in reports rather than erroring.
    laser.why = r.status === 404
      ? "laser not in this panel (restart it with --laser)"
      : `laser: ${errOf(r)}`;
  } else {
    laser.s = r.j;
    laser.up = laser.s.available !== false;
    laser.why = laser.s.reason || "";
  }
  paintLaser();
  return LASER_POLL_MS;
});
function startLaserPoll() { laserPoll.start(); }
function stopLaserPoll() { laserPoll.stop(); }

// ------------------------------------------- laser power on the DG1022Z ---
// The Mephisto's pump current, now on the DG1022Z that replaced the DG822
// (/wfg). Identical physics to the old card and identical rules — 0.1 A/V into
// MOD IN, added to the front-panel dial, so with the dial at 1.000 A:
//     -10 V = 0 A (off)   0 V = 1.0 A   +10 V = 2.0 A
// and an output that STOPS is the dial, not off. The conversion, the slew
// limiting and the enable lock all live server-side in rigol_dg1022z.laser;
// this card is amps in, amps out.
const WFG_API = ROOT + "/wfg/api";
const WFG_POLL_MS = 700;
let wlaser = { up: false, why: "", s: {}, card: null };

function makeWfgLaserCard() {
  const id = "wlaser";
  const el = document.createElement("section");
  el.className = "panel";
  el.dataset.id = id;
  el.innerHTML = `
    <div class="phead">
      <span class="dot off"></span><b>Laser power</b>
      <span class="pmeta">Mephisto &middot; DG1022Z</span>
      <span class="phx lock">
        <span class="lk-txt">laser control locked</span>
        <button class="lk-btn ghost tiny">enable</button>
      </span>
      <a class="icon" href="${ROOT}/wfg/" target="_blank" rel="noopener"
         title="open the waveform page" aria-label="open the waveform page">&#8599;</a>
      <span class="arr">
        <button class="icon a-prev" title="move earlier" aria-label="move laser earlier">&#9650;</button>
        <button class="icon a-next" title="move later" aria-label="move laser later">&#9660;</button>
        <button class="icon a-hide" title="hide" aria-label="hide laser">&#10005;</button>
      </span>
    </div>
    <div class="lz">
      <div class="lz-read"><span class="lz-a">&mdash;</span><span class="lz-u">A</span>
        <span class="lz-v"></span></div>
      <div class="lz-bar"><div class="lz-fill"></div></div>
      <button class="lz-off warn">laser OFF</button>
      <div class="lz-row">
        <span class="pair"><input type="text" class="lz-in" aria-label="laser current, amps"
          title="current in amps; Enter to ramp"><span class="u">A</span></span>
        <button class="lz-go tiny">go</button>
      </div>
      <div class="lz-row lz-mod">
        <span class="pm">&plusmn;</span>
        <span class="pair"><input type="text" class="lz-mamp"
          aria-label="modulation amplitude, amps (peak)"
          title="sine amplitude in amps, peak: 0.1 means ±0.1 A about the current"><span class="u">A</span></span>
        <span class="pair"><input type="text" class="lz-mhz"
          aria-label="modulation frequency, hertz"
          title="sine frequency in Hz, up to MOD IN's 5 kHz"><span class="u">Hz</span></span>
        <button class="lz-mgo tiny" title="start or retune the sine, with no step">sine</button>
        <button class="lz-mstop tiny" title="wind the sine down to the steady current">stop</button>
      </div>
      <div class="lz-rails sub"></div>
    </div>
    <div class="lz-wpbox">
      <div class="lz-wp"></div>
      <div class="lz-wpnote sub" hidden></div>
    </div>
    <div class="pfoot"><span class="pstat"></span></div>
    <div class="pwarn" hidden></div>
    <div class="pnote" hidden></div>`;
  const q = s => el.querySelector(s);
  const card = {
    id, kind: "wlaser", el, q, dot: q(".dot"), meta: q(".pmeta"),
    stat: q(".pstat"), warn: q(".pwarn"), note: q(".pnote"),
    amps: q(".lz-a"), volts: q(".lz-v"), fill: q(".lz-fill"),
    offBtn: q(".lz-off"), lkTxt: q(".lk-txt"), lkBtn: q(".lk-btn"),
    input: q(".lz-in"), goBtn: q(".lz-go"), rails: q(".lz-rails"), holdUntil: 0,
    mAmp: q(".lz-mamp"), mHz: q(".lz-mhz"), mGo: q(".lz-mgo"), mStop: q(".lz-mstop"),
  };
  card.line = (msg, isErr, hold) => {
    if (!hold && Date.now() < card.holdUntil) return;
    card.stat.textContent = msg || "";
    card.stat.title = msg || "";
    card.stat.classList.toggle("err", !!isErr);
    if (hold) card.holdUntil = Date.now() + 4000;
  };
  watch(card.input);
  card.offBtn.onclick = () => wfgLaserSend("off", {}, "laser off");
  card.lkBtn.onclick = () =>
    wfgLaserSend(wlaser.s.enabled ? "disable" : "enable", {},
                 wlaser.s.enabled ? "lock laser control" : "enable laser control");
  const go = () => {
    const a = parseExpr(card.input.value);
    if (!isFinite(a)) { card.line("current must be a number", true, true); return; }
    wfgLaserSend("current", { amps: a }, `set ${a} A`);
  };
  card.goBtn.onclick = go;
  card.input.addEventListener("keydown", e => { if (e.key === "Enter") go(); });

  // The sine: the generator's own, started from the present level and grown
  // without a step (rigol_dg1022z.laser.modulate). Empty boxes take what is
  // running, or the placeholder.
  watch(card.mAmp);
  watch(card.mHz);
  const sine = () => {
    const m = (wlaser.s || {}).modulation || {};
    const a = card.mAmp.value.trim() ? parseExpr(card.mAmp.value)
      : (m.target_amplitude_a || parseFloat(card.mAmp.placeholder));
    const f = card.mHz.value.trim() ? parseExpr(card.mHz.value)
      : (m.target_frequency_hz || parseFloat(card.mHz.placeholder));
    if (!isFinite(a) || a <= 0) { card.line("amplitude must be a positive number", true, true); return; }
    if (!isFinite(f) || f <= 0) { card.line("frequency must be a positive number", true, true); return; }
    wfgLaserSend("modulate", { amps: a, hz: f }, `sine ±${a} A at ${f} Hz`);
  };
  card.mGo.onclick = sine;
  for (const box of [card.mAmp, card.mHz])
    box.addEventListener("keydown", e => { if (e.key === "Enter") sine(); });
  card.mStop.onclick = () => wfgLaserSend("unmodulate", {}, "stop the modulation (sine or noise)");

  // The IR waveplate (PRM1-Z8 on KDC101 27006288, before a PBS): the IR alone, where the current above sets
  // green and IR together. The same controls as the Laser power tab (static/waveplate.js).
  card.wpNote = q(".lz-wpnote");
  card.wp = window.makeWaveplate
    ? window.makeWaveplate(q(".lz-wp"), { api: LASERPOWER_API, onState: () => wpPoll.kick() }) : null;

  q(".a-prev").onclick = () => moveId(id, -1, [...panels.keys()]);
  q(".a-next").onclick = () => moveId(id, +1, [...panels.keys()]);
  q(".a-hide").onclick = () => hideId(id);
  panels.set(id, card);
  wlaser.card = card;
  return card;
}

// The waveplate row's own poll: the Laser power tab's state (xsphere_daq/laserpower.py).
const LASERPOWER_API = ROOT + "/laserpower/api";
const wpPoll = pollLoop(async stale => {
  const card = wlaser.card;
  if (!card || !card.wp) return 0;
  const r = await getJSON(`${LASERPOWER_API}/state`);
  if (stale()) return 0;
  const box = card.wp && card.el.querySelector(".lz-wp");
  if (!r.ok || !r.j || !r.j.waveplate) {
    box.hidden = true;
    card.wpNote.hidden = false;
    card.wpNote.textContent = r.status === 404
      ? "IR waveplate: restart the panel to mount the Laser power tab"
      : `IR waveplate: ${errOf(r)}`;
    return 3000;
  }
  box.hidden = false;
  card.wpNote.hidden = true;
  card.wp.paint(r.j);
  return r.j.waveplate.moving ? 300 : 1000;
});
function startWpPoll() { wpPoll.start(); }
function stopWpPoll() { wpPoll.stop(); }

async function wfgLaserSend(path, body, what) {
  const card = wlaser.card;
  if (!card) return;
  card.line(`${what}…`, false, true);
  const r = await request(`${WFG_API}/laser/${path}`, body || {});
  if (!r.ok) card.line(`${what}: ${errOf(r)}`, true, true);
  else {
    card.line(`sent: ${what}`, false, true);
    if (r.j) { wlaser.s = r.j; wlaser.up = true; paintWfgLaser(); }
  }
  setTimeout(() => wfgLaserPoll.kick(), 300);
}

function paintWfgLaser() {
  const card = wlaser.card;
  if (!card) return;
  const s = wlaser.s || {};
  // CH1 handed to the /wfg page (its Release button): the card drives nothing.
  const released = !!s.released;
  const avail = wlaser.up && s.available !== false && !released;
  const a = s.current_a, v = s.volts;
  const isOff = typeof a === "number" && a <= 1e-6;
  const on = !!s.enabled;

  // Amber when emitting, grey when dark: a lit laser is a fact to notice, not
  // a reassurance, so deliberately not the default green.
  card.dot.className = "dot" + (avail && !isOff ? " lit" : " off");
  const m = s.modulation || {};
  const modOn = !!m.on;
  const modWanted = (m.target_amplitude_a || 0) > 0;
  card.amps.textContent = typeof a === "number" ? a.toFixed(3) : "—";
  card.amps.classList.toggle("dim", !avail || isOff);
  card.volts.textContent = typeof v === "number"
    ? (modOn ? (m.kind === "noise" ? `noise ±${(m.amplitude_a * 1000).toFixed(1)} mA` + (m.noise && m.noise.rms_a ? ` (${(m.noise.rms_a * 1000).toFixed(1)} rms)` : "") + " · " : `±${(m.amplitude_a * 1000).toFixed(1)} mA · ${m.frequency_hz} Hz · `) : "")
      + `${v >= 0 ? "+" : ""}${v.toFixed(2)} V` + (s.ramping ? " →" : "") : "";

  const lo = s.limit_min_a ?? 0, hi = s.limit_max_a ?? 2;
  const frac = typeof a === "number"
    ? Math.max(0, Math.min(1, (a - lo) / Math.max(1e-9, hi - lo))) : 0;
  card.fill.style.width = (frac * 100).toFixed(1) + "%";

  card.lkTxt.textContent = avail
    ? (on ? "⚠ laser control ENABLED" : "laser control locked")
    : released ? "CH1 released to the /wfg page" : "laser control: unavailable";
  card.lkTxt.title = avail
    ? (on ? `Enabled: levels can be commanded up to ${hi.toFixed(2)} A.`
          : "Locked: levels cannot be commanded. Laser OFF never needs this.")
    : (wlaser.why || "unavailable");
  card.lkTxt.classList.toggle("warn", on && avail);
  card.lkBtn.textContent = on ? "lock" : "enable";
  card.lkBtn.classList.toggle("on", on);
  setDisabled(card.lkBtn, !avail);
  card.el.classList.toggle("armed", on && avail);

  card.offBtn.disabled = !avail;              // off is never gated
  // The steady current does not move under a sine: stop it first.
  card.goBtn.disabled = !avail || !on || modOn || modWanted;
  card.input.disabled = !avail || !on || modOn || modWanted;
  if (card.input !== document.activeElement && !card.input.dataset.dirty) {
    card.input.placeholder = typeof a === "number" ? a.toFixed(2) : "1.00";
  }
  card.mGo.disabled = !avail || !on;          // a sine raises: behind the lock
  card.mAmp.disabled = card.mHz.disabled = !avail || !on;
  card.mStop.disabled = !avail || !(modOn || modWanted);   // never gated
  card.mGo.classList.toggle("on", modOn);
  if (card.mAmp !== document.activeElement && !card.mAmp.dataset.dirty)
    card.mAmp.placeholder = modOn ? m.amplitude_a.toFixed(3) : "0.10";
  if (card.mHz !== document.activeElement && !card.mHz.dataset.dirty)
    card.mHz.placeholder = modOn && m.frequency_hz ? String(m.frequency_hz) : "100";
  card.rails.textContent = avail
    ? `rails ${lo.toFixed(2)}–${hi.toFixed(2)} A · ${(s.slew_a_per_s ?? 2).toFixed(1)} A/s`
      + ` · dial ${(s.front_panel_a ?? 1).toFixed(3)} A` + (on ? "" : " · locked")
    : "";

  if (avail && s.output_on === false) {
    card.warn.hidden = false;
    card.warn.textContent =
      `CH1's output is OFF, which puts MOD IN at 0 V — that is the front-panel `
      + `current (${(s.front_panel_a ?? 1).toFixed(3)} A), not laser off.`;
  } else card.warn.hidden = true;

  const notes = [...(s.notes || []), ...(avail || released ? [] : [wlaser.why || "unavailable"])];
  card.note.hidden = !notes.length;
  card.note.textContent = notes.join("  ");

  if (released) card.line("CH1 released: reserve it on the /wfg page", true);
  else if (!avail) card.line(wlaser.why || "unavailable", true);
  else if (s.ramping && (modOn || modWanted))
    card.line(modWanted ? `sine → ±${(m.target_amplitude_a * 1000).toFixed(1)} mA`
                        : "winding the sine down");
  else if (s.ramping) card.line(`ramping to ${(s.target_current_a ?? 0).toFixed(3)} A`);
  else if (modOn) card.line(`sine ${(m.trough_a ?? 0).toFixed(3)}–${(m.peak_a ?? 0).toFixed(3)} A`
                            + ` at ${m.frequency_hz} Hz`);
  else if (isOff) card.line("off — holding −10 V");
  else card.line(`holding ${(a ?? 0).toFixed(3)} A`);
}

const wfgLaserPoll = pollLoop(async stale => {
  const r = await getJSON(`${WFG_API}/laser`);
  if (stale()) return 0;
  if (!r.ok || !r.j) {
    wlaser.up = false;
    wlaser.why = r.status === 404
      ? "DG1022Z not in this panel (restart it with --wfg)"
      : `laser: ${errOf(r)}`;
  } else {
    wlaser.s = r.j;
    wlaser.up = wlaser.s.available !== false;
    wlaser.why = wlaser.s.reason || "";
  }
  paintWfgLaser();
  return WFG_POLL_MS;
});
function startWfgLaserPoll() { wfgLaserPoll.start(); }
function stopWfgLaserPoll() { wfgLaserPoll.stop(); }

// ------------------------------------------- acquire: every camera at once --
// Timelapse all (quick rates), record all, and one line on the always-on
// archive, all through the dock's /all and /archive routes (camera_dock
// webapp.AllCameras, archive.py). A panel started before those routes existed
// answers 404: the card then says to restart the panel and stays inert.
// The Timelapse page (static/timelapse.html) has the full controls.
const ALL_API = CAM_BASE + "/all";
const ACQ_POLL_MS = 2000;
const TL_PRESETS = [[1, "1 Hz"], [5, "0.2 Hz"], [10, "0.1 Hz"], [60, "1/min"]];
const TIMELAPSE_URL = ROOT + "/static/timelapse.html";
// Record all (xsphere_daq/acquire.py): every camera and the scope's enabled
// channels into <day>/<base name>/<N> on the data drive, N counted for you.
// A panel started before it answers 404: the button then records the cameras
// only, into recordings/, as before.
const ACQ_API = ROOT + "/acquire/api";
const ACQ_BASE_KEY = "xsphere.dashboard.acqBase";
let acq = { up: null, s: null, card: null, polledAt: 0, tick: null,
            named: null, a: null };

const plural = (n, w) => `${n} ${w}${n === 1 ? "" : "s"}`;

function fmtClock(s) {
  s = Math.max(0, Math.floor(s));
  const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, x = s % 60;
  const p = n => String(n).padStart(2, "0");
  return h ? `${h}:${p(m)}:${p(x)}` : `${m}:${p(x)}`;
}
function fmtEvery(s) {
  if (s >= 60 && s % 60 === 0) return s === 60 ? "1/min" : `every ${s / 60} min`;
  if (s <= 1) return "1 Hz";
  return `every ${+s.toFixed(2)} s`;
}
/** "5", "5 s", "2 min", "0.2 Hz" -> seconds, or NaN. */
function parseEvery(txt) {
  const m = /^\s*([0-9]*\.?[0-9]+)\s*(s|sec|m|min|h|hz)?\s*$/i.exec(txt || "");
  if (!m) return NaN;
  const v = parseFloat(m[1]), u = (m[2] || "s").toLowerCase();
  if (u === "hz") return v > 0 ? 1 / v : NaN;
  return v * (u === "h" ? 3600 : u === "m" || u === "min" ? 60 : 1);
}
function fmtTB(gb) {
  return gb >= 1000 ? `${(gb / 1000).toFixed(2)} TB` : `${Math.round(gb)} GB`;
}

function makeAcqPanel() {
  const id = "acq";
  const el = document.createElement("section");
  el.className = "panel acq";
  el.dataset.id = id;
  el.innerHTML = `
    <div class="phead">
      <span class="dot off"></span><b>Acquire</b>
      <span class="pmeta">every camera at once</span>
      <button class="icon q-open" title="open the Timelapse page (archive, timelapse, storage)"
              aria-label="open the Timelapse page">&#8599;</button>
      <span class="arr">
        <button class="icon a-prev" title="move earlier" aria-label="move Acquire earlier">&#9650;</button>
        <button class="icon a-next" title="move later" aria-label="move Acquire later">&#9660;</button>
        <button class="icon a-hide" title="hide" aria-label="hide Acquire">&#10005;</button>
      </span>
    </div>
    <div class="qgrid">
      <label>timelapse</label>
      <span class="qrow">${TL_PRESETS.map(([s, t]) =>
        `<button class="ghost tiny q-rate" data-s="${s}"
                 title="timelapse every camera at ${t} (into captures/, never reduced)">${t}</button>`).join("")}
        <input type="text" class="q-every" placeholder="… s" aria-label="custom timelapse interval"
               title="a custom interval: 5, 30 s, 2 min, 0.5 Hz; Enter starts">
        <button class="warn tiny q-tlstop" hidden title="stop the timelapse-all">&#9632; stop</button>
      </span>
      <label>tag</label>
      <span class="qrow"><input type="text" class="q-tag" placeholder="optional: names the folder"
             aria-label="timelapse folder tag" spellcheck="false"></span>
      <label>record</label>
      <span class="qrow"><input type="text" class="q-base" placeholder="base name, e.g. krypton"
             aria-label="base folder name for record all" spellcheck="false"
             title="each recording goes into &lt;day&gt;/&lt;base name&gt;/1, then /2, ... on the data drive; Enter starts">
        <button class="tiny q-rec"
             title="record every camera and the scope's enabled channels">&#9679; record all</button>
        <span class="q-recinfo"></span></span>
    </div>
    <div class="qline q-recline"></div>
    <div class="qline q-tl"></div>
    <div class="qline q-arch" role="button" tabindex="0"
         title="the always-on archive: open the Timelapse page"></div>
    <div class="pfoot"><span class="pstat"></span></div>
    <div class="pnote" hidden></div>`;
  const q = s => el.querySelector(s);
  const p = { id, el, kind: "acq", label: "Acquire", dot: q(".dot"), q,
              stat: q(".pstat"), note: q(".pnote"), holdUntil: 0,
              rates: [...el.querySelectorAll(".q-rate")], every: q(".q-every"),
              tag: q(".q-tag"), tlstop: q(".q-tlstop"), rec: q(".q-rec"),
              recinfo: q(".q-recinfo"), tl: q(".q-tl"), arch: q(".q-arch"),
              base: q(".q-base"), recline: q(".q-recline") };
  p.line = (msg, isErr, hold) => {
    if (!hold && Date.now() < p.holdUntil) return;
    p.stat.textContent = msg || "";
    p.stat.title = msg || "";
    p.stat.classList.toggle("err", !!isErr);
    if (hold) p.holdUntil = Date.now() + 5000;
  };
  for (const b of p.rates) b.onclick = () => acqTimelapse(Number(b.dataset.s));
  p.every.addEventListener("keydown", ev => {
    if (ev.key !== "Enter") return;
    ev.preventDefault();
    const s = parseEvery(p.every.value);
    if (!(s >= 1)) { p.line("interval: at least 1 s (5, 30 s, 2 min, 0.5 Hz)", true, true); return; }
    acqTimelapse(s);
  });
  p.tlstop.onclick = acqTimelapseStop;
  p.rec.onclick = acqRecord;
  try { p.base.value = localStorage.getItem(ACQ_BASE_KEY) || ""; } catch (e) { }
  p.base.addEventListener("input", () => {
    try { localStorage.setItem(ACQ_BASE_KEY, p.base.value.trim()); } catch (e) { }
    acqPoll.kick();                // the line under it says where Record will go
  });
  p.base.addEventListener("keydown", ev => {
    if (ev.key !== "Enter") return;
    ev.preventDefault();
    if (!(acq.a && acq.a.phase === "recording")) acqRecord();
  });
  const openPage = () => openFull("timelapse", TIMELAPSE_URL);
  q(".q-open").onclick = openPage;
  p.arch.onclick = openPage;
  p.arch.onkeydown = ev => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); openPage(); } };
  q(".a-prev").onclick = () => moveId(id, -1, [...panels.keys()]);
  q(".a-next").onclick = () => moveId(id, +1, [...panels.keys()]);
  q(".a-hide").onclick = () => hideId(id);
  // A saved arrangement from before this card would put it last: it belongs
  // on top, where taking data is one click.
  if (pref.order.length && !pref.order.includes(id)) pref.order.unshift(id);
  acq.card = p;
  panels.set(id, p);
  setAcqEnabled(false);
  return p;
}

function setAcqEnabled(on) {
  const p = acq.card;
  if (!p) return;
  for (const b of [...p.rates, p.every, p.tag, p.tlstop, p.rec, p.base]) {
    if (!b.dataset.busy) b.disabled = !on;
  }
}

async function acqTimelapse(seconds) {
  const p = acq.card, s = acq.s;
  if (!p || !s) return;
  const tl = s.timelapse || {};
  if (tl.running && tl.run) {
    if (Math.abs(tl.run.interval_s - seconds) < 1e-6) { p.line(`already ${fmtEvery(seconds)}`, false, true); return; }
    if (!confirm(`Restart the timelapse-all at ${fmtEvery(seconds)}?\n\n`
               + "The current one stops (its frames are kept) and a new folder starts.")) return;
    const r = await request(`${ALL_API}/timelapse/stop`);
    if (!r.ok) { p.line(`stop: ${errOf(r)}`, true, true); return; }
  }
  const q = new URLSearchParams({ interval: String(seconds), tag: p.tag.value.trim(),
                                  fmt: "png", scale: "view", resolution: "full" });
  for (const b of p.rates) { b.disabled = true; b.dataset.busy = "1"; }
  const r = await request(`${ALL_API}/timelapse/start?${q}`);
  for (const b of p.rates) delete b.dataset.busy;
  if (!r.ok) { p.line(`timelapse: ${errOf(r)}`, true, true); acqPoll.kick(); return; }
  const j = r.j, bits = [];
  bits.push(j.started.length ? `timelapse ${fmtEvery(seconds)} on ${j.started.length} camera${j.started.length === 1 ? "" : "s"}`
                             : "no camera started");
  if (j.already_running.length) bits.push(`${j.already_running.join(", ")}: own timelapse, left alone`);
  const failed = Object.entries(j.failed || {});
  if (failed.length) bits.push(failed.map(([n, e]) => `${n}: ${e}`).join("; "));
  p.line(bits.join(" · "), !j.started.length || failed.length > 0, true);
  p.every.value = "";
  acqPoll.kick();
}

async function acqTimelapseStop() {
  const p = acq.card, tl = acq.s && acq.s.timelapse;
  if (!p || !tl) return;
  const n = (tl.capturing || []).length;
  if (!confirm(`Stop the timelapse-all on ${n} camera${n === 1 ? "" : "s"}?\n\nFrames already saved are kept.`)) return;
  const r = await request(`${ALL_API}/timelapse/stop`);
  if (!r.ok) p.line(`stop: ${errOf(r)}`, true, true);
  else p.line(`timelapse stopped on ${Object.keys(r.j.stopped || {}).length} cameras`, false, true);
  acqPoll.kick();
}

async function acqNamedRecord() {
  const p = acq.card, a = acq.a;
  if (!p || !a) return;
  if (a.phase === "finalizing") { p.line("still finalizing the last recording: a moment", false, true); return; }
  const recording = a.phase === "recording";
  const base = p.base.value.trim();
  if (!recording && !base) {
    p.line("type a base name first (e.g. krypton)", true, true);
    p.base.focus();
    return;
  }
  p.rec.disabled = true;
  p.rec.dataset.busy = "1";
  let r;
  if (recording) {
    r = await request(`${ACQ_API}/stop`);
    if (r.ok) p.line(`stopped ${r.j.run.rel}: finalizing the files`, false, true);
  } else {
    // The scope records at what its card shows (rate, record length); the
    // card's own Start is not involved. Unreadable: the server's last.
    const body = { base };
    if (scope && scope.rate) {
      const rate = Number(scope.rate.value.trim()), bits = Number(scope.bits.value.trim());
      if (rate > 0 && Number.isInteger(bits) && bits >= 2 && bits <= 25) body.scope = { rate, bits };
    }
    r = await request(`${ACQ_API}/start`, body);
    if (r.ok) {
      const run = r.j.run, sc = run.scope || {};
      const what = [plural(Object.keys(run.cameras || {}).length, "camera")];
      if (sc.started) what.push(`scope ${(sc.channels || []).join(", ")}`);
      const bits = [`recording ${what.join(" + ")} → ${run.rel}`];
      const sk = Object.entries(run.skipped || {});
      if (sk.length) bits.push("not recording: " + sk.map(([k, v]) => `${k} (${v})`).join("; "));
      p.line(bits.join(" · "), sk.length > 0, true);
    }
  }
  delete p.rec.dataset.busy;
  p.rec.disabled = !acq.up;
  if (!r.ok) p.line(`record: ${errOf(r)}`, true, true);
  acqPoll.kick();
  refresh();                       // tiles show REC at once
}

async function acqRecord() {
  if (acq.named) return acqNamedRecord();
  const p = acq.card, rec = acq.s && acq.s.record;
  if (!p || !rec) return;
  p.rec.disabled = true;
  p.rec.dataset.busy = "1";
  let r;
  if (rec.running) {
    const n = rec.recording.length;
    if (!confirm(`Stop recording on ${n} camera${n === 1 ? "" : "s"}?\n\nEach file is finalized as it stops.`)) {
      delete p.rec.dataset.busy; p.rec.disabled = false; return;
    }
    r = await request(`${ALL_API}/record/stop`);
    if (r.ok) p.line(`stopped ${Object.keys(r.j.stopped || {}).length} recordings; finalizing`, false, true);
  } else {
    r = await request(`${ALL_API}/record/start`);
    if (r.ok) {
      const j = r.j, bits = [`recording ${j.started.length} camera${j.started.length === 1 ? "" : "s"}`];
      const busy = Object.keys(j.busy || {}), failed = Object.entries(j.failed || {});
      if (busy.length) bits.push(`${busy.join(", ")} busy`);
      if (failed.length) bits.push(failed.map(([n, e]) => `${n}: ${e}`).join("; "));
      p.line(bits.join(" · "), !j.started.length || failed.length > 0, true);
    }
  }
  delete p.rec.dataset.busy;
  p.rec.disabled = !acq.up;
  if (!r.ok) p.line(`record: ${errOf(r)}`, true, true);
  acqPoll.kick();
  refresh();                       // tiles show REC at once
}

function paintAcqNamed() {
  const p = acq.card, a = acq.a;
  if (!p || !a) return;
  const run = a.run, phase = a.phase;
  const on = phase === "recording", fin = phase === "finalizing";
  p.base.hidden = false;
  p.el.classList.toggle("recording", on);
  p.rec.classList.toggle("warn", on);
  if (!p.base.dataset.busy) p.base.disabled = on || fin || !acq.up;
  if (!p.rec.dataset.busy) p.rec.disabled = fin || !acq.up;
  if (on) {
    const el = (run.elapsed_s || 0) + (Date.now() - acq.polledAt) / 1000;
    p.rec.innerHTML = `&#9632; stop &middot; ${fmtClock(el)}`;
    p.rec.title = `stop recording ${run.rel}`;
  } else if (fin) {
    p.rec.innerHTML = "finalizing&hellip;";
    p.rec.title = "the camera files are being finalized and the scope is finishing its last record";
  } else {
    p.rec.innerHTML = "&#9679; record all";
    p.rec.title = "record every camera and the scope's enabled channels into the folder below";
  }
  const others = ((acq.s && acq.s.record && acq.s.record.others) || []).length;
  p.recinfo.textContent = others ? `${others} other recording${others === 1 ? "" : "s"}` : "";
  let bits = [], cls = "";
  const tips = [];
  if (run && (on || fin)) {
    const cams = Object.values(run.cameras || {}), sc = run.scope || {};
    bits.push(`${on ? "REC" : "finalizing"} ${run.rel}`);
    bits.push(plural(cams.length, "camera"));
    if (fin) {
      const enc = cams.filter(c => c.rec_state && c.rec_state !== "idle").length;
      if (enc) bits.push(`${enc} encoding`);
    }
    if (sc.started) {
      const left = sc.record_left_s != null ? ` (${fmtSec(sc.record_left_s)} left)` : "";
      bits.push(`scope ${(sc.channels || []).join(", ")}: ${plural(sc.files || 0, "file")}`
                + (sc.finishing ? `, finishing its record${left}` : ""));
    }
    cls = on ? "on" : "";
    tips.push(run.folder || "");
  } else {
    if (run && phase === "done") {
      bits.push(`saved ${run.rel}: ${plural(run.n_files || 0, "file")}, ${fmtBytes(run.bytes)}`);
      tips.push(run.folder || "");
    }
    const nx = a.next;
    if (nx && nx.rel) bits.push(`next → ${nx.rel}`);
    else if (nx && nx.error) { bits.push(nx.error); cls = "err"; }
    else bits.push(`into ${a.today}/<base name>/1, 2, …`);
    // What the scope will record at: its card's settings. A long record is
    // what Stop waits for, so say how long one is.
    if (!run || phase === "done") {
      const rate = scope && scope.rate ? Number(scope.rate.value) : NaN;
      const nb = scope && scope.bits ? Number(scope.bits.value) : NaN;
      if (rate > 0 && Number.isInteger(nb)) bits.push(`scope ${fmtRateHz(rate)}, ${fmtSec(2 ** nb / rate)} records`);
    }
    if (!run) tips.push(a.root || "");
  }
  if (run) {
    const sk = Object.entries(run.skipped || {});
    if (sk.length) {
      bits.push("not recording: " + sk.map(([k]) => k).join(", "));
      tips.push(...sk.map(([k, v]) => `${k}: ${v}`));
      if (cls !== "err") cls = "warn";
    }
    if ((run.warnings || []).length) {
      tips.push(...run.warnings);
      if (cls !== "err") cls = "warn";
    }
  }
  p.recline.textContent = bits.join(" · ");
  p.recline.className = "qline q-recline " + cls;
  p.recline.title = tips.filter(Boolean).join("\n");
}

function paintAcqRec() {
  if (acq.named) return paintAcqNamed();
  const p = acq.card, rec = acq.s && acq.s.record;
  if (!p || !rec) return;
  p.base.hidden = acq.named === false;
  if (acq.named === false) {
    p.recline.textContent = "record all into <day>/<base name>/N, with the scope: after a panel restart";
    p.recline.className = "qline q-recline";
  }
  const on = !!rec.running;
  p.el.classList.toggle("recording", on);
  p.rec.classList.toggle("warn", on);
  if (on) {
    const el = (rec.elapsed_s || 0) + (Date.now() - acq.polledAt) / 1000;
    p.rec.innerHTML = `&#9632; stop &middot; ${fmtClock(el)}`;
    p.rec.title = `stop the recording on ${rec.recording.join(", ")}`;
  } else {
    p.rec.innerHTML = "&#9679; record all";
    p.rec.title = "record every connected camera (into recordings/)";
  }
  const bits = [];
  if (on) bits.push(`${rec.recording.length} camera${rec.recording.length === 1 ? "" : "s"}`);
  if ((rec.others || []).length) bits.push(`${rec.others.length} other recording${rec.others.length === 1 ? "" : "s"}`);
  p.recinfo.textContent = bits.join(" · ");
}

function paintAcq() {
  const p = acq.card;
  if (!p) return;
  if (acq.up === false) {
    p.dot.className = "dot off";
    p.note.hidden = false;
    p.note.textContent = "Timelapse all, record all and the always-on archive are new: "
                       + "restart the panel to get them.";
    p.tl.textContent = "";
    p.arch.textContent = "";
    return;
  }
  const s = acq.s;
  if (!s) return;
  p.note.hidden = true;
  const tl = s.timelapse || {}, a = s.archive || {}, rec = s.record || {};
  // timelapse
  const cur = tl.running && tl.run ? tl.run.interval_s : null;
  for (const b of p.rates) b.classList.toggle("sel", cur !== null && Math.abs(Number(b.dataset.s) - cur) < 1e-6);
  p.tlstop.hidden = !tl.running;
  const tbits = [];
  if (tl.running) {
    const caps = Object.values(tl.cameras || {}).filter(c => c.state === "capturing");
    const taken = caps.map(c => c.taken || 0);
    const total = Object.keys(tl.cameras || {}).length;
    tbits.push(`timelapse ${fmtEvery(cur)} · ${tl.capturing.length}${total > tl.capturing.length ? " of " + total : ""} cameras`);
    if (taken.length) {
      const lo = Math.min(...taken), hi = Math.max(...taken);
      tbits.push(`${lo}${hi !== lo ? "–" + hi : ""} frame${hi === 1 ? "" : "s"}`);
    }
    const dir = (tl.run.dir || "").split(/[\\/]/).pop();
    if (dir) tbits.push(dir);
  }
  if ((tl.others || []).length) tbits.push(`${tl.others.length} camera${tl.others.length === 1 ? "" : "s"} in a timelapse of ${tl.others.length === 1 ? "its" : "their"} own`);
  p.tl.textContent = tbits.join(" · ");
  p.tl.classList.toggle("on", !!tl.running);
  p.tl.title = tl.running ? (tl.run.dir || "") : "";
  // record
  paintAcqRec();
  // archive, one line
  let txt, cls = "";
  if (!a.available) { txt = "archive: off in this server"; cls = "warn"; }
  else if (!a.running) { txt = `archive not running: ${a.paused || "stopped"}`; cls = "err"; }
  else if (!a.enabled) { txt = "archive OFF (switched off on the Timelapse page)"; cls = "warn"; }
  else if (a.paused) { txt = `archive PAUSED: ${a.paused}`; cls = "err"; }
  else {
    const c = a.counts || {};
    const bits = [`archive on · ${a.rate_hz >= 1 ? a.rate_hz + " Hz" : fmtEvery(a.interval_s)}`];
    bits.push(`${c.archiving || 0} archiving`);
    if (c.superseded) bits.push(`${c.superseded} superseded`);
    const errs = (a.cameras || []).reduce((n, x) => n + (x.errors || 0), 0);
    if (errs) { bits.push(`${errs} errors`); cls = "warn"; }
    if (a.disk) bits.push(`${(a.root || "").slice(0, 2)} ${fmtTB(a.disk.free_gb)} free`);
    txt = bits.join(" · ");
  }
  p.arch.textContent = txt;
  p.arch.className = "qline q-arch " + cls;
  const named = acq.a && acq.a.phase === "recording";
  p.dot.className = "dot " + (rec.running || named ? "rec" : cls === "err" ? "warn" : a.running && a.enabled ? "" : "off");
}

const acqPoll = pollLoop(async stale => {
  const r = await getJSON(ALL_API + "/status");
  if (stale()) return 0;
  if (r.status === 404) {
    acq.up = false;
    setAcqEnabled(false);
    paintAcq();
    return 30000;                  // needs a panel restart: ask again only slowly
  } else if (r.ok && r.j && r.j.archive) {
    acq.up = true;
    acq.s = r.j;
    // Record all into a named folder (acquire.py); ?base says where it goes.
    const base = acq.card ? acq.card.base.value.trim() : "";
    const ra = await getJSON(`${ACQ_API}/status` + (base ? `?base=${encodeURIComponent(base)}` : ""));
    if (stale()) return 0;
    if (ra.status === 404) acq.named = false;
    else if (ra.ok && ra.j && ra.j.phase) { acq.named = true; acq.a = ra.j; }
    acq.polledAt = Date.now();
    setAcqEnabled(true);
  } else {
    // No reply: keep the last picture, lock the buttons.
    setAcqEnabled(false);
    if (acq.card) acq.card.line(errOf(r), true);
  }
  paintAcq();
  return ACQ_POLL_MS;
});
function startAcqPoll() {
  acqPoll.start();
  // The record button's clock runs between polls.
  if (!acq.tick) acq.tick = setInterval(() => {
    if ((acq.s && acq.s.record && acq.s.record.running) || (acq.a && acq.a.phase === "recording")) paintAcqRec();
  }, 1000);
}
function stopAcqPoll() {
  acqPoll.stop();
  if (acq.tick) { clearInterval(acq.tick); acq.tick = null; }
}

// ------------------------------------------------------------------ boot --
// CH1 only: it is the nebulizer. CH2 is the chopper's external reference and
// lives on the chopper card, which drives it through /chopper (and CH2's 0-5 V
// reservation); the generator page has both channels in full.
// Default order: the two cards without time plots first, then every card with
// one, so the plot column runs unbroken down the side. Acquire (timelapse all,
// record all, the archive) goes above them all: taking data is one click.
makeAcqPanel();
makeRigolPanel(1);
// The laser's generator is the DG1022Z (/wfg) since 2026-11-03. The DG822 that
// used to drive it is off the bench, so makeLaserCard() is deliberately NOT
// called: a second, permanently-unavailable "Laser power" card is noise. Its
// page is still mounted at /laser if that generator ever comes back.
makeWfgLaserCard();
makeScopePanel();
makeChopperPanel();              // no time plot, so the plot column stays unbroken
makeTiptiltPanel();              // the tip-tilt pickoff QPD: where the IR points
makeImgQpdPanel();               // the imaging beam's QPD (K-Cube 69254669), green
makePressureCard();
makeSlowPanels();
new ResizeObserver(() => paintSparks()).observe(panelsEl);   // plots follow the column
rigolUp = null;                  // force the first paint: fail closed until it answers
setRigolEnabled(false, "waiting for the generator");
chopperUp = null;                // the same: fail closed until it answers
setChopperEnabled(false, "waiting for the chopper");
if (pref.sideShut) setSideShut(true);
relayoutAll();
refresh();
// Viewed from another machine: once the extra stream ports answer, move any
// stream that started before they did onto its own port.
findStreamPorts().then(moved => {
  if (!moved) return;
  for (const t of tiles.values()) {
    if (t.streaming) { t.streaming = false; syncStream(t); }
  }
});
