// The Optics page (xsphere_daq/optics/web.py). The drawing is optics-suite's (bench.js); here is what is only this
// rig's: its readings, its knobs, the droplet views and QPD faces. Read states: what the laser, waveplate, mirror and
// QPDs read, against what the model expects. Demo: the model on its own, with the scope's traces and the droplet's
// motion. Nothing here writes to the rig: the POSTs are calculations.
import { Bench, U, chart, el, esc, fix, power } from "../bench/bench.js";

const $ = (s, el = document) => el.querySelector(s);
const COL = { 1064: "var(--ir)", 532: "var(--green)" };
const NAME = { 1064: "IR", 532: "green" };
const MOVE = { x: "var(--move2)", y: "var(--move)", z: "var(--move)" };
const X = x => x * U, Y = y => -y * U;
const FIELD = 90;                              // half the width of the droplet views, um

let L = null, live = null, liveAt = 0, liveErr = "", mode = "read";
const demo = { state: null, out: null, traces: null, sweep: null, seq: 0, timer: 0, play: true, phase: 0 };
let bench = null, inset = {}, afterChopper = new Set();

// ---------------------------------------------------------------- helpers
async function api(path, body) {
  const r = await fetch("api/" + path, body === undefined ? { cache: "no-store" }
    : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  let j = {};
  try { j = await r.json(); } catch (e) { /* no body */ }
  if (!r.ok) throw new Error(typeof j.detail === "string" ? j.detail : "HTTP " + r.status);
  return j;
}
const um = s => esc(s).replace(/\bum\b/g, "µm").replace(/\bdeg\b/g, "°").replace(/ °/g, "°").replace(/\+-/g, "±");
const signed = (v, d) => (v >= 0 ? "+" : "−") + fix(Math.abs(v), d);

// ---------------------------------------------------------------- the drawing
// The four pole tips of the magnetic trap, end-on, instead of the suite's sign for a trap.
const poles = g => {
  for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) el("path", { d: `M${a * 5} ${b * 7}L${a * 13} ${b * 22}H${a * 3}Z`, class: "sym" }, g);
  el("circle", { r: 4, class: "drop" }, g);
};
function draw() {
  bench = new Bench($("#table"), L, {
    colours: COL, names: NAME, gain: { 532: 8 }, glyphs: { trap: poles }, onSelect: showPart,
    cls: c => c.props.known === "assumed" ? "assumed" : "",
    keepOut: [{ x: 8.4, y: 14.4, w: 16, h: 16 }],      // the four small views, in the middle of the table
  });
  afterChopper = bench.after("CHOP", 1064);
  drawInsets($("#table"));
}

// ---------------------------------------------------------------- the four small views in the middle (px of the drawing)
function drawInsets(svg) {
  const W = 7.7 * U, k = W / 2 / FIELD, H2 = 5.8 * U;
  const box = (x, y, w, h, title) => {
    const g = el("g", { transform: `translate(${X(x)} ${Y(y)})` }, svg);
    el("rect", { width: w, height: h, rx: 6, class: "inset" }, g);
    el("text", { x: 8, y: 16, class: "ititle" }, g, title);
    return g;
  };
  const id = "clip" + Math.random().toString(36).slice(2, 7);
  const defs = el("defs", {}, svg);
  el("rect", { x: -W / 2 + 1, y: -W / 2 + 1, width: W - 2, height: W - 2 }, el("clipPath", { id }, defs));
  const view = (x, title) => {
    const g = box(x, 14.4, W, W + 22, title);
    const v = el("g", { transform: `translate(${W / 2} ${W / 2 + 21})`, "clip-path": `url(#${id})` }, g);
    el("path", { d: `M${W / 2 - 10 - 50 * k} ${W / 2 - 10}h${50 * k}`, stroke: "#999", "stroke-width": 2 }, v);
    el("text", { x: W / 2 - 10 - 25 * k, y: W / 2 - 15, "text-anchor": "middle", class: "small" }, v, "50 µm");
    return v;
  };
  const f = view(8.4, "Along the beams");
  const s = view(16.6, "From the side");
  inset = { k, W };
  inset.field = el("circle", { fill: "none", stroke: "#777", "stroke-dasharray": "2 4" }, f);
  inset.g = el("circle", { fill: "var(--green)", "fill-opacity": .13, stroke: "var(--green)" }, f);
  inset.i = el("circle", { fill: "var(--ir)", "fill-opacity": .16, stroke: "var(--ir)" }, f);
  inset.d = el("circle", { fill: "#9fd0ff", "fill-opacity": .5, stroke: "#d5eaff" }, f);
  el("text", { x: -W / 2 + 8, y: W / 2 - 10, class: "small" }, f, "dotted: QPD view");
  inset.sg = el("rect", { x: -W / 2, width: W, fill: "var(--green)", "fill-opacity": .13 }, s);
  inset.si = el("rect", { x: -W / 2, width: W, fill: "var(--ir)", "fill-opacity": .16 }, s);
  inset.rest = el("circle", { fill: "none", stroke: "#888", "stroke-dasharray": "3 3" }, s);
  inset.sd = el("circle", { fill: "#9fd0ff", "fill-opacity": .5, stroke: "#d5eaff" }, s);
  el("path", { d: `M${-W / 2 + 10} ${W / 2 - 12}h30m-6 -4l6 4l-6 4`, fill: "none", stroke: "#999" }, s);
  el("text", { x: -W / 2 + 46, y: W / 2 - 8, class: "small" }, s, "light, z");
  const face = (x, title, r) => {
    const g = box(x, 5, W, H2, title);
    const v = el("g", { transform: `translate(42 ${H2 / 2 + 9})` }, g);
    el("circle", { r: 33, fill: "#181818", stroke: "#888" }, v);
    el("path", { d: "M-33 0H33M0 -33V33", stroke: "#555" }, v);
    const o = { r, ring: el("circle", { r: 5, fill: "none", stroke: "#ddd" }, v), dot: el("circle", { r: 4 }, v), t: [] };
    for (let i = 0; i < 5; i++) o.t.push(el("text", { x: 82, y: 40 + i * 17, class: "small" }, g));
    return o;
  };
  inset.pick = face(8.4, "IR pick-off QPD", .6);
  inset.read = face(16.6, "Green readout QPD", .1);
  inset.pick.dot.setAttribute("fill", "var(--ir)");
  inset.read.dot.setAttribute("fill", "var(--green)");
}

