"""The gas-network simulator (xsphere_daq/gasnet): netlist parsing, phase curves, and the four
rules: open paths equalise at once, flow parts set the pace, zones sit on the coldest spot's
phase boundary, LN2 levels set the temperatures."""
import glob
import json
import math
import os

import pytest

from xsphere_daq.gasnet import (KRYPTON, SCCM, XENON, GasNet, Netlist, load, load_rig,
                                rig_paths)
from xsphere_daq.gasnet.model import PSI
from xsphere_daq.gasnet.scenario import run_file

HERE = os.path.dirname(os.path.abspath(__file__))
GASNET = os.path.join(HERE, "..", "xsphere_daq", "gasnet")


def _r3(**valves):
    sim = load_rig()
    sim.set_valves(valves, others="closed")
    return sim


# ------------------------------------------------------------------ netlist

def test_r3_netlist_parses_and_splits_the_ln2_circuit():
    net = Netlist.load(rig_paths()[0])
    assert len(net.components) == 79
    assert (len(net.pipes), len(net.signals), len(net.thermal)) == (69, 6, 6)
    sim = GasNet(net)
    assert sim.ln2_refs == {"DW-1", "X-4", "SV-1", "SV-2", "SV-3", "JK-1", "JK-2", "CR-1"}
    assert {v: sim._ln2_path_valves(v) for v in sim.vessels} == \
        {"JK-1": {"SV-1"}, "JK-2": {"SV-2"}, "CR-1": {"SV-3"}}
    assert sim.valve_refs() == ["AV-1", "AV-2", "AV-3", "PV-1", "PV-2", "SV-1", "SV-2", "SV-3"] + \
        [f"XV-{i}" for i in range(1, 12)]
    # PI-2 and PI-3 share the pump-line cross; the chamber gauge PI-4 is between XV-5 and XV-9
    assert sim.sensors["PI-2"][1] == sim.sensors["PI-3"][1]


def test_psch_props_and_json_form():
    net = Netlist.from_psch("""Version 1
[components]
  B1  gas_bottle  label="My bottle"  sim.volume=2.5
  V1  manual_valve  sim.state=open
  B2  gas_bottle
[pipes]
  B1.out -> V1.a   spec=VCR-4   # comment
  V1.b   -> B2.out
""")
    assert net.components["B1"].props == {"label": "My bottle", "sim.volume": 2.5}
    assert net.pipes[0].props == {"spec": "VCR-4"}
    sim = GasNet(net)
    assert sim.devices["V1"].open                     # sim.state=open
    assert sim.zone("B1") is sim.zone("B2")
    j = {"components": [{"ref": "A", "type": "gas_bottle", "props": {"sim.volume": "0.5"}},
                        {"ref": "B", "type": "gas_bottle", "props": {}}],
         "pipes": [{"a": {"ref": "A", "port": "out"}, "b": {"ref": "B", "port": "out"},
                    "props": {}}]}
    sim2 = GasNet(Netlist.from_json(j))
    assert sum(e.V for e in sim2.elems if e.owner == "A") == pytest.approx(0.5)


def test_unknown_ref_in_a_pipe_is_an_error():
    with pytest.raises(ValueError):
        Netlist.from_psch("[components]\n A tee\n[pipes]\n A.a -> B.b\n")


# ------------------------------------------------------------------ phase data

def test_xenon_and_krypton_curves():
    assert XENON.psat(165.05) == pytest.approx(1013.25, rel=0.01)     # normal boiling point
    assert 1e-3 < XENON.psat(77.3) < 4e-3                              # solid xenon at LN2
    assert 1.5 < KRYPTON.psat(77.3) < 3.5                              # krypton does not pump out
    assert XENON.psat(XENON.tt - 1e-6) == pytest.approx(XENON.psat(XENON.tt), rel=1e-5)
    assert XENON.psat(300) == math.inf                                 # supercritical
    for t in (80, 120, 161, 170, 200, 280):
        assert XENON.tsat(XENON.psat(t)) == pytest.approx(t, abs=1e-3)
    z = 1 + XENON.b_virial(296) * 51000 / (83.1446 * 296)
    assert 0.65 < z < 0.8                                              # the 51 bar bottle


