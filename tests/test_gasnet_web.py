"""The gas page (xsphere_daq/gasnet/web.py, live.py): the P&ID with the rig's states on it.

Pins:
- the registers land on the right netlist tags, and every part says where its state came from
  (register, hand-set, assumed);
- a hand-set valve joins volumes, and a gauge's reading fills the volume it sees;
- the checks catch gauges that cannot both be right with the valves as set;
- what-ifs run from the live state and say what changes, including a round trip;
- the API: hand-set states validated, saved and logged; demos on their own clock;
- the panel mounts it at /gasnet, keeps a sim panel's hand-set states beside its runs, and
  neither the controls lock nor Instrument gates it;
- the page only ever posts to its own model API: nothing on it writes to the rig.
"""
import json
import os
import re

import pytest
from fastapi.testclient import TestClient

from xsphere_daq.gasnet import RIGS
from xsphere_daq.gasnet.live import HandStates, LiveModel, summarize
from xsphere_daq.gasnet.netlist import Netlist
from xsphere_daq.gasnet.web import create_app, load_layout

STATIC = os.path.join(os.path.dirname(RIGS), "static")


def regs(**over):
    """A register matrix shaped like rig.registers(): the rig as it read on 12-20 (warm, xenon in
    the main bottle's line at 2.3 bar, everything else pumped by the turbo)."""
    base = {
        "p_primary_bottle": (2298.0, "mbar"), "p_xe_cube": (0.70, "mbar"),
        "vac_ghs": (8.7e-5, "mbar"), "p_chamber_setra4": (2.23, "mbar"),
        "p_backup_bottle": (77.6, "mbar"), "vac_outer": (4.8e-12, "mbar"),
        "env_ghs_baro": (1011.0, "hPa"), "env_ghs_temp": (23.4, "C"),
        "t_cube_bottom_cal": (304.9, "K"), "t_cube_top_cal": (301.8, "K"),
        "t_cube_nozzle_cal": (303.4, "K"),
        "level_primary_xe": (1.07, "V"), "level_ballast": (0.005, "V"),
        "level_cryostat_probe": (0.89, "V"),
        "valve_primary_xe": (False, ""), "valve_primary_xe_desired": (False, ""),
        "valve_ballast": (False, ""), "valve_ballast_desired": (False, ""),
        "valve_cryostat": (False, ""), "valve_cryostat_desired": (False, ""),
        "pneumatic_ballast": (True, ""), "pneumatic_ballast_desired": (True, ""),
        "pneumatic_pump": (True, ""), "pneumatic_pump_desired": (True, ""),
        "pneumatic_bottle": (True, ""), "pneumatic_bottle_desired": (True, ""),
        "pid_bottom_setpoint": (3.0, "K"), "pid_top_setpoint": (3.0, "K"),
        "pid_nozzle_setpoint": (3.0, "K"), "pid_bottom_mode": ("auto", ""),
        "pid_bottom_output": (0.0, "%"), "nge_ch1_power": (0.0, "W"),
        "pv_interlock_tripped": (False, ""),
        "turbo_ghs_frequency": (1200.0, "Hz"), "turbo_ghs_state": ("normal", ""),
        "turbo_ghs_power": (12.9, "W"), "turbo_ghs_setpoint": (1200.0, "Hz"),
        "turbo_ghs_mode": ("on", ""), "turbo_ghs_fault": (False, ""),
        "turbo_outer_frequency": (1200.0, "Hz"), "turbo_outer_state": ("normal", ""),
        "turbo_outer_power": (12.2, "W"), "turbo_outer_fault": (False, ""),
    }
    for k, v in over.items():
        base[k] = (v, base.get(k, (None, ""))[1])
    rows = [{"id": k, "value": v, "unit": u, "freshness": "fresh", "age_s": 0.5, "flags": []}
            for k, (v, u) in base.items()]
    return {"slow": {"kind": "test", "ok": True, "age_s": 0.5}, "groups": {"all": rows}}


def model(hand=None, **over):
    h = HandStates(None)
    for k, v in (hand or {}).items():
        h.set(k, v)
    return LiveModel(lambda: regs(**over), h)


# ------------------------------------------------------------------ the live mapping
def test_registers_land_on_their_tags_and_every_part_says_where_it_came_from():
    sim, info = model().build()
    src, tags = info["source"], info["tags"]
    assert src["AV-1"] == {"source": "register", "text": "open"}
    assert tags["AV-2"]["register"] == "pneumatic_pump" and tags["AV-2"]["commanded"] == "open"
    assert src["SV-1"]["source"] == "register" and tags["SV-1"]["register"] == "valve_primary_xe"
    assert src["VP-2"]["text"] == "on" and tags["VP-2"]["hz"] == 1200.0
    assert src["VP-1"]["source"] == "assumed" and src["VP-1"]["text"] == "on (VP-2 runs normally)"
    # the OVC: its turbo from turbo_outer_*, its backing pump assumed from it, its gauge dead
    assert tags["VP-4"]["on"] is True and tags["VP-4"]["label"] == "OVC turbo"
    assert src["VP-3"]["text"] == "on (VP-4 runs normally)"
    assert tags["PI-5"]["register"] == "vac_outer" and tags["PI-5"]["dead"]
    assert info["zones"]["OVC-1"]["source"] == "assumed" and info["zones"]["OVC-1"]["species"] == "air"
    assert src["XV-1"]["source"] == "assumed" and sim.devices["XV-1"].open is False
    # the 3 K interlock placeholder is not a setpoint: the heater is off
    assert tags["HTR-1"]["active"] is False and sim.heaters["HTR-1"].setpoint is None
    # a dead level sensor cannot say, so its flask is assumed dry
    assert tags["LI-2"]["dead"] and src["JK-2"]["source"] == "assumed"
    # the chamber's thermometers are pinned to the live readings
    assert sim.read("TI-1") == pytest.approx(304.9)
    assert info["room_k"] == pytest.approx(296.55)
    assert sim.read("PI-1") == pytest.approx(2298.0, rel=1e-3)