function setCircle(e, x, y, r) { e.setAttribute("cx", x); e.setAttribute("cy", y); e.setAttribute("r", Math.max(r, 0)); }

/** The droplet views. at: {x,y,z} the droplet's motion (um), beam: the IR's place, ir/green: 0-1 brightness. */
function paintViews(o, at, beam, ir, green) {
  const k = inset.k, s = o.state, d = o.droplet;
  setCircle(inset.field, 0, 0, o.readout.field_um / 2 * k);
  setCircle(inset.g, 0, 0, s.green_w_um * k);
  setCircle(inset.i, beam[0] * k, -beam[1] * k, s.ir_w_um * k);
  inset.sg.setAttribute("y", -s.green_w_um * k); inset.sg.setAttribute("height", 2 * s.green_w_um * k);
  inset.si.setAttribute("y", (-beam[1] - s.ir_w_um) * k); inset.si.setAttribute("height", 2 * s.ir_w_um * k);
  for (const e of [inset.g, inset.sg]) e.style.opacity = green > 0 ? .25 + .75 * green : 0;
  for (const e of [inset.i, inset.si]) e.style.opacity = ir > 0 ? .25 + .75 * ir : 0;
  const r = d ? d.d_um / 2 * k : 0;
  for (const e of [inset.d, inset.sd, inset.rest]) e.style.display = d ? "" : "none";
  setCircle(inset.d, (s.drop_x + at.x) * k, -(s.drop_y + at.y) * k, r);
  setCircle(inset.rest, 0, -s.drop_y * k, r);
  setCircle(inset.sd, at.z * k, -(s.drop_y + at.y) * k, r);
}

/** A QPD's face. now/want: {x, y} as shares of the sum (null: none), lines: up to five lines of text. */
function paintFace(f, now, want, lines) {
  const put = (e, p) => {
    e.style.display = p && p.x !== null && p.x !== undefined ? "" : "none";
    if (p) { const c = v => Math.max(-1, Math.min(1, v / f.r)) * 29; e.setAttribute("cx", c(p.x)); e.setAttribute("cy", -c(p.y)); }
  };
  put(f.dot, now); put(f.ring, want);
  f.t.forEach((t, i) => { t.textContent = lines[i] || ""; });
}

// ---------------------------------------------------------------- beams and values
function paintBeams(beams, seen) {
  const hid = (nm, p) => !!seen && seen[nm] === false && p > 1e-3;
  bench.paint(beams, { unseen: hid, why: (id, nm) => hid(nm, beams[id][nm]) ? "by the settings, but its QPD sees none" : "" });
  $("#keydash").hidden = !L.beams.some(b => b.colours.some(nm => hid(nm, beams[b.id][nm])));
}

