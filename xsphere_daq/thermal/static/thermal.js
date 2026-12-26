// The Thermal page (xsphere_daq/thermal/web.py): the cryostat's CAD painted with the thermal
// model's temperatures, the RTDs and heaters on it. Read states: the rig as slow control reads
// it, beside the model kept with it (driven by the measured heater watts and tree), where it
// settles, what-ifs, and setpoint controls that go through the panel's /slow/api/set (signed-in
// people only). Demo: the model on its own clock, from a preset.
"use strict";

const API = "api/";
const SLOW = "../slow/api/";
const $ = (s, el = document) => el.querySelector(s);
const ZONES = ["top", "bottom", "nozzle"];
// one colour per thing, the Gas handling page's: bottom wall aqua, top violet, nozzle red, tree blue
const SER = {
  t_cube_top: ["#9887ef", "RTD3 top wall"], t_cube_bottom: ["#00a888", "RTD2 bottom wall"],
  t_cube_nozzle: ["#eb6263", "RTD1 nozzle flange"], t_lnvessel_base: ["#338ced", "RTD4 tree"],
  t_top_clamp: ["#e76624", "RTD6 top clamp"], trap_lower: ["#d28e05", "trap, lower poles"],
  trap_upper: ["#e24d8b", "trap, upper poles"], bottom_flange: ["#0aac23", "bottom flange (trap blank)"],
};
const ZONE_SENSOR = { top: "t_cube_top", bottom: "t_cube_bottom", nozzle: "t_cube_nozzle" };
const ZC = { top: SER.t_cube_top[0], bottom: SER.t_cube_bottom[0], nozzle: SER.t_cube_nozzle[0] };
const ZNAME = { top: "HTR2 top", bottom: "HTR1 bottom", nozzle: "HTR3 nozzle" };
const RANGES = { rel: [0.5, 1, 2, 5, 10, 20, 50], abs: ["auto", "77-300", "100-200", "120-180", "155-180", "160-175"] };
const HORIZONS = [[60, "1 h"], [120, "2 h"], [240, "4 h"], [480, "8 h"], [720, "12 h"], [1440, "24 h"]];

let L = null, viewer = null, mode = "read";
let live = null, liveRows = [], liveSince = 0;
const demo = { sid: null, rows: [], since_t: -1, since_ev: 0, events: [], clock: {}, title: "", view: null, preset: "" };
const res = { read: { settle: null, whatif: null }, demo: { settle: null, whatif: null } };
let slowOK = null;           // is the panel's /slow there (null: not asked yet)
let markerEls = {};
let timer = null;

// ---------------------------------------------------------------------------------- helpers
async function api(path, body, base = API) {
  const opt = body === undefined ? { cache: "no-store" }
    : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
  const r = await fetch(base + path, opt);
  let j = {};
  try { j = await r.json(); } catch (e) { /* no body */ }
  if (!r.ok) {
    const d = j.detail || j.error || j.message;
    throw new Error(typeof d === "string" ? d : d ? JSON.stringify(d) : (r.statusText || ("HTTP " + r.status)));
  }
  return j;
}
function esc(s) { return String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }
const fin = v => v != null && isFinite(v);
function fK(v, d = 2) { return fin(v) ? Number(v).toFixed(d) + " K" : "—"; }
function fW(v) { return fin(v) ? (Math.abs(v) < 0.05 ? "0 W" : Number(v).toFixed(1) + " W") : "—"; }
function fdK(v, d = 2) { return fin(v) ? (v >= 0 ? "+" : "−") + Math.abs(v).toFixed(d) + " K" : "—"; }
function hms(s) {
  s = Math.max(0, Math.round(s));
  const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
  return h ? `${h}:${String(m).padStart(2, "0")}:${String(x).padStart(2, "0")}` : `${m}:${String(x).padStart(2, "0")}`;
}
function dur(s) { return !fin(s) ? "—" : s < 90 ? `${s.toFixed(0)} s` : s < 5400 ? `${(s / 60).toFixed(0)} min` : `${(s / 3600).toFixed(1)} h`; }
function ago(s) { return s == null ? "" : s < 90 ? `${Number(s).toFixed(0)} s` : `${(s / 60).toFixed(0)} min`; }
function banner(s) { const b = $("#banner"); b.textContent = s; b.style.display = s ? "block" : "none"; }
function hex(h) { return [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255); }
function lerp(a, b, t) { return a.map((v, i) => v + (b[i] - v) * t); }
function ramp(stops, t) {                     // stops: [[t, [r,g,b]], ...]
  t = Math.max(stops[0][0], Math.min(stops[stops.length - 1][0], t));
  for (let i = 1; i < stops.length; i++) if (t <= stops[i][0]) {
    const [t0, c0] = stops[i - 1], [t1, c1] = stops[i];
    return lerp(c0, c1, (t - t0) / Math.max(t1 - t0, 1e-9));
  }
  return stops[stops.length - 1][1];
}

// ---------------------------------------------------------------------------------- colour
// relative: diverging, blue (colder than the bottom wall) - grey - red (warmer); absolute:
// one hue, the blue ramp, cold dark to warm light.
const DIV = [[-1, hex("#9dc8f7")], [-0.5, hex("#2370cd")], [0, hex("#6e6e6e")], [0.5, hex("#c94a4b")], [1, hex("#f5a3a3")]];
const SEQ = [[0, hex("#0f4a96")], [0.3, hex("#1b64be")], [0.55, hex("#338ced")], [0.8, hex("#84b9f3")], [1, hex("#cce3fd")]];
const colour = { mode: "rel", range: 5, lo: 100, hi: 300, ref: null };
function colorFn() {
  if (colour.mode === "rel") {
    const ref = colour.ref, r = colour.range;
    return T => ramp(DIV, ref == null ? 0 : (T - ref) / r);
  }
  const lo = colour.lo, hi = colour.hi;
  return T => ramp(SEQ, (T - lo) / Math.max(hi - lo, 1e-6));
}
function paintNodes() {
  const side = res[mode];
  const sel = $("#paint").value;
  if (sel === "settle" && side.settle) return [side.settle.nodes, "where it settles"];
  if (sel === "whatif" && side.whatif) return [side.whatif.nodes_end, `the what-if after ${dur(side.whatif.horizon_s)}`];
  if (mode === "read") return [live && live.model ? live.model.nodes : null, "the model now"];
  return [demo.view ? demo.view.nodes : null, "the model now"];
}
function repaint() {
  if (!viewer) return;
  const [nodes, what] = paintNodes();
  if (!nodes) return;
  colour.ref = nodes["cube.rtd_bot"];
  if (colour.mode === "abs") {
    const r = $("#crange").value;
    if (r === "auto") {
      let lo = Infinity, hi = -Infinity;
      for (const p of viewer.parts) if (p.visible) for (const n of p.meta.nodes) {
        const v = nodes[n]; if (fin(v)) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
      }
      if (hi - lo < 0.5) { lo -= 0.25; hi += 0.25; }
      colour.lo = lo; colour.hi = hi;
    } else { const [a, b] = r.split("-").map(Number); colour.lo = a; colour.hi = b; }
  } else colour.range = parseFloat($("#crange").value);
  viewer.setTemps(nodes, colorFn());
  drawKey(what);
}
function drawKey(what) {
  const stops = colour.mode === "rel" ? DIV : SEQ;
  const css = stops.map(([t, c]) => `rgb(${c.map(v => Math.round(v * 255)).join(",")}) ${colour.mode === "rel" ? (t + 1) * 50 : t * 100}%`).join(",");
  let ticks;
  if (colour.mode === "rel") {
    const r = colour.range;
    ticks = [`−${r} K`, `−${r / 2}`, `bottom wall ${fin(colour.ref) ? colour.ref.toFixed(2) + " K" : ""}`, `+${r / 2}`, `+${r} K`];
  } else {
    const a = colour.lo, b = colour.hi;
    ticks = [0, .25, .5, .75, 1].map(t => (a + (b - a) * t).toFixed(b - a < 10 ? 1 : 0) + (t === 1 ? " K" : ""));
  }
  $("#key").innerHTML = `<div>Painting ${esc(what)} · ${colour.mode === "rel" ? "colder (blue) or warmer (red) than the bottom wall, RTD2" : "temperature"}</div>
    <div class="bar" style="background:linear-gradient(90deg,${css})"></div>
    <div class="ticks">${ticks.map(t => `<span>${esc(t)}</span>`).join("")}</div>`;
}

