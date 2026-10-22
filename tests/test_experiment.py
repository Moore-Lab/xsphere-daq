"""The experiment surface: saturation physics, run-list limits, the approval
gate, the executor, and the AI's MCP server.

What is pinned down here, and why:

* the xenon vapour-pressure curve against NIST's fixed points, because every
  "is it saturated?" judgement on the Runs tab and in the AI's reasoning rests
  on it;
* that a run list cannot leave experiment.json's limits: not at submit, not by
  a large jump, not through the zone arithmetic of the gradient controller
  (base + dv below xenon's triple point), and not if slow control is in the
  wrong mode;
* that nothing executes until approval (or a hand-over, and only for the AI's
  submissions), and that a panel restart never resumes a run unattended;
* that a shot switches the nebulizer on through the generator's own timer and
  off again when aborted, and that the decay metrics recover a known lifetime;
* that the MCP server speaks the protocol and has no way to approve a run.

Hardware-free: simulated cameras, the simulated cryostat (SimSlowLink), and a
fake generator that records what it is told. Safe to run while the rig is live.
"""
import json
import math
import os
import threading
import time

import numpy as np
import pytest

import xsphere_daq.panel  # noqa: F401  (first: it puts camera_dock on sys.path)
from xsphere_daq import agent_mcp, readiness, runs, saturation, shot, slowlink
from xsphere_daq import bench as benchmod
from xsphere_daq.rig import Rig, load_config
from camera_dock import webapp  # noqa: E402


# ------------------------------------------------------------- saturation --
def test_xenon_curve_hits_nists_fixed_points():
    # Normal boiling point 165.02 K at 1013.25 mbar; triple point 161.38 K at 816 mbar.
    assert saturation.psat_mbar(165.02) == pytest.approx(1013.25, rel=0.01)
    assert saturation.psat_mbar(161.38) == pytest.approx(816.0, rel=0.01)
    assert saturation.tsat_k(1013.25) == pytest.approx(165.02, abs=0.15)


def test_tsat_inverts_psat():
    for t in (162.0, 165.0, 170.0, 180.0):
        assert saturation.tsat_k(saturation.psat_mbar(t)) == pytest.approx(t, abs=1e-9)


def test_assess_reads_the_live_rig_case_as_undersaturated():
    # The cube as read on 2026-10-15: 980 mbar, walls 165.7-170.7 K.
    a = saturation.assess(980.0, {"top": 168.31, "bottom": 165.74, "nozzle": 170.70})
    assert a["ok"] and a["tsat_k"] == pytest.approx(164.40, abs=0.05)
    assert a["min_superheat_k"] > 0.5            # every wall above the dew point
    assert a["warmest"] == "nozzle" and a["coldest"] == "bottom"
    assert "undersaturated everywhere" in a["summary"]


def test_assess_does_not_call_a_wide_spread_near_saturation():
    # Coldest wall at the dew point pins the pressure; the warm wall is far above it.
    p = saturation.psat_mbar(164.0)
    a = saturation.assess(p, {"top": 167.0, "bottom": 164.0, "nozzle": 169.0})
    assert "near saturation" not in a["summary"]
    assert "saturated only at the bottom" in a["summary"]
    near = saturation.assess(p, {"top": 164.2, "bottom": 164.0, "nozzle": 164.3})
    assert near["summary"].startswith("near saturation")


def test_a_warm_or_empty_cube_says_no_liquid_not_undersaturated():
    # The 2026-10-22 rig: 210 mbar at room temperature. The old summary called it
    # "undersaturated everywhere, droplets evaporate", as if a dew point applied.
    a = saturation.assess(210.6, {"top": 301.35, "bottom": 300.34, "nozzle": 301.15})
    assert a["regime"] == "no_liquid" and a["liquid_possible"] is False
    assert a["above_critical"] and a["below_triple"]
    assert a["tsat_k"] is None and a["min_superheat_k"] is None
    assert all(w["superheat_k"] is None for w in a["walls"].values())
    assert "no liquid xenon can exist" in a["summary"] and "warm" in a["summary"]
    assert "undersaturated" not in a["summary"]
    # Cold walls, too little gas: below the triple point it can only freeze.
    b = saturation.assess(500.0, {"top": 170.0, "bottom": 160.0})
    assert not b["liquid_possible"] and "triple-point" in b["summary"]
    assert b["freezing"] == ["bottom"]
    # Plenty of gas but warm walls: above the critical temperature.
    c = saturation.assess(1000.0, {"top": 295.0, "bottom": 292.0})
    assert not c["liquid_possible"] and "critical temperature" in c["summary"]


def test_assess_never_raises_without_data():
    assert saturation.assess(None, {"top": 165.0})["ok"] is False
    a = saturation.assess(1000.0, {"top": None, "bottom": 165.0})
    assert a["walls"]["top"] == {"t_k": None} and a["coldest"] == "bottom"