function paintRead() {
  if (!live) return;
  const r = live.readings, w = live.expected, s = w.state;
  paintBeams(w.beams, live.seen);
  const pk = r.pickoff_qpd, rd = r.readout_qpd, tt = r.tiptilt.v;
  bench.values({
    LAS1064: r.laser.ok ? fix(r.laser.current_a, 2) + " A" : "not read",
    HWP1: fix(r.waveplate.deg, 1) + "°" + (r.waveplate.how === "read" ? "" : " (log)"),
    CHOP: !r.chopper.ok ? "not read" : r.chopper.running ? fix(r.chopper.hz, 0) + " Hz" : "stopped",
    TT1: r.tiptilt.ok ? `${fix(tt.x, 1)} / ${fix(tt.y, 1)} / ${fix(tt.z, 1)} V` : "not read",
    QPD1: pk.ok ? fix(pk.sum_v, 2) + " V" : "not read", QPD2: rd.ok ? fix(rd.sum_v, 2) + " V" : "not read",
    L1: r.lens.ok ? (r.lens.homed ? fix(r.lens.mm, 2) + " mm" : "not homed") : "",
  });
  paintViews(w, { x: 0, y: 0, z: 0 }, w.ir_offset_um, live.seen["1064"] === false ? 0 : w.ir_mw / 100,
    live.seen["532"] === false ? 0 : w.laser.green_rel);
  paintFace(inset.pick, pk, w.pickoff, [pk.ok ? `sum ${fix(pk.sum_v, 3)} V` : "not read", `expect ${fix(w.pickoff.A_v, 2)} V`,
    !pk.ok ? "" : pk.x === null ? "too dark" : `B/A ${signed(pk.x, 3)}`, pk.x === null ? "" : `C/A ${signed(pk.y, 3)}`, "ring: 5 Dec"]);
  paintFace(inset.read, rd, null, [rd.ok ? `sum ${fix(rd.sum_v, 3)} V` : "not read", `empty ${fix(w.readout.empty_v, 2)} V`,
    !rd.ok ? "" : rd.x === null ? "too dark" : `x ${signed(rd.x, 3)}`, rd.x === null ? "" : `y ${signed(rd.y, 3)}`, "edge ±0.1"]);

  $("#checks").className = "";
  $("#checks").innerHTML = live.checks.map(c => `<div class="chk ${esc(c.level)}"${c.ref ? ` data-ref="${esc(c.ref)}"` : ""}>${um(c.text)}</div>`).join("");
  const row = (ref, name, now, want) => `<tr data-ref="${ref}"><td>${name}</td><td class="n">${now}</td><td class="n dim">${want || ""}</td></tr>`;
  const m = live.measured;
  $("#readings").innerHTML = "<tr><th></th><th>reads</th><th>settings give</th></tr>"
    + row("LAS1064", "Laser current", r.laser.ok ? fix(r.laser.current_a, 2) + " A" : "–")
    + row("HWP1", "Waveplate", fix(r.waveplate.deg, 1) + "°" + (r.waveplate.how === "read" ? "" : " from its log"))
    + row("TT1", "Tip-tilt X / Y / Z", r.tiptilt.ok ? ["x", "y", "z"].map(a => fix(tt[a], 1)).join(" / ") + " V" : "–",
      "aligned " + ["x", "y", "z"].map(a => fix(L.defaults["tt_" + a], 1)).join(" / "))
    + row("QPD1", "IR pick-off sum (scope A)", pk.ok ? fix(pk.sum_v, 3) + " V" : "not read", fix(w.pickoff.A_v, 2) + " V")
    + row("QPD2", "Green readout sum (scope F)", rd.ok ? fix(rd.sum_v, 3) + " V" : "not read", fix(w.readout.empty_v, 2) + " V, empty trap")
    + row("TRAP", "IR at the droplet", live.seen["1064"] === false ? "none seen" : m.ir_mw === undefined ? "–" : power(m.ir_mw) + ", by the pick-off", "about " + power(w.ir_mw))
    + row("TRAP", "Green at the droplet", "–", "about " + fix(w.green_mw, 1) + " mW");
}

