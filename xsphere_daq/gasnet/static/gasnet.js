// The gas page (xsphere_daq/gasnet/web.py): the P&ID drawn from the netlist with the rig's states
// on it (Read states), or a model of its own to click around in (Demo). Nothing here writes to
// the rig: in Read states a click sets what nobody can read (hand valves) or asks "what if".
"use strict";

const API = "api/";
const NS = "http://www.w3.org/2000/svg";
const $ = (s, el = document) => el.querySelector(s);
// The dataviz palette's dark-mode steps, fixed order; colour follows the thing, not its rank.
const C = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"];
const SERIES = {
  "PI-1": [C[0], ""], "P:XB-1": [C[0], "dash"], "PI-2": [C[3], ""], "PI-3": [C[4], ""],
  "PI-4": [C[2], ""], "P:SC-1": [C[2], "dash"], "P:XB-2": [C[1], ""], "P:XB-3": [C[5], ""],
  "TI-1": [C[2], ""], "TI-2": [C[6], ""], "TI-3": [C[7], ""], "T:XB-1": [C[0], ""], "T:XB-2": [C[1], ""],
  "cond:XB-1": [C[0], ""], "cond:XB-2": [C[1], ""], "cond:SC-1": [C[2], ""], "cond:XB-3": [C[5], ""],
  "cond:elsewhere": [C[6], ""], "lost": [C[7], ""],
  "LI-1": [C[0], ""], "LI-2": [C[1], ""], "LI-3": [C[2], ""],
};
const NAMES = {
  "P:XB-1": "XB-1 itself", "P:XB-2": "XB-2 (ballast)", "P:XB-3": "XB-3 (4 L)", "P:SC-1": "cube",
  "T:XB-1": "XB-1", "T:XB-2": "XB-2", "cond:XB-1": "in XB-1", "cond:XB-2": "in XB-2",
  "cond:SC-1": "in the cube", "cond:XB-3": "in XB-3", "cond:elsewhere": "elsewhere",
  "lost": "lost (vented/pumped)", "LI-1": "JK-1 (XB-1's flask)", "LI-2": "JK-2 (XB-2's flask)",
  "LI-3": "CR-1 (cryostat)",
};
const LN2 = "#338ced", LN2_DRY = "#2b3540", AIR = "#7d8590", VAC = "#36404a", UNKNOWN = "#4a4a4a";
const NO_LINE = new Set(["bottle", "chamber", "vessel", "dewar", "gauge", "analyser", "thermometer",
                         "level", "heater"]);
const QUIET = new Set(["vcr_fitting", "tube", "welded_tube", "cf_flange", "vcr_cf_adapter", "mnpt_thread"]);
const HORIZONS = [[10, "10 min"], [30, "30 min"], [60, "1 h"], [120, "2 h"], [240, "4 h"], [720, "12 h"], [1440, "24 h"]];

let L = null;                    // the layout (api/layout)
let mode = "read";
let live = null;                 // the last api/live
let V = null;                    // the view being drawn
const demo = { sid: null, rows: [], since_t: -1, since_ev: 0, events: [], clock: {}, title: "", busy: false };
const wi = { list: [], horizon: 60, result: null, running: false };
let partEls = {}, valEls = {}, routeEls = [], hitEls = [], ppEls = [], portRoute = {}, comp = {};
let popRef = null, popZone = null, hoverZone = null;
let vb = null, vbFit = null;