# ------------------------------------------------------------------ the four rules

def test_open_valve_equalises_at_once_and_conserves():
    sim = _r3()
    sim.set_pressure("XB-1", 2832)
    n0 = sim.inventory()["in_system_mmol"]
    assert sim.read("PI-1") == 0.0
    sim.open("XV-1")
    assert sim.read("PI-1") == pytest.approx(sim.pressure("XB-1"))
    assert 2700 < sim.read("PI-1") < 2832
    sim.open("XV-2", "AV-3", "XV-6", "XV-5", "XV-9")
    assert sim.read("PI-4") == pytest.approx(sim.read("PI-1"))
    assert sim.inventory()["in_system_mmol"] == pytest.approx(n0)


def test_cryopump_seal_and_warm_up():
    sim = _r3(**{"XV-1": "open", "XV-2": "open", "AV-3": "open", "XV-6": "open",
                 "XV-5": "open", "XV-9": "open"})
    sim.set_temperature("SC-1", 165.0)    # warm, 143 mmol here would be 2.24 bar: over BD-2
    sim.add_gas("SC-1", 143)
    assert not sim.devices["BD-2"].ruptured
    sim.open("SV-1")
    sim.run(120)
    assert sim.pressure("SC-1") == pytest.approx(XENON.psat(77.3), rel=1e-3)
    assert sim.condensed()["XB-1"] * 1e3 == pytest.approx(143, abs=0.01)
    assert sim.snapshot()["zones"]  # plain data
    sim.close("XV-1", "SV-1")
    sim.set_ln2("JK-1", 0.0)                       # the flask runs dry
    sim.step(1)
    assert "XB-1" not in sim.condensed()
    p = sim.pressure("XB-1")
    assert 3300 < p < 3600                         # 143 mmol in ~1 L at 296 K
    row = [c for c in sim.warm_check() if c["zone"] == "XB-1"][0]
    assert row["ok"] and "BD-1" in row["verdict"]


def test_condensate_stays_where_it_is_trapped():
    sim = _r3(**{"XV-1": "open", "XV-2": "open"})
    sim.set_ln2("JK-1", 2.0)
    sim.add_gas("XB-1", 50)
    sim.close("XV-1")
    sim.set_ln2("JK-1", 2.0)
    assert sim.condensed()["XB-1"] * 1e3 == pytest.approx(50, abs=0.01)
    assert sim.pressure("PI-1") < 0.01             # Cross B: only the vapour left at closing


def test_warm_bottle_over_its_disk_bursts_and_vents():
    sim = _r3()
    sim.add_gas("XB-1", 250)                       # ~6 bar warm: over BD-1's 47 psig
    sim.step(1)
    assert sim.devices["BD-1"].ruptured
    sim.run(600)
    assert sim.pressure("XB-1") == pytest.approx(1013.25, abs=1.0)
    inv = sim.inventory()
    assert inv["lost_mmol"] > 100
    assert inv["unaccounted_mmol"] == pytest.approx(0, abs=1e-6)
    assert any(k == "burst" for _, k, _ in sim.events)


def test_chamber_pressure_follows_its_coldest_sensor():
    sim = _r3(**{"XV-5": "open", "XV-9": "open"})
    sim.set_ln2("CR-1", 3.0)
    for h, sp in (("HTR-1", 166), ("HTR-2", 163.5), ("HTR-3", 167)):
        sim.set(h, sp)
    sim.add_gas("SC-1", 60)
    assert sim.read("TI-2") == 163.5
    assert sim.read("PI-4") == pytest.approx(XENON.psat(163.5), rel=1e-6)
    sim.set_ln2("CR-1", 0.0)                       # cryostat dry: room temperature
    assert sim.read("TI-1") == sim.room_k
    assert "SC-1" not in sim.condensed()