def test_a_plausible_heater_setpoint_is_used():
    sim, info = model(pid_bottom_setpoint=165.0).build()
    assert info["tags"]["HTR-1"]["active"] and sim.heaters["HTR-1"].setpoint == 165.0


def test_a_hand_set_valve_joins_the_bottle_to_its_gauge():
    sim0, info0 = model().build()
    assert sim0.pressure("XB-1") == 0.0                       # behind a shut XV-1: unknown, empty
    sim, info = model({"XV-1": "open"}).build()
    assert info["source"]["XV-1"]["source"] == "hand"
    assert sim.pressure("XB-1") == pytest.approx(2298.0, rel=1e-3)
    assert info["zones"]["XB-1"]["by"] == "PI-1"
    assert 90 < sim.zone("XB-1").N["gas"] * 1e3 < 100        # ~96 mmol in 1 L at 2.3 bar


def test_hand_set_gas_and_condensate_for_volumes_no_gauge_sees():
    sim, info = model({"gas:XB-2": 500.0, "JK-2": "liquid", "cond:XB-2": 40.0}).build()
    assert info["source"]["JK-2"]["source"] == "hand"
    assert sim.bodies["XB-2"].t_gas() == pytest.approx(77.3)
    assert sim.condensed()["XB-2"] * 1e3 == pytest.approx(40.0, rel=0.02)


def test_two_gauges_in_one_volume_that_disagree_are_flagged():
    _, info = model().build()
    assert info["checks"] == []
    # XV-1, XV-2 and XV-6 open put PI-1 (2.3 bar) in one volume with PI-3 (vacuum, on the pump line).
    _, info = model({"XV-1": "open", "XV-2": "open", "XV-6": "open"}).build()
    kinds = {c["kind"] for c in info["checks"]}
    assert "gauges disagree" in kinds
    assert any("PI-1" in c["tags"] for c in info["checks"])


def test_a_vacuum_gauge_at_its_xenon_ceiling_is_not_a_disagreement():
    # XV-2 and XV-6 open (AV-3 and AV-2 read open) join PI-1 (a Setra) on Cross B to PI-3 (the
    # PTR 90) on the pump line; with xenon in it the PTR 90 sits at ~1.1 mbar: only "at least".
    hand = {"XV-2": "open", "XV-6": "open"}
    sim, info = model(hand, p_primary_bottle=980.0, vac_ghs=1.1).build()
    assert sim.zone("PI-1") is sim.zone("PI-3")
    assert not [c for c in info["checks"] if set(c["tags"]) == {"PI-1", "PI-3"}]
    assert info["tags"]["PI-3"]["ceiling"]
    assert sim.read("PI-1") == pytest.approx(980.0, rel=1e-3)


def test_pi2_reads_the_ballast_since_rev_d():
    # Lucas 12-21: the gauge by AV-2 and the cold cathode gauge moved to a new cross between the
    # ballast pneumatic AV-1 and BD-3. Its register (p_xe_cube) now gives the ballast XB-2.
    sim, info = model(p_xe_cube=300.0).build()
    assert sim.pressure("XB-2") == pytest.approx(300.0, rel=1e-3)
    assert info["zones"][sim.zone("XB-2").label]["by"] == "PI-2"
    assert sim.zone("PI-2") is not sim.zone("PI-3")


def test_below_1_mbar_the_ccg_reads_the_ballast_through_the_open_needle():
    # Lucas 12-21: the Setras bottom out around 1 mbar; the CCG reads below that. With AV-1,
    # PV-2, XV-7 and AV-2 open the CCG on the pump line sees the ballast, needle or not.
    m = model({"XV-7": "open", "PV-2": 1.0}, p_xe_cube=0.65, vac_ghs=1.2e-6)
    sim, info = m.build()
    z = info["zones"][sim.zone("XB-2").label]
    assert (z["by"], z["via"]) == ("PI-3", ["PV-2"])
    assert sim.pressure("XB-2") == pytest.approx(1.2e-6, rel=1e-3)
    assert "PI-2 reads 0.7 mbar, at its floor (~1 mbar)" in z["why"]
    assert info["tags"]["PI-2"]["floor"] and "below ~1 mbar" in info["tags"]["PI-2"]["text"]
    # the needle shut: nothing in range sees the ballast, so PI-2's reading, said for what it is
    sim, info = model({"XV-7": "open"}, p_xe_cube=0.65, vac_ghs=1.2e-6).build()
    z = info["zones"][sim.zone("XB-2").label]
    assert z["by"] == "PI-2" and z["why"].startswith("no gauge in range")


