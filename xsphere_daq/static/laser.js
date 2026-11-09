/* Laser power pane.
 *
 * Talks amps; xsphere_daq.laser_link owns the conversion to MOD IN volts and
 * the slew limiting, so nothing here ever computes a voltage it then commands.
 * URLs are relative, so the page works mounted under /laser or anywhere else.
 */
'use strict';

const $ = (id) => document.getElementById(id);
let S = {};                      // last state
let busy = false;

// The same operator key access.js and runs.js use, from the same place. The
// browser the operator is sitting at has it; a tool call does not, which is
// exactly how the server tells "operator" from "AI".
const KEY_STORE = 'xsphere.operator.key';
function opKey() {
  try { return localStorage.getItem(KEY_STORE) || ''; } catch (e) { return ''; }
}
function askKey(why) {
  const k = prompt((why ? why + '\n\n' : '')
    + 'Enter the operator key: open %USERPROFILE%\\.xsphere\\operator.key on the '
    + "DAQ PC (the panel's console names the file and shows its fingerprint).");
  if (!k) return false;
  try { localStorage.setItem(KEY_STORE, k.trim()); } catch (e) { }
  return true;
}

async function api(path, body) {
  const headers = {};
  const key = opKey();
  if (key) headers['X-Operator-Key'] = key;
  const opts = body === undefined
    ? { method: 'GET', headers }
    : { method: 'POST',
        headers: { ...headers, 'Content-Type': 'application/json' },
        body: JSON.stringify(body) };
  const resp = await fetch('api/' + path, opts);
  let data = null;
  try { data = await resp.json(); } catch (e) { /* non-JSON error page */ }
  if (!resp.ok) {
    const detail = (data && (data.detail || data.error)) || `HTTP ${resp.status}`;
    throw new Error(detail);
  }
  return data;
}

// A refusal has to stay on screen long enough to read. Without this the 500 ms
// poll overwrites "outside the guard rails" with "holding 1.000 A" before the
// eye gets there, and the laser looks like it silently ignored you.
let holdUntil = 0;
function say(text, kind, hold) {
  if (!hold && Date.now() < holdUntil) return;
  const el = $('status');
  el.textContent = text;
  el.className = 'status' + (kind ? ' ' + kind : '');
  el.title = text;
  if (hold) holdUntil = Date.now() + 6000;
}

function fmtA(a) { return (a === null || a === undefined) ? '—' : a.toFixed(3); }
function fmtV(v) { return (v === null || v === undefined) ? '—' : v.toFixed(2); }

/* ------------------------------------------------------------- rendering */

function render(s) {
  S = s;
  if (s.available === false) {
    $('main').hidden = true;
    $('unavailable').hidden = false;
    $('unavailable').textContent = s.reason || 'no laser generator configured';
    say('unavailable', 'err');
    return;
  }
  $('unavailable').hidden = true;
  $('main').hidden = false;

  const a = s.current_a, v = s.volts;
  const isOff = a !== null && a !== undefined && a <= 1e-6;
  $('amps').textContent = fmtA(a);
  $('amps').parentElement.classList.toggle('off', isOff);
  $('volts').textContent = `${fmtV(v)} V on MOD IN`
    + (s.ramping && s.target_current_a !== null
        ? `  →  ${fmtA(s.target_current_a)} A` : '');

  const lo = s.min_current_a ?? 0, hi = s.max_current_a ?? 2;
  const frac = (a === null || a === undefined) ? 0
    : Math.max(0, Math.min(1, (a - lo) / Math.max(1e-9, hi - lo)));
  $('fill').style.width = (frac * 100).toFixed(1) + '%';

  const out = $('f-out');
  out.textContent = s.output_on === true ? 'output ON'
    : s.output_on === false ? 'OUTPUT OFF' : 'output ?';
  out.className = 'flag ' + (s.output_on === true ? 'on'
    : s.output_on === false ? 'hot' : 'warn');

  const rmp = $('f-ramp');
  rmp.textContent = s.ramping ? 'ramping' : 'settled';
  rmp.className = 'flag' + (s.ramping ? ' warn' : '');

  const arm = $('f-arm');
  arm.textContent = s.armed ? `armed ${Math.round(s.armed_for_s)}s` : 'not armed';
  arm.className = 'flag' + (s.armed ? ' warn' : '');

  const armBtn = $('btn-arm');
  armBtn.textContent = s.enabled ? 'Lock control' : 'Enable control';
  armBtn.classList.toggle('on', !!s.enabled);
  $('armnote').textContent = s.enabled
    ? `ENABLED${s.enabled_by ? ' by ' + s.enabled_by : ''} — levels up to `
      + `${(s.limit_max_a ?? 2).toFixed(2)} A can be commanded`
    : 'locked — levels cannot be commanded. Laser OFF never needs this.';

  if (!document.activeElement || document.activeElement.id !== 'lim-min-a') {
    $('lim-min-a').value = (s.limit_min_a ?? 0).toFixed(2);
  }
  if (!document.activeElement || document.activeElement.id !== 'lim-max-a') {
    $('lim-max-a').value = (s.limit_max_a ?? 2).toFixed(2);
  }
  $('limnote').textContent =
    `${(s.limit_min_v ?? -10).toFixed(2)} .. ${(s.limit_max_v ?? 10).toFixed(2)} V `
    + `on MOD IN, with the dial at ${(s.front_panel_a ?? 1).toFixed(3)} A. `
    + `Reachable at all: ${(s.reachable_min_a ?? 0).toFixed(2)}`
    + `..${(s.reachable_max_a ?? 2).toFixed(2)} A.`;

  $('slew-a').textContent = (s.slew_a_per_s ?? 0).toFixed(1);
  $('hz-fp').textContent = (s.front_panel_a ?? 1).toFixed(3);
  $('hz-a').textContent = (s.front_panel_a ?? 1).toFixed(3);
  $('slewnote').textContent = s.achievable_slew_v_per_s
    ? `writes land about every ${s.step_period_ms} ms and no single step exceeds `
      + `${s.max_step_v} V (${s.max_step_ma.toFixed(0)} mA), so this generator `
      + `sustains about ${s.achievable_slew_v_per_s} V/s.`
    : '';

  if (!document.activeElement || document.activeElement.id !== 'amps-in') {
    $('amps-in').max = hi;
    $('amps-in').min = lo;
  }

  const notes = $('notes');
  notes.innerHTML = '';
  (s.notes || []).forEach((n) => {
    const el = document.createElement('div');
    el.className = 'note';          // something to act on
    el.textContent = n;
    notes.appendChild(el);
  });
  (s.info || []).forEach((n) => {
    const el = document.createElement('div');
    el.className = 'note info';     // something to know
    el.textContent = n;
    notes.appendChild(el);
  });

  if (!busy) {
    if (s.ramping) say(`ramping to ${fmtA(s.target_current_a)} A`, 'busy');
    else if (isOff) say('laser off (−10 V held)');
    else say(`holding ${fmtA(a)} A`);
  }
}