// ---------------------------------------------------------------- demo: settings
const KNOBS = [
  ["laser_a", "Laser current", .01, "A"], ["plate_deg", "IR waveplate", .5, "°", 0, 180], ["chopper", "Chopper"],
  ["tt_x", "Tip-tilt X", .1, "V"], ["tt_y", "Tip-tilt Y", .1, "V"], ["tt_z", "Tip-tilt Z", .1, "V"],
  ["drop_um", "Droplet diameter", 1, "µm"], ["drop_x", "Droplet off axis, x", .5, "µm"], ["drop_y", "Droplet off axis, y", .5, "µm"],
  ["ir_w_um", "IR beam radius", 1, "µm", 15, 150], ["green_w_um", "Green beam radius", 1, "µm", 15, 150],
  ["drive", "Drive"], ["drive_hz", "Drive frequency", .1, "Hz"], ["drive_amp", "Drive size", .01, ""],
];
const DRIVES = [["none", "none"], ["laser", "laser current (pushes in z)"], ["tt_x", "tip-tilt X"], ["tt_y", "tip-tilt Y"],
                ["tt_z", "tip-tilt Z"], ["chopper", "chopper"]];
const logHz = { to: v => Math.log10(v), from: v => Number((10 ** v).toPrecision(3)) };

function buildKnobs() {
  const box = $("#knobs");
  box.innerHTML = "";
  for (const [key, name, step, unit, lo, hi] of KNOBS) {
    const d = document.createElement("div");
    d.className = "knob"; d.dataset.key = key;
    if (key === "chopper" || key === "drive") {
      const opts = key === "drive" ? DRIVES : [["open", "open"], ["closed", "closed"]];
      d.innerHTML = `<label for="k_${key}">${name}</label><select id="k_${key}" class="wide">${opts.map(([v, t]) => `<option value="${v}">${t}</option>`).join("")}</select>`;
      $("select", d).addEventListener("change", e => {
        demo.state[key] = e.target.value;
        if (key === "drive") driveDefaults();
        changed();
      });
    } else {
      const lim = L.limits[key] || {}, a = lo ?? lim.min ?? 0, b = hi ?? lim.max ?? 1, lg = key === "drive_hz";
      d.innerHTML = `<label for="k_${key}">${name}</label><input type="range" aria-label="${name}" min="${lg ? -1 : a}" max="${lg ? 3 : b}" step="${lg ? .002 : step}">`
        + `<input type="number" id="k_${key}" step="${step}"><span class="dim">${unit}</span>`;
      const [rg, num] = [$("input[type=range]", d), $("input[type=number]", d)];
      rg.addEventListener("input", () => {
        let v = lg ? logHz.from(+rg.value) : +rg.value;
        if (key === "drop_um" && v > 0 && v < 20) v = v < 10 ? 0 : 20;
        demo.state[key] = v; num.value = v; changed();
      });
      num.addEventListener("change", () => { if (num.value !== "") { demo.state[key] = +num.value; showKnobs(); changed(); } });
    }
    box.appendChild(d);
    if (key === "drive_hz") {
      const q = document.createElement("div");
      q.className = "knob"; q.dataset.key = "res";
      q.innerHTML = `<span class="dim">resonances</span><span class="wide">${["x", "y", "z"].map(a => `<button class="tiny" data-res="${a}"></button>`).join(" ")}</span>`;
      box.appendChild(q);
      q.addEventListener("click", e => {
        const a = e.target.dataset.res;
        if (a && demo.out && demo.out.droplet) { demo.state.drive_hz = Number(demo.out.droplet.f_hz[a].toFixed(1)); showKnobs(); changed(); }
      });
    }
  }
}
function driveDefaults() {
  const s = demo.state, f = demo.out && demo.out.droplet ? demo.out.droplet.f_hz : { x: 120, y: 129, z: 11 };
  if (s.drive === "laser") { s.laser_a = 1.5; s.drive_amp = .5; s.drive_hz = Number(f.z.toFixed(1)); }
  if (s.drive === "chopper") s.drive_hz = 20;
  if (s.drive.startsWith("tt_")) {
    s.drive_amp = 60; s.drive_hz = Number((s.drive === "tt_x" ? f.x : f.y).toFixed(1));
    const c = L.defaults[s.drive]; if (s[s.drive] - 30 < 0 || s[s.drive] + 30 > 75) s[s.drive] = c;
  }
  showKnobs();
}
function showKnobs() {
  const s = demo.state;
  for (const d of document.querySelectorAll("#knobs .knob")) {
    const key = d.dataset.key;
    d.hidden = (["drive_hz", "drive_amp", "res"].includes(key) && s.drive === "none") || (key === "drive_amp" && s.drive === "chopper")
      || (key === "res" && !(s.drop_um > 0)) || (["drop_x", "drop_y"].includes(key) && !(s.drop_um > 0));
    if (key === "res") continue;
    const se = $("select", d);
    if (se) { se.value = s[key]; continue; }
    const [rg, num] = [$("input[type=range]", d), $("input[type=number]", d)];
    if (key === "drive_amp") {
      const tilt = s.drive.startsWith("tt_");
      rg.max = tilt ? 75 : 1; rg.step = num.step = tilt ? 1 : .01;
      d.lastChild.textContent = tilt ? "Vpp" : "± A";
    }
    num.value = s[key]; rg.value = key === "drive_hz" ? logHz.to(s[key]) : s[key];
  }
}
function changed() { clearTimeout(demo.timer); demo.timer = setTimeout(solve, 90); }