// ---------------------------------------------------------------------------------- helpers
async function api(path, body) {
  const opt = body === undefined ? { cache: "no-store" }
    : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
  const r = await fetch(API + path, opt);
  let j = {};
  try { j = await r.json(); } catch (e) { /* no body */ }
  if (!r.ok) {
    const d = j.detail;
    throw new Error(typeof d === "string" ? d : d ? JSON.stringify(d) : (r.statusText || ("HTTP " + r.status)));
  }
  return j;
}
function mk(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
function esc(s) { return String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }
function fmtP(p) {
  if (p == null || !isFinite(p)) return "?";
  if (p >= 1000) return (p / 1000).toFixed(p >= 10000 ? 1 : 2) + " bar";
  if (p >= 10) return p.toFixed(0) + " mbar";
  if (p >= 1) return p.toFixed(1) + " mbar";
  if (p <= 0) return "0 mbar";
  return p.toExponential(1) + " mbar";
}
function fmtK(k) { return k == null || !isFinite(k) ? "?" : k.toFixed(1) + " K"; }
function fmtMmol(m) { return m == null ? "?" : (m >= 10 ? m.toFixed(0) : m.toFixed(1)) + " mmol"; }
function hms(s) {
  s = Math.max(0, Math.round(s));
  const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
  return h ? `${h}:${String(m).padStart(2, "0")}:${String(x).padStart(2, "0")}` : `${m}:${String(x).padStart(2, "0")}`;
}
function ago(s) { return s == null ? "" : s < 90 ? `${s.toFixed(0)} s` : `${(s / 60).toFixed(0)} min`; }
const RAMP = [[74, 53, 34], [138, 85, 30], [210, 122, 30], [245, 168, 74], [255, 221, 168]];
function pColor(p) {
  if (p == null || !isFinite(p)) return UNKNOWN;
  if (p <= 1e-4) return VAC;
  let t = (Math.log10(p) + 4) / 9;
  t = Math.max(0, Math.min(1, t));
  const x = t * (RAMP.length - 1), i = Math.min(Math.floor(x), RAMP.length - 2), f = x - i;
  return `rgb(${RAMP[i].map((v, k) => Math.round(v + (RAMP[i + 1][k] - v) * f))})`;
}
function tColor(k) {           // a bottle's tint: 77 K icy, room dark
  if (k == null) return "#1a1a1a";
  const f = Math.max(0, Math.min(1, (k - 77) / (296 - 77)));
  const a = [30, 80, 130], b = [26, 26, 26];
  return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * f))})`;
}
function rot(v, deg) {          // the netlist rotates counter-clockwise on a y-down page
  const r = -deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
  return [v[0] * c - v[1] * s, v[0] * s + v[1] * c];
}
const kindOf = ref => L.kinds[ref];
const isHand = ref => !!L.hand_parts[ref];

// ---------------------------------------------------------------------------------- the drawing
function build() {
  const svg = $("#pid");
  svg.innerHTML = "";
  const [x0, y0, x1, y1] = L.bounds;
  vbFit = [x0 - 6, y0 - 5, (x1 - x0) + 14, (y1 - y0) + 10];
  vb = vbFit.slice();
  setVB();
  const gR = mk("g", { id: "routes" }, svg), gP = mk("g", { id: "pp" }, svg),
        gS = mk("g", { id: "parts" }, svg), gL = mk("g", { id: "labels" }, svg),
        gH = mk("g", { id: "hits" }, svg);
  partEls = {}; valEls = {}; routeEls = []; hitEls = []; ppEls = []; portRoute = {}; comp = {};
  for (const c of L.components) comp[c.ref] = c;
  // routes
  L.routes.forEach((r, i) => {
    const pts = r.points.map(p => p.join(",")).join(" ");
    const cf = r.kind === "pipe" && isCF(r);
    const e = mk("polyline", { points: pts, class: `route ${r.kind}${cf ? " cf" : ""}` }, gR);
    routeEls.push(e);
    portRoute[r.a] = i; portRoute[r.b] = i;
    if (r.kind === "pipe") {
      const h = mk("polyline", { points: pts, class: "hit", "data-route": i }, gH);
      h.addEventListener("mousemove", ev => hoverRoute(i, ev));
      h.addEventListener("mouseleave", () => { setHover(null); hideTip(); });
      h.addEventListener("click", ev => { ev.stopPropagation(); openPop(null, ev, i); });
      hitEls.push(h);
    }
  });
  // the lines through each part, from its middle to each port
  for (const c of L.components) {
    const k = kindOf(c.ref);
    if (NO_LINE.has(k)) continue;
    for (const [p, info] of Object.entries(c.ports)) {
      if (info.kind !== "process" || !info.connected) continue;
      const port = `${c.ref}.${p}`;
      const ri = portRoute[port];
      const cf = ri != null && routeEls[ri].classList.contains("cf");
      const e = mk("line", { x1: c.at[0], y1: c.at[1], x2: info.at[0], y2: info.at[1], class: "pp" + (cf ? " cf" : "") }, gP);
      ppEls.push([port, e]);
    }
  }
  // symbols
  for (const c of L.components) {
    const g = drawPart(c, gS);
    if (g) partEls[c.ref] = g;
    drawLabels(c, gL);
  }
  for (const x of L.extras || []) drawExtra(x, gS, gL);
  svg.addEventListener("click", () => closePop());
  drawKey();
  initPanZoom(svg);
}
function isCF(r) {
  const a = r.a.split(".")[0], b = r.b.split(".")[0];
  const cf = new Set(["CF-1", "CF-2", "CF-3", "CF-4", "XV-8", "AI-3", "PI-3", "VP-2"]);
  return (a.startsWith("CF-") || b.startsWith("CF-")) && cf.has(a) && cf.has(b);
}

function drawPart(c, parent) {
  const k = kindOf(c.ref), t = c.type;
  if (QUIET.has(t) && t !== "mnpt_thread") return null;
  const g = mk("g", { class: `part k-${k} t-${t}`, transform: `translate(${c.at[0]},${c.at[1]}) rotate(${-c.rot})`, "data-ref": c.ref }, parent);
  if (k === "junction" && (t === "tee" || t === "cross")) {
    mk("circle", { r: .3, class: "node" }, g);
    g.classList.remove("part");
    return null;
  }
  if (t === "mnpt_thread") {
    mk("line", { x1: -.7, y1: 0, x2: .7, y2: 0, stroke: "#bbb", "stroke-width": .3 }, g);
    g.classList.remove("part");
    return null;
  }
  switch (k) {
    case "valve": {
      mk("path", { d: "M-1.6,-.95 L1.6,.95 L1.6,-.95 L-1.6,.95 Z", class: "body" }, g);
      if (t === "pneumatic_valve") {
        mk("line", { x1: 0, y1: 0, x2: 0, y2: -1.05, class: "stem" }, g);
        mk("path", { d: "M-.75,-1.05 A.75,.75 0 0 1 .75,-1.05 Z", class: "act" }, g);
      } else if (t === "solenoid_valve") {
        mk("line", { x1: 0, y1: 0, x2: 0, y2: -1, class: "stem" }, g);
        mk("rect", { x: -.65, y: -2.2, width: 1.3, height: 1.2, class: "act" }, g);
        mk("path", { d: "M-.65,-1.6 L.65,-1.6", class: "stem" }, g);
      }
      break;
    }
    case "needle": {
      mk("path", { d: "M-1.6,-.95 L1.6,.95 L1.6,-.95 L-1.6,.95 Z", class: "body" }, g);
      mk("line", { x1: 0, y1: -.15, x2: 0, y2: -1.8, class: "stem" }, g);
      mk("line", { x1: -.7, y1: -1.8, x2: .7, y2: -1.8, class: "stem" }, g);
      mk("path", { d: "M-.32,-.75 L.32,-.75 L0,-.12 Z", class: "act" }, g);
      break;
    }
    case "regulator": {
      mk("path", { d: "M-1,-.65 L1,.65 L1,-.65 L-1,.65 Z", class: "body" }, g);
      mk("line", { x1: 0, y1: 0, x2: 0, y2: -.9, class: "stem" }, g);
      mk("path", { d: "M-.8,-.9 A.8,.55 0 0 1 .8,-.9 Z", class: "act" }, g);
      mk("path", { d: "M-.5,-1.9 L.5,-1.55", class: "stem" }, g);
      break;
    }
    case "burst": {
      mk("rect", { x: -.55, y: -.95, width: 1.1, height: 1.9, class: "body" }, g);
      mk("path", { d: "M-.15,-.8 Q.45,0 -.15,.8", class: "disk" }, g);
      mk("path", { d: "M0,-.8 L.3,-.35 L-.25,0 L.3,.35 L0,.8", class: "jag" }, g);
      break;
    }
    case "pump": {
      mk("circle", { r: 1.6, class: "body" }, g);
      if (t === "turbo_pump") {
        const r = mk("g", { class: "rotor" }, g);
        for (const a of [0, 60, 120]) {
          const [x, y] = rot([1.15, 0], a);
          mk("line", { x1: -x, y1: -y, x2: x, y2: y }, r);
        }
        mk("circle", { r: .3, fill: "#1a1a1a" }, r);
        mk("path", { d: "M-1.15,-1.15 L1.15,1.15 M1.15,-1.15 L-1.15,1.15", class: "xdmg" }, g);
      } else {
        mk("path", { d: "M-1.6,0 L.85,-1.35 M-1.6,0 L.85,1.35", class: "stem" }, g);
      }
      break;
    }
    case "bottle": {
      mk("rect", { x: -1.3, y: -2.6, width: 2.6, height: 5.2, rx: 1.1, class: "body" }, g);
      mk("rect", { x: -.45, y: -3, width: .9, height: .5, class: "act" }, g);
      mk("rect", { x: -1.1, y: 2.4, width: 2.2, height: 0, class: "condfill" }, g);
      break;
    }
    case "chamber": {
      mk("rect", { x: -3, y: -4, width: 6, height: 8, rx: .6, class: "body" }, g);
      mk("rect", { x: -2.75, y: 3.75, width: 5.5, height: 0, class: "condfill" }, g);
      break;
    }
    case "vessel": {
      mk("rect", { x: -1.85, y: -2.9, width: 3.7, height: 5.8, rx: .3, class: "body" }, g);
      mk("rect", { x: -1.6, y: 2.7, width: 3.2, height: 0, class: "ln2fill" }, g);
      g.classList.add("vessel");
      break;
    }
    case "dewar": {
      mk("rect", { x: -2.9, y: -2.9, width: 5.8, height: 5.8, rx: .9, class: "body" }, g);
      mk("rect", { x: -2.6, y: 2.6, width: 5.2, height: 0, class: "ln2fill" }, g);
      g.classList.add("dewar");
      break;
    }
    case "gauge": case "analyser": case "thermometer": case "level": {
      mk("circle", { r: 1, class: "bubble" }, g);
      break;
    }
    case "heater": {
      mk("rect", { x: -.8, y: -1.6, width: 1.6, height: 3.2, class: "body" }, g);
      mk("path", { d: "M0,-1.3 L.45,-.9 L-.45,-.45 L.45,0 L-.45,.45 L.45,.9 L0,1.3", class: "coil" }, g);
      break;
    }
    case "reservoir": {
      mk("path", { d: "M0,0 L-.9,-.7 L-.9,.7 Z", class: "body" }, g);
      g.classList.remove("part");
      return null;
    }
    default: {
      if (t === "gas_purifier") {
        mk("rect", { x: -1.6, y: -.9, width: 3.2, height: 1.8, class: "body" }, g);
        mk("path", { d: "M-1.1,.9 L.1,-.9 M-.1,.9 L1.1,-.9", class: "stem" }, g);
      } else return null;
    }
  }
  g.addEventListener("mousemove", ev => hoverPart(c.ref, ev));
  g.addEventListener("mouseleave", () => { setHover(null); hideTip(); });
  g.addEventListener("click", ev => { ev.stopPropagation(); openPop(c.ref, ev); });
  return g;
}

function txt(parent, x, y, s, cls, anchor) {
  const e = mk("text", { x, y, class: cls, "text-anchor": anchor || "middle" }, parent);
  e.textContent = s;
  return e;
}
// Where a part's tag and value go: away from its actuator or its pipe.
const LABEL_AT = {
  "XB-3": { side: "left" }, "XB-1": { side: "right" }, "XB-2": { side: "right" },
  "HTR-1": { dx: -1.4, dy: 0, anchor: "end" }, "HTR-3": { dx: 1.4, dy: 0, anchor: "start" },
  "HTR-2": { dx: 0, dy: 1.9, anchor: "middle" },
  "XV-11": { dx: 1.5, dy: -.1, anchor: "start" }, "RG-1": { dx: -1.5, dy: .2, anchor: "end" },
  "VP-1": { dx: 0, dy: 2.6 }, "VP-2": { dx: 0, dy: 2.6 }, "VP-3": { dx: 0, dy: 2.6 }, "VP-4": { dx: 0, dy: 2.6 },
  "SV-2": { dx: -2.1, dy: -1.75, anchor: "end" }, "SV-3": { dx: -2.1, dy: -1.75, anchor: "end" },
  "LI-1": { vdx: 0, vdy: 2.1, vanchor: "middle" },
  "DW-1": { dx: 3.5, dy: -.5, anchor: "start" },
};
function drawLabels(c, parent) {
  const k = kindOf(c.ref), t = c.type, [x, y] = c.at;
  const o = LABEL_AT[c.ref] || {};
  let tag = null, val = null;
  if (t === "gas_purifier") {
    txt(parent, x + 1.6, y - .2, `${c.ref} ${c.label}`, "lab", "start");
    return;
  }
  if (k === "junction") {
    const land = { "VCR-8": "Cross A", "VCR-3": "Cross B" }[c.ref];
    if (land) txt(parent, x + .7, y - .7, land, "lab land", "start");
    return;
  }
  if (k === "reservoir") {
    const p = Object.values(c.ports)[0];
    const d = p ? [x - (p.at[0] - x) * 1.9, y - (p.at[1] - y) * 1.9 + .3] : [x, y];
    txt(parent, d[0], d[1], "ATM", "lab small", "middle");
    return;
  }
  if (["gauge", "analyser", "thermometer", "level"].includes(k)) {
    const [letters, num] = c.ref.split("-");
    txt(parent, x, y - .05, letters, "inbub");
    txt(parent, x, y + .62, num, "inbub");
    const p = Object.values(c.ports)[0];
    const dx = p ? x - p.at[0] : 0, dy = p ? y - p.at[1] : 1;
    let ax = x + dx * 1.45, ay = y + dy * 1.45 + .32, anchor = dx > .1 ? "start" : dx < -.1 ? "end" : "middle";
    if (Math.abs(dx) < .1) ay += dy > 0 ? .55 : -.2;
    if (o.vdx != null) { ax = x + o.vdx; ay = y + o.vdy; anchor = o.vanchor || "middle"; }
    val = txt(parent, ax, ay, "", "val", anchor);
    valEls[c.ref] = [val];
    return;
  }
  if (k === "bottle") {
    const side = o.side || "right", s = side === "right" ? 1 : -1, an = side === "right" ? "start" : "end";
    txt(parent, x + s * 1.8, y - 2.2, c.ref, "lab", an);
    txt(parent, x + s * 1.8, y - 1.25, c.label, "lab small", an);
    valEls[c.ref] = [0, 1, 2].map(i => txt(parent, x + s * 1.8, y - .2 + i * 1.05, "", "val", an));
    return;
  }
  if (k === "chamber") {
    txt(parent, x, y - 2.6, `${c.ref}`, "lab");
    txt(parent, x, y - 1.6, c.label, "lab small");
    valEls[c.ref] = [0, 1, 2].map(i => txt(parent, x, y - .3 + i * 1.05, "", "val"));
    return;
  }
  if (k === "vessel") {
    txt(parent, x, y + 4.1, c.ref, "lab");
    txt(parent, x, y - 3.5, c.label, "lab small");
    valEls[c.ref] = [txt(parent, x, y + 5.1, "", "val")];
    return;
  }
  if (k === "dewar") {
    const dx = o.dx ?? 0, dy = o.dy ?? 4.1, an = o.anchor || "middle";
    txt(parent, x + dx, y + dy, `${c.ref} ${c.label}`, "lab", an);
    valEls[c.ref] = [txt(parent, x + dx, y + dy + 1, "", "val", an)];
    return;
  }
  if (k === "heater") {
    const dx = o.dx ?? 0, dy = o.dy ?? 2.5, an = o.anchor || "middle";
    txt(parent, x + dx, y + dy, c.ref, "lab", an);
    valEls[c.ref] = [txt(parent, x + dx, y + dy + 1, "", "val", an)];
    return;
  }
  if (["valve", "needle", "regulator", "burst", "pump"].includes(k)) {
    let dx, dy, an;
    if (o.dx != null) { dx = o.dx; dy = o.dy; an = o.anchor || "middle"; }
    else {
      const ax = rot([1, 0], c.rot);                     // the flow axis
      const horiz = Math.abs(ax[0]) > .5;
      const actv = rot([0, -1], c.rot);                  // where its actuator points
      const hasAct = ["pneumatic_valve", "solenoid_valve", "needle_valve", "regulator"].includes(t);
      if (horiz) {
        const below = !(hasAct && actv[1] > .5);
        dx = 0; dy = below ? (k === "pump" ? 2.6 : 2.0) : -2.9; an = "middle";
        if (!below && hasAct) dy = -2.6;
      } else {
        const right = !(hasAct && actv[0] > .5);
        dx = right ? 1.5 : -1.5; dy = -.15; an = right ? "start" : "end";
      }
    }
    txt(parent, x + dx, y + dy, c.ref, "lab", an);
    valEls[c.ref] = [txt(parent, x + dx, y + dy + 1, "", "val", an)];
    if (k === "pump") valEls[c.ref].push(txt(parent, x + dx, y + dy + 1.9, "", "val", an));
  }
}
function drawExtra(x, gS, gL) {
  const g = mk("g", { class: "part extra", transform: `translate(${x.at[0]},${x.at[1]})`, "data-ref": x.id }, gS);
  if (x.lead_to) mk("line", { x1: x.at[0], y1: x.at[1], x2: x.lead_to[0], y2: x.lead_to[1], class: "route thermal" }, gS.parentNode.querySelector("#routes"));
  if (x.kind === "turbo") {
    mk("circle", { r: 1.6, class: "body" }, g);
    const r = mk("g", { class: "rotor" }, g);
    for (const a of [0, 60, 120]) { const [u, v] = rot([1.15, 0], a); mk("line", { x1: -u, y1: -v, x2: u, y2: v }, r); }
    mk("circle", { r: .3, fill: "#1a1a1a" }, r);
  }
  txt(gL, x.at[0], x.at[1] + 2.6, x.label, "lab");
  valEls[x.id] = [txt(gL, x.at[0], x.at[1] + 3.6, "", "val")];
  txt(gL, x.at[0], x.at[1] - 2.1, "not on the netlist", "lab small");
  partEls[x.id] = g;
  g.addEventListener("mousemove", ev => hoverPart(x.id, ev));
  g.addEventListener("mouseleave", hideTip);
  g.addEventListener("click", ev => { ev.stopPropagation(); openPop(x.id, ev); });
}
function drawKey() {
  const stops = [];
  for (let i = 0; i <= 20; i++) stops.push(`${pColor(10 ** (-4 + 9 * i / 20))} ${i * 5}%`);
  // Folds to one line ("Key ▸"), as the Thermal page's panel does (Lucas 12-21); starts folded,
  // and the browser remembers the choice.
  $("#key").innerHTML = `<button class="khead" id="keyToggle" title="show or hide the key">Key <span id="keyCaret"></span></button>
    <div class="kbody">pressure in the pipes (xenon + air)
    <div class="bar" style="background: linear-gradient(90deg, ${stops.join(",")})"></div>
    <div class="ticks"><span>1e-4</span><span>0.01</span><span>1</span><span>100 mbar</span><span>10 bar</span></div>
    <div><span style="color:${LN2}">━</span> LN2 flowing · <span style="color:${VAC}">━</span> vacuum ·
    <span style="color:${AIR}">━</span> room air</div>
    <div>valves: filled with the gas colour = open, black = shut</div>
    <div id="keyread">dashed, <i>?</i> = nobody reads it and nobody has said: assumed</div></div>`;
  $("#keyToggle").addEventListener("click", ev => { ev.stopPropagation(); setKeyOpen($("#key").classList.contains("folded")); });
  let open = false;
  try { open = localStorage.getItem("gasnet.keyOpen") === "1"; } catch (e) { /* no storage: folded */ }
  setKeyOpen(open);
}
function setKeyOpen(open) {
  $("#key").classList.toggle("folded", !open);
  $("#keyCaret").textContent = open ? "▾" : "▸";
  $("#keyToggle").setAttribute("aria-expanded", open ? "true" : "false");
  try { localStorage.setItem("gasnet.keyOpen", open ? "1" : "0"); } catch (e) { /* no storage */ }
}

// ---------------------------------------------------------------------------------- pan and zoom
function setVB() { $("#pid").setAttribute("viewBox", vb.join(" ")); }
function initPanZoom(svg) {
  svg.addEventListener("wheel", ev => {
    ev.preventDefault();
    const r = svg.getBoundingClientRect();
    const s = Math.min(vb[2] / r.width, vb[3] / r.height);
    const ox = vb[0] + (ev.clientX - r.left - (r.width - vb[2] / s) / 2) * s;
    const oy = vb[1] + (ev.clientY - r.top - (r.height - vb[3] / s) / 2) * s;
    const f = Math.exp(ev.deltaY * 0.0015);
    const w = Math.max(15, Math.min(vbFit[2] * 1.5, vb[2] * f)), h = vb[3] * (w / vb[2]);
    vb = [ox - (ox - vb[0]) * (w / vb[2]), oy - (oy - vb[1]) * (h / vb[3]), w, h];
    setVB();
  }, { passive: false });
  let drag = null;
  svg.addEventListener("mousedown", ev => { if (ev.button === 0) drag = [ev.clientX, ev.clientY, vb[0], vb[1], false]; });
  window.addEventListener("mousemove", ev => {
    if (!drag) return;
    const r = svg.getBoundingClientRect();
    const s = Math.max(vb[2] / r.width, vb[3] / r.height);
    const dx = ev.clientX - drag[0], dy = ev.clientY - drag[1];
    if (Math.abs(dx) + Math.abs(dy) > 3) drag[4] = true;
    if (drag[4]) { vb[0] = drag[2] - dx * s; vb[1] = drag[3] - dy * s; setVB(); }
  });
  window.addEventListener("mouseup", ev => {
    if (drag && drag[4]) { ev.stopPropagation(); svg.addEventListener("click", e => e.stopPropagation(), { capture: true, once: true }); }
    drag = null;
  });
  svg.addEventListener("dblclick", () => { vb = vbFit.slice(); setVB(); });
}

// ---------------------------------------------------------------------------------- painting a view
function zoneOf(ref) { const c = V && V.comps[ref]; return c && c.zone != null ? c.zone : null; }
function zoneSource(z) {
  if (mode !== "read" || !live || z == null) return null;
  return live.zones[V.zones[z].label] || null;
}
function routeColor(i) {
  const z = V.routes[i];
  if (z === "wet") return LN2;
  if (z === "dry") return LN2_DRY;
  if (z == null) return null;
  const Z = V.zones[z];
  return Z.res ? AIR : pColor(Z.P);
}
function paint() {
  if (!V || !L) return;
  L.routes.forEach((r, i) => {
    const e = routeEls[i];
    if (r.kind === "thermal") {
      const ves = [r.a, r.b].map(p => p.split(".")[0]).find(ref => kindOf(ref) === "vessel");
      e.classList.toggle("cold", !!(ves && V.comps[ves] && V.comps[ves].liquid));
      return;
    }
    if (r.kind !== "pipe") return;
    e.style.stroke = routeColor(i);
    const z = V.routes[i];
    const src = typeof z === "number" ? zoneSource(z) : null;
    e.style.strokeDasharray = src && src.source === "assumed" && !V.zones[z].res ? ".7 .45" : "";
    e.classList.toggle("zhl", hoverZone != null && z === hoverZone);
  });
  for (const [port, e] of ppEls) {
    const ri = portRoute[port];
    let col = ri != null ? routeColor(ri) : null;
    if (col == null && V.ports[port] != null) col = V.zones[V.ports[port]].res ? AIR : pColor(V.zones[V.ports[port]].P);
    e.style.stroke = col || "#777";
    e.classList.toggle("zhl", hoverZone != null && V.ports[port] === hoverZone);
  }
  for (const [ref, g] of Object.entries(partEls)) paintPart(ref, g);
}
function setText(ref, lines, classes) {
  const els = valEls[ref];
  if (!els) return;
  els.forEach((e, i) => {
    e.textContent = lines[i] ?? "";
    e.setAttribute("class", "val" + ((classes && classes[i]) ? " " + classes[i] : ""));
  });
}
function srcOf(ref) { return mode === "read" && live ? (live.source[ref] || null) : null; }
// The closed valves whose opening would damage a running turbo (the model tries each one).
function guardsOf(ref) { return ((V && V.guards) || []).filter(x => x.valve === ref); }
function tagOf(ref) { return mode === "read" && live ? (live.tags[ref] || null) : null; }
function paintPart(ref, g) {
  const c = V.comps[ref], k = kindOf(ref), src = srcOf(ref), tag = tagOf(ref);
  const handCls = src ? (src.source === "hand" ? "hand" : src.source === "assumed" ? "assumed" : "") : "";
  g.classList.toggle("sel", ref === popRef);
  if ((L.extras || []).some(x => x.id === ref)) return paintExtra(ref, g);
  if (k === "valve" || k === "needle") {
    const open = c ? (k === "needle" ? c.opening > 0 : c.open) : false;
    g.classList.toggle("closed", !open);
    g.classList.toggle("unknown", src != null && src.source === "assumed");
    const body = g.querySelector(".body");
    let fill = "#0b0b0b";
    if (open) {
      if (c.circuit === "ln2") fill = (V.comps[ref] && isWet(ref)) ? LN2 : LN2_DRY;
      else if (c.zones) fill = V.zones[c.zones[0]].res ? AIR : pColor(V.zones[c.zones[0]].P);
    }
    body.style.fill = fill;
    g.classList.toggle("guard", guardsOf(ref).length > 0);
    let s = k === "needle" ? (c.opening > 0 ? `${Math.round(c.opening * 100)}% open` : "shut") : (open ? "open" : "shut");
    if (src && src.source === "assumed") s = "? (" + s + ")";
    if (tag && tag.commanded && tag.state && tag.commanded !== tag.state) s += ` (told ${tag.commanded === "open" ? "open" : "shut"})`;
    setText(ref, [s], [handCls]);
  } else if (k === "pump") {
    g.classList.toggle("on", !!(c && c.on));
    const inZ = c && c.zones ? V.zones[c.zones[0]] : null;
    g.querySelector(".body").style.fill = c && c.on ? "#1f1f1f" : "#0b0b0b";
    let s = c && c.on ? "on" : "off", s2 = "";
    if (tag && tag.kind === "turbo" && tag.hz != null) { s = tag.on ? "on" : "off"; s2 = `${tag.hz.toFixed(0)} Hz, ${tag.power_w ?? "?"} W`; }
    if (src && src.source === "assumed") s2 = "(assumed)";
    g.classList.toggle("damaged", !!(c && c.damaged));
    if (c && c.damaged) { setText(ref, ["DAMAGED", "replace it"], ["bad", "small bad"]); return; }
    if (c && c.on && c.at_speed === false && !tag) s2 = "starting";
    setText(ref, [s, s2], [tag && tag.warning ? "stale" : handCls, "small " + (tag && tag.warning ? "stale" : handCls)]);
  } else if (k === "burst") {
    g.classList.toggle("ruptured", !!(c && c.ruptured));
    setText(ref, [c && c.ruptured ? "RUPTURED" : "intact"], [c && c.ruptured ? "bad" : handCls]);
  } else if (k === "regulator") {
    setText(ref, [c ? `${fmtP(c.setpoint)} out` : ""], [handCls]);
  } else if (k === "bottle") {
    const P = c.P, cold = c.cond_mmol > 0.05;
    g.querySelector(".body").style.fill = tColor(c.T);
    const h = cold ? Math.min(4.6, .5 + 4.1 * Math.min(1, c.cond_mmol / 150)) : 0;
    const f = g.querySelector(".condfill");
    f.setAttribute("y", 2.4 - h); f.setAttribute("height", h);
    const zs = zoneSource(c.zone);
    const pcls = zs ? (zs.source === "register" ? "" : zs.source === "hand" ? "hand" : "assumed") : "";
    const ptxt = zs && zs.source === "assumed" ? `? (${fmtP(P)} assumed)` : fmtP(P);
    const phase = c.T_cold < 161.4 ? "frozen" : "liquid";
    setText(ref, [`${c.T.toFixed(0)} K${c.cooled_by ? "" : ""}`, ptxt, cold ? `${fmtMmol(c.cond_mmol)} ${phase}` : ""],
            ["", pcls, ""]);
  } else if (k === "chamber") {
    g.querySelector(".body").style.fill = tColor(c.T_cold);
    const cold = c.cond_mmol > 0.05;
    const h = cold ? Math.min(7.5, .4 + 7 * Math.min(1, c.cond_mmol / 150)) : 0;
    const f = g.querySelector(".condfill");
    f.setAttribute("y", 3.75 - h); f.setAttribute("height", h);
    const zs = zoneSource(c.zone);
    if ((L.info[ref] || {}).contents === "air") {   // the OVC: air, nothing condenses
      setText(ref, [fmtP(c.P) + " air", fmtK(c.T)], [zs && zs.source === "assumed" ? "assumed" : "", ""]);
      return;
    }
    setText(ref, [fmtP(c.P), `coldest ${fmtK(c.T_cold)}`, cold ? `${fmtMmol(c.cond_mmol)} ${c.T_cold < 161.4 ? "frozen" : "liquid"}` : "no liquid"],
            [zs && zs.source === "assumed" ? "assumed" : "", "", ""]);
  } else if (k === "vessel") {
    g.classList.toggle("feeding", !!c.feeding);
    const h = c.capacity ? 5.4 * Math.min(1, c.level / c.capacity) : 0;
    const f = g.querySelector(".ln2fill");
    f.setAttribute("y", 2.7 - h); f.setAttribute("height", h);
    let s = c.liquid ? `LN2 ${c.level.toFixed(2)} L` : (c.feeding ? `cooling ${Math.round(c.coldness * 100)}%` : "dry");
    if (c.liquid && c.minutes_left) s += `, ${c.minutes_left < 120 ? c.minutes_left.toFixed(0) + " min" : (c.minutes_left / 60).toFixed(1) + " h"} left`;
    if (src && src.source === "assumed") s = "? " + s;
    setText(ref, [s], [handCls]);
  } else if (k === "dewar") {
    // Read states: the LN2 from the dewar's scale (kg, and litres at 0.807 kg/L) when it has a
    // current value; the model's litres otherwise (and always in the demo).
    const sc = tag && tag.kind === "scale" ? tag : null;
    const lit = sc && sc.litres != null ? sc.litres : c.litres;
    const info = L.info[ref] || {};
    const cap = Math.max(info.capacity_l || info.ln2_l || 100, lit || 0);
    const h = lit == null ? 5.2 : 5.2 * Math.min(1, lit / cap);
    const f = g.querySelector(".ln2fill");
    f.setAttribute("y", 2.6 - h); f.setAttribute("height", h);
    if (sc && sc.ln_kg != null) setText(ref, [`${sc.ln_kg.toFixed(1)} kg LN2 · ${sc.litres.toFixed(0)} L`], [""]);
    else if (sc) setText(ref, [(sc.tare_kg == null ? "scale: no tare set" : "scale: no current value") + (c.litres != null ? ` · ${c.litres.toFixed(0)} L ${handCls === "hand" ? "(you)" : "(guess)"}` : "")], ["stale"]);
    else setText(ref, [c.litres == null ? "unlimited" : `${c.litres.toFixed(1)} L`], [handCls]);
  } else if (k === "heater") {
    const sp = c ? c.setpoint : null;
    g.classList.toggle("heating", sp != null);
    let s = sp != null ? `SP ${sp.toFixed(1)} K` : "off";
    if (tag && tag.output != null) s += `, ${tag.output.toFixed(0)}%`;
    setText(ref, [s], [""]);
  } else if (["gauge", "analyser", "thermometer", "level"].includes(k)) {
    const r = V.readings[ref];
    const bub = g.querySelector(".bubble");
    let s = "", cls = "";
    if (mode === "read" && tag) {
      const fresh = tag.freshness === "fresh";
      if (k === "gauge") s = tag.dead ? "dead" : (tag.ceiling ? "≥ " : tag.floor ? "< " : "") + fmtP(tag.floor ? tag.floor_mbar : Number(tag.value));
      else if (k === "thermometer") s = fmtK(Number(tag.value));
      else if (k === "level") s = tag.dead ? (srcOf(tag.vessel) && srcOf(tag.vessel).source === "hand" ? `dead; you: ${live.hand[tag.vessel].value}` : "dead") : (tag.liquid ? "LN2" : "no LN2");
      if (!fresh) { s = (s || "") + " (" + (tag.freshness || "no data") + ")"; cls = "stale"; }
      if (tag.flags && tag.flags.length || tag.dead) cls = "stale";
    } else if (r) {
      if (k === "gauge") s = fmtP(r.value);
      else if (k === "thermometer") s = fmtK(r.value);
      else if (k === "level") s = r.liquid ? `LN2 ${r.value.toFixed(2)} L` : "dry";
      else if (k === "analyser") s = `Xe ${fmtP(r.value.Xe ?? Object.values(r.value)[0])}`;
    }
    if (k === "gauge" && r && V.zones) bub.style.stroke = "";
    setText(ref, [s], [cls]);
  }
}
function isWet(ref) {
  const c = comp[ref];
  return Object.keys(c.ports).some(p => { const ri = portRoute[`${ref}.${p}`]; return ri != null && V.routes[ri] === "wet"; });
}
function paintExtra(ref, g) {
  const x = mode === "read" && live ? (live.extras || []).find(e => e.id === ref) : null;
  if (!x) { setText(ref, [mode === "demo" ? "not in the model" : "…"], ["assumed"]); g.classList.remove("on"); return; }
  g.classList.toggle("on", !!x.on);
  const s = x.hz != null ? `${x.on ? "on" : "off"}, ${x.hz.toFixed(0)} Hz, ${x.power_w ?? "?"} W` : (x.text || "no data");
  setText(ref, [s], [x.fault ? "bad" : (x.warning ? "stale" : "")]);
}

// ---------------------------------------------------------------------------------- hover
function setHover(z) { if (hoverZone !== z) { hoverZone = z; paint(); } }
function showTip(ev, html) {
  const t = $("#tip"), r = $("#drawing").getBoundingClientRect();
  t.innerHTML = html;
  t.style.display = "block";
  const x = ev.clientX - r.left + 14, y = ev.clientY - r.top + 14;
  t.style.left = Math.min(x, r.width - t.offsetWidth - 8) + "px";
  t.style.top = Math.min(y, r.height - t.offsetHeight - 8) + "px";
}
function hideTip() { $("#tip").style.display = "none"; }
// A gauge seen through open needles (Lucas 12-21: an open needle does not stop a gauge reading).
function srcVia(zs) {
  return zs && zs.via && zs.via.length ? ` through ${esc(zs.via.join(", "))}` : "";
}

function zoneText(z) {
  const Z = V.zones[z];
  if (!Z) return "";
  if (Z.res) return `<b>${esc(Z.label)}</b>: the room, ${fmtP(Z.P)}`;
  let s = `<b>${esc(Z.label)}</b>: ${fmtP(Z.P)}`;
  if (Z.pa > 1e-3 && Z.P > 0) s += ` (${Math.round(100 * Z.pa / Z.P)}% air)`;
  s += `\n${Z.gas_mmol.toFixed(2)} mmol xenon in it`;
  if (Z.cond_mmol > .01) s += `, ${Z.cond_mmol.toFixed(1)} mmol of it condensed at ${Object.keys(Z.cond_at).join(", ")} (${Z.phase}, ${Z.coldest_k.toFixed(1)} K)`;
  const zs = zoneSource(z);
  if (zs) s += "\n" + (zs.source === "register" ? `pressure from ${zs.by}${srcVia(zs)} (live)${zs.why ? ": " + esc(zs.why) : ""}` : zs.source === "hand" ? `pressure as you set it` : `no gauge sees it and nobody has said: taken as empty`);
  const parts = Z.parts.filter(p => ["bottle", "chamber", "gauge", "valve", "pump", "needle"].includes(kindOf(p)));
  if (parts.length) s += `\n<span class="dim">${esc(parts.join(" "))}</span>`;
  return s;
}
function hoverRoute(i, ev) {
  const z = V && V.routes[i];
  if (typeof z === "number") { setHover(z); showTip(ev, zoneText(z)); }
  else if (z === "wet" || z === "dry") { setHover(null); showTip(ev, z === "wet" ? "LN2 line: liquid nitrogen in it" : "LN2 line: empty (its solenoid is shut, or the dewar is dry)"); }
}
function hoverPart(ref, ev) {
  if (!V) return;
  const z = zoneOf(ref);
  setHover(z);
  showTip(ev, partSummary(ref));
}
function partSummary(ref) {
  const c = comp[ref], k = kindOf(ref), v = V.comps[ref], tag = tagOf(ref), src = srcOf(ref);
  const x = (L.extras || []).find(e => e.id === ref);
  if (x) {
    const lx = live && (live.extras || []).find(e => e.id === ref);
    return `<b>${esc(x.label)}</b>\n${esc(x.note || "")}` + (lx ? `\n${esc(lx.text || "")}${lx.last_error ? "\nlast error: " + esc(lx.last_error) : ""}` : "");
  }
  let s = `<b>${esc(ref)}</b> ${esc(c.label || c.type.replace(/_/g, " "))}`;
  if (v && v.text) s += `\n${esc(v.text)}`;
  if (tag) {
    if (tag.register) s += `\nregister ${esc(tag.register)}${tag.age_s != null ? `, ${ago(tag.age_s)} old` : ""}`;
    if (tag.commanded != null) s += `\ncommanded: ${esc(tag.commanded)}`;
    if (tag.text) s += `\n${esc(tag.text)}`;
    if (tag.where) s += `\n${esc(tag.where)}`;
    if (tag.flags && tag.flags.length) s += `\n<span class="warn">${esc(tag.flags.join(", "))}</span>`;
  }
  if (v && v.damage) s += `\n<span class="bad">damaged at ${hms(v.damage.t_s)}: ${fmtP(v.damage.inlet_mbar)} at its inlet${v.damage.after ? ", after " + esc(v.damage.after) : ""}</span>`;
  else if (v && v.damage_at != null && !v.damaged) s += `\n<span class="dim">at speed, more than ${fmtP(v.damage_at)} at its inlet damages it</span>`;
  for (const gd of guardsOf(ref)) s += `\n<span class="warn">${esc(gd.text)}</span>`;
  if (src) s += `\n<span class="dim">${src.source === "hand" ? "as you set it" : src.source === "assumed" ? "assumed: " : ""}${esc(src.source === "assumed" ? src.text : "")}</span>`;
  if (v && v.zones && v.zones[0] !== v.zones[1]) s += `\n${esc(V.zones[v.zones[0]].label)} ${fmtP(V.zones[v.zones[0]].P)} | ${esc(V.zones[v.zones[1]].label)} ${fmtP(V.zones[v.zones[1]].P)}`;
  s += `\n<span class="dim">click for ${mode === "demo" ? "controls" : (isHand(ref) ? "what you know about it, and what if" : (L.info[ref] || {}).controls ? "its controls (signed in) and what if" : "details and what if")}</span>`;
  return s;
}

// ---------------------------------------------------------------------------------- popover
function closePop() { $("#pop").style.display = "none"; popRef = null; popZone = null; if (V) paint(); }
function placePop(ev) {
  const p = $("#pop"), r = $("#drawing").getBoundingClientRect();
  p.style.display = "block";
  let x = ev.clientX - r.left + 12, y = ev.clientY - r.top + 12;
  if (x + p.offsetWidth > r.width - 6) x = ev.clientX - r.left - p.offsetWidth - 12;
  if (y + p.offsetHeight > r.height - 6) y = Math.max(6, r.height - p.offsetHeight - 6);
  p.style.left = Math.max(6, x) + "px"; p.style.top = y + "px";
}
function openPopAt(ref) {
  const g = partEls[ref];
  if (!g) return;
  const b = g.getBoundingClientRect();
  openPop(ref, { clientX: b.right, clientY: b.top });
}
function btn(label, fn, cls) { return `<button class="${cls || ""}" data-fn="${fn}">${esc(label)}</button>`; }
function openPop(ref, ev, routeIdx) {
  hideTip();
  popRef = ref; popZone = null;
  const p = $("#pop");
  let h = `<button class="x" data-fn="close">×</button>`;
  if (ref == null) {
    const z = V.routes[routeIdx];
    if (typeof z !== "number") return;
    popZone = z;
    h += `<h3>${esc(V.zones[z].label)}</h3><div>${zoneText(z)}</div>` + gasControls(V.zones[z].parts, z);
  } else {
    h += `<h3>${esc(ref)} <span class="dim" style="font-weight:400">${esc(comp[ref] ? (comp[ref].label || comp[ref].type.replace(/_/g, " ")) : "")}</span></h3>`;
    h += `<div style="white-space:pre-line">${partSummary(ref).split("\n").slice(1).filter(l => !l.includes("click for") && !(isHand(ref) && l.includes("assumed"))).join("\n")}</div>`;
    h += mode === "demo" ? demoControls(ref) : readControls(ref);
  }
  h += `<div class="msg" id="popmsg"></div>`;
  p.innerHTML = h;
  p.onclick = e => {
    e.stopPropagation();
    const b = e.target.closest("[data-fn]");
    if (b) popAction(b.dataset.fn, b);
  };
  placePop(ev);
  paint();
}
function num(id) { const v = parseFloat(($("#" + id) || {}).value); return isFinite(v) ? v : null; }

function demoControls(ref) {
  const k = kindOf(ref), v = V.comps[ref];
  if (!k || (L.extras || []).some(x => x.id === ref)) return `<div class="sec note">Not in the model.</div>`;
  let h = `<div class="sec">`;
  if (k === "valve") h += `<div class="row">${btn("Open", "set:" + ref + ":open", v && v.open ? "on" : "")}${btn("Shut", "set:" + ref + ":closed", v && !v.open ? "on" : "")}</div>`;
  else if (k === "needle") h += `<div class="row">${[0, .1, .25, .5, 1].map(o => btn(o ? Math.round(o * 100) + "%" : "shut", "set:" + ref + ":" + o, v && Math.abs(v.opening - o) < 1e-6 ? "on" : "")).join("")}</div>`;
  else if (k === "pump" && v && v.damaged) h += `<div class="row">${btn("Replace it", "set:" + ref + ":replaced")}</div><div class="note">A new pump, off. Switch it on once its inlet is below ${fmtP(v.damage_at ?? 1)}, or it only starts.</div>`;
  else if (k === "pump") h += `<div class="row">${btn("On", "set:" + ref + ":on", v && v.on ? "on" : "")}${btn("Off", "set:" + ref + ":off", v && !v.on ? "on" : "")}</div>`;
  else if (k === "burst") h += `<div class="row">${btn("Rupture it", "set:" + ref + ":ruptured", "warnb")}${btn("Fit a new one", "set:" + ref + ":intact")}</div>`;
  else if (k === "regulator") h += `<div class="row">delivers <input type="number" id="pv" value="${v ? v.setpoint : 230}"> mbar ${btn("Set", "setnum:" + ref + ":pv")}</div>`;
  else if (k === "heater") h += `<div class="row">setpoint <input type="number" id="pv" value="${v && v.setpoint != null ? v.setpoint : 165}"> K ${btn("Set", "setnum:" + ref + ":pv")}${btn("Off", "set:" + ref + ":off")}</div><div class="note">With LN2 in the cryostat, the paired thermometer sits at this setpoint (77 K with the heater off).</div>`;
  else if (k === "thermometer") h += `<div class="row">pin at <input type="number" id="pv" value="${(V.readings[ref] || {}).value?.toFixed(1) ?? 165}"> K ${btn("Pin", "setnum:" + ref + ":pv")}${btn("Release", "set:" + ref + ":release")}</div><div class="note">Pinned, it holds this value whatever the LN2 and the heater do.</div>`;
  else if (k === "vessel") h += `<div class="row">LN2 level <input type="number" id="pv" value="${v ? v.capacity : 2}" step="0.1"> L ${btn("Set", "setnum:" + ref + ":pv")}${btn("Empty", "set:" + ref + ":0")}</div><div class="note">Normally you fill it with its solenoid.</div>`;
  else if (k === "dewar") h += `<div class="row">LN2 <input type="number" id="pv" value="100"> L ${btn("Refill", "setnum:" + ref + ":pv")}</div>`;
  if (["bottle", "chamber"].includes(k)) h += gasControls([ref], v.zone);
  return h + `</div>`;
}
function gasControls(parts, z) {
  const anchor = parts.find(p => ["bottle", "chamber"].includes(kindOf(p))) || parts.find(p => kindOf(p) === "junction") || parts[0];
  if (mode === "demo") {
    return `<div class="sec"><div class="row">add <input type="number" id="gv" value="20"> mmol xenon ${btn("Add", "gas:" + anchor + ":gv")}</div>
      <div class="row">fill to <input type="number" id="gp" value="1000"> mbar ${btn("Fill", "pressure:" + anchor + ":gp")}</div>
      <div class="row">let in <input type="number" id="ga" value="5"> mmol air ${btn("Air", "air:" + anchor + ":ga")}</div></div>`;
  }
  // read mode: what a person can say about a volume no gauge sees
  const zs = zoneSource(z);
  if (!zs) return "";
  let h = `<div class="sec">`;
  if (zs.source === "register") h += `<div class="note">Its pressure is ${esc(zs.by)}'s live reading${srcVia(zs)}${zs.why ? `: ${esc(zs.why)}` : ""}.</div>`;
  else {
    const key = "gas:" + anchor, cur = live.hand[key];
    h += `<div class="note">No gauge sees this volume. ${cur ? `You set ${fmtP(cur.value)}.` : "Nobody has said what is in it: taken as empty."}</div>
      <div class="row">pressure <input type="number" id="hv" value="${cur ? cur.value : ""}"> mbar ${btn("Set", "hand:" + key + ":hv")}${cur ? btn("Forget", "handclear:" + key) : ""}</div>`;
  }
  const cold = parts.filter(p => ["bottle", "chamber"].includes(kindOf(p)));
  if (zs.saturated || cold.some(p => live.hand["cond:" + p])) {
    for (const p of cold) {
      const key = "cond:" + p, cur = live.hand[key];
      h += `<div class="note">At the vapour pressure of its coldest spot: how much is condensed in ${esc(p)} cannot be read.</div>
        <div class="row">in ${esc(p)} <input type="number" id="cv${p}" value="${cur ? cur.value : ""}"> mmol ${btn("Set", "hand:" + key + ":cv" + p)}${cur ? btn("Forget", "handclear:" + key) : ""}</div>`;
    }
  }
  return h + `</div>`;
}
function readControls(ref) {
  const k = kindOf(ref), tag = tagOf(ref), cur = live && live.hand[ref];
  if ((L.extras || []).some(x => x.id === ref)) return "";
  let h = "";
  // A part slow control commands: its controls, for a signed-in person (Lucas 12-21).
  if ((L.info[ref] || {}).controls) {
    h += `<div class="sec" id="ctlBox"><div class="note">reading slow control…</div></div>`;
    setTimeout(() => loadControls(ref), 0);
  }
  if (isHand(ref)) {
    const as = ((srcOf(ref) || {}).text || "?").replace(/ \(nobody has said\)/, "").replace("closed", "shut");
    h += `<div class="sec"><div class="note">Nobody reads this one. ${cur ? `You set <b>${esc(String(cur.value))}</b> (${esc((cur.utc || "").replace("T", " ").replace("Z", " UTC"))}).` : "Nobody has said, so the model takes it as <b>" + esc(as) + "</b>."}</div><div class="row">`;
    if (k === "valve") h += btn("Open", "hand:" + ref + ":open", cur && cur.value === "open" ? "on" : "") + btn("Shut", "hand:" + ref + ":closed", cur && cur.value === "closed" ? "on" : "");
    else if (k === "needle") h += [0, .1, .25, .5, 1].map(o => btn(o ? Math.round(o * 100) + "%" : "shut", "hand:" + ref + ":" + o, cur && Number(cur.value) === o ? "on" : "")).join("");
    else if (k === "burst") h += btn("Intact", "hand:" + ref + ":intact", cur && cur.value === "intact" ? "on" : "") + btn("Ruptured", "hand:" + ref + ":ruptured", cur && cur.value === "ruptured" ? "on warnb" : "warnb");
    else if (k === "pump") h += btn("On", "hand:" + ref + ":on", cur && cur.value === "on" ? "on" : "") + btn("Off", "hand:" + ref + ":off", cur && cur.value === "off" ? "on" : "");
    else if (k === "regulator") h += `delivers <input type="number" id="hv" value="${cur ? cur.value : V.comps[ref].setpoint}"> mbar ${btn("Set", "hand:" + ref + ":hv")}`;
    h += cur ? btn("Don't know", "handclear:" + ref) : "";
    h += `</div></div>`;
  }
  if (k === "vessel" && tag == null) {
    const li = Object.values(live.tags).find(t => t.kind === "level" && t.vessel === ref);
    if (li && li.dead) h += `<div class="sec"><div class="note">Its level sensor is dead. Does the flask hold LN2?</div><div class="row">${btn("LN2 in it", "hand:" + ref + ":liquid", cur && cur.value === "liquid" ? "on" : "")}${btn("Dry", "hand:" + ref + ":dry", cur && cur.value === "dry" ? "on" : "")}${cur ? btn("Don't know", "handclear:" + ref) : ""}</div></div>`;
  }
  if (k === "dewar" && tag && tag.kind === "scale") {
    h += `<div class="sec" id="scaleBox"><div class="note">reading the scale…</div></div>`;
    setTimeout(() => loadScale(), 0);
  }
  if (k === "dewar") h += `<div class="sec">${tag && tag.kind === "scale" ? `<div class="note">Only while the scale has no current value: what is in it by eye</div>` : ""}<div class="row">LN2 in it <input type="number" id="hv" value="${cur ? cur.value : ""}"> L ${btn("Set", "hand:" + ref + ":hv")}${cur ? btn("Forget", "handclear:" + ref) : ""}</div></div>`;
  if (["bottle", "chamber"].includes(k)) h += gasControls([ref], V.comps[ref].zone);
  // what if
  const wiBtns = [];
  if (k === "valve" || k === "needle") wiBtns.push(btn("…it opened", "wi:" + ref + ":open"), btn("…it shut", "wi:" + ref + ":closed"));
  else if (k === "pump") wiBtns.push(btn("…it stopped", "wi:" + ref + ":off"), btn("…it started", "wi:" + ref + ":on"));
  else if (k === "heater") wiBtns.push(`<input type="number" id="wv" value="${tag && tag.active ? tag.setpoint : 165}"> K ` + btn("…set to this", "winum:" + ref + ":wv"), btn("…off", "wi:" + ref + ":off"));
  else if (k === "burst") wiBtns.push(btn("…it ruptured", "wi:" + ref + ":ruptured"));
  else if (k === "regulator") wiBtns.push(`<input type="number" id="wv" value="${V.comps[ref].setpoint}"> mbar ` + btn("…set to this", "winum:" + ref + ":wv"));
  if (wiBtns.length) h += `<div class="sec"><div class="note">What if, from the rig as it reads now… (added to the list on the right; nothing moves on the rig)</div><div class="row">${wiBtns.join("")}</div></div>`;
  return h;
}
// A part's slow-control states, and buttons for them. Each move is checked on the gas model first
// (a warning holds it until "Do it anyway"), then read back from slow control.
function actFn(kind, ref, id, value) { return `${kind}:${ref}:${id}:${encodeURIComponent(JSON.stringify(value))}`; }
function actBtn(label, ref, id, value, current, enabled) {
  return enabled ? btn(label, actFn("act", ref, id, value), current ? "on" : "")
                 : `<button class="${current ? "on" : ""}" disabled>${esc(label)}</button>`;
}
async function loadControls(ref, r, req) {
  if (!$("#ctlBox")) return;
  let d;
  try { d = await api(`controls?ref=${encodeURIComponent(ref)}`); }
  catch (e) { if ($("#ctlBox")) $("#ctlBox").innerHTML = `<div class="note bad">${esc(e.message)}</div>`; return; }
  const box = $("#ctlBox");
  if (!box || popRef !== ref) return;
  let h = `<div><b>Control</b> <span class="dim">on slow control${d.you ? `, as ${esc(d.you)}` : ""}</span></div>`;
  for (const c of d.controls) {
    const stale = c.freshness && c.freshness !== "fresh";
    h += `<div class="ctl"><div class="cl">${esc(c.label)}${stale ? ` <span class="warn">(${esc(c.freshness)})</span>` : ""}</div>`;
    if (!c.commandable) { h += `<div class="note">slow control offers no control for it now</div></div>`; continue; }
    h += `<div class="row">`;
    const v = c.value;
    if (c.kind === "bool") {
      const on = v === true || v === 1 || v === "true" || v === "on";
      h += actBtn(c.on_word || "on", ref, c.id, true, v != null && on, d.can_set) + actBtn(c.off_word || "off", ref, c.id, false, v != null && !on, d.can_set);
    } else if (Array.isArray(c.kind)) {
      for (const o of c.kind) h += actBtn(o, ref, c.id, o, v === o, d.can_set);
    } else {
      h += `<input id="cv_${c.id}" type="${c.kind === "number" ? "number" : "text"}" value="${esc(v ?? "")}" style="width:9em"${d.can_set ? "" : " disabled"}> `
        + (d.can_set ? btn("Set", `actin:${ref}:${c.id}`) : "");
    }
    h += `</div></div>`;
  }
  if (!d.can_set) {
    h += `<div class="note">${esc(d.why_not)}</div>`;
    if (/sign in/.test(d.why_not || "")) h += `<div class="row">${btn("Sign in", "signin:")}<span class="note">then click the part again</span></div>`;
  }
  if (r && r.needs_confirm) {
    h += `<div class="warnbox"><b>Not sent: ${esc(r.what)}.</b> The gas model warns:<ul>${r.model.warnings.map(w => `<li>${esc(w)}</li>`).join("")}</ul>`
      + `${btn("Do it anyway", actFn("actc", ref, req.id, req.value), "warnb")} ${btn("Cancel", "ctlcancel:" + ref)}</div>`;
  } else if (r) {
    h += `<div class="${r.confirmed ? "ok" : "warn"}" style="margin-top:4px">${esc(r.text)}</div>`;
    if (r.model && r.model.expects && r.model.expects.length) h += `<div class="note">The model expects: ${esc(r.model.expects.join("; "))}</div>`;
  }
  box.innerHTML = h;
  clampPop();
}