function buildQuick() {
  const host = $('quick');
  host.innerHTML = '';
  [0.0, 0.5, 1.0, 1.25, 1.5, 1.75, 2.0].forEach((a) => {
    const b = document.createElement('button');
    b.textContent = a.toFixed(2) + ' A';
    b.addEventListener('click', () => setCurrent(a));
    host.appendChild(b);
  });
}

/* -------------------------------------------------------------- actions */

async function act(fn, what) {
  busy = true;
  say(what + '…', 'busy');
  try {
    render(await fn());
    busy = false;
  } catch (err) {
    busy = false;
    // 401/403 on an operator-only route means this browser has no key yet
    // (or a stale one). Ask for it once and retry, the way access.js does.
    if (/operator key/i.test(err.message) && askKey(err.message)) {
      try { render(await fn()); say(what + ': done', null, true); return; }
      catch (e2) { say(`${what}: ${e2.message}`, 'err', true); refresh(); return; }
      finally { busy = false; }
    }
    say(`${what}: ${err.message}`, 'err', true);
    refresh();
  }
}

function setCurrent(a) {
  act(() => api('current', { amps: a, reason: 'laser page' }),
      `set ${a.toFixed(2)} A`);
}

async function refresh() {
  try {
    const s = await api('state');
    render(s);
  } catch (err) {
    say(err.message, 'err');
  }
}

function preview() {
  const a = parseFloat($('amps-in').value);
  if (!isFinite(a)) { $('preview').textContent = ''; return; }
  const fp = S.front_panel_a ?? 1.0;
  const apv = S.a_per_v ?? 0.1;
  const v = (a - fp) / apv;
  const lo = S.limit_min_a ?? 0, hi = S.limit_max_a ?? 2;
  let note = '';
  if (a < lo - 1e-9 || a > hi + 1e-9) note = ' — outside the guard rails';
  else if (!S.enabled) note = ' — control is locked';
  $('preview').textContent = `→ ${v >= 0 ? '+' : ''}${v.toFixed(2)} V${note}`;
}

function boot() {
  buildQuick();

  $('btn-off').addEventListener('click',
    () => act(() => api('off', {}), 'laser off'));

  $('btn-arm').addEventListener('click', () =>
    act(() => S.enabled ? api('disable', {}) : api('enable', {}),
        S.enabled ? 'lock control' : 'enable control'));

  $('btn-lim').addEventListener('click', () =>
    act(() => api('limits', { min_amps: parseFloat($('lim-min-a').value),
                              max_amps: parseFloat($('lim-max-a').value) }),
        'set guard rails'));

  $('btn-set').addEventListener('click', () => {
    const a = parseFloat($('amps-in').value);
    if (isFinite(a)) setCurrent(a);
  });
  $('amps-in').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { const a = parseFloat($('amps-in').value);
                             if (isFinite(a)) setCurrent(a); }
  });
  $('amps-in').addEventListener('input', preview);

  $('btn-fp').addEventListener('click', () =>
    act(() => api('front-panel', { amps: parseFloat($('fp-in').value) }),
        'set dial'));
  $('btn-slew').addEventListener('click', () =>
    act(() => api('slew', { v_per_s: parseFloat($('slew-in').value) }),
        'set slew'));

  refresh();
  // Poll: a ramp moves for a second or so and the state is small.
  setInterval(() => { if (!document.hidden && !busy) refresh(); }, 500);
}

boot();
