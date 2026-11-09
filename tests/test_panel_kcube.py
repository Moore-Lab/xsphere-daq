"""The panel's ownership of the KPA101 K-Cubes.

The thorlabs-kpa101 repo tests its own driver; these pin the seam this repo owns:

- building the panel opens nothing, and create_panel's default is "off", so no
  test here or elsewhere can take the real cubes (their USB handles are
  exclusive, and they run the experiment's beam alignment);
- the lifespan connects every cube READING ONLY, and shutdown only releases
  the handles: each cube is left in the mode it was in, nothing written;
- in the panel, opening a cube's lock and writing need the operator key (the
  laser card's rule), and a write is refused while the lock is closed;
- the stub pages say why the subsystem is missing;
- the rail lists it.

Hardware-free by construction: the simulated cubes, generator, scope and
cryostat, or the "off" stub.
"""
import os

import pytest
from fastapi.testclient import TestClient

from xsphere_daq import experiment
from xsphere_daq.panel import _kcube_app, create_panel
from camera_dock import webapp  # noqa: E402  (panel wires sys.path on import)


def _sessions():
    return {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim")}


def _operator_headers():
    key = experiment.load_operator_key(os.environ["XSPHERE_OPERATOR_KEY_FILE"])
    return {"X-Operator-Key": key}


@pytest.fixture
def panel():
    return create_panel(_sessions(), rigol="off", scope="off", slow="off", kcube="sim")


def test_the_default_never_reaches_for_the_real_cubes():
    app = create_panel(_sessions(), rigol="off", scope="off")
    assert app.state.kcubes is None
    with TestClient(app) as client:
        r = client.get("/kcube/")
        assert r.status_code == 503 and "disabled with --kcube off" in r.text


def test_building_the_panel_opens_nothing(panel):
    cubes = panel.state.kcubes
    assert cubes.simulated and len(cubes.cubes) == 2
    for cube in cubes.cubes.values():
        assert not cube.connected and cube.sim.received == []


def test_lifespan_connects_reading_only_and_leaves_the_cubes_running(panel):
    cubes = panel.state.kcubes
    with TestClient(panel) as client:
        st = client.get("/kcube/api/state").json()
        assert [c["connected"] for c in st["cubes"]] == [True, True]
        modes = {c["id"]: c["mode"] for c in st["cubes"]}
        assert modes == {"kpa-69900001": "closed_loop", "kpa-69900002": "monitor"}
    for cube in cubes.cubes.values():
        assert not cube.connected and not cube.sim.attached, "shutdown kept a handle"
        assert set(cube.sim.kinds()) == {"read"}, "the panel sent a cube something not a read"
    assert cubes.get("69900001").sim.mode == 3       # still closed loop: left running


def test_a_failing_connect_does_not_break_the_lifespan(panel):
    for cube in panel.state.kcubes.cubes.values():
        cube.sim.held_elsewhere = True                # as Kinesis holding them
    with TestClient(panel) as client:
        assert client.get("/").status_code == 200
        st = client.get("/kcube/api/state").json()
        assert all(not c["connected"] and "in use" in c["error"] for c in st["cubes"])


def test_the_lock_and_writes_take_the_operator_key(panel):
    cubes = panel.state.kcubes
    op = _operator_headers()
    with TestClient(panel) as client:
        r = client.post("/kcube/api/cubes/69900002/mode", json={"mode": "closed_loop"},
                        headers=op)
        assert r.status_code == 409                      # locked
        r = client.post("/kcube/api/cubes/69900002/unlock", json={})
        assert r.status_code == 403 and "operator key" in r.json()["detail"]
        assert client.post("/kcube/api/cubes/69900002/unlock", json={},
                           headers=op).status_code == 200
        r = client.post("/kcube/api/cubes/69900002/mode", json={"mode": "closed_loop"})
        assert r.status_code == 403                      # no key: the AI cannot
        r = client.post("/kcube/api/cubes/69900002/mode", json={"mode": "closed_loop"},
                        headers=op)
        assert r.status_code == 200 and r.json()["mode"] == "closed_loop"
        assert client.post("/kcube/api/cubes/69900002/lock", json={}).status_code == 200
    assert cubes.get("69900002").sim.kinds()["write"] == 1


def test_labels_need_no_key(panel, tmp_path):
    cubes = panel.state.kcubes
    cubes.labels.path = None                              # keep the sim labels file untouched
    with TestClient(panel) as client:
        r = client.post("/kcube/api/cubes/69900001/label", json={"inputs": "A/B/C"})
        assert r.status_code == 200 and r.json()["inputs"] == "A/B/C"


def test_off_and_bad_specs_explain_themselves():
    app, cubes = _kcube_app("off")
    assert cubes is None
    with TestClient(app) as client:
        r = client.get("/")
        assert r.status_code == 503 and "disabled with --kcube off" in r.text
    app, cubes = _kcube_app("COM9")
    assert cubes is None
    with TestClient(app) as client:
        r = client.get("/")
        assert r.status_code == 503 and "not a K-Cube serial" in r.text


def test_the_rail_lists_the_k_cubes():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "xsphere_daq", "static", "shell.js")
    with open(path, encoding="utf-8") as f:
        js = f.read()
    assert 'ROOT + "/kcube/"' in js and 'id: "kcube"' in js