// The dewar's scale in the popover: what it reads, the tare in force, and (for a signed-in
// person only) the tare as printed on the dewar. Lucas, 12-21.
async function loadScale(result) {
  if (!$("#scaleBox")) return;
  let d;
  try { d = await api("scale"); } catch (e) { if ($("#scaleBox")) $("#scaleBox").innerHTML = `<div class="note bad">${esc(e.message)}</div>`; return; }
  const box = $("#scaleBox");
  if (!box) return;                                    // the popover closed meanwhile
  const s = d.scale || {}, st = d.status || {};
  const kg = v => v == null ? "–" : `${v.toFixed(1)} kg`, lb = v => v == null ? "" : ` (${v.toFixed(1)} lb)`;
  const utc = t => String(t || "").replace("T", " ").replace(/\.\d+/, "").replace("Z", " UTC");
  let h = `<div><b>The scale</b> <span class="dim">${s.connected === false ? "not answering" : s.stable === false ? "answering, in motion" : "answering"}</span></div><div class="kv">`;
  h += `<div>LN2</div><div>${s.ln_kg != null ? `<b>${kg(s.ln_kg)}</b>${lb(s.ln_lb)} = ${s.litres.toFixed(0)} L` : `<span class="warn">${esc(s.text || "no current value")}</span>`}</div>`;
  h += `<div>gross</div><div>${kg(s.gross_kg)}${lb(s.gross_lb)}${s.samples != null ? `, the minute's median of ${s.samples.toFixed(0)} stable readings` : ""}</div>`;
  h += `<div>tare</div><div>${st.tare_value != null ? `${st.tare_value} ${esc(st.tare_unit)} as entered${st.tare_set_utc ? ` <span class="dim">(${esc(utc(st.tare_set_utc))})</span>` : ""}` : (s.tare_kg != null ? kg(s.tare_kg) : "none set yet")}</div>`;
  h += `<div>live</div><div>${kg(s.live_kg)}${lb(s.live_lb)}</div>`;
  if (st.last_tare) h += `<div>last tare</div><div class="${st.last_tare.ok ? "ok" : "bad"}">${st.last_tare.ok ? "accepted" : "refused"}${st.last_tare.text ? ": " + esc(st.last_tare.text) : ""}</div>`;
  h += `</div>`;
  if (d.can_set) {
    const u = st.tare_unit || "kg";
    h += `<div class="row">tare <input type="number" id="tarev" min="0" step="0.1" value="${st.tare_value ?? ""}" style="width:6em"> <select id="tareu"><option value="kg"${u === "kg" ? " selected" : ""}>kg</option><option value="lb"${u === "lb" ? " selected" : ""}>lb</option></select> ${btn("Set tare", "tare:" + d.ref)}</div>
      <div class="note">The dewar's tare as printed on it, in its unit. LN2 = gross − tare, from the next minute's median. Signed in as ${esc(d.you)}; logged.</div>`;
  } else {
    h += `<div class="note">${esc(d.why_not)}</div>`;
    if (/sign in/.test(d.why_not || "")) h += `<div class="row">${btn("Sign in", "signin:")}<span class="note">then click the dewar again</span></div>`;
  }
  if (result) h += `<div class="${result.ok ? "ok" : "bad"}" style="margin-top:4px">${esc(result.text)}</div>`;
  box.innerHTML = h;
  clampPop();
}
// Keep the popover inside the drawing after it grew (the scale's part arrives late).
function clampPop() {
  const p = $("#pop"), r = $("#drawing").getBoundingClientRect();
  if (!p || p.style.display === "none") return;
  const top = parseFloat(p.style.top) || 0;
  if (top + p.offsetHeight > r.height - 6) p.style.top = Math.max(6, r.height - p.offsetHeight - 6) + "px";
}