# ----------------------------------------------------------------- fixtures --
class FakeRigol:
    """Records what the generator is told; a timed output switches itself off."""

    def __init__(self):
        self.ch = {"output": False, "frequency": 113000.0, "amplitude": 10.0,
                   "offset": -5.0, "function": "sine", "off_at": None}
        self.calls = []
        self._timer = None

    def channel(self, n):
        return dict(self.ch)

    def state(self, refresh=False):
        return {"connected": True, "sim": True, "error": ""}

    def set_output(self, n, on, seconds=None, cycles=None):
        self.calls.append(("output", n, on, seconds))
        if self._timer:
            self._timer.cancel()
        self.ch["output"] = bool(on)
        if on and seconds:
            self._timer = threading.Timer(seconds, lambda: self.ch.update(output=False))
            self._timer.daemon = True
            self._timer.start()
        return dict(self.ch)

    def set_params(self, n, payload):
        self.calls.append(("params", n, dict(payload)))
        self.ch.update(payload)
        return dict(self.ch)


@pytest.fixture(scope="module")
def cams():
    s = {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"))}
    webapp.start_all(s)
    yield s
    webapp.stop_all(s)


class ColdCube(slowlink.SimSlowLink):
    """The simulated cryostat, plus an LN2 vessel that is cold (or not)."""

    lnvessel_k = 80.0

    def snapshot(self):
        snap = super().snapshot()
        snap["states"]["t_lnvessel_base"] = {"value": self.lnvessel_k, "unit": "K",
                                             "freshness": "fresh", "age_s": 0.0}
        return snap


# Thresholds the simulated cube meets: 980 mbar, walls 165-170 K, bottom +0.6 K
# from the 164.4 K dew point, 5 K spread, LN2 vessel at 80 K.
READY = {"pressure_mbar": {"min": 900, "max": 1100}, "wall_k": {"min": 160, "max": 175},
         "max_coldest_superheat_k": 2.0, "max_wall_spread_k": 6.0,
         "lnvessel_signal": "t_lnvessel_base", "lnvessel_base_max_k": 100.0,
         "max_age_s": 15}


@pytest.fixture
def rig(cams):
    cfg = load_config()
    cfg["cameras"] = [{"role": "wide", "camera": "sim", "label": "wide (sim)"}]
    cfg["shot_defaults"]["cameras"] = ["wide"]
    cfg["shot_defaults"]["record"] = False      # keep the suite fast and diskless
    cfg["readiness"] = dict(READY)
    r = Rig(cams, FakeRigol(), ColdCube(tau_s=0.5), cfg)
    return r


@pytest.fixture
def runner(rig, tmp_path):
    rn = runs.Runner(rig, runs.RunStore(str(tmp_path)))
    rig.runner = rn
    rn.bench = benchmod.Bench(rig, str(tmp_path))
    rn.start()
    yield rn
    rn.stop()


def wait_for(pred, timeout=30.0):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        if pred():
            return True
        time.sleep(0.1)
    return False


# --------------------------------------------------------------- validation --
def _errs(v):
    return " | ".join(e["msg"] for e in v["errors"])


def test_a_large_jump_is_refused_and_named(rig):
    v = runs.validate({"title": "t", "steps": [
        {"do": "set", "control": "gradient.dv", "value": 0.0}]}, rig)   # -3 -> 0
    assert not v["ok"] and "max_step" in _errs(v)


def test_steps_within_max_step_chain_through_the_trajectory(rig):
    v = runs.validate({"title": "t", "steps": [
        {"do": "set", "control": "gradient.dv", "value": -2.0},
        {"do": "set", "control": "gradient.dv", "value": -1.0},
        {"do": "set", "control": "gradient.dv", "value": 0.0}]}, rig)
    assert v["ok"], _errs(v)
    assert [t["gradient.dv"] for t in v["trajectory"]] == [-2.0, -1.0, 0.0]


def test_limits_unknown_controls_and_steps_are_refused(rig):
    for step, needle in [
        ({"do": "set", "control": "gradient.base", "value": 150}, "outside"),
        ({"do": "set", "control": "valve.cryostat", "value": 1}, "unknown control"),
        ({"do": "launch", "x": 1}, "unknown step"),
        ({"do": "shot", "cameras": ["periscope"]}, "unknown camera role"),
        ({"do": "shot", "nebulize_s": 999}, "nebulize_s"),
        ({"do": "wait", "seconds": -1}, "seconds"),
    ]:
        v = runs.validate({"title": "t", "steps": [step]}, rig)
        assert not v["ok"] and needle in _errs(v), (step, _errs(v))


def test_zone_arithmetic_cannot_freeze_the_cube(rig):
    # base 168 -> 162 in 1 K steps is fine on its own; with dv = -3 the bottom
    # zone would be asked for 159 K, below xenon's triple point.
    steps = [{"do": "set", "control": "gradient.base", "value": b}
             for b in (167.0, 166.0, 165.0, 164.0)]
    v = runs.validate({"title": "t", "steps": steps}, rig)
    assert not v["ok"] and "zone setpoints" in _errs(v)


def test_slow_writes_need_gradient_mode(rig):
    rig.slow.mode = "absolute"
    v = runs.validate({"title": "t", "steps": [
        {"do": "set", "control": "gradient.dv", "value": -2.5}]}, rig)
    assert not v["ok"] and "gradient_mode" in _errs(v)
    # A camera-only run list does not care.
    assert runs.validate({"title": "t", "steps": [{"do": "shot"}]}, rig)["ok"]


def test_set_control_rechecks_limits_itself(rig):
    with pytest.raises(ValueError):
        rig.set_control("gradient.base", 200.0)
    with pytest.raises(ValueError):
        rig.set_control("gradient.dv", 1.0, prev=-3.0)
    assert rig.slow.commands == []                # nothing reached slow control


# ------------------------------------------------------ approval & execution --
PLAN = {"title": "scan", "author": "claude", "steps": [
    {"do": "set", "control": "gradient.dv", "value": -2.0},
    {"do": "settle", "tol_k": 0.3, "hold_s": 0.5, "timeout_s": 30},
    {"do": "shot", "label": "s", "pre_s": 1.0, "nebulize_s": 0.5, "post_s": 1.0},
    {"do": "note", "text": "done"}]}


def test_nothing_moves_until_approved(runner, rig):
    run = runner.submit(PLAN, source="ai")
    assert run["status"] == "pending"
    time.sleep(1.0)
    assert rig.slow.commands == [] and rig.rigol.calls == []
    runner.reject(run["id"], reason="not tonight")
    assert runner.store.get(run["id"])["status"] == "rejected"


def test_an_approved_run_executes_in_order(runner, rig):
    runner.bench.arm(minutes=5, max_burst_s=1, budget_s=5, min_gap_s=0, by="test")
    run = runner.submit(PLAN, source="ai")
    runner.approve(run["id"], by="test")
    assert wait_for(lambda: runner.store.get(run["id"])["status"] == "done", 60), \
        runner.store.get(run["id"])
    rec = runner.store.get(run["id"])
    assert [s["state"] for s in rec["steps"]] == ["done"] * 4
    assert rig.slow.commands == [("xsphere/commands/gradient/vertical", {"delta_k": -2.0})]
    assert rec["steps"][0]["result"]["readback"] == -2.0
    # The nebulizer went on through the generator's timer, for exactly the shot's time.
    assert ("output", 1, True, 0.5) in rig.rigol.calls
    shot_res = rec["steps"][2]["result"]
    assert "wide" in shot_res["cameras"] and shot_res["timeline_s"]["nebulizer_on"] >= 1.0


def test_handover_auto_approves_only_the_ais_runs(runner):
    runner.set_handover(5, by="test")
    ai = runner.submit({"title": "a", "steps": [{"do": "note", "text": "x"}]}, source="ai")
    op = runner.submit({"title": "o", "steps": [{"do": "note", "text": "x"}]}, source="operator")
    assert ai["status"] in ("approved", "running", "done")
    assert op["status"] == "pending"
    runner.set_handover(0)
    later = runner.submit({"title": "b", "steps": [{"do": "note", "text": "x"}]}, source="ai")
    assert later["status"] == "pending"


def test_abort_stops_the_run_and_the_nebulizer(runner, rig):
    runner.bench.arm(minutes=5, max_burst_s=25, budget_s=30, min_gap_s=0, by="test")
    run = runner.submit({"title": "long", "steps": [
        {"do": "shot", "label": "s", "pre_s": 0.5, "nebulize_s": 20, "post_s": 5},
        {"do": "note", "text": "never"}]}, source="ai")
    runner.approve(run["id"])
    assert wait_for(lambda: rig.rigol.ch["output"], 10)
    runner.abort(run["id"], by="test")
    assert wait_for(lambda: runner.store.get(run["id"])["status"] == "aborted", 10)
    assert rig.rigol.ch["output"] is False
    assert rig.rigol.calls[-1][:3] == ("output", 1, False)
    assert runner.store.get(run["id"])["steps"][1]["state"] == "skipped"


def test_a_restart_never_resumes_a_run_unattended(rig, tmp_path):
    store = runs.RunStore(str(tmp_path))
    rn = runs.Runner(rig, store)                  # not started: nothing executes
    a = rn.submit({"title": "a", "steps": [{"do": "note", "text": "x"}]})
    rn.approve(a["id"])
    b = rn.submit({"title": "b", "steps": [{"do": "note", "text": "x"}]})
    store.get(b["id"])["status"] = "running"
    store.save(store.get(b["id"]))
    again = runs.RunStore(str(tmp_path))
    assert again.get(a["id"])["status"] == "pending"
    assert again.get(b["id"])["status"] == "interrupted"


# ------------------------------------------------------------------ metrics --
def test_summarize_recovers_a_known_decay():
    t = np.arange(0, 20, 0.05)
    t_on, t_off, tau = 2.0, 5.0, 2.0
    rng = np.random.default_rng(0)
    x = 1.0 + rng.normal(0, 0.01, t.size)
    x[(t >= t_on) & (t < t_off)] += 10.0
    after = t >= t_off
    x[after] += 10.0 * np.exp(-(t[after] - t_off) / tau)
    m = shot.summarize(t, x, t_on, t_off, t_end=20.0)
    assert m["detected"] and not m["persisting"]
    assert m["t_decay_1e"] == pytest.approx(tau, abs=0.1)
    assert m["t_clear"] is not None and m["t_clear"] > m["t_decay_1e"]


def test_summarize_flags_mist_that_outlives_the_shot():
    t = np.arange(0, 20, 0.05)
    x = np.where(t >= 2.0, 8.0, 1.0) + 0.001 * np.sin(t)
    m = shot.summarize(t, x, 2.0, 5.0, t_end=20.0)
    assert m["persisting"] and m["t_decay_1e"] is None and m["t_clear"] is None


# ---------------------------------------------------------------------- MCP --
def test_mcp_initialize_and_tools():
    init = agent_mcp.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                             "params": {"protocolVersion": "2025-06-18"}})
    assert init["result"]["protocolVersion"] == "2025-06-18"
    assert "tools" in init["result"]["capabilities"]
    tools = agent_mcp.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    names = {t["name"] for t in tools["result"]["tools"]}
    assert {"rig_status", "look", "submit_run_list", "shot_images"} <= names
    assert not any("approve" in n or "handover" in n for n in names)
    assert agent_mcp.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None
    unknown = agent_mcp.handle({"jsonrpc": "2.0", "id": 3, "method": "nope"})
    assert unknown["error"]["code"] == -32601