// ---------------------------------------------------------------------------------- markers
// Labels are short (NAME:value, the rest on hover). A click shrinks one to a box on its spot,
// a click on the box opens it again; remembered in this browser.
const SHORT = { t_cube_top: "RTD3", t_cube_bottom: "RTD2", t_cube_nozzle: "RTD1", t_lnvessel_base: "RTD4",
  t_top_clamp: "RTD6", t_bottom_clamp: "RTD5", htr_top: "HTR2", htr_bottom: "HTR1", htr_nozzle: "HTR3",
  trap_lower: "TrapL", trap_upper: "TrapU", bottom_flange: "Floor", ln2: "LN2" };
let minimised = (() => { try { return JSON.parse(localStorage.getItem("thermal.labels.min")) || { t_bottom_clamp: true }; } catch (e) { return { t_bottom_clamp: true }; } })();
const hiddenMarker = {};
function saveMin() { try { localStorage.setItem("thermal.labels.min", JSON.stringify(minimised)); } catch (e) { /* private mode */ } }
function setMin(k, on) {
  minimised[k] = !!on;
  markerEls[k].classList.toggle("min", !!on);
  saveMin();
  placeMarkers();
}
function buildMarkers() {
  const box = $("#labels");
  box.innerHTML = "";
  markerEls = {};
  for (const [k, m] of Object.entries(L.mesh.markers)) {
    const d = document.createElement("div");
    d.className = `mk ${m.kind}${k === "t_bottom_clamp" ? " stuck" : ""}${minimised[k] ? " min" : ""}`;
    d.innerHTML = `<i class="dot"></i><i class="ln"></i><span class="t"></span>`;
    d.querySelector(".t").addEventListener("click", e => { e.stopPropagation(); setMin(k, true); });
    d.querySelector(".dot").addEventListener("click", e => { e.stopPropagation(); setMin(k, !minimised[k]); });
    box.appendChild(d);
    markerEls[k] = d;
  }
}
// Each open label sits beside its point; labels that would overlap are pushed down, with a leader.
function placeMarkers() {
  if (!viewer) return;
  const on = $("#showlabels").checked;
  const r = $("#stage").getBoundingClientRect();
  const items = [];
  for (const [k, m] of Object.entries(L.mesh.markers)) {
    const el = markerEls[k];
    const p = on && !hiddenMarker[k] ? viewer.project(m.at) : null;
    if (!p || p[0] < -50 || p[1] < -20 || p[0] > r.width + 50 || p[1] > r.height + 20) { el.style.display = "none"; continue; }
    el.style.display = "";
    el.style.left = p[0] + "px";
    el.style.top = p[1] + "px";
    if (minimised[k]) continue;
    const t = el.querySelector(".t");
    const w = t.offsetWidth, flip = p[0] + 10 + w > r.width - 4;      // no room on the right: put it on the left
    el.classList.toggle("flip", flip);
    items.push({ el, t, x: flip ? p[0] - 10 - w : p[0] + 10, y: p[1], w, h: t.offsetHeight });
  }
  items.sort((a, b) => a.y - b.y);
  const placed = [];
  for (const it of items) {
    let top = it.y - it.h / 2;
    for (let pass = 0; pass < 20; pass++) {
      const hit = placed.find(q => it.x < q.x + q.w + 3 && q.x < it.x + it.w + 3 && top < q.top + q.h + 1 && q.top < top + it.h + 1);
      if (!hit) break;
      top = hit.top + hit.h + 2;
    }
    placed.push({ x: it.x, w: it.w, top, h: it.h });
    const dy = top + it.h / 2 - it.y;
    it.t.style.top = (dy - it.h / 2) + "px";
    const ln = it.el.querySelector(".ln");
    ln.style.top = Math.min(0, dy) + "px";
    ln.style.height = Math.abs(dy) + "px";
    ln.style.display = Math.abs(dy) > 1 ? "" : "none";
  }
}
function markerText() {
  const ms = L.mesh.markers;
  const [nodes] = paintNodes();
  const k1 = v => fin(v) ? Number(v).toFixed(1) + "K" : "—";
  const set = (k, text, title) => {
    const el = markerEls[k];
    if (!el) return;
    el.querySelector(".t").textContent = `${SHORT[k] || k}:${text}`;
    el.title = title;
    el.querySelector(".dot").title = (minimised[k] ? "click to open · " : "") + title;
  };
  if (mode === "read") {
    if (!live) return;
    const meas = (live.meas && live.meas.sensors) || {}, mod = (live.model && live.model.sensors) || {};
    const zs = (live.meas && live.meas.zones) || {};
    for (const [k, m] of Object.entries(ms)) {
      hiddenMarker[k] = false;
      if (m.kind === "rtd") {
        if (k === "t_bottom_clamp") set(k, "stuck", `${m.label}: stuck at ${fK(meas[k], 1)} since October · model ${fK(mod[k])}`);
        else set(k, k1(meas[k]), `${m.label}: ${fK(meas[k])} measured · model ${fK(mod[k])}${m.note ? " · " + m.note : ""}`);
      } else if (m.kind === "heater") {
        const z = zs[m.zone] || {};
        const T = nodes ? nodes[m.node] : null;
        set(k, k1(T), `${m.label}: ${fW(z.W)}${fin(z.out) ? ", " + z.out.toFixed(0) + " %" : ""}${z.parked ? ", parked" : ""} · heater block ${fK(T)} (model)`);
      } else if (m.kind === "model") {
        set(k, k1(mod[k]), `${m.label}: ${fK(mod[k])} (model; no sensor)`);
      } else if (m.kind === "ln2") {
        const l = (live.meas && live.meas.ln2) || {};
        set(k, fin(l.frac) ? (100 * l.frac).toFixed(0) + "%" : "—", `LN2 level probe ${fin(l.probe_V) ? l.probe_V.toFixed(2) + " V" : "—"} · XV3 ${l.xv3 ? "open" : "shut"}`);
      }
    }
  } else {
    const v = demo.view;
    if (!v) return;
    for (const [k, m] of Object.entries(ms)) {
      hiddenMarker[k] = false;
      if (m.kind === "rtd" || m.kind === "model") {
        set(k, k1(v.sensors[k]), `${m.label}: ${fK(v.sensors[k])} (model)`);
      } else if (m.kind === "heater") {
        const z = v.zones[m.zone], T = nodes ? nodes[m.node] : null;
        set(k, k1(T), `${m.label}: ${fW(z.W)}, ${z.out.toFixed(0)} %, ${z.mode} · heater block ${fK(T)}`);
      } else if (m.kind === "ln2") {
        const l = v.ln2;
        hiddenMarker[k] = !l;
        if (l) set(k, l.level_L.toFixed(1) + "L", `LN2 ${l.level_L.toFixed(2)} L of ${l.capacity_L} · XV3 ${l.xv3 ? "open" : "shut"}`);
      }
    }
  }
  placeMarkers();
}