def test_needle_valve_sets_the_rate():
    sim = _r3(**{"XV-7": "open", "AV-1": "open", "XV-5": "open", "XV-9": "open"})
    sim.set("PV-2", 0.5)
    sim.set_pressure("XB-2", 1000)
    p_cell0 = sim.pressure("SC-1")
    k = sim.devices["PV-2"].k_full * 0.5
    sim.step(1.0)
    moved = sim.zone("SC-1").N["gas"]
    assert moved == pytest.approx(k * (1000 - p_cell0) * 1.0, rel=0.02)
    sim.run(20000, dt=5)
    assert sim.pressure("SC-1") == pytest.approx(sim.pressure("XB-2"), rel=1e-3)


def test_mfc_moves_its_setpoint_into_a_cold_bottle():
    sim = load(os.path.join(GASNET, "rigs", "demo-mfc", "demo-mfc.psch"))
    sim.set_valves({"VA": "open", "VB": "open"}, others="closed")
    sim.set_pressure("BA", 2000)
    sim.set_ln2("JK", 1.0)
    sim.set("MFC-1", 50)
    sim.run(600)
    assert sim.condensed()["BB"] == pytest.approx(50 * SCCM * 600, rel=1e-3)
    assert sim.read("PB") == pytest.approx(XENON.psat(77.3), rel=1e-3)
    with pytest.raises(ValueError):
        sim.set("MFC-1", 500)                      # over its 100 sccm full scale


def test_regulator_feeds_up_to_its_setpoint_only():
    sim = _r3(**{"XV-10": "open"})
    sim.set_pressure("RG-1", 51000)
    sim.run(600)
    assert sim.read("PI-1") == pytest.approx(230, abs=0.5)
    assert sim.pressure("RG-1") > 40000


def test_power_fail_puts_pneumatics_to_their_normal_state():
    sim = _r3(**{"AV-1": "closed", "AV-2": "open", "AV-3": "closed", "SV-3": "open"})
    sim.set("VP-2", "on")
    sim.set("HTR-1", 165)
    sim.power_fail()
    d = sim.devices
    assert (d["AV-1"].open, d["AV-2"].open, d["AV-3"].open) == (True, False, True)
    assert not sim.ln2_valves["SV-3"].open and not d["VP-2"].on
    assert sim.heaters["HTR-1"].setpoint is None


def test_turbo_pumps_the_line_to_the_room_and_counts_the_loss():
    sim = _r3(**{"XV-4": "open", "XV-8": "open"})
    sim.set_pressure("PI-2", 0.5)
    sim.set("VP-1", "on")
    sim.set("VP-2", "on")
    sim.run(300)
    assert sim.read("PI-2") < 0.01
    assert sim.inventory()["lost_mmol"] > 0
    assert sim.inventory()["unaccounted_mmol"] == pytest.approx(0, abs=1e-9)


def test_every_valve_is_reported_with_its_state():
    sim = load_rig()
    rows = {r["tag"]: r for r in sim.valve_states()}
    for tag in sim.valve_refs() + ["BD-1", "BD-2", "BD-3", "RG-1", "VP-1", "VP-2"]:
        assert tag in rows and rows[tag]["state"]
    assert rows["SV-1"]["feeds"] == "JK-1"
    assert rows["AV-2"]["register"] == "pneumatic_pump"
    assert "VALVES" in sim.report()


@pytest.mark.parametrize("path", sorted(glob.glob(os.path.join(GASNET, "scenarios", "*.json"))),
                         ids=os.path.basename)
def test_bundled_scenarios_pass_their_checks(path):
    sim, rows, checks = run_file(path, out=lambda s: None, quiet=True)
    assert checks, "a scenario should check something"
    assert [t for t, ok in checks if not ok] == []
    assert sim.inventory()["unaccounted_mmol"] == pytest.approx(0, abs=1e-6)