def test_mcp_reports_an_unreachable_panel_as_a_tool_error(monkeypatch):
    monkeypatch.setattr(agent_mcp, "API", "http://127.0.0.1:9/experiment/api")
    r = agent_mcp.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                          "params": {"name": "rig_status", "arguments": {}}})
    assert r["result"]["isError"] and "cannot reach" in r["result"]["content"][0]["text"]


# -------------------------------------------------------------------- bench --

@pytest.fixture
def bench(rig, tmp_path):
    return benchmod.Bench(rig, str(tmp_path))


QUICK = dict(pre_s=0.6, post_s=0.6, record=False)


def test_the_ai_cannot_nebulize_unless_armed(bench, rig):
    with pytest.raises(benchmod.NotArmed):
        bench.burst(0.3, **QUICK)
    assert rig.rigol.calls == []


def test_arming_limits_hold(bench, rig):
    bench.arm(minutes=5, max_burst_s=0.5, budget_s=0.8, min_gap_s=0, by="test")
    with pytest.raises(benchmod.NotArmed, match="maximum"):
        bench.burst(0.6, **QUICK)
    rec = bench.burst(0.4, **QUICK)
    assert ("output", 1, True, 0.4) in rig.rigol.calls and rec["kind"] == "burst"
    with pytest.raises(benchmod.NotArmed, match="budget"):
        bench.burst(0.5, **QUICK)                   # 0.4 + 0.5 > 0.8
    bench.disarm()
    with pytest.raises(benchmod.NotArmed):
        bench.burst(0.1, **QUICK)