async function popAction(fn, b) {
  const [what, a, c] = fn.split(":");
  const msg = $("#popmsg");
  try {
    if (what === "close") return closePop();
    if (what === "act" || what === "actc" || what === "actin") {
      const parts = fn.split(":"), ref = parts[1], id = parts[2];
      let value;
      if (what === "actin") {
        const el = $("#cv_" + id);
        value = el.type === "number" ? (el.value === "" ? null : Number(el.value)) : el.value;
      } else value = JSON.parse(decodeURIComponent(parts[3]));
      if (msg) msg.textContent = "";
      const label = b.textContent;
      b.disabled = true; b.textContent = "…";
      try {
        const r = await api("actuate", { ref, id, value, confirm: what === "actc" });
        await loadControls(ref, r, { id, value });
        if (r.sent) pollLive();
      } finally { if (b.isConnected) { b.disabled = false; b.textContent = label; } }
      return;
    }
    if (what === "ctlcancel") { await loadControls(a); return; }
    if (what === "signin") {
      // Inside the panel's shell: switch it to the Instrument tab; on its own: open that page.
      let inShell = false;
      try { inShell = window.top !== window && !!window.top.location.href; } catch (e) { inShell = false; }
      if (inShell) window.top.location.hash = "instrument";
      else window.open("/instrument/", "_blank");
      return;
    }
    if (what === "tare") {
      const v = ($("#tarev") || {}).value;
      if (msg) msg.textContent = "";
      b.disabled = true; b.textContent = "setting…";
      try {
        const r = await api("scale/tare", { value: v === "" || v == null ? null : Number(v), unit: ($("#tareu") || {}).value });
        await loadScale({ ok: r.confirmed, text: r.text });
        pollLive();
      } finally { if (b.isConnected) { b.disabled = false; b.textContent = "Set tare"; } }
      return;
    }
    if (mode === "demo") {
      let ref = a, value = c;
      if (what === "setnum") value = num(c);
      else if (what === "gas") { ref = "add_gas:" + a; value = num(c); }
      else if (what === "air") { ref = "add_air:" + a; value = num(c); }
      else if (what === "pressure") { ref = "pressure:" + a; value = num(c); }
      else if (what === "set" && ["release", "off"].includes(c)) value = null;
      else if (what === "set" && /^[0-9.]+$/.test(c)) value = parseFloat(c);
      if (value === null && !["set"].includes(what)) throw new Error("give a number");
      await api(`demo/${demo.sid}/act`, { ref, value });
      await pollDemo();
      if (popRef) openPopAt(popRef); else closePop();
      return;
    }
    if (what === "hand" || what === "handclear") {
      let value = what === "handclear" ? null : c;
      if (what === "hand" && c && (c.startsWith("hv") || c.startsWith("cv"))) value = num(c);
      if (what === "hand" && value === null) throw new Error("give a number");
      await api("hand", { key: a, value });
      await pollLive();
      if (popRef) openPopAt(popRef); else closePop();
      return;
    }
    if (what === "wi" || what === "winum") {
      const value = what === "winum" ? num(c) : (c === "off" ? (kindOf(a) === "heater" ? null : "off") : c);
      wi.list.push({ ref: a, value, at_min: 0 });
      closePop();
      renderSide();
      $("#wiRun") && $("#wiRun").scrollIntoView({ block: "nearest" });
    }
  } catch (e) { if (msg) msg.textContent = e.message; }
}