def test_above_1_mbar_each_volume_takes_its_own_setra_with_every_valve_open():
    # Range first (the CCG tops out at ~1 mbar with xenon), then nearness: the ballast's Setra
    # gives the ballast and the bottle's the bottle, though open valves and needles join them.
    hand = {"XV-1": "open", "XV-2": "open", "XV-6": "open", "XV-7": "open", "PV-2": 1.0}
    sim, info = model(hand, p_xe_cube=500.0, p_primary_bottle=520.0, vac_ghs=1.1).build()
    assert info["zones"][sim.zone("XB-2").label]["by"] == "PI-2"
    assert info["zones"][sim.zone("XB-1").label]["by"] == "PI-1"
    assert sim.pressure("XB-2") == pytest.approx(500.0, rel=1e-3)
    assert sim.pressure("XB-1") == pytest.approx(520.0, rel=1e-3)
    # Cross A has only the CCG, at its ceiling: it takes the nearest Setra in range instead
    za = info["zones"][sim.zone("VCR-8").label]
    assert za["by"] == "PI-1" and "PI-3 reads 1.1 mbar, at its ceiling" in za["why"]
    # below 1 mbar the CCG wins over a Setra in the same volume reading its offset
    sim, info = model(hand, p_xe_cube=0.6, p_primary_bottle=2.2, vac_ghs=3e-6).build()
    assert info["zones"][sim.zone("XB-1").label]["by"] == "PI-3"
    assert info["zones"][sim.zone("XB-2").label]["by"] == "PI-3"


def test_a_gauge_above_the_vapour_pressure_of_its_cold_volume_is_flagged():
    _, info = model({"XV-1": "open"}, level_primary_xe=2.6).build()     # JK-1 full: XB-1 at 77 K
    assert any(c["kind"] == "above the vapour pressure" and c["tags"] == ["PI-1"]
               for c in info["checks"])


# ------------------------------------------------------------------ what if
def test_forecast_from_the_live_state_cryopumps_and_comes_back():
    m = model({"XV-1": "open"})
    r = m.forecast([{"ref": "SV-1", "value": "open"}], 1800)
    assert r["series"][-1]["PI-1"] < 0.01
    assert r["series"][-1]["cond:XB-1"] == pytest.approx(96.4, abs=2)
    assert any(c.startswith("PI-1: 2298") for c in r["changes"])
    assert any("JK-1 has LN2" in e["text"] for e in r["events"])
    # open, then shut after 5 min: the flask boils dry within the horizon and it all comes back
    r = m.forecast([{"ref": "SV-1", "value": "open"},
                    {"ref": "SV-1", "value": "closed", "at_min": 5}], 6 * 3600)
    assert any("lowest" in c and "back to 2298" in c for c in r["changes"])
    assert any("JK-1 is dry" in e["text"] for e in r["events"])


def test_forecast_releases_the_chamber_thermometers_when_its_cooling_changes():
    r = model(pid_bottom_setpoint=165.0, pid_top_setpoint=166.0,
              pid_nozzle_setpoint=167.0).forecast([{"ref": "SV-3", "value": "open"}], 3600)
    assert any("follow the model" in a["text"] for a in r["actions"])
    assert r["series"][-1]["TI-1"] == pytest.approx(165.0)


def test_a_running_turbo_guards_the_valves_that_would_damage_it():
    # XV-8 open by hand puts VP-2 behind AV-2; with AV-2 shut and Cross A (no gauge there) set by
    # hand to 500 mbar, opening AV-2 would damage the turbo. The page and gas_state list it; a
    # forecast shows the damage.
    m = model({"XV-8": "open", "gas:VCR-8": 500.0}, pneumatic_pump=False,
              pneumatic_pump_desired=False)
    sim, info = m.build()
    (g,) = sim.turbo_guards()
    assert g["valve"] == "AV-2" and g["pump"] == "VP-2" and g["inlet_mbar"] > 1.0
    r = m.forecast([{"ref": "AV-2", "value": "open", "t_s": 60}], 600)
    (d,) = r["damaged"]
    assert d["pump"] == "VP-2" and d["after"] == "AV-2 opened" and d["t_s"] == 60
    assert any(e["kind"] == "damage" for e in r["events"])


def test_a_turbo_the_model_puts_above_its_limit_is_a_check():
    # The register says VP-2 runs at speed; the valves as set put 500 mbar at its inlet.
    sim, info = model({"XV-8": "open"}, vac_ghs=50.0).build()
    (c,) = [c for c in info["checks"] if c["kind"] == "turbo inlet above its limit"]
    assert c["tags"] == ["VP-2"] and "1200 Hz" in c["text"]


def test_summarize_reports_extremes_once():
    rows = [{"t_s": 0, "PI-1": 100.0, "P:XB-1": 100.0}, {"t_s": 60, "PI-1": 1.0, "P:XB-1": 1.0},
            {"t_s": 120, "PI-1": 100.0, "P:XB-1": 100.0}]
    out = summarize(rows)
    assert len(out) == 1 and "lowest" in out[0] and "1 min" in out[0]


# ------------------------------------------------------------------ the API
@pytest.fixture
def client(tmp_path):
    hand = tmp_path / "hand.json"
    return TestClient(create_app(lambda: regs(), str(hand))), hand


