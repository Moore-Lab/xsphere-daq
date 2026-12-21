/* The IR waveplate's controls (PRM1-Z8 on KDC101 27006288, a half-wave plate before a PBS), shared by the
 * Laser power tab and the dashboard's Laser power card, so both behave the same.
 *
 * Like a motor controller: a small arrow turns one step, a big arrow ten, the box in the middle is the angle
 * (Enter goes there, once the stage is homed). The IR box sets the IR as a percentage of the most the waveplate
 * passes (Enter; needs the angle of most IR, set on the Laser power tab). Home and stop sit on the right.
 *
 * Everything goes through the HTTP API, which a script or the AI session can call the same way:
 *   POST <lp>/waveplate/api/step {deg}      turn BY deg           (the arrows)
 *   POST <lp>/waveplate/api/move {deg}      turn TO deg           (Enter in the angle box)
 *   POST <lp>/waveplate/api/home {confirm: true}                  (up to a full turn)
 *   POST <lp>/waveplate/api/stop
 *   POST <lp>/api/ir {percent}              the IR as % of its most
 *   GET  <lp>/api/state
 * The cube refuses a move while the stage is still turning, so clicks made meanwhile add up and go as one
 * step when it stops.
 */
(function () {
  "use strict";
  const STEP_KEY = "xsphere.waveplate.step";
  const STEP_MIN = 0.01, STEP_MAX = 90;

  const css = `
  .wpc { font-size: 12px; }
  .wpc-head { display: flex; align-items: baseline; gap: 6px; flex-wrap: wrap; margin: 2px 0 4px; }
  .wpc-ang { font-size: 18px; font-variant-numeric: tabular-nums; color: #eee; }
  .wpc-ir { color: #fc8; font-variant-numeric: tabular-nums; }
  .wpc-flags { color: #999; flex: 1; min-width: 6em; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .wpc-flags.warn { color: #e9a250; }
  .wpc-row { display: flex; align-items: center; gap: 3px; flex-wrap: wrap; margin: 3px 0; color: #999; }
  .wpc input { width: 58px; box-sizing: border-box; text-align: right; }
  .wpc input.wpc-step { width: 46px; }
  .wpc input.pending { color: #fd6; }
  .wpc input.dirty { border-color: #a80; }
  .wpc button.wpc-b { padding: 1px 6px; min-width: 26px; line-height: 1.3; font-size: 11px; }
  .wpc button.wpc-big { letter-spacing: -3px; padding-right: 9px; }
  .wpc-sp { width: 8px; }
  .wpc-msg { min-height: 1.2em; color: #888; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .wpc-msg.err { color: #e88; }`;

  function addStyle() {
    if (document.getElementById("wpc-style")) return;
    const s = document.createElement("style");
    s.id = "wpc-style";
    s.textContent = css;
    document.head.appendChild(s);
  }
  function loadStep() {
    try {
      const v = Number(localStorage.getItem(STEP_KEY));
      if (Number.isFinite(v) && v >= STEP_MIN && v <= STEP_MAX) return v;
    } catch (e) { }
    return 1;
  }
  function saveStep(v) { try { localStorage.setItem(STEP_KEY, String(v)); } catch (e) { } }
  const f2 = v => (v == null || !Number.isFinite(Number(v))) ? "—" : Number(v).toFixed(2);

  /** Build the waveplate controls inside ``root``. ``opts.api`` is the Laser power API base
   *  (".../laserpower/api"); ``opts.onState(state)`` gets every state a command returns. Returns
   *  {paint(state), refresh()}. */
  window.makeWaveplate = function (root, opts) {
    addStyle();
    const api = opts.api, wpApi = api.replace(/\/api$/, "/waveplate/api");
    const onState = opts.onState || (() => { });
    root.classList.add("wpc");
    root.innerHTML = `
      <div class="wpc-head">${opts.title === "" ? "" : `<b>${opts.title || "IR waveplate"}</b>`}<span class="wpc-ang">—</span><span>°</span>
        <span class="wpc-ir"></span><span class="wpc-flags"></span>
        <button class="wpc-home ghost tiny" title="find the home switch: up to a full turn">home</button>
        <button class="wpc-stop tiny" title="stop the waveplate">stop</button></div>
      <div class="wpc-row">
        <button class="wpc-b wpc-big ghost" data-n="-10" disabled>&#9664;&#9664;</button>
        <button class="wpc-b ghost" data-n="-1" disabled>&#9664;</button>
        <input class="wpc-pos" type="text" inputmode="decimal" aria-label="waveplate angle, degrees" disabled>
        <button class="wpc-b ghost" data-n="1" disabled>&#9654;</button>
        <button class="wpc-b wpc-big ghost" data-n="10" disabled>&#9654;&#9654;</button></div>
      <div class="wpc-row">step <input class="wpc-step" type="text" inputmode="decimal"
          aria-label="waveplate step, degrees" title="one small arrow turns this many degrees; a big arrow ten times as much">°
        <span class="wpc-sp"></span>IR <input class="wpc-irin" type="text" inputmode="decimal"
          aria-label="IR, percent of the most the waveplate passes" disabled>% of its most</div>
      <div class="wpc-msg"></div>`;
    const q = s => root.querySelector(s);
    const el = { ang: q(".wpc-ang"), ir: q(".wpc-ir"), flags: q(".wpc-flags"), home: q(".wpc-home"),
                 stop: q(".wpc-stop"), step: q(".wpc-step"), pos: q(".wpc-pos"), irin: q(".wpc-irin"),
                 msg: q(".wpc-msg"), btns: [...root.querySelectorAll(".wpc-b")] };
    let step = loadStep();
    el.step.value = String(step);
    let last = null, pending = 0, busy = false, waitTimer = null;

    function say(text, isErr) {
      el.msg.textContent = text || "";
      el.msg.title = text || "";
      el.msg.classList.toggle("err", !!isErr);
    }
    function readStep() {
      const v = Number(el.step.value.trim());
      if (!Number.isFinite(v) || v < STEP_MIN || v > STEP_MAX) { say(`step: ${STEP_MIN}-${STEP_MAX}°`, true); return null; }
      if (v !== step) { step = v; saveStep(v); }
      el.step.classList.remove("dirty");
      return v;
    }
    el.step.addEventListener("input", () => el.step.classList.add("dirty"));
    el.step.addEventListener("change", () => readStep());
    el.step.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); if (readStep() != null) say(`step ${step}°`); } });

    async function req(url, body) {
      try {
        const r = await fetch(url, body === undefined ? {} : {
          method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
        let j = {};
        try { j = await r.json(); } catch (e) { }
        return { ok: r.ok, status: r.status, j: j || {} };
      } catch (e) { return { ok: false, status: 0, j: { detail: "no reply from the panel" } }; }
    }
    const errOf = r => (r.j && r.j.detail) ? String(r.j.detail) : `error ${r.status}`;
    // Waveplate routes answer with the cube's state; the Laser power routes with the whole state.
    async function refresh() {
      const r = await req(`${api}/state`);
      if (r.ok && r.j.waveplate) { paint(r.j); onState(r.j); }
      return r;
    }

    function wp() { return (last && last.waveplate) || {}; }

    for (const b of el.btns) {
      const n = Number(b.dataset.n);
      b.onclick = () => {
        const s = readStep();
        if (s == null) return;
        const w = wp(), [lo, hi] = w.travel || [0, 360];
        if (w.homed && w.position != null) {
          const to = w.position + pending + n * s;
          if (to < lo - 1e-9 || to > hi + 1e-9) { say(`${f2(to)}° would be outside ${lo}-${hi}° — nothing sent`, true); return; }
        }
        pending = Math.round((pending + n * s) * 1000) / 1000;
        showPos();
        flush();
      };
    }
    function showPos() {
      const w = wp();
      if (w.position == null) return;
      el.pos.value = f2(w.position + pending);
      el.pos.classList.toggle("pending", pending !== 0 || busy);
    }
    async function flush() {
      if (busy || !pending) return;
      const w = wp();
      if (w.moving) {                       // the cube refuses a move while it turns: wait for it
        clearTimeout(waitTimer);
        waitTimer = setTimeout(async () => { await refresh(); flush(); }, 250);
        return;
      }
      const d = Math.max(-360, Math.min(360, pending));
      pending = Math.round((pending - d) * 1000) / 1000;
      busy = true;
      showPos();
      const r = await req(`${wpApi}/step`, { deg: d });
      busy = false;
      if (!r.ok) { pending = 0; say(errOf(r), true); await refresh(); return; }
      say(`turned ${d > 0 ? "+" : ""}${f2(d)}°`);
      await refresh();
      if (pending) flush();
      else follow();
    }
    // Poll quickly while the stage turns, so the angle updates without waiting for the page's own poll.
    function follow() {
      clearTimeout(waitTimer);
      waitTimer = setTimeout(async () => { const r = await refresh(); if (r.ok && wp().moving) follow(); }, 250);
    }

    el.pos.addEventListener("input", () => el.pos.classList.add("dirty"));
    el.pos.addEventListener("keydown", async e => {
      if (e.key === "Escape") { el.pos.classList.remove("dirty"); el.pos.blur(); if (last) paint(last); return; }
      if (e.key !== "Enter") return;
      e.preventDefault();
      const v = Number(el.pos.value.trim());
      if (!Number.isFinite(v)) { say("angle: not a number", true); return; }
      el.pos.classList.remove("dirty");
      say(`→ ${f2(v)}°…`);
      const r = await req(`${wpApi}/move`, { deg: v });
      if (!r.ok) { say(errOf(r), true); await refresh(); return; }
      say(`turning to ${f2(v)}°`);
      await refresh();
      follow();
    });
    el.irin.addEventListener("input", () => el.irin.classList.add("dirty"));
    el.irin.addEventListener("keydown", async e => {
      if (e.key === "Escape") { el.irin.classList.remove("dirty"); el.irin.blur(); if (last) paint(last); return; }
      if (e.key !== "Enter") return;
      e.preventDefault();
      const v = Number(el.irin.value.trim());
      if (!Number.isFinite(v)) { say("IR: not a number", true); return; }
      el.irin.classList.remove("dirty");
      const r = await req(`${api}/ir`, { percent: v });
      if (!r.ok) { say(errOf(r), true); await refresh(); return; }
      say(`IR → ${v}% of its most`);
      paint(r.j); onState(r.j);
      follow();
    });
    el.home.onclick = async () => {
      if (!confirm("Home the IR waveplate?\n\nIt turns until it finds its home switch: up to a full turn, about " +
                   "36 s. The IR at the trap swings through full power four times on the way. Block the IR or " +
                   "check there is no sphere first.")) return;
      const r = await req(`${wpApi}/home`, { confirm: true });
      if (!r.ok) { say(errOf(r), true); return; }
      say("homing…");
      await refresh();
      follow();
    };
    el.stop.onclick = async () => {
      pending = 0;
      const r = await req(`${wpApi}/stop`, {});
      say(r.ok ? "stopped" : errOf(r), !r.ok);
      await refresh();
    };

    function paint(s) {
      last = s;
      const w = wp(), cal = s.calibration || {};
      const up = !!w.connected, still = up && !w.moving;
      const editing = x => x.classList.contains("dirty") || document.activeElement === x;
      el.ang.textContent = w.position == null ? "—" : Number(w.position).toFixed(2);
      el.ir.textContent = w.ir_fraction == null ? "" : `IR ${(w.ir_fraction * 100).toFixed(1)}%`;
      el.ir.title = "IR through the PBS as a fraction of the most, from the calibration (angle of most IR "
        + `${cal.max_deg ?? "?"}°, darkest ${((cal.min_fraction || 0) * 100).toFixed(1)}%)`;
      const flags = [];
      if (!w.available) flags.push(w.error || "no waveplate in this panel");
      else if (!up) flags.push(w.released ? "released (for Kinesis)" : `not connected${w.error ? ": " + w.error : ""}`);
      else {
        if (w.homing) flags.push("homing…"); else if (w.moving) flags.push("turning…");
        if (!w.homed && !w.homing) flags.push("not homed");
        if (w.enabled === false) flags.push("channel disabled");
        if ((w.mismatch || []).length) flags.push("settings differ from PRM1-Z8");
      }
      el.flags.textContent = flags.join(" · ");
      el.flags.title = w.error || flags.join(" · ");
      el.flags.classList.toggle("warn", up && (!w.homed || w.enabled === false));
      for (const b of el.btns) {
        b.disabled = !up || w.enabled === false;
        b.title = !up ? "the waveplate is not connected" : w.enabled === false ? "the motor channel is disabled"
          : `${Number(b.dataset.n) > 0 ? "+" : "−"}${Math.abs(Number(b.dataset.n)) === 1 ? "one step" : "ten steps"}`
            + (w.homed ? "" : " (not homed: relative to where it was at power-up)");
      }
      el.pos.disabled = !up || !w.homed;
      el.pos.title = w.homed ? "the waveplate angle; type one and press Enter to turn there"
        : "home the waveplate to set angles (until then it counts from power-up)";
      if (!editing(el.pos)) {
        if (pending || busy) showPos();
        else { el.pos.value = w.position == null ? "" : f2(w.position); el.pos.classList.remove("pending"); }
      }
      const canIr = up && w.homed && cal.max_deg != null;
      el.irin.disabled = !canIr;
      el.irin.title = canIr ? "IR as % of the most the waveplate passes; Enter to turn there"
        : cal.max_deg == null ? "set the angle of most IR on the Laser power tab first" : "home the waveplate first";
      if (!editing(el.irin)) el.irin.value = w.ir_fraction == null ? "" : (w.ir_fraction * 100).toFixed(1);
      el.home.disabled = !still || w.enabled === false;
      el.stop.disabled = !up;
    }

    return { paint, refresh };
  };
})();