// ---------------------------------------------------------------------------------- polling
let timer = null;
async function pollLive() {
  try {
    live = await api("live");
    if (mode !== "read") return;
    V = live.view;
    const s = live.slow || {};
    $("#slow").innerHTML = s.ok ? `<span class="ok">reading</span> <span class="dim">(${esc(s.kind || "")}, ${ago(s.age_s)} old)</span>` : `<span class="bad">not reachable</span> <span class="dim">${esc(s.error || "")}</span>`;
    banner("");
    paint();
    renderSide();
  } catch (e) { banner("Cannot reach the gas page's server: " + e.message); }
}
async function startDemo(preset) {
  demo.busy = true;
  try {
    const d = await api("demo", { preset: preset || $("#preset").value, speed: parseFloat($("#speed").value) || 60 });
    Object.assign(demo, { sid: d.sid, rows: d.rows, since_t: d.rows.length ? d.rows[d.rows.length - 1].t_s : -1, since_ev: d.view.events_total, events: d.view.events, clock: d.clock, title: d.title });
    V = d.view;
    $("#play").textContent = "Pause";
    paint(); renderSide();
  } catch (e) { banner("Could not start the demo: " + e.message); }
  demo.busy = false;
}
// One poll at a time: the timer's and the one after a click would otherwise both ask for "since
// N" and both append the same rows and events.
function pollDemo() {
  if (!demo.sid || demo.busy) return Promise.resolve();
  if (!demo.inflight) demo.inflight = pollDemoOnce().finally(() => { demo.inflight = null; });
  return demo.inflight;
}
async function pollDemoOnce() {
  try {
    const sid = demo.sid, ev0 = demo.since_ev;
    const d = await api(`demo/${sid}?since_t=${demo.since_t}&since_ev=${ev0}`);
    if (mode !== "demo" || demo.sid !== sid || demo.since_ev !== ev0) return;   // restarted meanwhile
    V = d.view;
    demo.clock = d.clock;
    for (const r of d.rows) demo.rows.push(r);
    if (demo.rows.length > 4000) demo.rows = demo.rows.filter((_, i) => i % 2 === 0);
    if (d.rows.length) demo.since_t = d.rows[d.rows.length - 1].t_s;
    demo.events.push(...d.view.events);
    demo.since_ev = d.view.events_total;
    $("#clock").textContent = hms(V.t_s);
    banner("");
    paint(); renderSide();
  } catch (e) {
    if (/ended/.test(e.message)) { banner("That demo had ended; started another."); await startDemo(); }
    else banner("Cannot reach the gas page's server: " + e.message);
  }
}
function banner(s) { const b = $("#banner"); b.textContent = s; b.style.display = s ? "block" : "none"; }
function schedule() {
  clearInterval(timer);
  if (mode === "read") { pollLive(); timer = setInterval(pollLive, 2000); }
  else { if (!demo.sid) startDemo(); timer = setInterval(pollDemo, 600); }
}

