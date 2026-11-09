"""The xenon cell model (xsphere_daq/xecell.py) and the burst scorer (xsphere_daq/nebcheck.py), against the numbers
measured on the rig: they must keep reproducing them."""
import pytest

from xsphere_daq import nebcheck, xecell


@pytest.fixture(scope="module")
def c():
    return xecell.load()


def test_vapour_curves_meet_at_the_triple_point():
    p = xecell.psat(xecell.T_TP)
    assert xecell.psat(xecell.T_TP - 1e-6) == pytest.approx(p, rel=1e-5)
    assert xecell.tsat(xecell.psat(165.0)) == pytest.approx(165.0, abs=1e-3)       # liquid branch
    assert xecell.tsat(xecell.psat(150.0)) == pytest.approx(150.0, abs=1e-3)       # solid branch
    assert xecell.tsat(1013.25) == pytest.approx(165.0, abs=0.1)                   # normal boiling point


def test_every_valve_open_matches_the_warm_ups(c):
    s = xecell.s_l_per_k(c, True, True, 168.5)
    assert 1.0 / xecell.mbar_per_mmol(s) == pytest.approx(0.115, abs=0.004)       # mmol/mbar, 11-01 / 11-02
    cube = xecell.s_l_per_k(c, False, False, 168.5)
    assert cube * 1e3 == pytest.approx(2.8, abs=0.4)                               # mL/K, 10-26


def test_inventory_from_the_11_01_plateau(c):
    n = xecell.inventory_from_all_gas(c, 1256.1, 173.0, True, True)
    assert 139 <= n <= 147                                                         # Scribe, 11-04: 139-144


def test_split_reproduces_10_31(c):
    o = xecell.operating_points(c, 143.0, True, True, n_flood=15.0)
    assert o["p_drum"] == pytest.approx(1115, abs=6)
    assert o["mbar_per_mmol"] == pytest.approx(8.7, abs=0.2)
    assert o["condensed_at_tp_mmol"] == pytest.approx(48, abs=3)


def test_less_xenon_moves_the_film_down_and_toward_the_triple_point(c):
    hi = xecell.operating_points(c, 143.0, True, True, n_flood=14.0)
    lo = xecell.operating_points(c, 110.0, True, True, n_flood=14.0)
    assert lo["p_drum"] < hi["p_drum"] - 250
    assert any("triple point" in i for i in lo["issues"])
    assert not hi["issues"]


def test_shutting_both_bottles_flags_the_burst_disk(c):
    keep = xecell.stranded_mmol(c, 1130.0, True, True)
    assert keep == pytest.approx(92, abs=2)
    o = xecell.operating_points(c, 143.0 - keep, False, False, n_flood=14.0)
    assert o["p_all_warm"] > c["limits"]["burst_disk_abs_mbar"]
    assert any("burst disk" in i for i in o["issues"])
    assert o["p_drum"] == pytest.approx(1124, abs=25)                              # the band stays (roughly)


def test_inventory_ranges(c):
    r = xecell.inventory_range(c, True, True, 14.0)
    assert 105 < r["n_lo"] < 120 and 165 < r["n_hi"] < 185
    both = xecell.inventory_range(c, False, False, 14.0)
    assert both["n_disk"] < both["n_lo"]                                           # unsafe to warm with a film


def test_growth_law():
    assert xecell.evap_um2_s_per_k(167.0) == pytest.approx(100, rel=0.15)          # 10-29: ~100 um^2/s per K
    assert xecell.stall_um(20000, 15, 9.6) == pytest.approx(93, abs=1)


def _rec(neb_diffuse, neb_peak, neb_base, neb_noise, trap_diffuse, detected=False, p1=1120.0):
    return {"id": "burst_x", "started": "2026-11-05T04:30:21", "spec": {"nebulize_s": 3.0},
            "conditions_before": {"signals": {"p_xe_cube": p1}},
            "cameras": {
                "qpdview": {"camera": "ids-4103060615", "diffuse": {"contrast": neb_diffuse},
                            "spot": {"peak": neb_peak, "baseline": neb_base, "noise": neb_noise,
                                     "contrast": neb_peak - neb_base, "detected": detected}},
                "closeup": {"camera": "zelux-32943", "diffuse": {"contrast": trap_diffuse}, "spot": {}}}}


def test_nebcheck_on_the_11_05_classes(c):
    assert nebcheck.score(_rec(39.5, 218, 26, 5.7, 28.9, True), c)["verdict"] == "mist"       # 04:46:29
    assert nebcheck.score(_rec(1.0, 181, 20.5, 7.8, 0.3, True), c)["verdict"] == "drums"      # 04:30:21
    assert nebcheck.score(_rec(0.6, 131, 44.9, 27.4, 0.2, False), c)["verdict"] == "drums"    # 03:04:55, z 3.1
    assert nebcheck.score(_rec(0.6, 30, 25, 5.0, 0.2, False), c)["verdict"] == "nothing"


def test_nebcheck_split_reads_the_transitions():
    rows = [{"verdict": v, "p1_raw": p, "started": f"2026-11-05T03:0{i}:00"}
            for i, (v, p) in enumerate([("mist", 1128.5), ("drums", 1117.5), ("drums", 1122.2), ("mist", 1124.3)])]
    s = nebcheck.split(rows)
    assert s["band_lo_p1_raw"] == 1128.5 and s["band_hi_p1_raw"] == 1122.2