def test_layout_is_the_netlist_drawn(client):
    c, _ = client
    lay = c.get("/api/layout").json()
    net = Netlist.load(os.path.join(RIGS, "R3-xenon", "R3-xenon.psch"))
    assert {x["ref"] for x in lay["components"]} == set(net.components)
    assert len(lay["routes"]) == len(net.pipes) + len(net.signals) + len(net.thermal)
    assert lay["kinds"]["VP-2"] == "pump" and "XV-7" in lay["hand_parts"]
    assert "AV-1" not in lay["hand_parts"] and "VP-2" not in lay["hand_parts"]
    assert lay["extras"] == []        # the OVC turbo is on the netlist since rev C
    assert lay["kinds"]["VP-4"] == "pump" and lay["kinds"]["OVC-1"] == "chamber"
    assert "XV-12" in lay["hand_parts"] and "VP-3" in lay["hand_parts"]


def test_the_json_drawing_and_the_psch_netlist_agree():
    path = os.path.join(RIGS, "R3-xenon", "R3-xenon.json")
    a = Netlist.load(path)
    b = Netlist.load(os.path.join(RIGS, "R3-xenon", "R3-xenon.psch"))
    assert set(a.components) == set(b.components)
    pipes = lambda n: {frozenset((L.a, L.b)) for L in n.pipes}      # noqa: E731
    assert pipes(a) == pipes(b)


def test_live_view_has_every_tag_and_the_extras(client):
    c, _ = client
    g = c.get("/api/live").json()
    assert g["slow"]["ok"]
    assert {"PI-1", "PI-2", "PI-3", "PI-4", "TI-1", "LI-1", "SV-1", "AV-1", "VP-2", "HTR-1"} <= set(g["tags"])
    assert g["tags"]["VP-4"]["on"] is True and g["tags"]["VP-4"]["hz"] == 1200.0
    assert {x["id"] for x in g["extras"]} == {"Setra #3", "Barometer"}
    v = g["view"]
    routes = c.get("/api/layout").json()["routes"]
    assert len(v["routes"]) == len(routes)
    # every solenoid shut: LN2 stands in the manifold up to them, and nothing beyond
    state = {(r["a"], r["b"]): v["routes"][i] for i, r in enumerate(routes)}
    assert state[("DW-1.out", "X-4.b")] == "wet" and state[("X-4.c", "SV-1.a")] == "wet"
    assert state[("SV-1.b", "JK-1.in")] == "dry" and state[("SV-3.b", "CR-1.in")] == "dry"


def test_hand_states_are_checked_saved_and_logged(client):
    c, hand = client
    assert c.post("/api/hand", json={"key": "XV-1", "value": "open"}).status_code == 200
    assert json.loads(hand.read_text())["values"]["XV-1"]["value"] == "open"
    log = [json.loads(x) for x in (hand.parent / "hand.log.jsonl").read_text().splitlines()]
    assert log[-1]["key"] == "XV-1" and log[-1]["value"] == "open"
    assert c.get("/api/live").json()["source"]["XV-1"]["source"] == "hand"
    for bad in ({"key": "PV-2", "value": 2}, {"key": "nonsense", "value": "open"},
                {"key": "BD-1", "value": "open"}, {"key": "gas:XB-2", "value": -5}):
        assert c.post("/api/hand", json=bad).status_code == 400, bad
    assert c.post("/api/hand", json={"key": "XV-1", "value": None}).status_code == 200
    assert "XV-1" not in json.loads(hand.read_text())["values"]


def test_forecast_endpoint(client):
    c, _ = client
    c.post("/api/hand", json={"key": "XV-1", "value": "open"})
    r = c.post("/api/forecast", json={"actions": [{"ref": "SV-1", "value": "open"}],
                                      "horizon_min": 20})
    assert r.status_code == 200 and r.json()["series"][-1]["PI-1"] < 0.01
    assert c.post("/api/forecast", json={"actions": [{"ref": "NOPE-9", "value": 1}]}).status_code == 400


def test_demo_runs_on_its_own_clock_and_the_logic_shows(client):
    c, _ = client
    presets = {p["id"] for p in c.get("/api/presets").json()["presets"]}
    assert {"film", "bottle", "empty", "live"} <= presets
    for p in presets:
        d = c.post("/api/demo", json={"preset": p})
        assert d.status_code == 200, p
        json.dumps(d.json(), allow_nan=False)                         # no inf/nan reaches the page
    sid = c.post("/api/demo", json={"preset": "bottle"}).json()["sid"]
    assert c.post(f"/api/demo/{sid}/act", json={"ref": "SV-1", "value": "toggle"}).status_code == 200
    c.post(f"/api/demo/{sid}/clock", json={"step_s": 600})
    v = c.get(f"/api/demo/{sid}").json()["view"]
    assert v["comps"]["JK-1"]["liquid"] and v["comps"]["XB-1"]["T"] == pytest.approx(77.3)
    assert v["readings"]["PI-1"]["value"] < 0.01
    assert "wet" in v["routes"]
    assert c.post(f"/api/demo/{sid}/act", json={"ref": "XV-99", "value": 1}).status_code == 400
    assert c.get("/api/demo/not-a-session").status_code == 404