async function solve() {
  const n = ++demo.seq, s = { ...demo.state };
  try {
    const [out, tr, sw] = await Promise.all([api("solve", s), s.drive === "none" ? null : api("traces", s),
      s.drive === "none" || !(s.drop_um > 0) ? null : api("sweep", s)]);
    if (n !== demo.seq) return;
    Object.assign(demo, { out, traces: tr && tr.traces, sweep: sw });
    if (tr) demo.mean = Object.fromEntries(["x", "y", "z"].map(a => [a, tr.traces[a].reduce((t, v) => t + v, 0) / tr.traces[a].length]));
    $("#err").textContent = "";
  } catch (e) {
    if (n === demo.seq) $("#err").innerHTML = um(e.message) + ". The drawing shows the last settings that worked.";
    return;
  }
  if (mode === "demo") { paintDemo(); if (bench.sel) showPart(); }
}

// ---------------------------------------------------------------- demo: results
function paintDemo() {
  const o = demo.out;
  if (!o) return;
  const s = o.state, d = o.droplet, p = o.push;
  paintBeams(o.beams, null);
  bench.values({
    LAS1064: fix(s.laser_a, 2) + " A", HWP1: fix(s.plate_deg, 1) + "°",
    CHOP: s.drive === "chopper" ? fix(s.drive_hz, 0) + " Hz" : s.chopper,
    TT1: `${fix(s.tt_x, 1)} / ${fix(s.tt_y, 1)} / ${fix(s.tt_z, 1)} V`, TRAP: d ? fix(d.d_um, 0) + " µm" : "empty",
    QPD1: fix(o.pickoff.A_v, 2) + " V", QPD2: fix(o.readout.F_v, 2) + " V", DUMP1: power(beamInto("DUMP1", o)),
  });
  if (d) for (const b of document.querySelectorAll("[data-res]")) b.textContent = `${b.dataset.res} ${fix(d.f_hz[b.dataset.res], 1)} Hz`;
  const row = (ref, a, b) => `<tr data-ref="${ref}"><td>${a}</td><td class="n">${b}</td></tr>`;
  let h = row("TRAP", "IR at the droplet", `about ${power(o.ir_mw)}`) + row("TRAP", "Green at the droplet", `about ${fix(o.green_mw, 2)} mW`)
    + row("QPD1", "Pick-off QPD: A / B / C", `${fix(o.pickoff.A_v, 2)} / ${fix(o.pickoff.B_v, 2)} / ${fix(o.pickoff.C_v, 2)} V${o.pickoff.railed ? ", at its 10 V limit" : ""}`)
    + row("QPD2", "Readout QPD: F / G / H", `${fix(o.readout.F_v, 2)} / ${fix(o.readout.G_v, 3)} / ${fix(o.readout.H_v, 3)} V`);
  if (d) h += row("QPD2", "Green past the droplet, on the QPD", fix(100 * o.readout.passed, 0) + " %")
    + row("TRAP", "Push along z", `${fix(p.along_pn, 1)} pN (${fix(100 * p.of_weight, 1)} % of the weight)`)
    + row("TRAP", "Push sideways, x / y", `${fix(p.x_pn, 1)} / ${fix(p.y_pn, 1)} pN`)
    + row("TRAP", "Moves the droplet, x / y / z", ["x", "y", "z"].map(a => fix(p.move_um[a], a === "z" ? 1 : 3)).join(" / ") + " µm")
    + row("TRAP", "Resonances, x / y / z", ["x", "y", "z"].map(a => fix(d.f_hz[a], 1)).join(" / ") + " Hz")
    + row("TRAP", "Q, x / y / z", ["x", "y", "z"].map(a => fix(d.q[a], 1)).join(" / "));
  $("#results").innerHTML = h;
  $("#outsub").textContent = s.drive === "chopper" ? "at rest, blade open" : s.drive === "none" ? "at rest" : "at rest, at the drive's mean";
  paintCharts();
  paintFrame(0);
}
const beamInto = (ref, o) => L.beams.filter(b => b.to[0] === ref).reduce((t, b) => t + b.colours.reduce((u, c) => u + o.beams[b.id][c], 0), 0);