// ---------------------------------------------------------------------------------- hover, pick
function partTemps(p) {
  const [nodes] = paintNodes();
  if (!nodes) return [];
  return p.meta.nodes.map(n => [n, nodes[n]]);
}
function partSummary(p) {
  const ts = partTemps(p).filter(([, v]) => fin(v));
  if (!ts.length) return "no temperature";
  if (ts.length === 1) return fK(ts[0][1]);
  const vs = ts.map(x => x[1]);
  return `${Math.min(...vs).toFixed(2)}–${Math.max(...vs).toFixed(2)} K over ${ts.length} nodes`;
}
function onHover(p, e) {
  const tip = $("#tip");
  if (!p || !e) { tip.style.display = "none"; return; }
  tip.innerHTML = `<b>${esc(p.meta.label)}</b> <span class="dim">${esc(p.meta.mat)}</span>\n${esc(partSummary(p))}`;
  tip.style.display = "block";
  tip.style.left = Math.min(e.clientX + 14, window.innerWidth - tip.offsetWidth - 6) + "px";
  tip.style.top = (e.clientY + 14) + "px";
}
function onPick(p) { renderPartBox(p); }
function renderPartBox(p) {
  const box = $("#partbox");
  if (!box) return;
  p = p === undefined ? (viewer && viewer.selected) : p;
  if (!p) { box.innerHTML = ""; return; }
  const ts = partTemps(p);
  box.innerHTML = `<div class="box"><div class="row" style="justify-content:space-between"><b>${esc(p.meta.label)}</b>
    <button class="tiny" id="unpick">×</button></div>
    <div class="note">${esc(p.meta.mat)} · CAD: ${esc(p.meta.src || "made here")}</div>
    <table class="st">${ts.map(([n, v]) => `<tr><td>${esc(n)}</td><td class="r">${fK(v)}</td></tr>`).join("")}</table>
    ${ts.length > 1 ? `<div class="note">The part is painted with its own steady conduction field between these nodes.</div>` : ""}</div>`;
  $("#unpick").onclick = () => { viewer.select(null); box.innerHTML = ""; };
}

// ---------------------------------------------------------------------------------- charts
function chart(parent, rows, series, title, unit, tkey) {
  series = series.filter(s => rows.some(r => fin(r[s.key])));
  if (!series.length || rows.length < 2) return;
  const box = document.createElement("div");
  box.className = "chart";
  parent.appendChild(box);
  const W = Math.max(280, (parent.clientWidth || 440) - 4), H = 132, ml = 52, mr = 8, mt = 6, mb = 18;
  const t0 = rows[0][tkey], t1 = rows[rows.length - 1][tkey];
  let lo = Infinity, hi = -Infinity;
  for (const r of rows) for (const s of series) { const v = r[s.key]; if (fin(v)) { lo = Math.min(lo, v); hi = Math.max(hi, v); } }
  if (hi - lo < 0.2) { const m = (hi + lo) / 2; lo = m - 0.1; hi = m + 0.1; }
  const pad = (hi - lo) * .07; lo -= pad; hi += pad;
  const X = t => ml + (W - ml - mr) * (t - t0) / Math.max(t1 - t0, 1e-9);
  const Y = v => mt + (H - mt - mb) * (1 - (v - lo) / (hi - lo));
  let s = `<svg width="${W}" height="${H}" style="display:block">`;
  for (const v of niceTicks(lo, hi, 4)) {
    const y = Y(v);
    s += `<line x1="${ml}" x2="${W - mr}" y1="${y}" y2="${y}" stroke="#262626"/><text x="${ml - 4}" y="${y + 3.5}" font-size="10" fill="#9c9c9c" text-anchor="end">${+v.toFixed(3)}</text>`;
  }
  if (tkey === "t") {                         // wall clock
    const span = t1 - t0, step = [300, 600, 1800, 3600, 7200, 10800].find(x => span / x <= 6) || 21600;
    for (let v = Math.ceil(t0 / step) * step; v <= t1; v += step) {
      const d = new Date(v * 1000);
      s += `<text x="${X(v)}" y="${H - 4}" font-size="10" fill="#9c9c9c" text-anchor="middle">${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}</text>`;
    }
  } else {
    const hours = (t1 - t0) > 3 * 3600, tu = hours ? 3600 : 60;
    for (const v of niceTicks(t0 / tu, t1 / tu, 5)) {
      const x = X(v * tu);
      if (x < ml - .5 || x > W - mr + .5) continue;
      s += `<text x="${x}" y="${H - 4}" font-size="10" fill="#9c9c9c" text-anchor="middle">${+v.toFixed(2)}${hours ? " h" : " min"}</text>`;
    }
  }
  s += `<line x1="${ml}" x2="${ml}" y1="${mt}" y2="${H - mb}" stroke="#3a3a3a"/>`;
  for (const se of series) {
    // a gap in the data is a gap in the line
    let d = "", pen = false;
    for (const r of rows) {
      const v = r[se.key];
      if (!fin(v)) { pen = false; continue; }
      d += `${pen ? "L" : "M"}${X(r[tkey]).toFixed(1)},${Y(v).toFixed(1)}`;
      pen = true;
    }
    s += `<path d="${d}" fill="none" stroke="${se.color}" stroke-width="${se.thin ? 1.3 : 2}" ${se.dash ? 'stroke-dasharray="5 3"' : ""} stroke-linejoin="round"/>`;
  }
  s += `<line class="xh" x1="0" x2="0" y1="${mt}" y2="${H - mb}" stroke="#777" style="display:none"/></svg>`;
  box.innerHTML = `<div class="ctitle">${esc(title)} (${unit})</div>` +
    (series.length >= 2 ? `<div class="legend">${series.map(se => `<span class="${se.dash ? "dash" : ""}" style="--c:${se.color}">${esc(se.name)}</span>`).join("")}</div>` : "") + s;
  const svg = box.querySelector("svg"), xh = svg.querySelector(".xh");
  svg.addEventListener("mousemove", ev => {
    const r = svg.getBoundingClientRect(), x = ev.clientX - r.left;
    const t = t0 + (x - ml) / (W - ml - mr) * (t1 - t0);
    let best = rows[0];
    for (const rr of rows) if (Math.abs(rr[tkey] - t) < Math.abs(best[tkey] - t)) best = rr;
    xh.setAttribute("x1", X(best[tkey])); xh.setAttribute("x2", X(best[tkey])); xh.style.display = "";
    const when = tkey === "t" ? new Date(best.t * 1000).toLocaleTimeString() : hms(best[tkey]);
    showTip(ev, `<b>${when}</b>\n` + series.map(se => `<span style="color:${se.color}">${se.dash ? "╌" : "━"}</span> ${esc(se.name)}: ${fin(best[se.key]) ? Number(best[se.key]).toFixed(unit === "W" ? 1 : 3) + " " + unit : "—"}`).join("\n"));
  });
  svg.addEventListener("mouseleave", () => { xh.style.display = "none"; $("#tip").style.display = "none"; });
}
function showTip(ev, html) {
  const tip = $("#tip");
  tip.innerHTML = html; tip.style.display = "block";
  tip.style.left = Math.max(4, ev.clientX - tip.offsetWidth - 14) + "px";
  tip.style.top = (ev.clientY + 12) + "px";
}
function niceTicks(lo, hi, n) {
  const span = hi - lo; if (!(span > 0)) return [lo];
  const step0 = span / n, mag = 10 ** Math.floor(Math.log10(step0));
  const step = [1, 2, 5, 10].map(m => m * mag).find(s => s >= step0) || 10 * mag;
  const out = []; for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toPrecision(12));
  return out;
}
const S = (key, sensor, name, dash, thin) => ({ key, color: SER[sensor][0], name: name || SER[sensor][1], dash, thin });
function wallCharts(el, rows, tkey, opts = {}) {
  el.innerHTML = "";
  if (!rows || rows.length < 2) { el.innerHTML = `<div class="note">The history fills in as the model runs.</div>`; return; }
  const walls = ["t_cube_top", "t_cube_bottom", "t_cube_nozzle"];
  let ser = [];
  if (opts.measured) for (const k of walls) ser.push(S("m:" + k, k));
  for (const k of walls) ser.push(S("T:" + k, k, opts.measured ? SER[k][1].replace(/^RTD\d /, "") + " (model)" : null, !!opts.measured));
  if (opts.setpoints) for (const z of ZONES) ser.push({ key: "sp:" + z, color: ZC[z], name: `${z} setpoint (wall)`, dash: true, thin: true });
  chart(el, rows, ser, "Cube walls", "K", tkey);
  chart(el, rows, [S("T:trap_lower", "trap_lower", null, !!opts.measured), S("T:trap_upper", "trap_upper", null, !!opts.measured),
    opts.measured ? S("m:t_cube_bottom", "t_cube_bottom") : S("T:t_cube_bottom", "t_cube_bottom")], "The trap against the bottom wall", "K", tkey);
  const tr = opts.measured ? [S("m:t_lnvessel_base", "t_lnvessel_base"), S("m:t_top_clamp", "t_top_clamp"), S("T:t_top_clamp", "t_top_clamp", "top clamp (model)", true)]
    : [S("T:t_lnvessel_base", "t_lnvessel_base"), S("T:t_top_clamp", "t_top_clamp")];
  chart(el, rows, tr, "Tree and top clamp", "K", tkey);
  chart(el, rows, ZONES.map(z => ({ key: "W:" + z, color: ZC[z], name: ZNAME[z] })), "Heater power", "W", tkey);
  if (rows.some(r => fin(r["LN2:L"]))) chart(el, rows, [{ key: "LN2:L", color: SER.t_lnvessel_base[0], name: "LN2 in the vessel" }], "LN2 in the vessel", "L", tkey);
}

