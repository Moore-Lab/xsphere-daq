/* Jog the tip-tilt mirror like a motor controller: per axis, a small arrow
 * moves one step, a big arrow ten, and the box in the middle is the position
 * (Enter goes there). Used by the Tip-tilt tab and the dashboard's tip-tilt
 * card, so both behave the same.
 *
 * The position is the axis's SETPOINT, the level written over serial. The
 * MDT693A's output adds the front knob (2026-11-18: +0.4 / +2.4 / +0.2 V) and
 * the modulation input, and only the output can be read back; it is shown
 * beside each row ("out"). Steps move the setpoint, so the output moves by
 * exactly the step.
 *
 * Everything goes through the HTTP API (xsphere_daq/tiptilt.py), which a
 * script or the AI session can call the same way:
 *   POST <api>/step {axis, volts}   move BY volts      (the arrows)
 *   POST <api>/bias {axis, volts}   move TO volts      (Enter in the box)
 *   GET  <api>/state                per axis: setpoint, read, knob, drive
 *
 * Clicks faster than the mirror answers add up and go as one step, so ten
 * quick clicks never queue ten requests.
 */
(function () {
  "use strict";
  const STEP_KEY = "xsphere.tiptilt.step";
  const AXES = ["x", "y", "z"];
  const STEP_MIN = 0.01, STEP_MAX = 10;

  const css = `
  .ttj { font-size: 12px; }
  .ttj-head { display: flex; align-items: center; gap: 6px; margin: 2px 0 4px; color: #999; flex-wrap: wrap; }
  .ttj-head input { width: 52px; }
  .ttj-row { display: grid; grid-template-columns: 18px auto auto minmax(56px, 76px) auto auto 1fr;
             gap: 3px; align-items: center; margin: 3px 0; }
  .ttj-row b { color: #ddd; text-align: center; }
  .ttj button.ttj-b { padding: 1px 6px; min-width: 26px; line-height: 1.3; font-size: 11px; }
  .ttj button.ttj-big { letter-spacing: -3px; padding-right: 9px; }
  .ttj input.ttj-pos { width: 100%; box-sizing: border-box; text-align: right; }
  .ttj input.ttj-pos.pending { color: #fd6; }
  .ttj input.dirty { border-color: #a80; }
  .ttj-out { color: #888; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; padding-left: 4px; }
  .ttj-msg { min-height: 1.2em; color: #888; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .ttj-msg.err { color: #e88; }`;

  function addStyle() {
    if (document.getElementById("ttj-style")) return;
    const s = document.createElement("style");
    s.id = "ttj-style";
    s.textContent = css;
    document.head.appendChild(s);
  }

  function loadStep() {
    try {
      const v = Number(localStorage.getItem(STEP_KEY));
      if (Number.isFinite(v) && v >= STEP_MIN && v <= STEP_MAX) return v;
    } catch (e) { }
    return 0.5;
  }
  function saveStep(v) { try { localStorage.setItem(STEP_KEY, String(v)); } catch (e) { } }

  const f2 = v => (v == null || !Number.isFinite(Number(v))) ? "—" : Number(v).toFixed(2);
  const sgn = v => (v >= 0 ? "+" : "") + f2(v);

  /** Build the jog rows inside ``root``. ``opts.api`` is the tip-tilt API base
   *  (".../tiptilt/api"); ``opts.onState(state)`` is called with every state a
   *  move returns, so the page can repaint the rest. Returns {paint(state)}. */
  window.makeTtJog = function (root, opts) {
    addStyle();
    const api = opts.api, onState = opts.onState || (() => { });
    root.classList.add("ttj");
    root.innerHTML = `
      <div class="ttj-head">step <input class="ttj-step" type="text" inputmode="decimal"
        aria-label="jog step, volts" title="one small arrow moves the setpoint this much (piezo volts); a big arrow ten times as much"> V
        <span class="ttj-hint">&#9664; &#9654; one step · &#9664;&#9664; &#9654;&#9654; ten</span></div>
      ${AXES.map(a => `
      <div class="ttj-row" data-axis="${a}">
        <b>${a.toUpperCase()}</b>
        <button class="ttj-b ttj-big ghost" data-n="-10" disabled>&#9664;&#9664;</button>
        <button class="ttj-b ghost" data-n="-1" disabled>&#9664;</button>
        <input class="ttj-pos" type="text" inputmode="decimal" disabled
          aria-label="${a.toUpperCase()} setpoint, volts">
        <button class="ttj-b ghost" data-n="1" disabled>&#9654;</button>
        <button class="ttj-b ttj-big ghost" data-n="10" disabled>&#9654;&#9654;</button>
        <span class="ttj-out"></span>
      </div>`).join("")}
      <div class="ttj-msg"></div>`;
    const stepEl = root.querySelector(".ttj-step"), msg = root.querySelector(".ttj-msg");
    let step = loadStep();
    stepEl.value = String(step);
    const rows = {};
    let last = null;

    function say(text, isErr) {
      msg.textContent = text || "";
      msg.title = text || "";
      msg.classList.toggle("err", !!isErr);
    }
    function readStep() {
      const v = Number(stepEl.value.trim());
      if (!Number.isFinite(v) || v < STEP_MIN || v > STEP_MAX) {
        say(`step: ${STEP_MIN}-${STEP_MAX} V`, true);
        return null;
      }
      if (v !== step) { step = v; saveStep(v); }
      stepEl.classList.remove("dirty");
      return v;
    }
    stepEl.addEventListener("input", () => stepEl.classList.add("dirty"));
    stepEl.addEventListener("keydown", ev => { if (ev.key === "Enter") { ev.preventDefault(); if (readStep() != null) say(`step ${step} V`); } });
    stepEl.addEventListener("change", () => readStep());

    async function post(path, body) {
      try {
        const r = await fetch(`${api}/${path}`, {
          method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
        let j = {};
        try { j = await r.json(); } catch (e) { }
        return { ok: r.ok, status: r.status, j: j || {} };
      } catch (e) { return { ok: false, status: 0, j: { detail: "no reply from the panel" } }; }
    }
    const errOf = r => (r.j && r.j.detail) ? String(r.j.detail) : `error ${r.status}`;

    function accept(state) {
      if (state && state.axes) { paint(state); onState(state); }
    }

    for (const a of AXES) {
      const el = root.querySelector(`.ttj-row[data-axis="${a}"]`);
      const R = { el, pos: el.querySelector(".ttj-pos"), out: el.querySelector(".ttj-out"),
                  btns: [...el.querySelectorAll(".ttj-b")], pending: 0, inflight: 0, busy: false };
      rows[a] = R;
      for (const b of R.btns) {
        const n = Number(b.dataset.n);
        b.title = `${n > 0 ? "+" : "−"}${Math.abs(n) === 1 ? "one step" : "ten steps"}`;
        b.onclick = () => {
          const s = readStep();
          if (s == null) return;
          // Refuse the whole click if it would end outside the range: big moves
          // go in pieces, and pieces that run until the server refuses one
          // would leave the mirror at the edge instead of where it was.
          const ax = last && last.axes && last.axes[a], rng = last && last.range_v;
          if (ax && ax.setpoint != null && rng) {
            const to = ax.setpoint + R.inflight + R.pending + n * s;
            if (to < -1e-9 || to > rng + 1e-9) {
              say(`${a.toUpperCase()}: ${f2(to)} V would be outside 0-${rng} V — nothing sent`, true);
              return;
            }
          }
          R.pending = Math.round((R.pending + n * s) * 1000) / 1000;
          showPending(a);
          flush(a);
        };
      }
      R.pos.addEventListener("input", () => R.pos.classList.add("dirty"));
      R.pos.addEventListener("keydown", async ev => {
        if (ev.key === "Escape") { R.pos.classList.remove("dirty"); R.pos.blur(); if (last) paint(last); return; }
        if (ev.key !== "Enter") return;
        ev.preventDefault();
        const v = Number(R.pos.value.trim());
        if (!Number.isFinite(v)) { say(`${a.toUpperCase()}: not a number`, true); return; }
        R.busy = true;
        say(`${a.toUpperCase()} → ${f2(v)} V…`);
        const r = await post("bias", { axis: a, volts: v });
        R.busy = false;
        R.pos.classList.remove("dirty");
        if (!r.ok) { say(errOf(r), true); if (last) paint(last); return; }
        say(`${a.toUpperCase()} set to ${f2(v)} V`);
        accept(r.j);
        flush(a);
      });
    }

    function showPending(a) {
      const R = rows[a], sp = last && last.axes && last.axes[a] ? last.axes[a].setpoint : null;
      if (sp == null) return;
      R.pos.value = f2(sp + R.inflight + R.pending);
      R.pos.classList.toggle("pending", R.pending !== 0 || R.busy);
    }

    async function flush(a) {
      const R = rows[a];
      if (R.busy || !R.pending) return;
      const max = (last && last.limits && last.limits.max_step_v) || 20;
      const d = Math.max(-max, Math.min(max, R.pending));
      R.pending = Math.round((R.pending - d) * 1000) / 1000;
      R.busy = true;
      R.inflight = d;
      showPending(a);
      const r = await post("step", { axis: a, volts: d });
      R.busy = false;
      R.inflight = 0;
      if (!r.ok) {
        R.pending = 0;                 // a refused step must not be retried behind the user's back
        say(errOf(r), true);
        if (last) paint(last);
        return;
      }
      const ax = r.j.axes && r.j.axes[a];
      say(`${a.toUpperCase()} ${sgn(d)} V → ${f2(ax && ax.setpoint)} V`);
      accept(r.j);
      if (R.pending) flush(a);
    }

    function paint(s) {
      last = s;
      const up = !!(s && s.mdt && s.mdt.connected);
      for (const a of AXES) {
        const R = rows[a], ax = (s && s.axes && s.axes[a]) || {};
        const known = ax.setpoint != null;
        const old = up && !("setpoint" in ax);     // a panel started before the jog existed
        for (const b of R.btns) {
          b.disabled = !up || !known;
          b.title = !up ? "the MDT693A is not connected"
            : old ? "restart the panel to use the arrows (this panel predates them)"
            : !known ? `${a.toUpperCase()}'s setpoint is not known yet: type a level in the box and press Enter once`
            : `${Number(b.dataset.n) > 0 ? "+" : "−"}${Math.abs(Number(b.dataset.n)) === 1 ? "one step" : "ten steps"}`;
        }
        R.pos.disabled = !up;
        const editing = R.pos.classList.contains("dirty") || document.activeElement === R.pos;
        if (!editing) {
          if (R.pending || R.busy) showPending(a);
          else {
            R.pos.value = known ? f2(ax.setpoint) : "";
            R.pos.classList.remove("pending");
          }
        }
        R.pos.placeholder = known ? "" : old ? "restart" : "level?";
        R.pos.title = known
          ? `${a.toUpperCase()}'s setpoint (written over serial). Type a level and press Enter to go there (ramped).`
          : `${a.toUpperCase()}'s setpoint is not known (the read-back adds the knob). Type a level and press Enter once.`;
        const d = ax.drive || {};
        let t = `out ${ax.read == null ? "—" : Number(ax.read).toFixed(1)}`;
        if (d.mode === "sine") t += " · sine";
        else if (d.mode === "dc") t += ` · ${sgn(d.offset)}`;
        R.out.textContent = t;
        R.out.title = `output as the MDT693A reads it back: setpoint`
          + (ax.knob != null ? ` + knob ${sgn(ax.knob)} V` : " + knob")
          + (d.mode && d.mode !== "off" ? " + modulation" : "")
          + (ax.setpoint_from && ax.setpoint_from.startsWith("log") ? ` (setpoint recovered from the ${ax.setpoint_from})` : "");
      }
    }

    return { paint };
  };
})();