/** One moment of the drive (phase 0-1): the droplet views, the QPD faces, the beams' brightness. */
function paintFrame(ph) {
  const o = demo.out, T = demo.traces, s = o.state;
  if (!T) {
    paintViews(o, o.push ? o.push.move_um : { x: 0, y: 0, z: 0 }, o.ir_offset_um, o.ir_mw / 100, o.laser.green_rel);
    faces(o.pickoff.A_v, o.pickoff.B_v, o.pickoff.C_v, o.readout.F_v, o.readout.G_v, o.readout.H_v);
    bench.glow(() => 1);
    return;
  }
  const n = T.t_s.length / 2, i = Math.min(n - 1, Math.floor(ph * n));
  const mult = +$("#mult").value, at = {}, beam = o.ir_offset_um.slice();
  for (const a of ["x", "y", "z"]) at[a] = demo.mean[a] + (T[a][i] - demo.mean[a]) * mult;    // enlarged about its mean
  if (s.drive.startsWith("tt_")) {
    const v = s.drive_amp / 2 * Math.sin(2 * Math.PI * i / n), u = L.um_per_v;
    if (s.drive === "tt_x") beam[0] += v * u.x;
    if (s.drive === "tt_y") beam[1] += v * u.y;
    if (s.drive === "tt_z") { beam[0] += v * u.z / Math.SQRT2; beam[1] += v * u.z / Math.SQRT2; }
  }
  const g = interp(T.current_a[i], L.curves.laser.current_a, L.curves.laser.green);
  const irl = interp(T.current_a[i], L.curves.laser.current_a, L.curves.laser.ir);
  paintViews(o, at, beam, T.ir_mw[i] / 100, g);
  faces(T.A[i], T.B[i], T.C[i], T.F[i], T.G[i], T.H[i]);
  bench.glow((id, nm) => nm === "532" ? .15 + .85 * g : s.drive === "chopper" && afterChopper.has(id) ? (T.ir_mw[i] > 0 ? 1 : .08) : .15 + .85 * irl);
}
function faces(A, B, C, F, G, H) {
  const p = (a, b, s) => s > 1e-3 ? { x: a / s, y: b / s } : null;
  paintFace(inset.pick, p(B, C, A), null, [`A ${fix(A, 2)} V`, `B ${fix(B, 3)} V`, `C ${fix(C, 3)} V`, "", "edge ±0.6"]);
  paintFace(inset.read, p(G, H, F), null, [`F ${fix(F, 2)} V`, `G ${fix(G, 3)} V`, `H ${fix(H, 3)} V`, "", "edge ±0.1"]);
}
function interp(x, xs, ys) {
  let i = 1;
  while (i < xs.length - 1 && x > xs[i]) i++;
  const t = (x - xs[i - 1]) / (xs[i] - xs[i - 1]);
  return ys[i - 1] + Math.max(0, Math.min(1, t)) * (ys[i] - ys[i - 1]);
}

let lastT = 0;
function tick(t) {
  requestAnimationFrame(tick);
  const dt = Math.min(t - lastT, 100) / 1000;
  lastT = t;
  if (mode !== "demo" || !demo.traces || !demo.play) return;
  demo.phase = (demo.phase + dt / 3) % 1;           // one period in 3 s of yours
  paintFrame(demo.phase);
  for (const c of document.querySelectorAll("[data-time] .cur")) c.dispatchEvent(new CustomEvent("at", { detail: demo.phase / 2 }));
}