// ---------------------------------------------------------------------------------- read states
async function pollLive() {
  try {
    const d = await api(`live?since=${liveSince}`);
    live = d;
    for (const r of d.rows || []) liveRows.push(r);
    const cut = (liveRows.length ? liveRows[liveRows.length - 1].t : 0) - 8 * 3600;
    if (liveRows.length && liveRows[0].t < cut) liveRows = liveRows.filter(r => r.t >= cut);
    if (liveRows.length) liveSince = liveRows[liveRows.length - 1].t;
    if (mode !== "read") return;
    res.read.settle = res.read.preview || d.settle;
    const s = d.slow || {};
    $("#slow").innerHTML = s.ok ? `<span class="ok">reading</span> <span class="dim">(${esc(s.kind || "")}${s.age_s != null ? ", " + ago(s.age_s) + " old" : ""})</span>`
      : `<span class="bad">not reachable</span> <span class="dim">${esc(s.error || "")}</span>`;
    $("#syncnote").textContent = d.synced_at ? `model started ${new Date(d.synced_at * 1000).toLocaleTimeString()} (${d.sync_why || ""})` : "";
    banner(d.error ? "The model could not advance: " + d.error : "");
    repaint(); markerText(); updateRead();
  } catch (e) { banner("Cannot reach the Thermal page's server: " + e.message); }
}
function readSkeleton() {
  const side = $("#side");
  side.innerHTML = `<div id="partbox"></div>
  <h2>Now <span class="sub">RTDs (calibrated) against the model</span></h2><div id="livenotes"></div><div id="nowtbl"></div>
  <h2>Control <span class="sub">setpoints, through slow control</span></h2>
  <div class="box">
    <div class="ctl"><span></span><span class="dim">setpoint, raw K</span><span class="dim">now</span>
      ${ZONES.map(z => `<span class="z" style="color:${ZC[z]}">${ZNAME[z]}</span><input type="number" step="0.1" id="sp-${z}" placeholder="—"><span id="spnow-${z}" class="note"></span>`).join("")}
    </div>
    <div class="row note">The PLC regulates on the raw RTD: the wall sits about 0.5 K (top), 0.3 K (bottom) and 0.4 K (nozzle) below a setpoint.</div>
    <div class="row">what-if over <select id="hz">${HORIZONS.map(([m, s]) => `<option value="${m}" ${m === 240 ? "selected" : ""}>${s}</option>`).join("")}</select>
      tree <select id="treeopt"><option value="hold">held where it is</option><option value="trend">on its last half hour's trend</option></select></div>
    <div class="row"><button id="preview" title="Where it settles, and how it gets there, with these setpoints: nothing is sent">Preview</button>
      <button id="send" title="Write these setpoints to slow control (pid_*_setpoint_expr), as the dashboard does">Send to slow control</button>
      <button id="clearprev" class="tiny">Clear</button></div>
    <div class="msg" id="ctlmsg"></div>
    <div class="row" style="border-top:1px solid #262626;padding-top:6px">XV3, the cryostat's LN2 fill: <b id="xv3now">—</b>
      <button id="xv3open" class="tiny">Open</button><button id="xv3close" class="tiny">Close</button></div>
    <div id="ctlnotes"></div>
  </div>
  <div id="ctlres"></div>
  <h2>Where it settles <span class="sub" id="settlesub">present setpoints, tree held where it is</span></h2><div id="settle"></div>
  <h2>History <span class="sub">RTDs solid, model dashed</span></h2><div id="hist" class="charts"></div>
  <h2>Heat <span class="sub">the model, now</span></h2><div id="budget"></div>
  ${aboutHTML()}`;
  $("#preview").onclick = preview;
  $("#clearprev").onclick = () => { res.read.preview = null; res.read.whatif = null; res.read.settle = live && live.settle; $("#ctlres").innerHTML = ""; for (const z of ZONES) $("#sp-" + z).value = ""; repaint(); updateRead(); };
  armButton($("#send"), "Send to slow control", sendSetpoints, () => {
    const v = spInputs();
    if (!Object.keys(v).length) { $("#ctlmsg").innerHTML = `<span class="warn">Type a setpoint first.</span>`; return null; }
    return "Confirm: " + Object.entries(v).map(([z, x]) => `${z} ${x.toFixed(2)} K`).join(", ");
  });
  armButton($("#xv3open"), "Open", () => slowSet("valve_cryostat", true, "XV3 open"), () => "Confirm: open XV3");
  $("#xv3close").onclick = () => slowSet("valve_cryostat", false, "XV3 close");
  for (const z of ZONES) $("#sp-" + z).addEventListener("keydown", e => { if (e.key === "Enter") preview(); });
  updateSlowAvail();
}
// A button that asks twice: the first click shows what it will do, the second does it.
function armButton(b, label, go, ask) {
  b.onclick = async () => {
    if (!b.dataset.armed) {
      const q = ask();
      if (!q) return;
      b.dataset.armed = "1"; b.textContent = q; b.classList.add("armed");
      clearTimeout(b._t); b._t = setTimeout(() => { delete b.dataset.armed; b.textContent = label; b.classList.remove("armed"); }, 5000);
      return;
    }
    clearTimeout(b._t); delete b.dataset.armed; b.textContent = label; b.classList.remove("armed");
    await go();
  };
}
function spInputs() {
  const out = {};
  for (const z of ZONES) { const v = parseFloat($("#sp-" + z).value); if (isFinite(v)) out[z] = v; }
  return out;
}
async function updateSlowAvail() {
  if (slowOK === null) {
    try { const r = await fetch(SLOW + "state", { cache: "no-store" }); slowOK = r.status !== 404; } catch (e) { slowOK = false; }
  }
  for (const id of ["send", "xv3open", "xv3close"]) { const b = $("#" + id); if (b) b.disabled = !slowOK; }
  if (!slowOK && $("#ctlmsg")) $("#ctlmsg").innerHTML = `<span class="dim">This copy of the page is not served by the panel, so it cannot reach slow control: open it from the panel's Thermal tab to send.</span>`;
}
async function slowSet(id, value, what) {
  const msg = $("#ctlmsg");
  msg.textContent = `sending ${what}…`;
  try {
    await api("set", { id, value }, SLOW);
    msg.innerHTML = `<span class="ok">sent: ${esc(what)}</span>`;
    setTimeout(pollLive, 800);
    return true;
  } catch (e) {
    msg.innerHTML = `<span class="bad">${esc(what)}: ${esc(e.message)}</span>`;
    return false;
  }
}
async function sendSetpoints() {
  const v = spInputs();
  let ok = true;
  for (const [z, x] of Object.entries(v)) ok = (await slowSet(`pid_${z}_setpoint_expr`, String(+x.toFixed(3)), `${z} setpoint ${x.toFixed(2)} K`)) && ok;
  if (ok) $("#ctlmsg").innerHTML = `<span class="ok">sent: ${Object.entries(v).map(([z, x]) => `${z} ${x.toFixed(2)} K`).join(", ")}</span>`;
}
async function preview() {
  const v = spInputs();
  const msg = $("#ctlmsg");
  msg.textContent = "running the model…";
  try {
    const sp = {};
    const zs = (live && live.meas && live.meas.zones) || {};
    for (const z of ZONES) sp[z] = v[z] != null ? v[z] : zs[z] && zs[z].sp_raw;
    const settle = await api("settle", { sp: v });
    const actions = Object.entries(v).map(([z, x]) => ({ ref: "sp:" + z, value: x, at_min: 0 }));
    const wi = await api("forecast", { actions, horizon_min: +$("#hz").value, tree: $("#treeopt").value });
    res.read.preview = settle; res.read.settle = settle; res.read.whatif = wi;
    msg.textContent = "";
    $("#paint").value = "settle";
    repaint(); markerText(); updateRead();
    renderWhatIf($("#ctlres"), wi, settle, v);
  } catch (e) { msg.innerHTML = `<span class="bad">${esc(e.message)}</span>`; }
}
function renderWhatIf(el, wi, settle, sp) {
  const keys = ["t_cube_top", "t_cube_bottom", "t_cube_nozzle", "trap_lower", "trap_upper", "bottom_flange", "t_top_clamp"];
  let h = `<h2>What if <span class="sub">${sp && Object.keys(sp).length ? Object.entries(sp).map(([z, x]) => `${z} → ${x.toFixed(2)} K`).join(", ") : "nothing changed"}, over ${dur(wi.horizon_s)}</span></h2>`;
  h += `<table class="st"><tr><th></th><th class="r">now</th><th class="r">after ${dur(wi.horizon_s)}</th><th class="r">settles at</th><th class="r" title="from the change until it stays within 0.1 K of where the run ends">steady after</th></tr>`;
  for (const k of keys) {
    const s = wi.summary[k];
    if (!s) continue;
    const st = settle && settle.sensors ? settle.sensors[k] : null;
    const moving = Math.abs(s.still_moving_K_per_h) > 0.05 ? ` <span class="warn" title="still moving at the end">(${s.still_moving_K_per_h > 0 ? "+" : ""}${s.still_moving_K_per_h.toFixed(2)} K/h)</span>` : "";
    h += `<tr><td><span class="sw" style="--c:${SER[k][0]}"></span>${esc(SER[k][1])}</td><td class="r">${fK(s.start)}</td><td class="r">${fK(s.end)}${moving}</td><td class="r">${fK(st)}</td><td class="r">${s.settled_s == null ? (Math.abs(s.change) < 0.05 ? "no change" : "not yet") : dur(s.settled_s)}</td></tr>`;
  }
  h += `</table>`;
  if (settle) h += `<div class="note">Heaters when settled: ${ZONES.map(z => `${z} ${fW(settle.heater_W[z])} (${settle.heater_pct[z].toFixed(0)} %)`).join(" · ")}</div>`;
  for (const n of (settle && settle.notes) || []) h += `<div class="chk">${esc(n)}</div>`;
  const evs = (wi.events || []).filter(e => ["warn", "ln2"].includes(e.kind));
  for (const e of evs.slice(0, 8)) h += `<div class="chk">${hms(e.t_s)} ${esc(e.text)}</div>`;
  h += `<div class="charts" id="wicharts"></div>`;
  h += `<details><summary>what the what-if assumed</summary><ul class="tight note">${[...(wi.notes || []), ...(wi.assumed || [])].map(a => `<li>${esc(a)}</li>`).join("")}</ul></details>`;
  el.innerHTML = h;
  wallCharts($("#wicharts", el), wi.rows, "t_s", { setpoints: true });
}
function settleTable(st) {
  if (!st) return `<div class="note">…</div>`;
  const keys = ["t_cube_top", "t_cube_bottom", "t_cube_nozzle", "trap_lower", "trap_upper", "bottom_flange", "t_top_clamp"];
  let h = `<table class="st">` + keys.filter(k => fin(st.sensors[k])).map(k => `<tr><td><span class="sw" style="--c:${SER[k][0]}"></span>${esc(SER[k][1])}</td><td class="r">${fK(st.sensors[k])}</td></tr>`).join("") + `</table>`;
  h += `<div class="note">tree held at ${fK(st.tree_K, 1)} · heaters ${ZONES.map(z => `${z} ${fW(st.heater_W[z])}`).join(", ")} · ${fW(st.budget.heaters_W)} + ${fW(st.budget.from_room_W)} from the chamber → ${fW(st.budget.to_tree_W)} into the tree</div>`;
  for (const n of st.notes || []) h += `<div class="chk">${esc(n)}</div>`;
  return h;
}
function updateRead() {
  if (!live || !$("#nowtbl")) return;
  const m = live.meas || {}, sens = m.sensors || {}, mod = (live.model && live.model.sensors) || {}, zs = m.zones || {};
  const drift = live.drift || {};
  let h = `<table class="st"><tr><th></th><th class="r">RTD</th><th class="r">model</th><th class="r">model − RTD<br><span class="dim">10 min</span></th></tr>`;
  for (const k of ["t_cube_top", "t_cube_bottom", "t_cube_nozzle", "t_top_clamp", "t_lnvessel_base"]) {
    const row = (m.rows || {})[k] || {};
    const fresh = row.freshness === "fresh" || k === "t_lnvessel_base" || k === "t_top_clamp";
    h += `<tr><td><span class="sw" style="--c:${SER[k][0]}"></span>${esc(SER[k][1])}</td><td class="r ${fresh ? "" : "stale"}">${fK(sens[k])}</td><td class="r">${k === "t_lnvessel_base" ? '<span class="dim">input</span>' : fK(mod[k])}</td><td class="r">${k in drift ? fdK(drift[k]) : ""}</td></tr>`;
  }
  h += `<tr><td class="dim">RTD5 bottom clamp</td><td class="r stale" title="stuck since October">stuck ${fK(sens.t_bottom_clamp, 1)}</td><td class="r">${fK(mod.t_bottom_clamp)}</td><td></td></tr>`;
  for (const k of ["trap_lower", "trap_upper", "bottom_flange"]) h += `<tr><td><span class="sw dash" style="--c:${SER[k][0]}"></span>${esc(SER[k][1])}</td><td class="r dim">no sensor</td><td class="r">${fK(mod[k])}</td><td></td></tr>`;
  h += `</table><table class="st" style="margin-top:8px"><tr><th>zone</th><th>mode</th><th class="r">setpoint raw<br><span class="dim">(wall)</span></th><th class="r">output</th><th class="r">heat</th></tr>`;
  for (const z of ZONES) {
    const q = zs[z] || {};
    h += `<tr><td class="tag" style="color:${ZC[z]}">${ZNAME[z]}</td><td>${esc(q.mode || "?")}${q.rail_on === false ? ' <span class="warn">rail off</span>' : ""}</td>
      <td class="r">${q.parked ? `<span class="warn" title="setpoint 3 K: parked, as an interlock trip leaves it">parked</span>` : `${fK(q.sp_raw)}<br><span class="dim">${fK(q.sp_true)}</span>`}</td>
      <td class="r">${fin(q.out) ? q.out.toFixed(0) + " %" : "—"}</td><td class="r" title="${esc(q.W_source || "")}">${fW(q.W)}</td></tr>`;
  }
  h += `</table>`;
  const l = m.ln2 || {};
  h += `<div class="note" style="margin-top:6px">LN2: probe ${fin(l.probe_V) ? l.probe_V.toFixed(2) + " V" : "—"} <span class="lvl"><div style="width:${fin(l.frac) ? 100 * l.frac : 0}%"></div></span> ${fin(l.frac) ? (100 * l.frac).toFixed(0) + " %" : ""} · XV3 ${l.xv3 ? "<b>open</b>" : "shut"}${l.auto_open ? " · auto-open armed" : ""}${l.auto_close ? " · auto-close armed" : ""}</div>`;
  $("#nowtbl").innerHTML = h;
  $("#livenotes").innerHTML = (live.notes || []).map(n => `<div class="chk">${esc(n)}</div>`).join("");
  for (const z of ZONES) {
    const q = zs[z] || {};
    $("#spnow-" + z).innerHTML = q.parked ? `parked (3 K)` : fin(q.sp_raw) ? `${q.sp_raw.toFixed(2)} K · wall ${fK(q.sp_true)}${q.sp_expr ? ` · expr <code>${esc(q.sp_expr)}</code>` : ""}` : "—";
  }
  $("#xv3now").textContent = l.xv3 == null ? "—" : l.xv3 ? "open" : "shut";
  const notes = [];
  if (m.gradient_mode === "gradient") notes.push("Slow control is in gradient mode: a change to the gradient (base, ΔT) overwrites these setpoints.");
  if (ZONES.some(z => (zs[z] || {}).parked)) notes.push("The PIDs are parked (setpoint 3 K, outputs 0), as an interlock trip or a restart leaves them. A new setpoint puts a zone back to work.");
  const noPV = ZONES.filter(z => (zs[z] || {}).pv_expr === "");
  if (noPV.length) notes.push(`No PV expression on ${noPV.join(", ")}: that PID reads a frozen PV, not its RTD. Set the PV sources on the dashboard's temperature card ("defaults").`);
  if (m.interlock && m.interlock.pv_tripped) notes.push("The PV interlock is tripped: slow control holds every zone at SP 3 K, output 0.");
  notes.push("Only signed-in people can send (Instrument page). The AI drives slow control through the Pi's own service, not here.");
  $("#ctlnotes").innerHTML = notes.map((n, i) => `<div class="${i === notes.length - 1 ? "note" : "chk"}">${esc(n)}</div>`).join("");
  $("#settle").innerHTML = settleTable(live.settle);
  $("#settlesub").textContent = "present setpoints, tree held where it is";
  const hist = $("#hist");
  if (!(hist.contains(document.activeElement))) wallCharts(hist, liveRows, "t", { measured: true });
  const b = live.model && live.model.budget;
  $("#budget").innerHTML = b ? budgetHTML(b) : "";
  renderPartBox();
}
function budgetHTML(b) {
  let h = `<table class="st"><tr><td>heaters</td><td class="r">${fW(b.heaters_W)}</td><td class="src">${ZONES.map(z => `${z} ${fW(b.per_heater_W[z])}`).join(" · ")}</td></tr>
    <tr><td>from the 295 K chamber</td><td class="r">${fW(b.from_room_W)}</td><td class="src">radiation, the Xe tube, the hangers</td></tr>
    <tr><td>into the tree</td><td class="r">${fW(b.to_tree_W)}</td><td class="src">braids, the nozzle clamp</td></tr>`;
  if (fin(b.into_ln2_W)) h += `<tr><td>into the LN2</td><td class="r">${fW(b.into_ln2_W)}</td><td class="src">${b.boiloff_L_per_h.toFixed(2)} L/h boils off</td></tr>`;
  return h + `</table>`;
}
function aboutHTML() {
  return `<details><summary>what the model is, and what it does not know</summary><ul class="tight note">
    <li>A network of 87 nodes from the CAD (Desktop\\000Assembly.step, the trap's STEP, nozzle_clamp.step), no FEA: NIST k(T) and cp(T), bolted joints, radiation to the 295 K chamber, and voxel models of the cube, the cold fingers, the nozzle clamp, the viewports and the trap post reduced to their ports (Harpole et al. 2024).</li>
    <li>Fitted on the hold logs of 10-29 to 12-05; open loop it follows the walls to 0.5-1.5 K rms. Heaters 24 V / 36 W: 28.9 W each at 21.5 V.</li>
    <li>The trap stands on the cube's bottom flange (Lucas 12-21; placement from the CAD session's as-built): its blank is the cube's floor, where the liquid pools.</li>
    <li>Unconfirmed: the trap's aluminium post on washers, the nozzle clamp touching the tree's top plate, where the heater bores and the cube RTDs sit.</li>
    <li>Read states: the model is driven by the NGE's measured watts and RTD4, and starts from the steady state that matches the walls. Its trap and bottom flange have no sensor to check them.</li>
    <li>The PID emulation uses the PLC's gains scaled as read off the hold logs (approximate). The LN2 side (Demo) is not fitted on transients.</li>
    <li>runs/thermal_20261220/REPORT.md has the fit, the figures and the open questions.</li></ul></details>`;
}