// ---------------------------------------------------------------------------------- side panel
let sideKey = "";
function renderSide() {
  const side = $("#side");
  if (mode === "read") {
    if (!live) return;
    // keep inputs in the what-if list alive: rebuild only when something there changed
    const key = JSON.stringify([wi.list, wi.result ? wi.result.horizon_s : 0, wi.running, live.checks.length, live.utc.slice(0, 18)]);
    const keep = side.contains(document.activeElement) && document.activeElement.tagName === "INPUT";
    if (keep) return;
    side.innerHTML = checksHTML() + guardsHTML() + whatIfHTML() + tableHTML();
    bindSide();
    if (wi.result) drawCharts($("#wiCharts"), wi.result.series);
  } else {
    if (side.contains(document.activeElement) && document.activeElement.tagName === "INPUT") return;
    side.innerHTML = demoHTML();
    bindSide();
    drawCharts($("#demoCharts"), demo.rows);
  }
}
function checksHTML() {
  const ch = live.checks || [];
  let h = `<h2>Checks <span class="sub">the gauges against the valve states</span></h2><div class="checks">`;
  if (!ch.length) h += `<div class="chk okc">Nothing contradicts: no two gauges in one volume disagree, and no gauge reads above the vapour pressure of its volume's coldest spot.</div>`;
  for (const c of ch) h += `<div class="chk">${esc(c.text)}</div>`;
  return h + `</div>`;
}
// The turbos running at speed, and the closed valves that would damage them if opened.
function guardsHTML() {
  if (!V) return "";
  const running = Object.entries(V.comps).filter(([r, c]) => c.kind === "pump" && c.damage_at != null && c.on && c.at_speed);
  const gs = V.guards || [];
  if (!running.length && !gs.length) return "";
  let h = `<h2>Don't open <span class="sub">what would damage a running turbo</span></h2><div class="checks">`;
  if (!gs.length) h += `<div class="chk okc">${running.map(([r]) => esc(r)).join(", ")} running: no closed valve next to ${running.length > 1 ? "their inlets" : "its inlet"} has more than ${fmtP(running[0][1].damage_at)} behind it.</div>`;
  for (const g of gs) h += `<div class="chk">${esc(g.text)}</div>`;
  return h + `</div>`;
}
function whatIfHTML() {
  let h = `<h2>What if <span class="sub">from the rig as it reads now; nothing moves on the rig</span></h2><div class="wi">`;
  if (!wi.list.length) h += `<div class="note">Click a valve, the turbo, a heater or a solenoid on the drawing and pick "what if". The model starts from the states below, your hand-set valves included.</div>`;
  else {
    h += `<ol>` + wi.list.map((a, i) => `<li><b>${esc(a.ref)}</b> → ${esc(a.value == null ? "off" : String(a.value))} at <input type="number" min="0" step="1" data-wi="${i}" value="${a.at_min}" style="width:4.5em"> min <button class="tiny" data-wix="${i}">×</button></li>`).join("") + `</ol>`;
  }
  h += `<div class="row" style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">run for <select id="wiH">${HORIZONS.map(([m, s]) => `<option value="${m}" ${m === wi.horizon ? "selected" : ""}>${s}</option>`).join("")}</select>
        <button id="wiRun" ${wi.running ? "disabled" : ""}>${wi.list.length ? "Run" : "Run with nothing changed"}</button>${wi.list.length || wi.result ? `<button id="wiClear">Clear</button>` : ""}</div>`;
  if (wi.running) h += `<div class="note">running…</div>`;
  const r = wi.result;
  if (r) {
    h += `<div style="margin-top:8px"><b>What changes</b> <span class="dim">over ${HORIZONS.find(x => x[0] * 60 === r.horizon_s)?.[1] || (r.horizon_s / 60).toFixed(0) + " min"}</span><ul class="changes">` +
      (r.changes.length ? r.changes.map(c => `<li>${esc(c)}</li>`).join("") : `<li class="dim">no pressure or condensate changes</li>`) + `</ul>`;
    const ev = r.events.filter(e => ["burst", "damage", "relief", "warning", "ln2", "power"].includes(e.kind));
    if (ev.length) h += `<b>Events</b><ul class="changes">` + ev.map(e => `<li class="${["burst", "damage"].includes(e.kind) ? "bad" : ""}">${hms(e.t_s)} ${esc(e.text)}</li>`).join("") + `</ul>`;
    h += warmHTML(r.warm_check, "If it then all warmed up:");
    h += `<div class="charts" id="wiCharts"></div>`;
    h += `<details><summary>${r.assumed.length} things the model assumed</summary><ul class="changes note">${r.assumed.map(a => `<li>${esc(a)}</li>`).join("")}</ul></details>`;
    h += `<details><summary>what the model leaves out</summary><ul class="changes note">${r.notes.map(a => `<li>${esc(a)}</li>`).join("")}</ul></details>`;
    h += `</div>`;
  }
  return h + `</div>`;
}
// A warm-up row worth showing: one that warming would make worse (condensate to come back), not a
// supply bottle that already sits at its fill pressure.
function warmBad(w) { return !w.ok && w.warm_mbar > 1.05 * w.now_mbar + 5; }
function warmHTML(list, lead) {
  const bad = (list || []).filter(warmBad);
  if (!bad.length) return "";
  return `<div class="checks">` + bad.map(w => `<div class="chk">${lead} ${esc(w.zone)} would reach ${fmtP(w.warm_mbar)} (${esc(String(w.condensed_mmol.toFixed(1)))} mmol condensed now): ${esc(w.verdict)}</div>`).join("") + `</div>`;
}
function whereXenon(view) {
  const zs = view.zones.filter(z => !z.res && z.gas_mmol > .05).sort((a, b) => b.gas_mmol - a.gas_mmol);
  return zs.slice(0, 7).map(z => `<tr><td class="tag">${esc(z.label)}</td><td>${fmtMmol(z.gas_mmol)}</td><td>${fmtP(z.P)}</td><td class="src">${z.cond_mmol > .05 ? fmtMmol(z.cond_mmol) + " " + (z.phase || "condensed") : ""}</td></tr>`).join("");
}
function row(tag, reads, cmd, src, cls) {
  return `<tr class="row" data-ref="${esc(tag)}"><td class="tag">${esc(tag)}</td><td class="${cls || ""}">${reads}</td><td>${cmd || ""}</td><td class="src">${src || ""}</td></tr>`;
}
function regSrc(t) {
  if (!t) return "";
  const f = t.freshness === "fresh" ? "" : ` <span class="stale">${esc(t.freshness || "no data")}</span>`;
  return `${esc(t.register || "")}${t.age_s != null ? " · " + ago(t.age_s) : ""}${f}`;
}
function tableHTML() {
  const T = live.tags, S = live.source, H = live.hand;
  const sorted = (pred) => Object.keys(T).filter(r => pred(T[r])).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
  let h = `<h2>States <span class="sub">read, commanded, and what you set</span></h2><table class="st">`;
  h += `<tr class="grp"><td colspan="4">Pressures</td></tr>`;
  for (const r of sorted(t => t.kind === "gauge")) {
    const t = T[r], z = V.readings[r];
    const model = z && Math.abs(z.value - Number(t.value)) > Math.max(.05 * Math.abs(z.value), 3) ? ` <span class="dim">(model ${fmtP(z.value)})</span>` : "";
    if (t.dead) { h += row(r, "dead", "", regSrc(t) + `<br>${esc(t.text)}`, "stale"); continue; }
    h += row(r, (t.ceiling ? "≥ " : "") + fmtP(Number(t.value)) + model, "", regSrc(t) + (t.ceiling ? "<br>at its ceiling for xenon" : t.floor ? `<br>${esc(t.text)}` : ""), t.freshness !== "fresh" ? "stale" : "");
  }
  for (const x of live.extras.filter(x => x.kind === "gauge")) h += row(x.id, x.value == null ? "no data" : `${Number(x.value).toPrecision(4)} ${esc(x.unit || "")}`, "", regSrc(x) + ` <span class="dim">not on the netlist</span>`);
  h += `<tr class="grp"><td colspan="4">Temperatures</td></tr>`;
  for (const r of sorted(t => t.kind === "thermometer")) h += row(r, fmtK(Number(T[r].value)), "", esc(T[r].where) + " · " + regSrc(T[r]), T[r].freshness !== "fresh" ? "stale" : "");
  h += row("room", fmtK(live.room_k), "", "the warm volumes (GHS cart air)");
  h += `<tr class="grp"><td colspan="4">LN2</td></tr>`;
  for (const r of sorted(t => t.kind === "level")) h += row(r, esc(T[r].text || String(T[r].value)), "", `${esc(T[r].vessel)} · ` + regSrc(T[r]), T[r].dead ? "stale" : "");
  for (const r of sorted(t => t.kind === "scale")) h += row(r, esc(T[r].text), "", "the dewar scale · " + regSrc(T[r]) + (T[r].gross_kg != null ? `<br>gross ${T[r].gross_kg.toFixed(1)} kg − tare ${T[r].tare_kg == null ? "(none set)" : T[r].tare_kg.toFixed(1) + " kg"}` : ""), T[r].ln_kg == null ? "stale" : "");
  for (const r of Object.keys(S).filter(r => ["vessel", "dewar"].includes(kindOf(r)) && !(T[r] && T[r].kind === "scale" && T[r].ln_kg != null))) h += row(r, esc(S[r].text), "", S[r].source === "hand" ? "you set it" : S[r].source, S[r].source === "assumed" ? "stale" : "");
  h += `<tr class="grp"><td colspan="4">Valves the slow control reads <span class="dim" style="font-weight:400">· reads / commanded</span></td></tr>`;
  for (const r of sorted(t => /valve/.test(t.kind || ""))) {
    const t = T[r];
    const extra = [t.relay != null ? `relay ${t.relay ? "on" : "off"}` : "", t.auto_open ? "auto-open" : "", t.auto_close ? "auto-close" : "", t.normally ? `normally ${t.normally}` : ""].filter(Boolean).join(", ");
    h += row(r, esc(t.state || "?"), esc(t.commanded || ""), regSrc(t) + (extra ? `<br>${esc(extra)}` : ""), t.commanded && t.state && t.commanded !== t.state ? "warn" : "");
  }
  h += `<tr class="grp"><td colspan="4">Pumps</td></tr>`;
  for (const r of sorted(t => t.kind === "turbo")) h += row(r, esc(T[r].text), esc(T[r].commanded || ""), regSrc(T[r]) + (T[r].last_error ? `<br><span class="${T[r].warning ? "warn" : "dim"}">${esc(T[r].last_error)}</span>` : ""));
  for (const x of live.extras.filter(x => x.kind === "turbo")) h += row(x.id, esc(x.text), esc(x.commanded || ""), regSrc(x) + ` <span class="dim">not on the netlist</span>`);
  for (const r of Object.keys(S).filter(r => kindOf(r) === "pump" && !T[r])) h += row(r, esc(S[r].text), "", S[r].source === "hand" ? "you set it" : "no register", S[r].source === "assumed" ? "stale" : "");
  h += `<tr class="grp"><td colspan="4">Heaters <span class="dim" style="font-weight:400">· output / setpoint</span></td></tr>`;
  for (const r of sorted(t => t.kind === "heater")) {
    const t = T[r];
    h += row(r, `${t.output != null ? t.output.toFixed(0) + "%" : "?"}, ${t.power_w != null ? t.power_w.toFixed(1) + " W" : "?"}`, esc(t.commanded), esc(t.where) + " · " + regSrc(t));
  }
  h += `<tr class="grp"><td colspan="4">Set by hand <span class="dim" style="font-weight:400">· nobody reads these: click to set</span></td></tr>`;
  for (const r of Object.keys(L.hand_parts).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }))) {
    const s = S[r] || {};
    const who = H[r] ? `you, ${esc((H[r].utc || "").replace("T", " ").slice(5, 16))}` : (s.source === "params" ? "params file" : "<span class='stale'>nobody: assumed</span>");
    h += row(r, esc(s.text || "?"), "", who, s.source === "assumed" ? "stale" : "");
  }
  h += `<tr class="grp"><td colspan="4">Volumes no gauge sees</td></tr>`;
  for (const [lab, z] of Object.entries(live.zones)) {
    if (z.source === "register") continue;
    h += `<tr class="row" data-zone="${esc(lab)}"><td class="tag">${esc(lab)}</td><td class="${z.source === "assumed" ? "stale" : ""}">${z.source === "hand" ? fmtP(z.mbar) : "empty?"}</td><td></td><td class="src">${z.source === "hand" ? "you set it" : "nobody has said"}</td></tr>`;
  }
  return h + `</table>`;
}
function demoHTML() {
  let h = `<h2>${esc(demo.title)}</h2>`;
  const p = (window.PRESETS || []).find(x => x.id === $("#preset").value);
  if (p && p.about) h += `<div class="note">${esc(p.about)}</div>`;
  h += `<div class="note" style="margin-top:6px">Click any valve, solenoid, pump, heater or bottle to change it. The clock runs at ${demo.clock.speed || "?"}× (${demo.clock.running ? "running" : "paused"}).</div>`;
  const inv = V ? V.inventory : null;
  if (inv) {
    h += `<h2>Xenon <span class="sub">where it is</span></h2><table class="st">${whereXenon(V)}</table>`;
    h += `<div class="note">${inv.lost_mmol > .01 ? `${inv.lost_mmol.toFixed(1)} mmol lost (vented or pumped)` : "none lost"}${inv.air_in_system_mmol > .01 ? `; ${inv.air_in_system_mmol.toFixed(1)} mmol air inside` : ""}.</div>`;
  }
  if (V) h += warmHTML(V.warm_check, "If it all warmed now:");
  h += guardsHTML();
  h += `<h2>History <span class="sub">model time</span></h2><div class="charts" id="demoCharts"></div>`;
  h += `<h2>Events</h2><div id="events">` + demo.events.slice().reverse().map(e => `<div class="${e.kind}"><span class="t">${hms(e.t_s)}</span>${esc(e.text)}</div>`).join("") + `</div>`;
  return h;
}
function bindSide() {
  const side = $("#side");
  side.querySelectorAll("tr.row[data-ref]").forEach(tr => tr.addEventListener("click", () => {
    const ref = tr.dataset.ref;
    if (partEls[ref]) openPopAt(ref);
  }));
  side.querySelectorAll("tr.row[data-zone]").forEach(tr => tr.addEventListener("click", () => {
    const z = V.zones.findIndex(Z => Z.label === tr.dataset.zone);
    const anchor = z >= 0 ? V.zones[z].parts.find(p => partEls[p]) : null;
    if (anchor) openPopAt(anchor);
  }));
  side.querySelectorAll("input[data-wi]").forEach(inp => inp.addEventListener("change", () => { wi.list[+inp.dataset.wi].at_min = parseFloat(inp.value) || 0; }));
  side.querySelectorAll("button[data-wix]").forEach(b => b.addEventListener("click", () => { wi.list.splice(+b.dataset.wix, 1); renderSide(); }));
  const run = $("#wiRun");
  if (run) run.addEventListener("click", runWhatIf);
  const clr = $("#wiClear");
  if (clr) clr.addEventListener("click", () => { wi.list = []; wi.result = null; renderSide(); });
  const hz = $("#wiH");
  if (hz) hz.addEventListener("change", () => { wi.horizon = +hz.value; });
}
async function runWhatIf() {
  wi.running = true; renderSide();
  try {
    wi.result = await api("forecast", { actions: wi.list.map(a => ({ ref: a.ref, value: a.value, at_min: a.at_min })), horizon_min: wi.horizon });
  } catch (e) { banner("What-if failed: " + e.message); }
  wi.running = false; renderSide();
}