// ---------------------------------------------------------------- charts
function paintCharts() {
  const box = $("#charts"), T = demo.traces, s = demo.out.state;
  box.replaceChildren();
  if (!T) return;
  const ms = T.t_s.map(t => t * 1000), o = { time: true, xunit: "ms" };
  const h = document.createElement("h2");
  h.innerHTML = `On the scope and at the droplet <span class="sub">two periods, settled</span>`;
  box.append(h);
  const add = (t, u, k, c) => box.append(chart(t, u, ms, [{ y: T[k], color: c }], o));
  const ir = "var(--ir)", gr = "var(--green)", has = s.drop_um > 0;
  if (s.drive === "laser") { add("Laser current", "A", "current_a", "#bbb"); add("Pick-off sum A", "V", "A", ir); add("Readout sum F", "V", "F", gr); }
  if (s.drive === "chopper") { add("Pick-off sum A", "V", "A", ir); add("Readout sum F", "V", "F", gr); }
  if (s.drive === "tt_x" || s.drive === "tt_z") add("Pick-off B", "V", "B", ir);
  if (s.drive === "tt_y" || s.drive === "tt_z") add("Pick-off C", "V", "C", ir);
  if (has && (s.drive === "tt_x" || s.drive === "tt_z")) { add("Droplet x", "µm", "x", MOVE.x); add("Readout G", "V, before the amplifier", "G", gr); }
  if (has && (s.drive === "tt_y" || s.drive === "tt_z")) { add("Droplet y", "µm", "y", MOVE.y); add("Readout H", "V, before the amplifier", "H", gr); }
  if (has && (s.drive === "laser" || s.drive === "chopper")) add("Droplet z (seen by the close-up camera, not the QPD)", "µm", "z", MOVE.z);
  if (demo.sweep) {
    const S = demo.sweep, ax = { laser: ["z"], chopper: ["z"], tt_x: ["x"], tt_y: ["y"], tt_z: ["x", "y"] }[s.drive];
    const lim = ax.includes("z") ? [1, 60] : [40, 210], keep = S.f_hz.map((f, i) => i).filter(i => S.f_hz[i] >= lim[0] && S.f_hz[i] <= lim[1]);
    const h2 = document.createElement("h2");
    h2.innerHTML = `Motion against drive frequency <span class="sub">half the full swing; dashed: now</span>`;
    box.append(h2, chart("Droplet " + ax.join(" and "), "µm", keep.map(i => S.f_hz[i]),
      ax.map(a => ({ name: a, y: keep.map(i => S.um[a][i]), color: MOVE[a] })), { log: true, h: 130, zero: true, xunit: "Hz", mark: s.drive_hz }));
  }
}

// ---------------------------------------------------------------- one part
const VIEW = { CAM_IR: "zelux-35969", CAM_G: "zelux-29559", CAM_Q: "ids-4103060588" };
const still = id => `${L.panel || ""}/cameras/cam/${encodeURIComponent(id)}/snapshot?t=${Date.now()}`;
const KNOWN = { log: "In the records since", netlist: "Taken over from the optics-suite netlist cpt_2color,", assumed: "Assumed: it has to be there, but nobody wrote it down." };

function showPart() {
  const box = $("#part"), sel = bench.sel;
  if (!sel) { box.replaceChildren(); return; }
  const c = L.components.find(q => q.ref === sel), v = L.other_views.find(q => q.serial === sel);
  if (!c) {
    box.innerHTML = `<div class="box"><button class="close tiny" aria-label="close">×</button><h3>${esc(v.label)}</h3><p>${um(v.sees)}</p><p class="dim">${esc(v.serial)}</p><img alt="${esc(v.label)}" src="${still(v.serial)}"></div>`;
  } else {
    const o = mode === "demo" ? demo.out : live && live.expected, k = c.props.known;
    const lines = o ? L.beams.filter(b => b.to[0] === sel || (c.type === "laser" && b.from[0] === sel))
      .flatMap(b => b.colours.map(k => `${power(o.beams[b.id][k])} of ${NAME[k]}`)) : [];
    box.innerHTML = `<div class="box"><button class="close tiny" aria-label="close">×</button><h3>${esc(c.label)} <span class="dim">${esc(c.ref)}</span></h3>`
      + (lines.length ? `<p>${c.type === "laser" ? "Gives" : "Gets"} about ${lines.join(" and ")}${mode === "read" ? " by the settings" : ""}.</p>` : "")
      + (c.props.f ? `<p>Focal length: ${esc(c.props.f)}, unconfirmed.</p>` : "")
      + (L.wired[sel] ? `<p>${esc(L.wired[sel])}</p>` : "") + (c.note ? `<p>${um(c.note)}</p>` : "")
      + (c.ask.length ? `<p class="warn">To check on the bench: ${c.ask.map(um).join("; ")}.</p>` : "")
      + `<p class="dim">${KNOWN[k]}${k === "assumed" ? "" : " " + esc(c.props.since)}${k === "netlist" ? " and not confirmed for this rig." : k === "log" ? "." : ""}</p>`
      + (VIEW[sel] ? `<img alt="${esc(c.label)}" src="${still(VIEW[sel])}">` : "") + "</div>";
    const add = e => box.firstChild.appendChild(e);
    if (c.type === "laser" && o) add(chart("Light against current", "share of 2 A", L.curves.laser.current_a,
      [{ name: "IR", y: L.curves.laser.ir, color: "var(--ir)" }, { name: "green", y: L.curves.laser.green, color: "var(--green)" }],
      { h: 120, xunit: "A", mark: o.state.laser_a, zero: true }));
    if (c.type === "hwp" && o) add(chart("IR to the trap against angle", "share of the best angle", L.curves.plate.deg,
      [{ y: L.curves.plate.ir, color: "var(--ir)" }], { h: 120, xunit: "°", mark: o.state.plate_deg % 180, zero: true }));
  }
  const img = $("img", box);
  if (img) img.addEventListener("error", () => { img.replaceWith(Object.assign(document.createElement("p"), { className: "dim", textContent: "No picture from this camera." })); });
  $(".close", box).addEventListener("click", () => bench.select(null));
}

