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
 * cards: generator CH1 (the nebulizer), a small bench scope, and the
 * slow-control cards. Everything else (ROI, recording limits, arbitrary
 * waveforms, streaming, PID gains, interlocks, the sequencer) stays on the full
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
const SCOPE_RUN_MS = 150;        // trace refresh while the scope is running
const SCOPE_IDLE_MS = 1000;      // ... and while it is stopped
const SCOPE_STATUS_MS = 2000;    // channels, and whether another mode holds it
const SLOW_POLL_MS = 1500;       // slow control's own GUIs refresh at ~1.5 s
const POLL_MS = 2000;            // camera roster — the shell's cadence
const RIGOL_POLL_MS = 1000;      // the generator page's own cadence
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
      : (stale ? "cannot reach the camera dock" : "looking for cameras…");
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
  if (want && !t.streaming) {
    t.img.src = `${camUrl(t.name)}/stream?e=${++t.epoch}`;
    t.streaming = true;
  } else if (!want && t.streaming) {
    t.img.removeAttribute("src");
    t.streaming = false;
  }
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
      <span class="arr">
        <button class="icon a-prev" title="move earlier">&#9664;</button>
        <button class="icon a-next" title="move later">&#9654;</button>
        <button class="icon a-hide" title="hide this camera">&#10005;</button>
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
    </div>`;
  const q = s => el.querySelector(s);
  q(".name").textContent = name;
  // Four tiles carry identical buttons; name the camera for a screen reader.
  q(".t-pin").setAttribute("aria-label", `${name}: keep the controls open`);
  q(".t-open").setAttribute("aria-label", `${name}: open the full camera page`);
  q(".a-prev").setAttribute("aria-label", `move ${name} earlier`);
  q(".a-next").setAttribute("aria-label", `move ${name} later`);
  q(".a-hide").setAttribute("aria-label", `hide ${name}`);
  const t = {
    id, name, el, img: q("img"), dot: q(".dot"), stat: q(".tstat"),
    recBtn: q(".t-rec"), pinBtn: q(".t-pin"), noimg: q(".noimg:not(.popnote)"),
    popNote: q(".popnote"), rows: q(".ctlrows"), msg: q(".cmsg"),
    info: null, caps: null, capsAt: 0, ctlSig: "", ctl: {},
    aspect: 4 / 3, streaming: false, epoch: 0, hover: false, stalled: false,
    popped: false,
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
  for (const c of list) {
    let t = tiles.get("cam:" + c.name);
    if (!t) { t = makeTile(c.name); relayout = true; }
    if (updateTile(t, c)) relayout = true;
  }
  if (relayout) { paintHiddenList(); layout(); }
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
    <div class="pfoot">
      <button class="apply" disabled>apply</button>
      <button class="revert ghost tiny" disabled>revert</button>
      <span class="pstat"></span>
    </div>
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
}
function stopAllPolls() { stopRigolPoll(); stopScopePoll(); stopSlowPoll(); }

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

// ------------------------------------------------------------------ scope --
// A small bench scope over the PicoScope's triggered-sweep API — the calls its
// own page makes: run / single / stop, time/div, the trigger, and each input's
// on/off and range. The trace is the min/max envelope the scope sends per bin.
// Streaming, DAQ runs, recording and its generator stay on the scope page.
const SCOPE_CH = ["A", "B", "C", "D", "E", "F", "G", "H"];
const SCOPE_COLORS = ["#55ccff", "#ffdd66", "#ff8866", "#88ff88",
                      "#cc99ff", "#66cccc", "#ffaa88", "#aaaaff"];   // scope.js COLORS
const SCOPE_RANGES = ["R_10MV", "R_20MV", "R_50MV", "R_100MV", "R_200MV", "R_500MV",
                      "R_1V", "R_2V", "R_5V", "R_10V", "R_20V", "R_50V"];
const SCOPE_RANGE_LABEL = { R_10MV: "±10 mV", R_20MV: "±20 mV", R_50MV: "±50 mV",
  R_100MV: "±100 mV", R_200MV: "±200 mV", R_500MV: "±500 mV", R_1V: "±1 V",
  R_2V: "±2 V", R_5V: "±5 V", R_10V: "±10 V", R_20V: "±20 V", R_50V: "±50 V" };
const SCOPE_TPD = [100e-9, 200e-9, 500e-9, 1e-6, 2e-6, 5e-6, 10e-6, 20e-6, 50e-6,
  100e-6, 200e-6, 500e-6, 1e-3, 2e-3, 5e-3, 10e-3, 20e-3, 50e-3, 100e-3, 200e-3,
  500e-3, 1];
const SCOPE_INDICATOR = { "trig'd": ["Trig'd", "#8e8"], auto: ["Auto", "#fd8"],
  wait: ["Wait", "#fd8"], armed: ["Armed", "#bbb"], "free-run": ["Free run", "#bbb"],
  stop: ["Stop", "#f99"], error: ["Error", "#f99"] };
let scope = null;

function fmtSec(s) {
  const a = Math.abs(s);
  if (a >= 1) return sig(s, 3) + " s";
  if (a >= 1e-3) return sig(s * 1e3, 3) + " ms";
  if (a >= 1e-6) return sig(s * 1e6, 3) + " µs";
  return sig(s * 1e9, 3) + " ns";
}
function fmtVolt(v) {
  if (v == null || !isFinite(v)) return "—";
  return Math.abs(v) >= 1 ? sig(v, 3) + " V" : sig(v * 1e3, 3) + " mV";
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
  el.className = "panel scope wide";   // a trace wants the width more than a form
  el.dataset.id = id;
  el.innerHTML = `
    <div class="phead">
      <span class="dot off"></span><b>PicoScope</b>
      <span class="pmeta"></span>
      <span class="ind">—</span>
      <button class="s-run tiny" title="run: repeated sweeps" disabled>run</button>
      <button class="s-single ghost tiny" title="one triggered sweep" disabled>single</button>
      <button class="s-stop warn tiny" title="stop the scope" disabled>stop</button>
      <button class="icon s-open" title="open the scope page"
              aria-label="open the scope page">&#8599;</button>
      <span class="arr">
        <button class="icon a-prev" title="move earlier" aria-label="move the scope earlier">&#9650;</button>
        <button class="icon a-next" title="move later" aria-label="move the scope later">&#9660;</button>
        <button class="icon a-hide" title="hide the scope" aria-label="hide the scope">&#10005;</button>
      </span>
    </div>
    <canvas class="scv" role="img" aria-label="scope trace"></canvas>
    <div class="srow">
      <select class="s-tpd" aria-label="time per division">${SCOPE_TPD.map(t =>
        `<option value="${t}">${fmtSec(t)}/div</option>`).join("")}</select>
      <span class="u">trig</span>
      <select class="s-src" aria-label="trigger source"></select>
      <select class="s-dir" aria-label="trigger edge">
        <option value="RISING" title="rising">&#8593;</option>
        <option value="FALLING" title="falling">&#8595;</option>
        <option value="RISING_OR_FALLING" title="either">&#8597;</option></select>
      <input type="text" class="s-level" aria-label="trigger level, volts"
             title="trigger level in volts; Enter sets">
      <span class="u">V</span>
      <select class="s-mode" aria-label="trigger mode">
        <option value="auto">auto</option><option value="normal">normal</option></select>
    </div>
    <div class="schips"></div>
    <div class="smeas"></div>
    <div class="pfoot"><span class="pstat"></span></div>
    <div class="pnote" hidden></div>`;
  const q = s => el.querySelector(s);
  scope = {
    id, el, kind: "scope", label: "PicoScope", dot: q(".dot"), meta: q(".pmeta"),
    ind: q(".ind"), run: q(".s-run"), single: q(".s-single"), stopBtn: q(".s-stop"),
    canvas: q(".scv"), tpd: q(".s-tpd"), src: q(".s-src"), dir: q(".s-dir"),
    level: q(".s-level"), mode: q(".s-mode"), chips: q(".schips"), meas: q(".smeas"),
    stat: q(".pstat"), note: q(".pnote"),
    up: false, busy: "", running: false, cfg: null, ch: {}, chSig: "", last: null,
    lastId: -1, statusAt: 0, holdUntil: 0,
  };
  scope.line = (msg, isErr, hold) => {
    if (!hold && Date.now() < scope.holdUntil) return;
    scope.stat.textContent = msg || "";
    scope.stat.title = msg || "";
    scope.stat.classList.toggle("err", !!isErr);
    if (hold) scope.holdUntil = Date.now() + 4000;
  };
  for (const s of [scope.level]) watch(s);

  const act = async (path, body, what) => {
    const r = await scopeCall(path, body);
    if (!r.ok) scope.line(`${what}: ${errOf(r)}`, true, true);
    scope.statusAt = 0;                  // re-read channels and state now
    scopePoll.kick();
    return r.ok;
  };
  scope.run.onclick = () => act("/sweep-start", { mode: scope.mode.value }, "run");
  scope.single.onclick = () => scope.running
    ? act("/sweep-set", { mode: "single" }, "single")
    : act("/sweep-start", { mode: "single" }, "single");
  scope.stopBtn.onclick = () => act("/sweep-stop", {}, "stop");
  scope.tpd.onchange = () => act("/sweep-set", { time_per_div: Number(scope.tpd.value) }, "time/div");
  scope.src.onchange = () => act("/sweep-set", { source: scope.src.value }, "trigger source");
  scope.dir.onchange = () => act("/sweep-set", { direction: scope.dir.value }, "trigger edge");
  scope.mode.onchange = () => act("/sweep-set", { mode: scope.mode.value }, "trigger mode");
  scope.level.addEventListener("keydown", async ev => {
    if (ev.key !== "Enter") return;
    ev.preventDefault();
    let v;
    try { v = num(scope.level, "trigger level"); }
    catch (e) { scope.line(e.message, true, true); return; }
    if (await act("/sweep-set", { level: v }, "trigger level")) clean(scope.level);
  });
  q(".s-open").onclick = () => openFull("scope", ROOT + "/scope/");
  q(".a-prev").onclick = () => moveId(id, -1, [...panels.keys()]);
  q(".a-next").onclick = () => moveId(id, +1, [...panels.keys()]);
  q(".a-hide").onclick = () => hideId(id);
  new ResizeObserver(() => drawScope()).observe(scope.canvas);
  panels.set(id, scope);
  scopeEnable();
  return scope;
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
}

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
    const b = document.createElement("button");
    b.className = "chip" + (c.enabled ? " on" : "");
    b.textContent = ch;
    b.style.setProperty("--cc", SCOPE_COLORS[i]);
    b.title = c.enabled ? `switch input ${ch} off` : `switch input ${ch} on`;
    b.setAttribute("aria-pressed", c.enabled ? "true" : "false");
    b.onclick = () => scopeChannel(ch, { enabled: !c.enabled });
    scope.chips.appendChild(b);
  });
  scope.meas.innerHTML = "";
  const on = SCOPE_CH.filter(ch => scope.ch[ch] && scope.ch[ch].enabled);
  for (const ch of on) {
    const row = document.createElement("div");
    row.className = "mrow";
    row.dataset.ch = ch;
    row.innerHTML = `<span class="sw"></span><b>${ch}</b>
      <select aria-label="input ${ch} range">${SCOPE_RANGES.map(r =>
        `<option value="${r}">${SCOPE_RANGE_LABEL[r]}</option>`).join("")}</select>
      <span class="mv"></span>`;
    row.querySelector(".sw").style.background = SCOPE_COLORS[SCOPE_CH.indexOf(ch)];
    const sel = row.querySelector("select");
    sel.value = scope.ch[ch].range;
    sel.onchange = () => scopeChannel(ch, { range: sel.value });
    scope.meas.appendChild(row);
  }
  // The trigger can only use a switched-on input.
  const cur = scope.cfg && scope.cfg.source;
  scope.src.innerHTML = on.map(ch => `<option>${ch}</option>`).join("");
  if (cur && on.includes(cur)) scope.src.value = cur;
  scopeEnable();
}

function scopeEnable() {
  const ok = scope.up && !scope.busy;
  scope.run.disabled = !ok || scope.running;
  scope.single.disabled = !ok;
  scope.stopBtn.disabled = !scope.up || !scope.running;
  for (const el of [scope.tpd, scope.src, scope.dir, scope.level, scope.mode,
                    ...scope.el.querySelectorAll(".schips button, .smeas select")]) {
    el.disabled = !ok;
  }
}

function scopeDown(why) {
  scope.up = false;
  scope.running = false;
  scope.dot.className = "dot off";
  scope.ind.textContent = "—";
  scope.ind.style.color = "";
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
  scope.up = true;
  // Another acquisition owns the device: the scope page's streaming, a DAQ
  // run, or a recording. Run is refused then, so say so instead.
  scope.busy = (s.stream && s.stream.running) ? "streaming"
             : (s.daq && s.daq.running) ? "running a DAQ acquisition"
             : (s.recorder && s.recorder.recording) ? "recording" : "";
  scope.note.hidden = !scope.busy;
  if (scope.busy) {
    scope.note.textContent = `the scope is ${scope.busy} on its own page — the bench view is paused`;
  }
  const idt = s.identity || {};
  scope.meta.textContent = s.simulated ? "SIMULATED" : (idt.variant || "4824A");
  scope.ch = {};
  for (const c of (s.device && s.device.channels) || []) scope.ch[c.channel] = c;
  if (s.sweep) scopeSweepState(s.sweep);
  buildScopeChannels();
  scopeEnable();
}

function scopeSweepState(st) {
  scope.running = !!st.running;
  const cfg = st.config || {};
  scope.cfg = cfg;
  const idle = el => el !== document.activeElement;
  if (cfg.time_per_div && idle(scope.tpd)) {
    // Nearest offered step, so a value set elsewhere still shows sensibly.
    let best = SCOPE_TPD[0];
    for (const t of SCOPE_TPD) {
      if (Math.abs(Math.log(t / cfg.time_per_div)) < Math.abs(Math.log(best / cfg.time_per_div))) best = t;
    }
    scope.tpd.value = String(best);
  }
  if (cfg.source && idle(scope.src)) scope.src.value = cfg.source;
  if (cfg.direction && idle(scope.dir) && [...scope.dir.options].some(o => o.value === cfg.direction)) {
    scope.dir.value = cfg.direction;
  }
  if (cfg.mode && idle(scope.mode) && (cfg.mode === "auto" || cfg.mode === "normal")) {
    scope.mode.value = cfg.mode;
  }
  if (typeof cfg.level === "number") fill(scope.level, sig(cfg.level, 4));
  const key = scope.running ? (st.indicator || "armed") : (st.error ? "error" : "stop");
  const [text, color] = SCOPE_INDICATOR[key] || [key, "#bbb"];
  scope.ind.textContent = text;
  scope.ind.style.color = color;
  scope.dot.className = "dot" + (scope.running ? "" : " off");
  if (st.error) scope.line(st.error, true);
  else if (scope.running && st.sweep_rate_hz != null) {
    scope.line(`${sig(st.sweep_rate_hz, 3)} sweeps/s`
               + (cfg.mode === "single" ? " · single" : ""));
  } else scope.line(st.stopped_reason || "stopped");
}

function scopeTrace(t) {
  if (t.state) scopeSweepState(t.state);
  if (t.sweep) {
    scope.last = t.sweep;
    scope.lastId = t.sweep.id;
    for (const row of scope.meas.querySelectorAll(".mrow")) {
      const m = (t.sweep.measurements || {})[row.dataset.ch];
      const over = (t.sweep.overflow || {})[row.dataset.ch];
      row.querySelector(".mv").textContent = !m ? "" :
        `Vpp ${fmtVolt(m.vpp)} · rms ${fmtVolt(m.rms)}`
        + (m.freq_hz ? ` · ${fmtFreq(m.freq_hz)}` : "") + (over ? " · OVER RANGE" : "");
      row.classList.toggle("over", !!over);
    }
    drawScope();
  }
}

function drawScope() {
  if (!scope) return;
  const c = scope.canvas, dpr = window.devicePixelRatio || 1;
  const W = Math.round(c.clientWidth * dpr), H = Math.round(c.clientHeight * dpr);
  if (!W || !H) return;
  if (c.width !== W || c.height !== H) { c.width = W; c.height = H; }
  const g = c.getContext("2d");
  g.fillStyle = "#060606";
  g.fillRect(0, 0, W, H);
  g.lineWidth = 1;
  for (let i = 1; i < 10; i++) {                       // 10 x 8 graticule
    g.strokeStyle = i === 5 ? "#2c2c2c" : "#1a1a1a";
    g.beginPath(); g.moveTo(Math.round(i * W / 10) + .5, 0);
    g.lineTo(Math.round(i * W / 10) + .5, H); g.stroke();
  }
  for (let j = 1; j < 8; j++) {
    g.strokeStyle = j === 4 ? "#2c2c2c" : "#1a1a1a";
    g.beginPath(); g.moveTo(0, Math.round(j * H / 8) + .5);
    g.lineTo(W, Math.round(j * H / 8) + .5); g.stroke();
  }
  const sw = scope.last;
  if (!sw) {
    g.fillStyle = "#555";
    g.font = `${11 * dpr}px system-ui, sans-serif`;
    g.fillText(scope.up ? "no trace yet — run" : "no scope", 8 * dpr, 16 * dpr);
    return;
  }
  for (const ch of sw.channels || []) {
    const tr = (sw.traces || {})[ch];
    if (!tr || !tr.min || !tr.min.length) continue;
    const rv = (sw.ranges || {})[ch] || 1, n = tr.min.length;
    const col = SCOPE_COLORS[SCOPE_CH.indexOf(ch)] || "#ccc";
    const y = v => H / 2 - v / rv * (H / 2);
    const x = i => n > 1 ? i * (W - 1) / (n - 1) : 0;
    g.beginPath();
    for (let i = 0; i < n; i++) g.lineTo(x(i), y(tr.max[i]));
    for (let i = n - 1; i >= 0; i--) g.lineTo(x(i), y(tr.min[i]));
    g.closePath();
    g.fillStyle = col + "66";
    g.fill();
    g.strokeStyle = col;
    g.lineWidth = Math.max(1, dpr);
    g.stroke();
  }
  const cfg = scope.cfg;
  if (cfg) {                                           // trigger position and level
    const xp = Math.round((cfg.position == null ? 50 : cfg.position) / 100 * W) + .5;
    g.strokeStyle = "#444";
    g.setLineDash([3 * dpr, 3 * dpr]);
    g.beginPath(); g.moveTo(xp, 0); g.lineTo(xp, H); g.stroke();
    g.setLineDash([]);
    const rv = (sw.ranges || {})[cfg.source];
    if (rv && typeof cfg.level === "number") {
      const yl = H / 2 - cfg.level / rv * (H / 2), s = 5 * dpr;
      g.fillStyle = SCOPE_COLORS[SCOPE_CH.indexOf(cfg.source)] || "#ccc";
      g.beginPath(); g.moveTo(W, yl); g.lineTo(W - s * 1.6, yl - s); g.lineTo(W - s * 1.6, yl + s);
      g.closePath(); g.fill();
    }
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
  const bins = Math.max(200, Math.min(1000, Math.round(scope.canvas.clientWidth || 400)));
  const r = await scopeCall(`/sweep-trace?since=${scope.lastId}&max_points=${bins}`);
  if (stale()) return 0;
  if (r.ok && r.j) scopeTrace(r.j);
  scopeEnable();
  return scope.running ? SCOPE_RUN_MS : SCOPE_IDLE_MS;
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

function makeSlowCard(id, label, title, body) {
  const el = document.createElement("section");
  el.className = "panel slow";
  el.dataset.id = id;
  el.innerHTML = `
    <div class="phead">
      <span class="dot off"></span><b>${title}</b>
      <span class="pmeta"></span>
      <span class="phx"></span>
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
                 hx: q(".phx"), stat: q(".pstat"), note: q(".pnote"), holdUntil: 0 };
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
    ${extra || ""}
  </div>`;
}

function makeSlowPanels() {
  // Temperature: per zone, PV / SET / heater output, and the two expressions.
  const tcard = makeSlowCard("slow:temps", "temperature", "Temperature", `
    <div class="tgrid">
      <span class="th">zone</span><span class="th r">PV K</span><span class="th r">SET K</span>
      <span class="th r">out</span><span class="th">setpoint</span><span class="th">PV from</span>
      ${SLOW_ZONES.map(z => `
        <span class="tz">${z}</span><span class="r t-pv" data-z="${z}">—</span>
        <span class="r t-sp" data-z="${z}">—</span><span class="r t-out" data-z="${z}">—</span>
        <input type="text" class="t-spe" data-z="${z}" spellcheck="false"
               aria-label="${z} zone setpoint, kelvin or expression">
        <input type="text" class="t-pve" data-z="${z}" spellcheck="false"
               aria-label="${z} zone process variable expression">`).join("")}
    </div>
    <div class="hint t-hint"></div>`);
  tcard.el.classList.add("wide");      // six columns: it takes a row to itself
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
    <div class="lockrow"><span class="lk-txt">—</span>
      <button class="tiny ghost lk-btn">—</button></div>
    ${SLOW_GAS.map(([v, name, sense]) => valveRow("gas", `pneumatic_${v}`, name, sense,
      `${name} gas valve`,
      `<span class="vrel" title="the relay behind the valve">—</span>`)).join("")}`);
  // LN2 solenoid valves, with the PLC ladder's autofill arming.
  const lcard = makeSlowCard("slow:ln2", "LN2 valves", "LN₂ valves", `
    ${SLOW_LN2.map(([v, name, full]) => valveRow("ln2", `valve_${v}`, name, full,
      `${name} LN₂ valve`,
      `<span class="vauto"><button class="tiny ghost v-ao" aria-label="${name} auto-open"
         title="auto-open: the PLC opens it when the level is low">AO</button><button
         class="tiny ghost v-ac" aria-label="${name} auto-close"
         title="auto-close: the PLC closes it when the level is high">AC</button></span>`)).join("")}
    <div class="hint">AO / AC: the PLC's autofill arming (lit = armed)</div>`);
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
    <div class="trow"><span class="tdot vdot"></span><span class="u-state">—</span>
      <span class="u-speed"></span></div>
    <div class="trow"><span class="u-mode">—</span><span class="spacer"></span>
      <button class="tiny u-on" aria-label="chamber turbo on">on</button><button
        class="tiny u-off" aria-label="chamber turbo off">off</button>
      <button class="tiny ghost u-local" title="hand the pump back to its stand (TURBOLAB / X1)">release</button></div>
    <div class="lockrow"><span class="lk-txt">—</span>
      <button class="tiny ghost lk-btn">—</button></div>
    <div class="u-fault" hidden></div>`);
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

  const t = c["slow:temps"];
  if (t) {
    const gm = sv("gradient_mode"), p = sv("p_xe_cube");
    t.meta.textContent = [known(gm) ? `${gm.value} mode` : "",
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
          + " · type a new one and press Enter";
        setDisabled(inp, !slow.up);
      }
    }
    t.q(".t-hint").textContent = "Enter sets (K, or an expression: 165, rtd3+3)."
      + (known(gm) && gm.value === "gradient"
         ? " Gradient mode: a gradient change overwrites zone setpoints." : "");
  }
}

function slowDown(why) {
  slow.up = false;
  slow.why = why;
}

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
    if (r.j.ok) { slow.up = true; slow.why = ""; }
    else slowDown((slow.link && slow.link.kind === "off") ? "slow control is off (--slow off)"
                  : `slow control: ${r.j.error || "unavailable"}`);
  }
  paintSlow();
  return SLOW_POLL_MS;
});
function startSlowPoll() { slowPoll.start(); }
function stopSlowPoll() { slowPoll.stop(); }

// ------------------------------------------------------------------ boot --
// CH1 only: it is the nebulizer, and CH2 is not used while running. Its full
// setup, and CH2, are on the generator page.
makeRigolPanel(1);
makeScopePanel();
makeSlowPanels();
rigolUp = null;                  // force the first paint: fail closed until it answers
setRigolEnabled(false, "waiting for the generator");
if (pref.sideShut) setSideShut(true);
relayoutAll();
refresh();