// ---------------------------------------------------------------------------------- demo
async function startDemo(preset) {
  demo.busy = true;
  try {
    const d = await api("demo", { preset: preset || $("#preset").value, speed: parseFloat($("#speed").value) || 60 });
    Object.assign(demo, { sid: d.sid, rows: d.rows, since_t: d.rows.length ? d.rows[d.rows.length - 1].t_s : -1, since_ev: d.view.events_total, events: d.view.events, clock: d.clock, title: d.title, view: d.view, preset: d.preset });
    res.demo.settle = null; res.demo.whatif = null;
    $("#play").textContent = "Pause";
    demoSkeleton();
    repaint(); markerText(); updateDemo();
  } catch (e) { banner("Could not start the demo: " + e.message); }
  demo.busy = false;
}
function pollDemo() {
  if (!demo.sid || demo.busy) return Promise.resolve();
  if (!demo.inflight) demo.inflight = pollDemoOnce().finally(() => { demo.inflight = null; });
  return demo.inflight;
}
async function pollDemoOnce() {
  try {
    const sid = demo.sid, ev0 = demo.since_ev;
    const d = await api(`demo/${sid}?since_t=${demo.since_t}&since_ev=${ev0}`);
    if (mode !== "demo" || demo.sid !== sid || demo.since_ev !== ev0) return;
    demo.view = d.view; demo.clock = d.clock;
    for (const r of d.rows) demo.rows.push(r);
    if (demo.rows.length > 4000) demo.rows = demo.rows.filter((_, i) => i % 2 === 0);
    if (d.rows.length) demo.since_t = d.rows[d.rows.length - 1].t_s;
    demo.events.push(...d.view.events);
    demo.since_ev = d.view.events_total;
    $("#clock").textContent = hms(d.view.t_s);
    banner("");
    repaint(); markerText(); updateDemo();
  } catch (e) {
    if (/ended/.test(e.message)) { banner("That demo had ended; started another."); await startDemo(); }
    else banner("Cannot reach the Thermal page's server: " + e.message);
  }
}
async function demoAct(ref, value) {
  try {
    const r = await api(`demo/${demo.sid}/act`, { ref, value });
    $("#dmsg").innerHTML = `<span class="ok">${esc(r.done)}</span>`;
    await pollDemo();
  } catch (e) { $("#dmsg").innerHTML = `<span class="bad">${esc(e.message)}</span>`; }
}
function demoSkeleton() {
  const v = demo.view, p = (window.PRESETS || []).find(x => x.id === demo.preset) || {};
  const ln2 = v.tree_mode === "ln2";
  $("#side").innerHTML = `<div id="partbox"></div>
  <h2>${esc(demo.title)}</h2><div class="note">${esc(p.about || "")}</div>
  <h2>Zones <span class="sub">the PLC's PI loops; setpoints raw, as the PLC takes them</span></h2>
  <div class="box"><div class="ctl" style="grid-template-columns:6.5em 5.6em 6.4em 1fr">
    <span></span><span class="dim">mode</span><span class="dim">setpoint K</span><span class="dim">now</span>
    ${ZONES.map(z => `<span class="z" style="color:${ZC[z]}">${ZNAME[z]}</span>
      <select id="dm-${z}"><option value="auto">auto</option><option value="manual">manual</option><option value="off">off</option></select>
      <input type="number" step="0.1" id="dsp-${z}" title="Enter: apply (a manual zone takes this as its output, %)">
      <span id="dnow-${z}" class="note"></span>`).join("")}
  </div><div class="note">Enter applies. In manual the box is the output (%).</div></div>
  <h2>${ln2 ? "LN2" : "Tree"} <span class="sub">${ln2 ? "the vessel, XV3 and its fill logic" : "held, as the model was fitted"}</span></h2>
  <div class="box">${ln2 ? `
    <div class="row">level <span class="lvl"><div id="dlvl"></div></span> <b id="dlvltxt"></b></div>
    <div class="row">XV3 <b id="dxv3"></b> <button class="tiny" id="dxv3o">Open</button><button class="tiny" id="dxv3c">Close</button>
      <button class="tiny" id="dpour" title="Put LN2 straight in the vessel">pour 1 L</button></div>
    <div class="row">fill logic <select id="dlogic"><option value="none">by hand</option><option value="auto">autofill 30-90 %</option><option value="thermo">thermostat: tree above</option></select>
      <input type="number" step="0.5" id="dthermo" value="147" title="tree temperature that opens XV3 (K)"> K</div>
    <div class="note" id="dln2note"></div>` : `
    <div class="row">tree root (RTD4) at <input type="number" step="1" id="dtree"> K <span class="note">Enter applies</span></div>`}
    <div class="row">chamber (room) <input type="number" step="1" id="droom"> K</div>
  </div>
  <div class="row" style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:8px 0">
    <button id="dsettle" title="The steady state for the present setpoints and tree">Where it settles</button>
    <button id="dwhatif" title="Run a copy ahead, leaving the demo as it is">What if: run ahead</button>
    <select id="dhz">${HORIZONS.map(([m, s]) => `<option value="${m}" ${m === 240 ? "selected" : ""}>${s}</option>`).join("")}</select>
  </div>
  <div class="msg" id="dmsg"></div>
  <div id="dres"></div>
  <h2>Now <span class="sub">model time <b id="dclock"></b></span></h2><div id="dnow"></div>
  <h2>History <span class="sub">model time</span></h2><div id="dhist" class="charts"></div>
  <h2>Heat</h2><div id="dbudget"></div>
  <h2>Events</h2><div id="events"></div>
  ${aboutHTML()}`;
  for (const z of ZONES) {
    const zz = v.zones[z];
    $("#dm-" + z).value = zz.mode === "external" ? "manual" : zz.mode;
    $("#dm-" + z).onchange = e => demoAct("mode:" + z, e.target.value);
    const inp = $("#dsp-" + z);
    inp.placeholder = zz.mode === "manual" ? zz.out.toFixed(0) : zz.sp_raw.toFixed(2);
    inp.addEventListener("keydown", e => {
      if (e.key !== "Enter") return;
      const x = parseFloat(inp.value);
      if (!isFinite(x)) return;
      demoAct(($("#dm-" + z).value === "manual" ? "out:" : "sp:") + z, x).then(() => { inp.value = ""; });
    });
  }
  if (ln2) {
    $("#dxv3o").onclick = () => demoAct("xv3", true);
    $("#dxv3c").onclick = () => demoAct("xv3", false);
    $("#dpour").onclick = () => demoAct("ln2_L", 1.0);
    const lg = $("#dlogic");
    lg.value = v.ln2.thermostat ? "thermo" : v.ln2.autofill ? "auto" : "none";
    if (v.ln2.thermostat) $("#dthermo").value = v.ln2.thermostat.hi;
    const apply = () => lg.value === "thermo" ? demoAct("thermostat", { hi: parseFloat($("#dthermo").value) || 147 })
      : lg.value === "auto" ? demoAct("autofill", { lo: 0.3, hi: 0.9 }) : (demoAct("autofill", null), demoAct("thermostat", null));
    lg.onchange = apply;
    $("#dthermo").addEventListener("keydown", e => { if (e.key === "Enter") { lg.value = "thermo"; apply(); } });
  } else {
    const t = $("#dtree");
    t.placeholder = fin(v.tree_K) ? v.tree_K.toFixed(1) : "";
    t.addEventListener("keydown", e => { if (e.key === "Enter" && isFinite(parseFloat(t.value))) demoAct("tree", parseFloat(t.value)).then(() => { t.placeholder = t.value; t.value = ""; }); });
  }
  const rm = $("#droom");
  rm.placeholder = v.room_K.toFixed(0);
  rm.addEventListener("keydown", e => { if (e.key === "Enter" && isFinite(parseFloat(rm.value))) demoAct("room", parseFloat(rm.value)).then(() => { rm.placeholder = rm.value; rm.value = ""; }); });
  $("#dsettle").onclick = async () => {
    try { res.demo.settle = await api(`demo/${demo.sid}/settle`, {}); $("#paint").value = "settle"; repaint(); markerText();
      $("#dres").innerHTML = `<h2>Where it settles <span class="sub">present setpoints, tree held at ${fK(res.demo.settle.tree_K, 1)}</span></h2>` + settleTable(res.demo.settle); }
    catch (e) { $("#dmsg").innerHTML = `<span class="bad">${esc(e.message)}</span>`; }
  };
  $("#dwhatif").onclick = async () => {
    $("#dmsg").textContent = "running ahead…";
    try {
      const wi = await api(`demo/${demo.sid}/forecast`, { actions: [], horizon_min: +$("#dhz").value });
      res.demo.whatif = wi; $("#dmsg").textContent = ""; $("#paint").value = "whatif"; repaint();
      renderWhatIf($("#dres"), wi, null, null);
    } catch (e) { $("#dmsg").innerHTML = `<span class="bad">${esc(e.message)}</span>`; }
  };
}
function updateDemo() {
  const v = demo.view;
  if (!v || !$("#dnow")) return;
  $("#dclock").textContent = hms(v.t_s);
  for (const z of ZONES) {
    const q = v.zones[z];
    $("#dnow-" + z).innerHTML = `${q.mode === "auto" ? `SP ${q.sp_raw.toFixed(2)} (wall ${q.sp_true.toFixed(2)})` : q.mode} · ${q.out.toFixed(0)} % · ${fW(q.W)}`;
    const sel = $("#dm-" + z);
    if (document.activeElement !== sel) sel.value = q.mode === "external" ? "manual" : q.mode;
  }
  if (v.ln2) {
    const l = v.ln2;
    $("#dlvl").style.width = (100 * l.frac).toFixed(1) + "%";
    $("#dlvltxt").textContent = `${l.level_L.toFixed(2)} L of ${l.capacity_L} (probe ${l.probe_V.toFixed(2)} V)`;
    $("#dxv3").innerHTML = l.xv3 ? `<span class="ok">open</span> ${l.open_s != null ? dur(l.open_s) : ""}${l.line_cold < 0.6 ? " · line still cooling" : ""}` : "shut";
    $("#dln2note").textContent = `${fW(l.into_W)} into the LN2 · ${l.boiled_L.toFixed(2)} L boiled, ${l.delivered_L.toFixed(2)} L delivered so far`;
  }
  const s = v.sensors;
  let h = `<table class="st">`;
  for (const k of ["t_cube_top", "t_cube_bottom", "t_cube_nozzle", "t_top_clamp", "t_lnvessel_base", "trap_lower", "trap_upper", "bottom_flange"])
    h += `<tr><td><span class="sw" style="--c:${SER[k][0]}"></span>${esc(SER[k][1])}</td><td class="r">${fK(s[k])}</td></tr>`;
  h += `</table>`;
  const cold = Math.min(s.t_cube_top, s.t_cube_bottom);
  if (cold < 161.405) h += `<div class="chk badc">A cube wall is at ${cold.toFixed(1)} K, below xenon's triple point (161.4 K).</div>`;
  $("#dnow").innerHTML = h;
  $("#dbudget").innerHTML = budgetHTML(v.budget);
  const hist = $("#dhist");
  wallCharts(hist, demo.rows, "t_s", { setpoints: true });
  $("#events").innerHTML = demo.events.slice().reverse().map(e => `<div class="${e.kind}"><span class="t">${hms(e.t_s)}</span>${esc(e.text)}</div>`).join("");
  renderPartBox();
}