// ---------------------------------------------------------------- modes and start
function setMode(m) {
  mode = m;
  $("#mode").value = m;
  $("#pill").textContent = m === "read" ? "READ" : "DEMO";
  $("#pill").className = "pill " + m;
  $("#readbar").hidden = $("#readside").hidden = m !== "read";
  $("#demobar").hidden = $("#demoside").hidden = m !== "demo";
  bench.glow(() => 1);
  if (m === "read") paintRead(); else { showKnobs(); if (demo.out) paintDemo(); solve(); }
  if (bench.sel) showPart();
}
async function poll() {
  if (mode === "read" && !document.hidden) {
    try { live = await api("live"); liveAt = Date.now(); liveErr = ""; if (mode === "read") paintRead(); }
    catch (e) { liveErr = e.message; }
    if (liveErr && !live) $("#checks").textContent = "The readings did not come: " + liveErr;
  }
  const s = (Date.now() - liveAt) / 1000;
  $("#age").textContent = live ? (liveErr ? `last reading ${s.toFixed(0)} s ago: ${liveErr}` : "live") : "";
  $("#age").className = "note" + (liveErr ? " warn" : "");
  setTimeout(poll, 1500);
}

async function start() {
  let P;
  [L, P] = await Promise.all([api("layout"), api("presets")]);
  draw();
  demo.state = { ...L.defaults };
  buildKnobs();
  $("#preset").innerHTML = P.presets.map(p => `<option value="${p.id}">${um(p.name)}</option>`).join("") + `<option value="own" hidden>own settings</option>`;
  const load = id => {
    const p = P.presets.find(q => q.id === id);
    demo.state = { ...L.defaults, ...p.state }; demo.phase = 0;
    $("#ptext").innerHTML = um(p.text); showKnobs(); solve();
  };
  $("#preset").addEventListener("change", e => load(e.target.value));
  $("#knobs").addEventListener("input", () => { $("#preset").value = "own"; $("#ptext").textContent = ""; });
  $("#fromrig").addEventListener("click", async () => {
    try { live = await api("live"); } catch (e) { $("#err").textContent = "The rig's settings did not come: " + e.message; return; }
    const s = live.expected.state;
    for (const k of ["laser_a", "plate_deg", "tt_x", "tt_y", "tt_z"]) demo.state[k] = Number(s[k].toFixed(2));
    demo.state.drive = "none"; $("#preset").value = "own";
    $("#ptext").textContent = "The rig's laser current, waveplate and mirror as they read now. The droplet is yours to choose.";
    showKnobs(); solve();
  });
  $("#play").addEventListener("click", () => { demo.play = !demo.play; $("#play").textContent = demo.play ? "Pause" : "Play"; });
  $("#mult").addEventListener("change", () => { if (demo.out) paintFrame(demo.phase); });
  $("#mode").addEventListener("change", e => setMode(e.target.value));
  document.querySelector("aside").addEventListener("click", e => {
    const t = e.target.closest("[data-ref]");
    if (t) { bench.select(t.dataset.ref); document.querySelector("aside").scrollTo({ top: 0, behavior: "smooth" }); }
  });
  $("#views").innerHTML = L.other_views.map(v => `<tr data-ref="${esc(v.serial)}"><td>${esc(v.label)}</td><td class="dim">${um(v.sees)}</td></tr>`).join("");
  const asks = L.components.filter(c => c.ask.length || c.props.known === "assumed");
  $("#asksum").textContent = `To check on the bench (${asks.length} parts)`;
  $("#asks").innerHTML = asks.map(c => `<li><b>${esc(c.label)}</b>: ${c.ask.length ? c.ask.map(um).join("; ") : "is it there"}</li>`).join("");
  $("#sources").innerHTML = L.sources.map(s => `<li><b>${esc(s.what)}</b> (${{ measured: "measured", log: "from the records", assumed: "assumed" }[s.known]}): ${um(s.source)}</li>`).join("");
  load(P.presets[1].id); $("#preset").value = P.presets[1].id;
  requestAnimationFrame(tick);
  poll();
}
start().catch(e => { $("#checks").textContent = "The page could not start: " + e.message; });
