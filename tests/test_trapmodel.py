"""The trap's dipole model (xsphere_daq.trapmodel), its /trap app and the bench agent's trap tools.

Reference numbers: the field simulation of 17-20 Dec (runs/trapfield_20261217, NOTES.md 21 Dec): a free 65 um xenon
drop (model size), slot leaning 2.49 deg, rests at z = 48.7 um with 119.51 / 128.49 / 11.10 Hz; depth 36.1 um of height
for a point, 24.7 for 65 um, 5.3 for 130 um; nothing held above ~168 um.
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient  # noqa: E402

from xsphere_daq import agent_mcp  # noqa: E402
from xsphere_daq.trapmodel import TrapModel  # noqa: E402
from xsphere_daq.trapmodel.web import create_app  # noqa: E402


@pytest.fixture(scope="module")
def model():
    m = TrapModel()
    m.field_map()
    return m


@pytest.fixture(scope="module")
def client(model):
    return TestClient(create_app(model, warm=False))


def test_free_65_um_drop_matches_the_field_simulation(model):
    p = model.predict(65, measured=False)
    r = p["rest"]
    assert r is not None
    for k, ref, tol in (("fx", 119.51, .005), ("fy", 128.49, .005), ("fz", 11.10, .01)):
        assert abs(r[k] / ref - 1) < tol, (k, r[k])
    assert abs(r["z"] - 48.7) < 2
    assert abs(p["depth_um_of_height"] - 24.7) < 0.3


def test_depth_falls_with_size_and_ends_near_168_um(model):
    assert abs(model.depth_um(0) - 36.1) < 0.3
    assert abs(model.depth_um(130) - 5.3) < 0.3
    assert model.depth_um(180) == 0.0
    assert model.depth_um(65, lean=3.0) < model.depth_um(65) < model.depth_um(65, lean=2.3)


def test_held_at_a_place_along_the_slot(model):
    free = model.predict(65, measured=False)["rest"]
    held = model.predict(65, z_um=20.0, measured=False)["rest"]
    assert held is not None and abs(held["z"] - 20.0) < 1e-6
    assert abs(held["fx"] - free["fx"]) < 5          # x and y change little along the slot
    assert "depth_um_of_height" not in model.predict(65, z_um=20.0, measured=False)


def test_camera_sizes_get_the_fits_correction(model):
    p = model.predict(65)
    sc = model.info["size_correction"]
    assert abs(p["model_D_um"] - (65 * (1 + sc["Dsc"]) + sc["dD"])) < 1e-9


def test_size_from_frequencies_recovers_the_drop(model):
    off = model.info["data_offset"]                  # what the data would show: the model's mean offset put back
    for D in (65.0, 110.0):
        r = model.predict(D, measured=False)["rest"]
        s = model.size_from_freqs(fx=r["fx"] * (1 + off["fx"]), fy=r["fy"] * (1 + off["fy"]), measured=False)
        assert abs(s["d_um"] - D) <= 1.0, (D, s["d_um"])
        assert s["d_range_um"][0] <= D <= s["d_range_um"][1]


def test_api(client):
    info = client.get("/api/info").json()
    assert info["map_ready"] and "1,940" in info["what"]
    p = client.get("/api/predict", params={"d": 65, "measured": "false"}).json()
    assert p["held"] and abs(p["rest"]["fx"] - 119.5) < 1
    assert client.get("/api/predict", params={"d": -3}).status_code == 400
    s = client.post("/api/size", json={"fx": 119.51 * 1.0072, "fy": 128.49 * 1.0082, "measured": False}).json()
    assert s["found"] and abs(s["d_um"] - 65) <= 1
    assert client.post("/api/size", json={}).status_code == 400
    c = client.get("/api/curve", params={"step": 20}).json()
    assert c["rows"][0]["held"] and len(c["rows"]) == 9
    assert "Trap model" in client.get("/").text


def test_agent_tools_through_the_api(client, monkeypatch):
    def fake(method, path, body=None, timeout=None):
        r = client.request(method, "/api/" + path, json=body)
        assert r.status_code == 200, r.text
        return r.json()
    monkeypatch.setattr(agent_mcp, "_trap", fake)
    out = agent_mcp.TOOLS["trap_predict"][0]({"diameter_um": 65, "model_size": True})[0]["text"]
    assert "f_x 119.6" in out and "depth 24.7" in out
    out = agent_mcp.TOOLS["trap_size"][0]({"fx": 119.5, "fy": 128.5})[0]["text"]
    assert "diameter" in out
    with pytest.raises(agent_mcp.ToolError):
        agent_mcp.TOOLS["trap_size"][0]({})


def test_our_trap_in_the_3d_page(model, client):
    """the four tips of /trap/builder are the model's dipoles, and the page has them first in its list"""
    from xsphere_daq.trapmodel import builder
    a = builder.arrangement(model)
    r = a.trap().rest((-13, -18, 50))
    ref = model.predict(65, measured=False)["rest"]
    assert abs(r.fx - ref["fx"]) < 0.1 and abs(r.fy - ref["fy"]) < 0.1 and abs(r.fz - ref["fz"]) < 0.1 and abs(r.z - ref["z"]) < 0.3
    t = client.get("/builder").text
    assert "Trap builder" in t and '"label":"Our trap: the four iron tips"' in t


def test_a_missing_submodule_says_what_to_do(tmp_path):
    """without magnetism-suite the import fails with the command that fetches it (the panel shows it on /trap)"""
    import shutil
    import subprocess
    src = os.path.join(os.path.dirname(__file__), "..", "xsphere_daq", "trapmodel")
    shutil.copytree(src, tmp_path / "xsphere_daq" / "trapmodel", ignore=shutil.ignore_patterns("__pycache__"))
    (tmp_path / "xsphere_daq" / "__init__.py").write_text("")
    out = subprocess.run([sys.executable, "-c", "import xsphere_daq.trapmodel"], cwd=tmp_path, capture_output=True, text=True)
    assert out.returncode and "git submodule update --init --checkout magnetism-suite" in out.stderr