// ---------------------------------------------------------------------------------- start
function schedule() {
  clearInterval(timer);
  if (mode === "read") { pollLive(); timer = setInterval(pollLive, 3000); }
  else { if (!demo.sid) startDemo(); else { demoSkeleton(); repaint(); markerText(); updateDemo(); } timer = setInterval(pollDemo, 700); }
}
function setMode(m) {
  mode = m;
  $("#readbar").hidden = m !== "read";
  $("#demobar").hidden = m !== "demo";
  const pill = $("#modepill");
  pill.textContent = m === "read" ? "READ" : "DEMO: a model, not the rig";
  pill.className = "pill " + m;
  history.replaceState(null, "", "#" + m);
  $("#paint").value = "now";
  if (m === "read") { readSkeleton(); if (live) { repaint(); markerText(); updateRead(); } }
  else $("#side").innerHTML = "";
  schedule();
}
function fillRanges() {
  const r = $("#crange"), m = $("#cmode").value;
  r.innerHTML = RANGES[m].map(x => m === "rel" ? `<option value="${x}" ${x === 5 ? "selected" : ""}>± ${x} K</option>`
    : `<option value="${x}">${x === "auto" ? "auto range" : x.replace("-", "–") + " K"}</option>`).join("");
}
async function init() {
  try { L = await api("layout"); } catch (e) { banner("Cannot load the model's layout: " + e.message); return; }
  $("#sub").textContent = `· ${L.mesh.parts.length} parts of the CAD on ${L.model.nodes} model nodes`;
  let buf;
  try {
    const r = await fetch(API + "mesh.bin", { cache: "no-store" });
    if (!r.ok) throw new Error("HTTP " + r.status);
    buf = await r.arrayBuffer();
  } catch (e) { banner("Cannot load the CAD: " + e.message); }
  if (buf) {
    try {
      viewer = createViewer($("#gl"), L.mesh, buf, { onHover, onPick, onRender: placeMarkers, xray: ["cube", "viewports"] });
    } catch (e) { banner("Cannot draw the CAD here: " + e.message); }
  }
  // tools
  const gs = Object.entries(L.mesh.groups);
  $("#groups").innerHTML = `<table class="st">` + gs.map(([g, lab]) => `<tr><td>${esc(lab)}</td>
    <td><label><input type="checkbox" data-show="${g}" checked> shown</label></td>
    <td><label><input type="checkbox" data-xray="${g}" ${["cube", "viewports"].includes(g) ? "checked" : ""}> see-through</label></td></tr>`).join("") + `</table>`;
  $("#groups").addEventListener("change", e => {
    if (!viewer) return;
    const t = e.target;
    if (t.dataset.show) viewer.setGroupVisible(t.dataset.show, t.checked);
    else if (t.dataset.xray) viewer.setXray([...document.querySelectorAll("[data-xray]")].filter(x => x.checked).map(x => x.dataset.xray));
    repaint();
  });
  document.querySelectorAll("[data-view]").forEach(b => b.onclick = () => viewer && viewer.view(b.dataset.view));
  const ORB = { front: [Math.PI, 0.12], side: [-Math.PI / 2, 0.12], top: [-Math.PI / 2, 1.5] };
  document.querySelectorAll("[data-orbit]").forEach(b => b.onclick = () => viewer && viewer.orbit(...ORB[b.dataset.orbit]));
  fillRanges();
  $("#cmode").onchange = () => { colour.mode = $("#cmode").value; fillRanges(); repaint(); };
  $("#crange").onchange = repaint;
  $("#paint").onchange = () => { repaint(); markerText(); renderPartBox(); };
  $("#showlabels").onchange = () => viewer && viewer.redraw();
  $("#labelsopen").onclick = () => { for (const k in markerEls) { minimised[k] = false; markerEls[k].classList.remove("min"); } saveMin(); placeMarkers(); };
  $("#labelsmin").onclick = () => { for (const k in markerEls) { minimised[k] = true; markerEls[k].classList.add("min"); } saveMin(); placeMarkers(); };
  const tools = $("#tools"), tb = $("#toolsbtn");
  const fold = open => { tools.classList.toggle("folded", !open); tb.textContent = open ? "View ▾" : "View ▸"; try { localStorage.setItem("thermal.tools.open", open ? "1" : ""); } catch (e) { /* */ } };
  fold(localStorage.getItem("thermal.tools.open") === "1");
  tb.onclick = () => fold(tools.classList.contains("folded"));
  buildMarkers();
  // demo bar
  const pr = await api("presets");
  window.PRESETS = pr.presets;
  $("#preset").innerHTML = pr.presets.map(p => `<option value="${p.id}">${esc(p.title)}</option>`).join("");
  $("#speed").innerHTML = pr.speeds.map(s => `<option value="${s}" ${s === 60 ? "selected" : ""}>${s}× ${s === 1 ? "(real time)" : s === 60 ? "(1 min per s)" : s === 1800 ? "(30 min per s)" : s === 3600 ? "(1 h per s)" : ""}</option>`).join("");
  $("#mode").addEventListener("change", e => setMode(e.target.value));
  $("#preset").addEventListener("change", () => startDemo());
  $("#restart").addEventListener("click", () => startDemo());
  $("#play").addEventListener("click", async () => {
    const run = !(demo.clock.running);
    await api(`demo/${demo.sid}/clock`, { running: run });
    demo.clock.running = run; $("#play").textContent = run ? "Pause" : "Run";
  });
  $("#speed").addEventListener("change", async e => { if (demo.sid) await api(`demo/${demo.sid}/clock`, { speed: parseFloat(e.target.value) }); });
  $("#heatersoff").addEventListener("click", () => demoAct("heaters_off"));
  $("#resync").addEventListener("click", async () => { try { await api("resync", {}); liveRows = []; liveSince = 0; pollLive(); } catch (e) { banner(e.message); } });
  const m = location.hash.slice(1) === "demo" ? "demo" : "read";
  $("#mode").value = m;
  setMode(m);
}
init();