def test_the_gap_between_bursts_is_kept(bench):
    bench.arm(minutes=5, max_burst_s=0.5, budget_s=5, min_gap_s=30, by="test")
    bench.burst(0.2, **QUICK)
    with pytest.raises(benchmod.NotArmed, match="between bursts"):
        bench.burst(0.2, **QUICK)


def test_the_operators_own_burst_needs_no_arming(bench, rig):
    rec = bench.burst(0.3, operator=True, **QUICK)
    assert rec["by"] == "operator" and ("output", 1, True, 0.3) in rig.rigol.calls


def test_a_burst_waits_for_nothing_else(bench, rig):
    bench.arm(minutes=5, max_burst_s=1, budget_s=5, min_gap_s=0, by="test")
    with rig.action_lock:                             # a run list's shot, say
        with pytest.raises(benchmod.Busy):
            bench.burst(0.2, **QUICK)
    assert rig.rigol.calls == []


def test_a_burst_is_filed_with_film_conditions_and_notes(bench, tmp_path):
    rec = bench.burst(0.3, operator=True, note="why", **QUICK)
    d = bench.obs_dir(rec["id"])
    film = shot.load_film(d, "wide")
    assert film["nebulized"] and len(film["frames"]) >= 3
    assert film["t_off"] - film["t_on"] == pytest.approx(0.3, abs=1e-6)
    files = rec["cameras"]["wide"]["files"]
    assert {"sheet", "diff", "timeseries", "film"} <= set(files)
    # Any moments of it can be composed afterwards, as frames or differences.
    strip = shot.compose(d, "wide", [film["t_off"] + k * 0.1 for k in range(5)], diff=True)
    assert strip is not None and strip.ndim == 3
    bench.journal("note", "ai", text="looks like it falls", obs=rec["id"])
    j = bench.entries()
    burst = [e for e in j if e["kind"] == "burst"][0]
    assert burst["obs"] == rec["id"] and burst["text"] == "why"
    assert burst["t"].startswith(rec["started"][:19])          # dated by its start
    assert burst["conditions"]["tsat_k"] is not None and "wide" in burst["metrics"]
    assert j[-1]["kind"] == "note" and j[-1]["obs"] == rec["id"]