def test_the_demo_damages_the_turbo_and_replaces_it(client):
    c, _ = client
    sid = c.post("/api/demo", json={"preset": "film"}).json()["sid"]
    v = c.get(f"/api/demo/{sid}").json()["view"]
    assert [g["valve"] for g in v["guards"]] == ["AV-2"]
    assert v["comps"]["VP-2"]["at_speed"] and not v["comps"]["VP-2"]["damaged"]
    assert c.post(f"/api/demo/{sid}/act", json={"ref": "AV-2", "value": "open"}).status_code == 200
    c.post(f"/api/demo/{sid}/clock", json={"step_s": 10})
    d = c.get(f"/api/demo/{sid}").json()
    vp = d["view"]["comps"]["VP-2"]
    assert vp["damaged"] and not vp["on"] and vp["damage"]["after"] == "AV-2 opened"
    assert any(e["kind"] == "damage" for e in d["view"]["events"])
    r = c.post(f"/api/demo/{sid}/act", json={"ref": "VP-2", "value": "on"})
    assert r.status_code == 400 and "damaged" in r.json()["detail"]
    assert c.post(f"/api/demo/{sid}/act", json={"ref": "VP-2", "value": "replaced"}).status_code == 200
    assert not c.get(f"/api/demo/{sid}").json()["view"]["comps"]["VP-2"]["damaged"]


def test_the_film_demo_holds_liquid_in_the_cube_at_the_coldest_setpoint(client):
    c, _ = client
    v = c.post("/api/demo", json={"preset": "film"}).json()["view"]
    assert v["readings"]["PI-4"]["value"] == pytest.approx(1015, abs=3)     # P_sat(165 K)
    assert v["comps"]["SC-1"]["cond_mmol"] > 5


# ------------------------------------------------------------------ the LN2 dewar scale (12-21)
SCALE = dict(scale_connected=True, scale_stable=True, scale_gross_kg=213.4, scale_gross_lb=470.47,
             scale_tare_kg=117.5, scale_tare_lb=259.04, scale_ln_kg=95.9, scale_ln_lb=211.43,
             scale_live_kg=213.4, scale_live_lb=470.47, scale_samples=60.0)
TARE_TOPIC = "xsphere/commands/scale/ln_dewar/tare"
STATUS_TOPIC = "xsphere/status/scale/ln_dewar"


def test_the_dewar_reads_its_ln2_from_the_scale():
    sim, info = model(**SCALE).build()
    t = info["tags"]["DW-1"]
    assert t["kind"] == "scale" and t["ln_kg"] == 95.9
    assert t["litres"] == pytest.approx(95.9 / 0.807)
    assert sim.dewars["DW-1"] == pytest.approx(118.8, abs=0.1)
    assert info["source"]["DW-1"]["source"] == "register"
    # no tare yet: no LN2 value; the dewar falls back to the params guess, and says why
    sim, info = model(**{**SCALE, "scale_tare_kg": None, "scale_ln_kg": None}).build()
    assert info["tags"]["DW-1"]["text"] == "no tare set: gross 213.4 kg"
    assert sim.dewars["DW-1"] == 100 and info["source"]["DW-1"]["source"] == "params"
    # a stale minute is no current value; what a person set by eye then counts
    sim, info = model({"DW-1": 40}, **{**SCALE, "scale_ln_kg": None}).build()
    assert info["tags"]["DW-1"]["text"].startswith("no current value")
    assert sim.dewars["DW-1"] == 40 and info["source"]["DW-1"]["source"] == "hand"


class FakeScaleLink:
    """The panel's slow link, for the scale only: commands land in the status like the Pi's."""
    def __init__(self, refuse=()):
        self.commands, self.refuse = [], set(refuse)
        self.status = {"connected": True, "unit": "kg", "tare_value": None, "tare_unit": "",
                       "tare_set_utc": "", "last_tare": None}

    def snapshot(self):
        return {"ok": True, "states": {}, "raw": {STATUS_TOPIC: {"payload": dict(self.status)}}}

    def command(self, topic, payload):
        self.commands.append((topic, payload))
        utc = f"2026-12-21T17:{len(self.commands):02d}:00Z"
        if payload["value"] in self.refuse:
            self.status["last_tare"] = {"ok": False, "text": "refused for the test", "utc": utc}
        else:
            self.status.update(tare_value=payload["value"], tare_unit=payload["unit"],
                               tare_set_utc=utc,
                               last_tare={"ok": True, "text": "tare set", "utc": utc})