// ---------------------------------------------------------------------------------- charts
function drawCharts(el, rows) {
  if (!el || !rows || rows.length < 2) { if (el) el.innerHTML = `<div class="note">The history fills in as the model runs.</div>`; return; }
  const keys = Object.keys(rows[rows.length - 1]);
  const pick = pref => keys.filter(k => pref.some(p => k === p || k.startsWith(p)) && SERIES[k]);
  const varying = (k, rel) => {
    let lo = Infinity, hi = -Infinity;
    for (const r of rows) { const v = r[k]; if (v == null) continue; lo = Math.min(lo, v); hi = Math.max(hi, v); }
    return hi - lo > Math.max(rel * Math.abs(hi), 1e-6) ? [lo, hi] : null;
  };
  const same = (a, b) => rows.every(r => Math.abs((r[a] ?? 0) - (r[b] ?? 0)) <= .02 * Math.max(Math.abs(r[a] ?? 0), Math.abs(r[b] ?? 0), 1e-9));
  let pk = pick(["PI-", "P:"]).filter(k => varying(k, .005));
  pk = pk.filter(k => !(k === "P:XB-1" && pk.includes("PI-1") && same(k, "PI-1")) && !(k === "P:SC-1" && pk.includes("PI-4") && same(k, "PI-4")));
  const tk = pick(["TI-", "T:XB-"]).filter(k => varying(k, .002));
  const ck = pick(["cond:", "lost"]).filter(k => varying(k, .002));
  const lk = pick(["LI-"]).filter(k => varying(k, .002));
  el.innerHTML = "";
  const any = [[pk, "Pressure", "mbar", true], [tk, "Temperature", "K", false], [ck, "Condensed xenon, and lost", "mmol", false], [lk, "LN2 in the flasks", "L", false]]
    .filter(([k]) => k.length);
  if (!any.length) { el.innerHTML = `<div class="note">Nothing has changed yet.</div>`; return; }
  for (const [ks, title, unit, logOk] of any) chart(el, rows, ks, title, unit, logOk);
}
function chart(parent, rows, keys, title, unit, logOk) {
  const box = document.createElement("div");
  box.className = "chart";
  parent.appendChild(box);
  const W = Math.max(260, (parent.clientWidth || 420) - 4), H = 128, ml = 46, mr = 8, mt = 6, mb = 18;
  const t0 = rows[0].t_s, t1 = rows[rows.length - 1].t_s;
  const hours = (t1 - t0) > 3 * 3600, tu = hours ? 3600 : 60;
  let lo = Infinity, hi = -Infinity;
  for (const r of rows) for (const k of keys) { const v = r[k]; if (v != null && isFinite(v)) { lo = Math.min(lo, v); hi = Math.max(hi, v); } }
  const log = logOk && lo > 0 && hi / Math.max(lo, 1e-9) > 100 || (logOk && lo <= 0 && hi > 100);
  const floor = log ? Math.max(1e-5, Math.min(...rows.flatMap(r => keys.map(k => r[k])).filter(v => v > 0))) : 0;
  const fy = v => log ? Math.log10(Math.max(v, floor)) : v;
  let ylo = fy(log ? floor : lo), yhi = fy(hi);
  if (yhi - ylo < 1e-9) { yhi += log ? .5 : Math.max(1, Math.abs(yhi) * .05); ylo -= log ? .5 : Math.max(1, Math.abs(ylo) * .05); }
  const pad = (yhi - ylo) * .06; ylo -= pad; yhi += pad;
  const X = t => ml + (W - ml - mr) * (t - t0) / Math.max(t1 - t0, 1e-9);
  const Y = v => mt + (H - mt - mb) * (1 - (fy(v) - ylo) / (yhi - ylo));
  let s = `<svg width="${W}" height="${H}" style="display:block">`;
  const ticks = log ? range(Math.ceil(ylo), Math.floor(yhi)).map(e => [10 ** e, fmtTick(10 ** e, unit)]) : niceTicks(ylo, yhi, 4).map(v => [v, fmtTick(v, unit)]);
  for (const [v, lab] of ticks) {
    const y = Y(v);
    s += `<line x1="${ml}" x2="${W - mr}" y1="${y}" y2="${y}" stroke="#262626"/><text x="${ml - 4}" y="${y + 3.5}" font-size="10" fill="#9c9c9c" text-anchor="end">${lab}</text>`;
  }
  for (const v of niceTicks((t0) / tu, (t1) / tu, 5)) {
    const x = X(v * tu);
    if (x < ml - .5 || x > W - mr + .5) continue;
    s += `<text x="${x}" y="${H - 4}" font-size="10" fill="#9c9c9c" text-anchor="middle">${+v.toFixed(2)}${hours ? " h" : " min"}</text>`;
  }
  s += `<line x1="${ml}" x2="${ml}" y1="${mt}" y2="${H - mb}" stroke="#3a3a3a"/>`;
  for (const k of keys) {
    const [col, dash] = SERIES[k];
    const pts = rows.filter(r => r[k] != null && isFinite(r[k])).map(r => `${X(r.t_s).toFixed(1)},${Y(r[k]).toFixed(1)}`).join(" ");
    s += `<polyline points="${pts}" fill="none" stroke="${col}" stroke-width="2" ${dash ? 'stroke-dasharray="5 3"' : ""} stroke-linejoin="round"/>`;
  }
  s += `<line class="xh" x1="0" x2="0" y1="${mt}" y2="${H - mb}" stroke="#777" style="display:none"/></svg>`;
  box.innerHTML = `<div class="ctitle"><span>${esc(title)} (${unit}${log ? ", log" : ""})</span></div>` +
    (keys.length >= 2 ? `<div class="legend">${keys.map(k => `<span class="${SERIES[k][1]}" style="--c:${SERIES[k][0]}">${esc(NAMES[k] || k)}</span>`).join("")}</div>` :
      `<div class="legend"><span style="--c:${SERIES[keys[0]][0]}">${esc(NAMES[keys[0]] || keys[0])}</span></div>`) + s;
  const svg = box.querySelector("svg"), xh = svg.querySelector(".xh");
  svg.addEventListener("mousemove", ev => {
    const r = svg.getBoundingClientRect(), x = ev.clientX - r.left;
    const t = t0 + (x - ml) / (W - ml - mr) * (t1 - t0);
    let best = rows[0];
    for (const rr of rows) if (Math.abs(rr.t_s - t) < Math.abs(best.t_s - t)) best = rr;
    xh.setAttribute("x1", X(best.t_s)); xh.setAttribute("x2", X(best.t_s)); xh.style.display = "";
    const fmt = unit === "mbar" ? fmtP : unit === "K" ? fmtK : (v => `${v.toFixed(2)} ${unit}`);
    const dr = $("#drawing").getBoundingClientRect();
    showTipAbs(ev, `<b>${hms(best.t_s)}</b>\n` + keys.map(k => `<span style="color:${SERIES[k][0]}">━</span> ${esc(NAMES[k] || k)}: ${fmt(best[k])}`).join("\n"));
  });
  svg.addEventListener("mouseleave", () => { xh.style.display = "none"; hideTipAbs(); });
}
let tipAbs = null;
function showTipAbs(ev, html) {
  if (!tipAbs) { tipAbs = document.createElement("div"); tipAbs.id = "tip2"; Object.assign(tipAbs.style, { position: "fixed", pointerEvents: "none", background: "#1d1d1d", border: "1px solid #444", borderRadius: "4px", padding: "6px 8px", fontSize: "12px", lineHeight: "1.45", whiteSpace: "pre-line", zIndex: 9 }); document.body.appendChild(tipAbs); }
  tipAbs.innerHTML = html; tipAbs.style.display = "block";
  tipAbs.style.left = Math.max(4, ev.clientX - tipAbs.offsetWidth - 14) + "px";
  tipAbs.style.top = (ev.clientY + 12) + "px";
}
function hideTipAbs() { if (tipAbs) tipAbs.style.display = "none"; }
// The side panel is redrawn under the cursor, and a chart replaced that way never gets its
// mouseleave: hide the chart tooltip whenever the mouse is anywhere but over a chart.
document.addEventListener("mousemove", ev => {
  if (tipAbs && tipAbs.style.display !== "none" && !(ev.target.closest && ev.target.closest(".charts svg"))) hideTipAbs();
});
function range(a, b) { const o = []; for (let i = a; i <= b; i++) o.push(i); return o; }
function niceTicks(lo, hi, n) {
  const span = hi - lo; if (!(span > 0)) return [lo];
  const step0 = span / n, mag = 10 ** Math.floor(Math.log10(step0));
  const step = [1, 2, 5, 10].map(m => m * mag).find(s => s >= step0) || 10 * mag;
  const out = []; for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toPrecision(12));
  return out;
}
function fmtTick(v, unit) {
  if (unit === "mbar") return v >= 1000 ? (v / 1000) + "k" : v >= 1 ? +v.toPrecision(3) + "" : v.toExponential(0);
  return Math.abs(v) >= 100 ? v.toFixed(0) : +v.toPrecision(3) + "";
}