def test_watch_fires_nothing(bench, rig):
    rec = bench.watch(2.0)
    assert rec["kind"] == "watch" and rig.rigol.calls == []


def test_mcp_offers_bursts_but_cannot_arm():
    tools = agent_mcp.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    names = {t["name"] for t in tools["result"]["tools"]}
    assert {"nebulize_and_watch", "watch", "filmstrip", "note", "journal"} <= names
    assert not any(w in n for n in names for w in ("arm", "approve", "handover"))


# --------------------------------------------- plausibility and readiness --
def _states(**vals):
    return {k: {"value": v, "unit": "K", "freshness": "fresh", "age_s": 0.0}
            for k, v in vals.items()}


def test_interlock_placeholders_are_flagged_not_believed(rig):
    # The 2026-10-22 rig: every zone at the PV interlock's surrogates.
    st = _states(pid_top_pv=500.0, pid_top_setpoint=3.0, pid_bottom_pv=500.0,
                 pid_bottom_setpoint=3.0, gradient_base=3.0)
    fl = readiness.flags(rig.config, st)
    sur = [f for f in fl if f["id"] == "pid_surrogate"]
    assert sur and sur[0]["severity"] == "block"
    assert "top" in sur[0]["msg"] and "bottom" in sur[0]["msg"]
    assert "gradient_base" in sur[0]["msg"]
    real = _states(pid_top_pv=168.2, pid_top_setpoint=168.0)
    assert not [f for f in readiness.flags(rig.config, real) if f["id"] == "pid_surrogate"]


def _sample(tr, rig, minutes, every_s=60.0, **vals):
    """Feed the tracker one sample every ``every_s`` up to ``minutes``, like the
    5 s history sampler; a value of None means a non-fresh sample."""
    sids = readiness.watched_signals(rig.config)
    t = 0.0
    while t <= minutes * 60.0:
        st = {k: ({"value": v(t) if callable(v) else v, "unit": "K",
                   "freshness": "fresh", "age_s": 0.0} if v is not None else
                  {"value": None, "unit": "K", "freshness": "stale"})
              for k, v in vals.items()}
        tr.update(st, sids, now=t)
        t += every_s
    return st, t - every_s


