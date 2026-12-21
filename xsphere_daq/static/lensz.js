/* The lens Z stage card on the Tip-tilt tab (xsphere_daq/lens.py, /lens/api).
 *
 * Positions are mm FROM THE MIN SWITCH: homing zeroes each axis where MIN
 * trips on the slow approach, and + runs toward MAX. Until the stage is homed
 * there is no position, only a count since power-up, and only "home" works.
 *
 * The scale bar runs from the MIN switch (0) to where the MAX switch trips
 * (11.2725 mm on Z1, 2026-11-25, or what `travel` last measured); the blue
 * band is where moves may go, 0.5 mm short of each switch. MIN and MAX go to
 * the two ends of the band; "go to" goes to a typed position. The arrows move
 * by the step: a small arrow one step, a big arrow ten. Clicks made while the
 * stage is still moving add up and go as one move once it stops.
 *
 *   makeLensZ(root, { api: "/lens/api", chip: element })
 */
(function () {
  "use strict";
  const STEP_KEY = "xsphere.lens.step_um";
  const STEP_MIN = 0.2, STEP_MAX = 5000;
  // Only for a panel started before lens.py knew the range (it then sends no
  // "range" / "travel_mm"): Z1's MAX trips at 11.2725 mm, moves stop 0.5 short.
  const KNOWN_TRAVEL = { z1: 11.2725 }, CLEARANCE = 0.5;

  const css = `
  .lz { font-size: 12px; }
  .lz-state { color: #bbb; min-height: 1.3em; font-size: 13px; }
  .lz-state b { color: #eee; font-weight: 600; }
  .lz-state.moving { color: #8cf; }
  .lz-sw { display: inline-flex; gap: 4px; margin-left: 6px; vertical-align: 1px; }
  .lz-sw span { padding: 0 6px; border-radius: 8px; border: 1px solid #333; color: #777; font-size: 11px; }
  .lz-sw span.hit { border-color: #a65; color: #fb8; background: #2a1a10; }
  .lz .span .lz-mm { position: absolute; top: 0; bottom: 0; width: 1px; background: rgba(255,255,255,.18); }
  .lz-ticks { position: relative; height: 13px; color: #777; font-size: 10px; margin-bottom: 2px; }
  .lz-ticks span { position: absolute; top: 0; transform: translateX(-50%); white-space: nowrap; }
  .lz-ticks span.end-l { transform: none; }
  .lz-head { display: flex; align-items: center; gap: 6px; margin: 8px 0 4px; color: #999; flex-wrap: wrap; }
  .lz-head input { width: 56px; }
  .lz-row { display: grid; grid-template-columns: 26px auto auto minmax(80px, 100px) auto auto 1fr;
            gap: 3px; align-items: center; margin: 3px 0; }
  .lz-row b { color: #ddd; text-align: center; }
  .lz button.lz-b { padding: 1px 6px; min-width: 26px; line-height: 1.3; font-size: 11px; }
  .lz button.lz-big { letter-spacing: -3px; padding-right: 9px; }
  .lz .lz-pos { background: #0b0b0b; border: 1px solid #2a2a2a; border-radius: 3px; padding: 3px 6px;
                text-align: right; color: #eee; font-variant-numeric: tabular-nums; }
  .lz .lz-pos.pending { color: #fd6; }
  .lz input.dirty { border-color: #a80; }
  .lz-um { color: #888; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; padding-left: 4px; }
  .lz-go { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; margin-top: 8px; }
  .lz-go input { width: 76px; text-align: right; }
  .lz-go .lz-endb { min-width: 46px; }
  .lz-acts { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; margin-top: 8px; }
  .lz-msg { min-height: 1.2em; color: #888; margin-top: 4px; white-space: pre-wrap; }
  .lz-msg.err { color: #e88; }`;

  function addStyle() {
    if (document.getElementById("lz-style")) return;
    const s = document.createElement("style");
    s.id = "lz-style";
    s.textContent = css;
    document.head.appendChild(s);
  }
  function loadStep() {
    try {
      const v = Number(localStorage.getItem(STEP_KEY));
      if (Number.isFinite(v) && v >= STEP_MIN && v <= STEP_MAX) return v;
    } catch (e) { }
    return 10;
  }
  function saveStep(v) { try { localStorage.setItem(STEP_KEY, String(v)); } catch (e) { } }
  const mm4 = v => (v == null || !Number.isFinite(Number(v))) ? "—" : Number(v).toFixed(4);

  // Where MAX trips and where moves may go, for one axis of a state.
  function travelOf(s, a) {
    const z = (s && s.z && s.z[a]) || {};
    return z.travel_mm != null ? z.travel_mm : (KNOWN_TRAVEL[a] || null);
  }
  function rangeOf(s, a) {
    const z = (s && s.z && s.z[a]) || {};
    if (z.range) return z.range;
    const soft = z.soft || [0.5, 24.5], t = travelOf(s, a);
    return [soft[0], t ? Math.min(soft[1], t - CLEARANCE) : soft[1]];
  }

  window.makeLensZ = function (root, opts) {
    addStyle();
    const api = (opts && opts.api) || "/lens/api";
    const chipEl = opts && opts.chip;
    root.classList.add("lz");
    root.innerHTML = `
      <div class="lz-state">—</div>
      <div class="span"><div class="band"></div><div class="tick"></div></div>
      <div class="lz-ticks"></div>
      <div class="scale"><span>MIN switch = 0</span><span class="lz-maxcap" style="color:#c96">MAX switch</span></div>
      <div class="lz-head">step <input class="lz-step" type="text" inputmode="decimal"
        title="one small arrow; a big arrow is ten. 1 microstep = 0.156 µm, 1 full step = 1.25 µm">
        <span class="u">µm</span>
        <span class="u" style="margin-left:10px">speed</span>
        <input class="lz-speed" type="text" inputmode="decimal" title="move speed, up to 0.625 mm/s"><span class="u">mm/s</span>
        <button class="lz-setspeed">set</button></div>
      <div class="lz-rows"></div>
      <div class="lz-go">
        <button class="lz-endb lz-min" title="go to the lowest allowed position, 0.5 mm off the MIN switch">MIN</button>
        <span class="u">go to</span>
        <input class="lz-target" type="text" inputmode="decimal" placeholder="mm" title="mm from the MIN switch; Enter or go">
        <span class="u">mm</span>
        <button class="go lz-gobtn">go</button>
        <button class="lz-endb lz-max" title="go to the highest allowed position, 0.5 mm short of the MAX switch">MAX</button>
        <span class="u lz-rng"></span>
      </div>
      <div class="lz-acts">
        <button class="lz-home" title="seek MIN fast, back off 0.5 mm, find it again slowly (that trip is 0), park at 0.5 mm">home</button>
        <button class="lz-travel" title="crawl to the MAX switch to measure the range, then back off 0.5 mm. Needs homing first.">measure travel</button>
        <button class="stop lz-stop" title="stop the stage now (always obeyed)">stop</button>
        <span class="spacer" style="flex:1"></span>
        <button class="lz-release" title="let COM4 go so tools/flash.ps1 can reflash the Mega (the lens stays put, and keeps its homing)">release</button>
        <button class="lz-reconnect" title="reopen the Mega's port (no reset: the homing is kept)">reconnect</button>
      </div>
      <div class="lz-msg"></div>`;
    const q = s => root.querySelector(s);
    const el = { state: q(".lz-state"), bar: q(".span"), band: q(".band"), tick: q(".tick"),
                 ticks: q(".lz-ticks"), step: q(".lz-step"), rows: q(".lz-rows"), msg: q(".lz-msg"),
                 speed: q(".lz-speed"), target: q(".lz-target"), rng: q(".lz-rng") };
    el.step.value = String(loadStep());

    let st = null, inflight = false, rowsFor = null, timer = null, scaleFor = "";
    const rows = {};                     // axis -> {axis, pos, um, pending}

    function say(text, isErr) { el.msg.textContent = text || ""; el.msg.className = "lz-msg" + (isErr ? " err" : ""); }
    async function req(path, body) {
      const init = body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" },
                                                body: JSON.stringify(body) };
      try {
        const r = await fetch(`${api}/${path}`, init);
        let j = {}; try { j = await r.json(); } catch (e) { }
        return { ok: r.ok, status: r.status, j };
      } catch (e) { return { ok: false, status: 0, j: { detail: "no reply from the panel" } }; }
    }
    const errOf = r => (r.j && r.j.detail) ? String(r.j.detail) : `error ${r.status}`;

    function readStep() {
      const v = Number(el.step.value);
      if (!Number.isFinite(v) || v < STEP_MIN || v > STEP_MAX) { say(`step: ${STEP_MIN} to ${STEP_MAX} µm`, true); return null; }
      saveStep(v);
      return v / 1000;
    }

    // The ruler under the bar: a line every mm, a label every mm (every 2 mm
    // past 15 mm of range); the caption under it says where MAX trips.
    function drawScale(top) {
      const key = top.toFixed(4);
      if (key === scaleFor) return;
      scaleFor = key;
      for (const m of el.bar.querySelectorAll(".lz-mm")) m.remove();
      el.ticks.innerHTML = "";
      const every = top > 15 ? 2 : 1;
      for (let mm = 1; mm < top; mm++) {
        const x = mm / top * 100;
        const line = document.createElement("div");
        line.className = "lz-mm"; line.style.left = `calc(${x}% - 0.5px)`;
        el.bar.appendChild(line);
        if (mm % every === 0 && top - mm > 0.3 * every) {
          const lab = document.createElement("span");
          lab.style.left = x + "%"; lab.textContent = String(mm);
          el.ticks.appendChild(lab);
        }
      }
      const l = document.createElement("span");
      l.className = "end-l"; l.style.left = "0"; l.textContent = "0";
      el.ticks.append(l);
      q(".lz-maxcap").textContent = `MAX switch at ${top.toFixed(4)} mm`;
    }

    // One row per thing that can be jogged: Z1 on a one-motor build; Z (both),
    // Z1 and Z2 once the firmware reports two axes.
    function buildRows(axes) {
      rowsFor = axes;
      el.rows.innerHTML = "";
      for (const k of Object.keys(rows)) delete rows[k];
      const defs = axes >= 2 ? [["both", "Z"], ["z1", "Z1"], ["z2", "Z2"]] : [["z1", "Z1"]];
      for (const [axis, label] of defs) {
        const r = document.createElement("div");
        r.className = "lz-row";
        r.innerHTML = `<b>${label}</b>
          <button class="lz-b lz-big" data-n="-10" title="ten steps toward MIN">◀◀</button>
          <button class="lz-b" data-n="-1" title="one step toward MIN">◀</button>
          <span class="lz-pos" title="position, mm from the MIN switch">—</span>
          <button class="lz-b" data-n="1" title="one step toward MAX">▶</button>
          <button class="lz-b lz-big" data-n="10" title="ten steps toward MAX">▶▶</button>
          <span class="lz-um"></span>`;
        const row = { axis, pos: r.querySelector(".lz-pos"), um: r.querySelector(".lz-um"), pending: 0 };
        for (const b of r.querySelectorAll("button[data-n]")) {
          b.onclick = () => {
            const s = readStep(); if (s == null) return;
            row.pending = Math.round((row.pending + Number(b.dataset.n) * s) * 1e4) / 1e4;
            kick();
          };
        }
        rows[axis] = row;
        el.rows.appendChild(r);
      }
    }

    // A move the range does not allow, said here rather than sent: past the
    // top or bottom of the band, unless it heads back into it.
    function outside(a, target, from) {
      if (!st || !st.homed) return "";
      const [lo, hi] = rangeOf(st, a), t = travelOf(st, a);
      if (target > hi + 1e-4 && (from == null || target > from))
        return `${a.toUpperCase()} can go up to ${hi.toFixed(4)} mm` + (t ? ` (MAX trips at ${t.toFixed(4)})` : "");
      if (target < lo - 1e-4 && (from == null || target < from))
        return `${a.toUpperCase()} can go down to ${lo.toFixed(4)} mm (0 is the MIN switch)`;
      return "";
    }
    function fittedAxes() { return st && st.axes >= 2 ? ["z1", "z2"] : ["z1"]; }

    async function goTo(v) {
      for (const a of fittedAxes()) {
        const why = outside(a, v);
        if (why) { say(why, true); return; }
      }
      say(`moving to ${v.toFixed(4)} mm…`);
      const r = await req("move", { z: v });
      if (r.ok) { say(""); paint(r.j); schedule(150); } else say(errOf(r), true);
    }
    function goTyped() {
      const raw = el.target.value.trim(), v = Number(raw);
      if (raw === "" || !Number.isFinite(v)) { say("go to: a number of mm from the MIN switch", true); return; }
      el.target.classList.remove("dirty");
      goTo(v);
    }
    async function goEnd(which) {
      // Numbers, not "min"/"max": a panel started before lens.py knew the
      // range takes only numbers.
      const ends = fittedAxes().map(a => rangeOf(st, a)[which === "min" ? 0 : 1]);
      const v = which === "min" ? Math.max(...ends) : Math.min(...ends);
      say(`to ${which.toUpperCase()}: ${v.toFixed(4)} mm…`);
      const r = await req("move", { z: v });
      if (r.ok) { say(""); paint(r.j); schedule(150); } else say(errOf(r), true);
    }

    // Send what the arrows have added up, one move at a time.
    async function kick() {
      for (const row of Object.values(rows)) row.pos.classList.toggle("pending", row.pending !== 0);
      if (inflight || (st && st.moving)) return;
      const row = Object.values(rows).find(r => r.pending !== 0);
      if (!row) return;
      const mm = row.pending;
      row.pending = 0;
      const z = (st && st.z) || {};
      for (const a of (row.axis === "both" ? fittedAxes() : [row.axis])) {
        const p = z[a] && z[a].mm;
        const why = p == null ? "" : outside(a, p + mm, p);
        if (why) { say(why, true); for (const x of Object.values(rows)) x.pending = 0; kick(); return; }
      }
      inflight = true;
      const r = await req("step", { axis: row.axis, mm });
      inflight = false;
      row.pos.classList.toggle("pending", row.pending !== 0);
      if (r.ok) { say(""); paint(r.j); } else { say(errOf(r), true); for (const x of Object.values(rows)) x.pending = 0; }
      schedule(120);
    }

    function paint(s) {
      if (!s) return;
      st = s;
      const z1 = (s.z || {}).z1 || {}, z2 = (s.z || {}).z2 || {};
      if (s.connected && rowsFor !== s.axes) buildRows(s.axes || 1);
      if (!s.connected) {
        el.state.innerHTML = `<b>Lens Z not connected</b>`;
        el.state.className = "lz-state";
        if (chipEl) { chipEl.textContent = "Lens Z off"; chipEl.className = "chip bad"; chipEl.title = s.error || ""; }
        if (!el.msg.classList.contains("err") || !el.msg.textContent) say(s.error || "", true);
      } else {
        const what = s.moving ? (s.activity || "moving") : "idle";
        const posTxt = s.homed ? `<b>Z1 ${mm4(z1.mm)} mm</b> from MIN` + (s.axes >= 2 ? ` · <b>Z2 ${mm4(z2.mm)} mm</b>` : "")
                               : `<b>not homed</b> (count ${mm4(z1.mm)} mm since power-up)`;
        const sw = a => `<span class="${a.min ? "hit" : ""}" title="MIN switch ${a.min ? "TRIPPED" : "clear"}">MIN</span>`
                      + `<span class="${a.max ? "hit" : ""}" title="MAX switch ${a.max ? "TRIPPED" : "clear"}">MAX</span>`;
        el.state.innerHTML = `${posTxt} · ${what}<span class="lz-sw">${sw(z1)}</span>`
          + (s.axes >= 2 ? `<span class="lz-sw">${sw(z2)}</span>` : "");
        el.state.className = "lz-state" + (s.moving ? " moving" : "");
        if (chipEl) {
          chipEl.textContent = s.homed ? `Lens Z1 ${mm4(z1.mm)} mm` : "Lens Z not homed";
          chipEl.className = "chip " + (s.homed ? "ok" : "bad");
          chipEl.title = `${s.port} · lens_z ${s.firmware} · mm from the MIN switch`;
        }
      }
      // The bar: 0 = the MIN switch, the right end = where MAX trips.
      const rng = rangeOf(s, "z1"), t = travelOf(s, "z1");
      const top = t || (rng[1] + CLEARANCE);
      drawScale(top);
      el.band.style.left = (rng[0] / top * 100) + "%";
      el.band.style.width = Math.max(0.5, (rng[1] - rng[0]) / top * 100) + "%";
      el.band.title = `moves allowed from ${rng[0].toFixed(4)} to ${rng[1].toFixed(4)} mm`
        + (z1.travel_from ? ` · MAX: ${z1.travel_from}` : "");
      el.rng.textContent = `allowed ${rng[0].toFixed(4)} – ${rng[1].toFixed(4)} mm`;
      if (s.homed && z1.mm != null) { el.tick.hidden = false; el.tick.style.left = `calc(${Math.min(100, Math.max(0, z1.mm / top * 100))}% - 1px)`; }
      else el.tick.hidden = true;
      const can = !!(s.connected && s.homed);
      for (const [axis, row] of Object.entries(rows)) {
        const v = axis === "z2" ? z2.mm : z1.mm;
        row.pos.textContent = s.homed ? mm4(v) : "home first";
        row.um.textContent = s.homed && v != null ? `${(v * 1000).toFixed(1)} µm` : "";
        for (const b of row.pos.parentElement.querySelectorAll("button")) b.disabled = !can;
      }
      for (const b of [q(".lz-min"), q(".lz-max"), q(".lz-gobtn")]) b.disabled = !can || !!s.moving;
      el.target.disabled = !can;
      el.target.placeholder = can ? "mm" : "home first";
      if (document.activeElement !== el.speed && !el.speed.classList.contains("dirty"))
        el.speed.value = (s.speed_mm_s != null ? s.speed_mm_s : s.default_speed_mm_s || 0.5).toFixed(3);
      q(".lz-home").disabled = !s.connected || !!s.moving;
      q(".lz-travel").disabled = !s.connected || !!s.moving || !s.homed;
      q(".lz-setspeed").disabled = !s.connected;
      q(".lz-stop").disabled = !s.connected;
      q(".lz-release").hidden = !s.connected;
      q(".lz-reconnect").hidden = !!s.connected && !s.released;
      const o = s.last_outcome;
      if (o && o.t > (paint.seen || 0)) {
        paint.seen = o.t;
        if (!o.ok && o.message) say(o.message, true);
        else if (o.kind === "homed") say("homed: 0 is the MIN switch");
        else if (o.kind === "travel" && o.travel_mm) say(`travel measured: MAX trips at ${mm4(o.travel_mm.z1)} mm`);
      }
      kick();
    }

    async function poll() {
      const r = await req("state");
      if (r.ok) paint(r.j);
      else say(errOf(r), true);
      schedule(st && st.moving ? 250 : 1000);
    }
    function schedule(ms) { clearTimeout(timer); timer = setTimeout(poll, ms); }

    async function act(path, body, busyText, okText) {
      say(busyText || "…");
      const r = await req(path, body);
      if (r.ok) { say(okText || ""); paint(r.j); } else say(errOf(r), true);
      schedule(150);
      return r;
    }
    q(".lz-min").onclick = () => goEnd("min");
    q(".lz-max").onclick = () => goEnd("max");
    q(".lz-gobtn").onclick = goTyped;
    el.target.addEventListener("input", () => el.target.classList.add("dirty"));
    el.target.addEventListener("keydown", e => { if (e.key === "Enter") goTyped(); });
    q(".lz-home").onclick = () => {
      if (st && st.homed && !confirm("Home again? The stage runs to its MIN switch, backs off, finds it again slowly and parks at 0.5 mm (up to a minute or two).")) return;
      act("home", {}, "homing… (the slow approach to MIN takes a while)");
    };
    q(".lz-travel").onclick = () => {
      if (!confirm("Measure the travel? The stage crawls all the way to its MAX switch at the move speed and then backs off 0.5 mm. The measurement becomes the range.")) return;
      act("travel", {}, "measuring travel… crawling to MAX");
    };
    q(".lz-stop").onclick = () => { for (const r of Object.values(rows)) r.pending = 0; act("stop", {}, "", "stopped"); };
    q(".lz-setspeed").onclick = () => {
      const v = Number(el.speed.value);
      if (!Number.isFinite(v) || v <= 0) { say("speed: a positive number of mm/s", true); return; }
      el.speed.classList.remove("dirty");
      act("speed", { mm_s: v }, "", "");
    };
    el.speed.addEventListener("input", () => el.speed.classList.add("dirty"));
    q(".lz-release").onclick = () => {
      if (!confirm("Release the Mega's port? Do this before reflashing it. The lens stays where it is and keeps its homing; press reconnect afterwards.")) return;
      act("release", {}, "", "released: the port is free for flashing");
    };
    q(".lz-reconnect").onclick = () => act("reconnect", {}, "reconnecting…", "connected");
    buildRows(1);
    poll();
    return { paint, poll };
  };
})();
