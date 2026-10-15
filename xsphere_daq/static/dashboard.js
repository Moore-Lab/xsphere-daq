/* xsphere-daq dashboard — every camera and the signal generator on one screen.
 *
 * The rest of the panel gives each subsystem a full page, which is right for
 * setting one up and wasteful for running the experiment: a camera page is a
 * stream plus a tall control column, the generator page is two tall cards, and
 * watching them together meant four windows tiled by hand with most of each one
 * empty. This page is the running view. It composes the same mounted APIs the
 * subsystem pages use (camera dock at /cameras, DG822 at /rigol) and adds
 * nothing to the server.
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
 * the gear — so watching costs no screen. The generator gets one compact card
 * per channel: waveform, frequency, amplitude, offset, phase and the output.
 * Everything else (ROI, recording limits, arbitrary waveforms, timed runs) stays
 * on the full pages, one click away.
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
  return id;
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
  stopRigolPoll();
};
window.paneResume = () => {
  suspended = false;
  rearmStreams();
  refresh();
  startRigolPoll();
};

document.addEventListener("visibilitychange", () => {
  clearTimeout(hideTimer);
  if (document.hidden) {
    hideTimer = setTimeout(() => { pageHidden = true; syncStreams(); }, HIDE_GRACE_MS);
    stopRigolPoll();
  } else {
    if (pageHidden) { pageHidden = false; syncStreams(); }
    refresh();
    startRigolPoll();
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
let rigolLoop = 0;               // bumping it ends the running poll chain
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
    id, n, el, dot: q(".dot"), meta: q(".pmeta"), out: q(".out"),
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
  if (anyPanelShown()) startRigolPoll(); else stopRigolPoll();
}
const anyPanelShown = () => [...panels.values()].some(p => !p.el.hidden);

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
  for (const p of panels.values()) {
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

function startRigolPoll() {
  if (suspended || document.hidden || !anyPanelShown()) return;
  const my = ++rigolLoop;
  (async function tick() {
    if (my !== rigolLoop) return;
    const r = await getJSON(RIGOL_API + "/state");
    if (my !== rigolLoop) return;
    if (!r.ok || !r.j || !r.j.channels) {
      // A 404 here is the panel's stand-in page: generator off or unimportable.
      setRigolEnabled(false, r.status === 404 ? "generator not available in this panel"
                                              : "no reply from the generator");
    } else {
      const s = r.j;
      rigolSim = !!s.sim;
      setRigolEnabled(!!s.connected, s.connected ? "" :
        (s.error ? "not connected: " + s.error : "generator not connected"));
      for (const p of panels.values()) paintChannel(p, s.channels[String(p.n)], false);
    }
    // Chained, never setInterval: a slow reply must not stack polls up.
    setTimeout(tick, RIGOL_POLL_MS);
  })();
}
function stopRigolPoll() { rigolLoop++; }

// ------------------------------------------------------------------ boot --
makeRigolPanel(1);
makeRigolPanel(2);
rigolUp = null;                  // force the first paint: fail closed until it answers
setRigolEnabled(false, "waiting for the generator");
if (pref.sideShut) setSideShut(true);
relayoutAll();
refresh();