def test_a_reading_that_never_moves_is_flagged(rig):
    tr = readiness.StuckTracker()
    st, now = _sample(tr, rig, 31, t_top_clamp=200.75,
                      t_cube_top_cal=lambda t: 168.3 + 0.001 * (t // 60 % 3))
    stuck = {f["signals"][0]: f["severity"] for f in readiness.flags(rig.config, st, tr, now=now)
             if f["id"] == "stuck"}
    assert stuck == {"t_top_clamp": "warn"}     # a clamp RTD only warns
    # A cube wall frozen at one value blocks: its noise always moves it.
    tr = readiness.StuckTracker()
    st, now = _sample(tr, rig, 31, t_cube_top_cal=168.3)
    stuck = {f["signals"][0]: f["severity"] for f in readiness.flags(rig.config, st, tr, now=now)
             if f["id"] == "stuck"}
    assert stuck == {"t_cube_top_cal": "block"}


def test_the_stuck_clock_survives_pressure_dropouts(rig):
    # Live, p_xe_cube goes non-fresh for a sample every few minutes; that used
    # to reset the clock, so a frozen gauge was never flagged.
    tr = readiness.StuckTracker()
    st, now = _sample(tr, rig, 35, p_xe_cube=980.0)
    for t in (600.0, 1200.0):                                    # two dropouts
        tr.update({"p_xe_cube": {"value": None, "freshness": "stale"}},
                  readiness.watched_signals(rig.config), now=t)
    fl = readiness.flags(rig.config, {"p_xe_cube": {"value": 980.0, "unit": "mbar",
                                                    "freshness": "fresh"}}, tr, now=now)
    assert [f["severity"] for f in fl if f["id"] == "stuck"] == ["block"]
    # ...but no "stuck" when there is no current reading, and no crash formatting None.
    fl = readiness.flags(rig.config, {}, tr, now=now)
    assert not [f for f in fl if f["id"] == "stuck"]


def test_a_coarse_ln2_sensor_holding_its_value_only_warns(rig):
    tr = readiness.StuckTracker()
    st, now = _sample(tr, rig, 45, t_lnvessel_base=77.35)
    fl = readiness.flags(rig.config, st, tr, now=now)
    assert [f["severity"] for f in fl if f["id"] == "stuck"] == ["warn"]


def test_ready_when_the_sim_cube_meets_the_thresholds(rig):
    rd = rig.readiness()
    assert rd["ready"], rd["summary"]
    assert rd["configured"] and not rd["failing"]


def test_unset_thresholds_mean_not_ready(rig):
    rig.config["readiness"] = {**READY, "max_coldest_superheat_k": None,
                               "pressure_mbar": {"min": None, "max": None}}
    rd = rig.readiness()
    assert not rd["ready"] and set(rd["unset"]) == {"dew_point", "pressure"}
    assert "not set" in rd["summary"]


def test_a_warm_ln2_vessel_is_not_ready(rig):
    rig.slow.lnvessel_k = 250.0
    rd = rig.readiness()
    assert not rd["ready"] and "ln2" in rd["failing"]


def test_the_ai_cannot_burst_into_a_cube_that_is_not_ready(bench, rig):
    bench.arm(minutes=5, max_burst_s=1, budget_s=5, min_gap_s=0, by="test")
    rig.slow.lnvessel_k = 250.0
    with pytest.raises(benchmod.NotReady) as exc:
        bench.burst(0.3, **QUICK)
    assert "ln2" in exc.value.readiness["failing"]
    assert rig.rigol.calls == [] and bench.arming()["used_s"] == 0


def test_the_operator_must_override_a_failed_check_and_it_is_recorded(bench, rig):
    rig.slow.lnvessel_k = 250.0
    with pytest.raises(benchmod.NotReady):
        bench.burst(0.3, operator=True, **QUICK)
    assert rig.rigol.calls == []
    rec = bench.burst(0.3, operator=True, override=True, **QUICK)
    assert rec["readiness"]["override"] is True and "ln2" in rec["readiness"]["failing"]
    burst = [e for e in bench.entries() if e["kind"] == "burst"][-1]
    assert burst["readiness"]["override"] is True


def test_a_run_list_may_not_nebulize_more_than_the_budget(rig):
    steps = [{"do": "shot", "nebulize_s": 10, "pre_s": 1, "post_s": 1}] * 4   # 40 s > 30 s
    v = runs.validate({"title": "t", "steps": steps}, rig)
    assert not v["ok"] and "in total" in _errs(v) and v["nebulize_total_s"] == 40


def test_an_ai_run_list_cannot_nebulize_unarmed(runner, rig):
    run = runner.submit({"title": "a", "steps": [
        {"do": "shot", "label": "s", "pre_s": 0.6, "nebulize_s": 0.3, "post_s": 0.6}]},
        source="ai")
    runner.approve(run["id"])
    assert wait_for(lambda: runner.store.get(run["id"])["status"] == "failed", 20)
    assert "not armed" in runner.store.get(run["id"])["error"]
    assert not [c for c in rig.rigol.calls if c[0] == "output" and c[2]]   # never on


def test_a_run_list_shot_needs_a_ready_rig(runner, rig):
    rig.slow.lnvessel_k = 250.0
    run = runner.submit({"title": "o", "steps": [
        {"do": "shot", "label": "s", "pre_s": 0.6, "nebulize_s": 0.3, "post_s": 0.6}]},
        source="operator")
    runner.approve(run["id"])
    assert wait_for(lambda: runner.store.get(run["id"])["status"] == "failed", 20)
    assert "NOT READY" in runner.store.get(run["id"])["error"]
    assert not [c for c in rig.rigol.calls if c[0] == "output" and c[2]]   # never on


# ------------------------------------------------------ the operator key --
@pytest.fixture
def client(rig, tmp_path):
    from fastapi.testclient import TestClient
    from xsphere_daq import experiment
    app = experiment.create_app(rig, str(tmp_path), operator_key="opkey")
    return TestClient(app)


OP = {"X-Operator-Key": "opkey"}


def test_operator_actions_need_the_key(client):
    E = "/api"
    assert client.post(E + "/arm", json={"minutes": 5}).status_code == 401
    bad = {"X-Operator-Key": "nope"}
    assert client.post(E + "/arm", json={"minutes": 5}, headers=bad).status_code == 401
    assert client.post(E + "/handover", json={"minutes": 5}).status_code == 401
    plan = {"title": "t", "steps": [{"do": "note", "text": "x"}]}
    assert client.post(E + "/runs?source=operator", json=plan).status_code == 401
    rid = client.post(E + "/runs?source=ai", json=plan).json()["id"]
    assert client.post(E + f"/runs/{rid}/approve?by=operator").status_code == 401
    assert client.post(E + f"/runs/{rid}/approve", headers=OP).status_code == 200
    assert client.get(E + "/operator").json()["unlocked"] is False
    assert client.get(E + "/operator", headers=OP).json()["unlocked"] is True


def test_saying_by_operator_does_not_make_you_the_operator(client, rig):
    # The 2026-10-22 audit's bypass: a "by" in the body used to skip arming.
    r = client.post("/api/burst", json={"nebulize_s": 0.3, "by": "operator",
                                        "pre_s": 0.6, "post_s": 0.6, "record": False})
    assert r.status_code == 403 and "not armed" in r.json()["detail"]
    assert rig.rigol.calls == []
    r = client.post("/api/journal", json={"text": "hi", "by": "operator"})
    assert r.json()["by"] == "unverified"
    r = client.post("/api/journal", json={"text": "hi"}, headers=OP)
    assert r.json()["by"] == "operator"


def test_the_operator_burst_reports_readiness_and_can_override(client, rig):
    rig.slow.lnvessel_k = 250.0
    body = {"nebulize_s": 0.3, "pre_s": 0.6, "post_s": 0.6, "record": False}
    r = client.post("/api/burst", json=body, headers=OP)
    assert r.status_code == 409 and "ln2" in r.json()["readiness"]["failing"]
    assert rig.rigol.calls == []
    r = client.post("/api/burst", json={**body, "override": True}, headers=OP)
    assert r.status_code == 200 and r.json()["readiness"]["override"] is True
    # An AI may not override: without the key the flag is ignored.
    client.post("/api/arm", json={"minutes": 5, "max_burst_s": 1, "budget_s": 5,
                                  "min_gap_s": 0}, headers=OP)
    r = client.post("/api/burst", json={**body, "override": True})
    assert r.status_code == 409


def test_rig_status_reads_a_warm_cube_honestly(monkeypatch):
    warm = saturation.assess(210.6, {"top": 301.4, "bottom": 300.3, "nozzle": 301.2})
    state = {
        "saturation": warm,
        "readiness": {"ready": False, "summary": "NOT READY: no liquid",
                      "items": [{"id": "liquid", "ok": False, "msg": warm["summary"]}]},
        "flags": [{"id": "pid_surrogate", "severity": "block", "signals": [],
                   "msg": "PID zone(s) top show PV 500 K / setpoint 3 K"}],
        "slow": {"ok": True, "signals": {"pid_top_error": {"value": 497.0}}},
        "nebulizer": {}, "cameras": [], "bench": {}, "handover": {}, "pending": [],
    }
    monkeypatch.setattr(agent_mcp, "_req", lambda *a, **k: (200, state))
    text = agent_mcp.t_rig_status({})[0]["text"]
    assert text.startswith("NOT READY")
    assert "NO LIQUID POSSIBLE" in text and "MEANINGLESS" in text
    assert "superheat +" not in text and "superheat -" not in text   # no number


# ------------------------------------------ fixes from the 2026-10-22 review --
def test_readiness_is_decided_again_at_the_instant_of_firing(bench, rig):
    # READY when asked, NOT READY by the time the pre-roll ends: nothing fires,
    # nothing is spent, and the refusal is in the journal.
    bench.arm(minutes=5, max_burst_s=1, budget_s=5, min_gap_s=0, by="test")
    t = threading.Timer(0.3, lambda: setattr(rig.slow, "lnvessel_k", 250.0))
    t.start()
    with pytest.raises(benchmod.NotReady):
        bench.burst(0.3, pre_s=1.0, post_s=0.6, record=False)
    t.join()
    assert not [c for c in rig.rigol.calls if c[0] == "output" and c[2]]
    assert bench.arming()["used_s"] == 0 and bench.arming()["bursts"] == 0
    assert bench.entries()[-1]["kind"] == "refused"


def test_a_fired_burst_files_the_readiness_it_fired_on(bench, rig):
    rec = bench.burst(0.3, operator=True, **QUICK)
    assert rec["readiness"]["checked"] == "at firing" and rec["readiness"]["ready"]
    assert rec["readiness_at_fire"]["ready"]


def test_a_stop_during_the_checks_is_not_lost(bench, rig, monkeypatch):
    bench.arm(minutes=5, max_burst_s=1, budget_s=5, min_gap_s=0, by="test")
    real = rig.readiness

    def stop_while_checking(*a, **k):
        bench.stop()                                  # the operator presses stop now
        return real(*a, **k)
    monkeypatch.setattr(rig, "readiness", stop_while_checking)
    rec = bench.burst(0.3, **QUICK)
    assert rec["aborted"] and not [c for c in rig.rigol.calls if c[0] == "output" and c[2]]
    assert bench.arming()["used_s"] == 0


def test_a_burst_that_cannot_start_costs_nothing(bench, rig, cams):
    bench.arm(minutes=5, max_burst_s=1, budget_s=5, min_gap_s=0, by="test")
    rig.roles[:] = [{"role": "wide", "camera": "absent", "label": "nothing"}]
    with pytest.raises(shot.CannotStart):
        bench.burst(0.3, **QUICK)
    assert bench.arming()["used_s"] == 0


def test_a_frozen_slow_control_snapshot_is_not_current(monkeypatch):
    import io
    body = {"now": 10_000.0, "snapshot_age": 0.5, "mqtt_connected": True,
            "snapshot": {"generated_at": 9_000.0,             # 1000 s old
                         "states": {"p_xe_cube": {"value": 980.0, "freshness": "fresh",
                                                  "age_s": 0.5}}}}

    class Reply(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False
    monkeypatch.setattr(slowlink.urllib.request, "urlopen",
                        lambda *a, **k: Reply(json.dumps(body).encode()))
    snap = slowlink.HttpSlowLink("http://pi").snapshot()
    assert snap["ok"] is False and "old" in snap["error"] and snap["age_s"] == 1000.0
    assert snap["states"]["p_xe_cube"]["freshness"] == "stale"


def test_stale_interlock_status_is_not_ok(rig):
    snap = rig.slow_snapshot()
    snap["states"]["interlocks_ok"] = {"value": True, "freshness": "invalid"}
    sat = rig.saturation(snap["states"])
    rd = readiness.evaluate(rig.config, snap, sat, [], {"available": True, "output": False})
    assert not rd["ready"] and "interlocks" in rd["failing"]


def test_validation_reports_null_numbers_instead_of_crashing(rig):
    v = runs.validate({"title": "t", "steps": [
        {"do": "shot", "pre_s": None},                # null = the default
        {"do": "settle", "tol_k": None},
        {"do": "wait", "seconds": None}]}, rig)
    assert [e["step"] for e in v["errors"]] == [2]


def test_a_run_lists_author_is_its_verified_source(runner):
    run = runner.submit({"title": "t", "author": "operator",
                         "steps": [{"do": "note", "text": "x"}]}, source="ai")
    assert run["author"] == "ai" and run["author_claimed"] == "operator"


def test_an_ai_run_list_waits_out_the_armed_gap(runner, rig):
    runner.bench.arm(minutes=5, max_burst_s=1, budget_s=5, min_gap_s=1.5, by="test")
    shot_step = {"do": "shot", "label": "s", "pre_s": 0.6, "nebulize_s": 0.2, "post_s": 0.4}
    run = runner.submit({"title": "two", "steps": [shot_step, dict(shot_step)]}, source="ai")
    runner.approve(run["id"])
    assert wait_for(lambda: runner.store.get(run["id"])["status"] in ("done", "failed"), 30)
    rec = runner.store.get(run["id"])
    assert rec["status"] == "done", rec.get("error")
    assert len([c for c in rig.rigol.calls if c[0] == "output" and c[2]]) == 2


def test_assess_survives_a_nonsense_wall_reading():
    a = saturation.assess(1000.0, {"top": 12.5, "bottom": 165.0})
    assert a["ok"] and a["walls"]["top"]["psat_mbar"] is None


def test_the_key_file_tolerates_a_bom_and_refuses_garbage(tmp_path):
    from xsphere_daq import experiment
    p = tmp_path / "k"
    p.write_bytes("﻿abc123\r\n".encode("utf-8"))
    assert experiment.load_operator_key(str(p)) == "abc123"
    p.write_bytes("abcé".encode("utf-8"))
    with pytest.raises(RuntimeError):
        experiment.load_operator_key(str(p))
    fresh = tmp_path / "new" / "k"
    key = experiment.load_operator_key(str(fresh))
    assert fresh.read_text().strip() == key and len(key) >= 12


def test_a_simulated_panel_never_touches_the_rigs_key(capsys):
    from xsphere_daq.panel import create_panel
    app = create_panel({}, rigol="off", scope="off", slow="sim", runs_dir=None)
    exp = [r for r in app.routes if getattr(r, "path", None) == "/experiment"][0].app
    path = exp.state.operator_key_file
    assert path.endswith(os.path.join("runs-sim", "operator.key"))
    out = capsys.readouterr().out
    assert "fingerprint" in out
    with open(path, encoding="utf-8") as fh:
        assert fh.read().strip() not in out           # the key itself is never printed