def test_the_tare_is_a_persons_and_the_scale_confirms_it(tmp_path):
    link = FakeScaleLink(refuse={0.5})
    who = lambda req: ({"id": "p1", "name": "Lucas"}                       # noqa: E731
                       if req.headers.get("x-test-person") else None)
    app = create_app(lambda: regs(**SCALE), str(tmp_path / "hand.json"), slow_link=link,
                     person=who)
    c = TestClient(app)
    me = {"x-test-person": "1"}
    d = c.get("/api/scale").json()
    assert d["ref"] == "DW-1" and d["scale"]["ln_kg"] == 95.9 and not d["can_set"]
    assert "sign in" in d["why_not"]
    # nobody signed in (the AI, a stray browser): refused, and nothing sent
    r = c.post("/api/scale/tare", json={"value": 117.5, "unit": "kg"})
    assert r.status_code == 403 and link.commands == []
    assert c.get("/api/scale", headers=me).json()["can_set"]
    # a person: sent as entered, then confirmed from the scale's own status
    r = c.post("/api/scale/tare", json={"value": "117.5", "unit": "KG"}, headers=me).json()
    assert link.commands == [(TARE_TOPIC, {"value": 117.5, "unit": "kg"})]
    assert r["confirmed"] and "took it" in r["text"] and r["status"]["tare_value"] == 117.5
    r = c.post("/api/scale/tare", json={"value": 265, "unit": "lbs"}, headers=me).json()
    assert link.commands[-1][1] == {"value": 265.0, "unit": "lb"} and r["confirmed"]
    # refused by the scale: said so, the old tare stays
    r = c.post("/api/scale/tare", json={"value": 0.5, "unit": "kg"}, headers=me).json()
    assert not r["confirmed"] and "refused" in r["text"]
    # the slow control's own rules, checked before anything is sent
    n = len(link.commands)
    for bad in ({"value": True, "unit": "kg"}, {"value": -1, "unit": "kg"},
                {"value": "nan", "unit": "kg"}, {"value": "", "unit": "kg"},
                {"value": None, "unit": "kg"}, {"value": 1001, "unit": "kg"},
                {"value": 2300, "unit": "lb"}, {"value": 100, "unit": "g"},
                {"value": 100}):
        assert c.post("/api/scale/tare", json=bad, headers=me).status_code == 400, bad
    assert len(link.commands) == n
    assert c.post("/api/scale/tare", json={"value": 0, "unit": "kg"},
                  headers=me).json()["confirmed"]                     # 0: LN2 = gross
    log = (tmp_path / "scale_tare.log.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(log) == 4 and json.loads(log[0])["by"] == "Lucas"
    # beside a panel (no slow link): the page only reads
    c2 = TestClient(create_app(lambda: regs(**SCALE), None, person=who))
    assert c2.post("/api/scale/tare", json={"value": 1, "unit": "kg"}, headers=me).status_code == 503
    assert not c2.get("/api/scale", headers=me).json()["can_set"]


# ------------------------------------------------------------------ actuators, for a person (12-21)
def _ctl(topic, payload, kind="binary", **extra):
    return {"kind": kind, "control": {"topic": topic, "payload": payload}, **extra}


class FakePi:
    """The panel's slow link with the Pi's control blocks: a command lands in its state."""
    def __init__(self, refuse=()):
        self.commands, self.refuse = [], set(refuse)
        self.states = {
            "pneumatic_pump": {"value": True, **_ctl("xsphere/commands/pneumatic/pump/state",
                                                     {"state": "$value01"})},
            "pneumatic_control_enabled": {"value": True, "kind": "binary"},
            "valve_primary_xe": {"value": False, **_ctl("xsphere/commands/valve/primary_xe/state",
                                                        {"state": "$value01"})},
            "valve_primary_xe_auto_open": {"value": False, **_ctl(
                "xsphere/commands/valve/primary_xe/auto_open", {"enabled": "$value"})},
            "valve_primary_xe_auto_close": {"value": True, **_ctl(
                "xsphere/commands/valve/primary_xe/auto_close", {"enabled": "$value"})},
            "turbo_ghs_mode": {"value": "on", **_ctl("xsphere/commands/turbo/ghs/mode",
                                                     {"mode": "$value"}, kind="enum",
                                                     values=["local", "on", "off"])},
            "turbo_control_enabled": {"value": True, "kind": "binary"},
            "pid_bottom_setpoint_expr": {"value": "", **_ctl(
                "xsphere/commands/pid/bottom/setpoint_expr", {"expr": "$value"}, kind="text")},
            "pid_bottom_mode": {"value": "auto", **_ctl("xsphere/commands/pid/bottom/mode",
                                                        {"mode": "$value"}, kind="enum",
                                                        values=["auto", "manual"])},
            "pid_bottom_output": {"value": 0.0, **_ctl("xsphere/commands/pid/bottom/output",
                                                       {"value_pct": "$value"}, kind="analog")},
            "nge_ch1_output": {"value": True, **_ctl("xsphere/commands/nge/1/output",
                                                     {"state": "$value01"})},
        }
        self.by_topic = {s["control"]["topic"]: (k, s["control"]["payload"])
                         for k, s in self.states.items() if s.get("control")}
        self.by_topic["xsphere/commands/pneumatic_control/enable"] = ("pneumatic_control_enabled", None)

    def snapshot(self):
        return {"ok": True, "states": {k: dict(v, freshness="fresh") for k, v in self.states.items()},
                "raw": {}}

    def command(self, topic, payload):
        self.commands.append((topic, payload))
        sid, tmpl = self.by_topic[topic]
        if sid in self.refuse:
            return
        if tmpl is None:
            v = payload["enabled"]
        else:
            key = next(iter(tmpl))
            v = payload[key]
            if tmpl[key] == "$value01":
                v = bool(v)
        self.states[sid]["value"] = v


def _person_app(tmp_path, link, **regs_over):
    who = lambda req: ({"id": "p1", "name": "Lucas"}                       # noqa: E731
                       if req.headers.get("x-test-person") else None)
    return TestClient(create_app(lambda: regs(**regs_over), str(tmp_path / "hand.json"),
                                 slow_link=link, person=who))


ME = {"x-test-person": "1"}


def test_a_signed_in_person_commands_the_parts_and_the_pi_reads_them_back(tmp_path):
    pi = FakePi()
    c = _person_app(tmp_path, pi)
    assert "controls" in c.get("/api/layout").json()["info"]["AV-2"]
    d = c.get("/api/controls?ref=AV-2").json()
    assert [x["id"] for x in d["controls"]] == ["pneumatic_pump", "pneumatic_control_enabled"]
    assert d["controls"][0]["kind"] == "bool" and not d["can_set"] and "sign in" in d["why_not"]
    # nobody signed in (the AI, a stray browser): refused, nothing sent
    r = c.post("/api/actuate", json={"ref": "AV-2", "id": "pneumatic_pump", "value": False})
    assert r.status_code == 403 and pi.commands == []
    assert c.get("/api/controls?ref=AV-2", headers=ME).json()["can_set"]
    # a person: the Pi's own command, then read back
    r = c.post("/api/actuate", json={"ref": "AV-2", "id": "pneumatic_pump", "value": False},
               headers=ME).json()
    assert r["sent"] and r["confirmed"] and r["what"] == "AV-2 shut"
    assert pi.commands[-1] == ("xsphere/commands/pneumatic/pump/state", {"state": 0})
    for ref, cid, value, sent in (
            ("SV-1", "valve_primary_xe_auto_open", True,
             ("xsphere/commands/valve/primary_xe/auto_open", {"enabled": True})),
            ("VP-2", "turbo_ghs_mode", "off", ("xsphere/commands/turbo/ghs/mode", {"mode": "off"})),
            ("HTR-1", "pid_bottom_setpoint_expr", "rtd3+3",
             ("xsphere/commands/pid/bottom/setpoint_expr", {"expr": "rtd3+3"})),
            ("HTR-1", "pid_bottom_output", 12.5,
             ("xsphere/commands/pid/bottom/output", {"value_pct": 12.5})),
            ("AV-2", "pneumatic_control_enabled", False,
             ("xsphere/commands/pneumatic_control/enable", {"enabled": False}))):
        r = c.post("/api/actuate", json={"ref": ref, "id": cid, "value": value}, headers=ME).json()
        assert r["sent"] and r["confirmed"] and pi.commands[-1] == sent, (ref, cid)
    # a part may command only its own states, and only values of the right kind
    n = len(pi.commands)
    assert c.post("/api/actuate", json={"ref": "AV-2", "id": "valve_cryostat", "value": True},
                  headers=ME).status_code == 403
    for cid, bad in (("pneumatic_pump", "yes"), ("turbo_ghs_mode", "fast")):
        ref = "AV-2" if cid.startswith("pneumatic") else "VP-2"
        assert c.post("/api/actuate", json={"ref": ref, "id": cid, "value": bad},
                      headers=ME).status_code == 422
    assert c.post("/api/actuate", json={"ref": "HTR-1", "id": "pid_bottom_output", "value": 150},
                  headers=ME).status_code == 422
    assert len(pi.commands) == n
    log = (tmp_path / "actuate.log.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(log) == 6 and json.loads(log[0])["by"] == "Lucas"


def test_the_model_holds_a_move_that_would_damage_the_turbo(tmp_path):
    # VP-2 runs behind XV-8 (open by hand), AV-2 is shut, Cross A holds 500 mbar: opening AV-2
    # would put it on the turbo. The page says so and sends only on "Do it anyway".
    pi = FakePi()
    pi.states["pneumatic_pump"]["value"] = False
    c = _person_app(tmp_path, pi, pneumatic_pump=False, pneumatic_pump_desired=False)
    c.post("/api/hand", json={"key": "XV-8", "value": "open"})
    c.post("/api/hand", json={"key": "gas:VCR-8", "value": 500})
    r = c.post("/api/actuate", json={"ref": "AV-2", "id": "pneumatic_pump", "value": True},
               headers=ME).json()
    assert not r["sent"] and r["needs_confirm"] and pi.commands == []
    assert any("VP-2" in w and "damages it" in w for w in r["model"]["warnings"])
    r = c.post("/api/actuate", json={"ref": "AV-2", "id": "pneumatic_pump", "value": True,
                                     "confirm": True}, headers=ME).json()
    assert r["sent"] and pi.commands == [("xsphere/commands/pneumatic/pump/state", {"state": 1})]


def test_stopping_the_ovc_turbo_waits_for_do_it_anyway(tmp_path):
    pi = FakePi()
    pi.states["turbo_outer_mode"] = {"value": "on", **_ctl("xsphere/commands/turbo/outer/mode",
                                                           {"mode": "$value"}, kind="enum",
                                                           values=["local", "on", "off"])}
    pi.by_topic["xsphere/commands/turbo/outer/mode"] = ("turbo_outer_mode", {"mode": "$value"})
    c = _person_app(tmp_path, pi)
    r = c.post("/api/actuate", json={"ref": "VP-4", "id": "turbo_outer_mode", "value": "off"},
               headers=ME).json()
    assert not r["sent"] and "warms 4-5x faster" in r["text"] and pi.commands == []
    r = c.post("/api/actuate", json={"ref": "VP-4", "id": "turbo_outer_mode", "value": "off",
                                     "confirm": True}, headers=ME).json()
    assert r["sent"] and pi.commands == [("xsphere/commands/turbo/outer/mode", {"mode": "off"})]


def test_a_move_the_pi_does_not_take_is_said_so(tmp_path, monkeypatch):
    from xsphere_daq.gasnet import actuate
    real = actuate.read_back
    monkeypatch.setattr(actuate, "read_back", lambda *a, **k: real(*a, wait_s=1.0))
    pi = FakePi(refuse={"pneumatic_pump"})
    c = _person_app(tmp_path, pi)
    r = c.post("/api/actuate", json={"ref": "AV-2", "id": "pneumatic_pump", "value": False},
               headers=ME).json()
    assert r["sent"] and not r["confirmed"] and "does not read it back" in r["text"]


# ------------------------------------------------------------------ for the AI (teach.py)
def test_the_netlist_for_the_ai_has_lines_parts_rules_and_presets(client):
    c, _ = client
    d = c.get("/api/netlist").json()
    parts, lines = d["parts"], d["lines"]
    assert len(d["rules"]) >= 8 and {p["id"] for p in d["presets"]} >= {"film", "ovc"}
    # the fittings are merged into lines; VP-2's inlet line is XV-8's "a" side
    assert "CF-4" not in parts and parts["XV-8"]["ports"]["a"] == parts["VP-2"]["ports"]["in"]
    assert "CF-4" in lines[parts["VP-2"]["ports"]["in"]]["fittings"]
    assert parts["AV-2"]["known"] == "read: register pneumatic_pump"
    assert parts["XV-8"]["known"].startswith("nobody reads it")
    assert parts["VP-4"]["params"]["damage_inlet_mbar"] == 1.0
    assert "JK-1 (LN2) cools XB-1" in d["links"]
    f = c.get("/api/netlist?part=XV-12&hops=1").json()
    assert set(f["parts"]) == {"OVC-1", "PI-5", "XV-12", "VP-4", "VP-3"}
    assert c.get("/api/netlist?part=NOPE-1").status_code == 404


def test_a_demo_case_scores_the_ais_predictions(client):
    c, _ = client
    r = c.post("/api/demo/run", json={
        "preset": "ovc", "horizon_min": 5,
        "actions": [{"ref": "XV-12", "value": "open", "at_min": 1}],
        "expect": {"damaged:VP-4": True, "event:damage": True, "max:PI-5": [500, None],
                   "P:OVC-1": [None, 1.0]}}).json()
    assert r["start"]["guards_at_start"][0]["valve"] == "XV-12"
    got = {x["key"]: x["pass"] for x in r["prediction"]["results"]}
    assert got == {"damaged:VP-4": True, "event:damage": True, "max:PI-5": True, "P:OVC-1": False}
    assert r["prediction"]["right"] == 3 and r["prediction"]["of"] == 4
    # a set-up of its own on a blank rig
    r = c.post("/api/demo/run", json={
        "preset": "blank", "horizon_min": 1,
        "initial": {"valves": {"XV-1": "open", "XV-2": "open"}, "pressure": {"XB-1": 2000}},
        "actions": [{"ref": "AV-3", "value": "open"}],
        "expect": {"PI-1": [1900, 2000], "P:XV-6": [None, 1.0]}}).json()
    assert r["prediction"]["right"] == 2
    # a mistyped key fails before the run, with the list of keys; an unknown preset too
    bad = c.post("/api/demo/run", json={"preset": "ovc", "expect": {"PI-9": [0, 1]}})
    assert bad.status_code == 400 and "Expectation keys" in bad.json()["detail"]
    assert c.post("/api/demo/run", json={"preset": "nope"}).status_code == 404
    # the live forecast takes predictions too
    f = c.post("/api/forecast", json={"actions": [{"ref": "SV-1", "value": "open"}],
                                      "horizon_min": 10, "expect": {"liquid:JK-1": True}}).json()
    assert f["prediction"]["right"] == 1


def test_the_ais_gas_tools_read_as_text(client, monkeypatch):
    from xsphere_daq import agent_mcp as m
    c, _ = client

    def gas(method, path, body=None, timeout=None):
        r = c.request(method, "/api/" + path, json=body)
        if r.status_code >= 400:
            raise m.ToolError(r.json()["detail"])
        return r.json()
    monkeypatch.setattr(m, "_gas", gas)
    t = m.t_gas_netlist({"part": "AV-2", "hops": 1})[0]["text"]
    assert "RULES OF THE MODEL" in t and "AV-2 pneumatic_valve: a L" in t and "DEMO PRESETS" in t
    t = m.t_gas_demo({"preset": "bottle", "horizon_min": 30,
                      "actions": [{"ref": "SV-1", "value": "open"}],
                      "expect": {"PI-1": [1e-3, 1e-2], "liquid:JK-1": True}})[0]["text"]
    assert "YOUR PREDICTIONS: 2 of 2 right" in t and "PASS PI-1 = 2.2e-03 mbar" in t
    assert {"gas_netlist", "gas_demo"} <= set(m.TOOLS)
    assert "expect" in m.TOOLS["gas_forecast"][2]["properties"]
    assert "GAS HANDLING HAS A MODEL" in m.INSTRUCTIONS


# ------------------------------------------------------------------ the panel
def test_the_panel_mounts_it_and_nothing_gates_it(tmp_path):
    from xsphere_daq.panel import create_panel
    from camera_dock import webapp  # noqa: E402  (panel wires sys.path on import)
    sessions = {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim")}
    app = create_panel(sessions, rigol="off", scope="off", slow="off", runs_dir=str(tmp_path))
    c = TestClient(app)
    assert c.get("/gasnet/api/layout").status_code == 200
    assert c.get("/gasnet/").status_code == 200
    assert c.post("/gasnet/api/hand", json={"key": "XV-7", "value": "open"}).status_code == 200
    assert (tmp_path / "gasnet" / "hand_states.json").exists()          # beside the runs, not D:


def test_the_page_only_posts_to_its_own_model():
    js = open(os.path.join(STATIC, "gasnet.js"), encoding="utf-8").read()
    posts = set(re.findall(r'api\(\s*[`"]([a-z/]+)', js))
    allowed = {"hand", "forecast", "demo", "demo/", "live", "layout", "presets",
               "scale", "scale/tare", "controls", "actuate"}
    assert posts <= allowed, posts - allowed
    assert "fetch(" in js and js.count("fetch(") == 1                  # all requests go through api()