// ---------------------------------------------------------------------------------- start
function setMode(m) {
  mode = m;
  closePop();
  $("#readbar").hidden = m !== "read";
  $("#demobar").hidden = m !== "demo";
  const pill = $("#modepill");
  pill.textContent = m === "read" ? "READ" : "DEMO: a model, not the rig";
  pill.className = "pill " + m;
  $("#keyread").style.display = m === "read" ? "" : "none";
  if (m === "read" && live) V = live.view;
  if (m === "demo" && demo.sid) V = null;
  history.replaceState(null, "", "#" + m);
  $("#side").innerHTML = "";
  schedule();
  if (V) { paint(); renderSide(); }
}
async function init() {
  try { L = await api("layout"); } catch (e) { banner("Cannot load the drawing: " + e.message); return; }
  $("#rigname").textContent = `· ${L.rig} · ${L.gas}`;
  build();
  const pr = await api("presets");
  window.PRESETS = pr.presets;
  $("#preset").innerHTML = pr.presets.map(p => `<option value="${p.id}">${esc(p.title)}</option>`).join("");
  $("#speed").innerHTML = pr.speeds.map(s => `<option value="${s}" ${s === 60 ? "selected" : ""}>${s}× ${s === 1 ? "(real time)" : s === 60 ? "(1 min per s)" : s === 1800 ? "(30 min per s)" : ""}</option>`).join("");
  $("#mode").addEventListener("change", e => setMode(e.target.value));
  $("#preset").addEventListener("change", () => startDemo());
  $("#restart").addEventListener("click", () => startDemo());
  $("#play").addEventListener("click", async () => {
    const run = !(demo.clock.running);
    await api(`demo/${demo.sid}/clock`, { running: run });
    demo.clock.running = run; $("#play").textContent = run ? "Pause" : "Run";
  });
  $("#speed").addEventListener("change", async e => { if (demo.sid) await api(`demo/${demo.sid}/clock`, { speed: parseFloat(e.target.value) }); });
  $("#powerfail").addEventListener("click", async () => { await api(`demo/${demo.sid}/act`, { ref: "power_fail" }); pollDemo(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape") closePop(); });
  const m = location.hash.slice(1) === "demo" ? "demo" : "read";
  $("#mode").value = m;
  setMode(m);
}
init();
