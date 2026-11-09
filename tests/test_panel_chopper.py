"""The panel's ownership of the MC2000B chopper, and the cabling around it.

The chopper repo tests its own driver; these pin the seam this repo owns:

- mounting it opens nothing, and the lifespan opens it, then stops the blade and
  releases the port;
- the generator's CH2, cabled to the chopper's EXT REF IN, is reserved to a
  0-5 V envelope whenever the generator is here — with --chopper off too,
  because the cable is there either way — so no page can put the sine-about-0-V
  default on that input;
- CH2 as the chopper's reference (chopper_link.RigolReference) sets up a 0-5 V
  square into High-Z, the simulated chopper locks to it, and nothing it does
  waits for a nebulizer burst to finish;
- the chopper reaches the records (conditions and _lean) and every DAQ file.

Hardware-free by construction: the simulated chopper, generator, scope and
cryostat, or the "off" stub. create_panel's chopper default is "off", so no test
here or elsewhere can reach the real MC2000B on COM9.
"""
import time

import pytest
from fastapi.testclient import TestClient

from xsphere_daq import chopper_link
from xsphere_daq.panel import _chopper_app, create_panel
from xsphere_daq.shot import _lean
from camera_dock import webapp  # noqa: E402  (panel wires sys.path on import)


def _sessions():
    return {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim")}


def _mounted(app, path):
    for r in app.routes:
        if getattr(r, "path", None) == path:
            return r.app
    raise LookupError(path)


@pytest.fixture
def panel():
    return create_panel(_sessions(), rigol="sim", scope="sim", slow="sim", chopper="sim")


def test_the_default_never_reaches_for_the_real_chopper():
    # The command line defaults to auto; a panel built in code must ask for it.
    app = create_panel(_sessions(), rigol="off", scope="off")
    assert app.state.chopper_link.chopper is None
    with TestClient(app) as client:
        r = client.get("/chopper/")
        assert r.status_code == 503 and "disabled with --chopper off" in r.text


def test_building_the_panel_opens_nothing(panel):
    link = panel.state.chopper_link
    assert link.chopper.simulated and not link.chopper.connected


def test_ch2_is_reserved_even_without_the_chopper():
    app = create_panel(_sessions(), rigol="sim", scope="off", chopper="off")
    res = app.state.chopper_link.rigol.reservation(2)
    assert res is not None and (res["vmin"], res["vmax"], res["load"]) == (0.0, 5.0, "high-z")
    assert app.state.chopper_link.rigol.reservation(1) is None     # the nebulizer is untouched


def test_lifespan_opens_then_stops_the_blade_and_releases(panel):
    link = panel.state.chopper_link
    with TestClient(panel) as client:
        assert link.chopper.connected, "startup did not open the chopper"
        assert link.chopper.simulated, "test reached for real hardware"
        st = client.post("/chopper/api/start", json={"wait_lock": 10}).json()
        assert st["running"] and st["locked"]
        sim = link.chopper.sim
        assert sim.settings["enable"] == 1
    assert not link.chopper.connected, "shutdown did not release the port"
    assert sim.settings["enable"] == 0, "shutdown released the port with the blade spinning"


def test_a_failing_connect_does_not_break_the_lifespan(panel, monkeypatch):
    link = panel.state.chopper_link
    monkeypatch.setattr(link.chopper, "connect", lambda *a, **k: (_ for _ in ()).throw(
        RuntimeError("COM9 is in use by another program")))
    with TestClient(panel) as client:
        assert client.get("/").status_code == 200
        assert not link.chopper.connected


def test_the_bad_ch2_default_cannot_be_switched_on(panel):
    with TestClient(panel) as client:
        # The generator's own default: a sine about 0 V, -2.5..2.5 V EMF.
        r = client.post("/rigol/api/ch/2/apply", json={"waveform": "sine", "frequency": 1000,
                                                      "amplitude": 5.0, "offset": 0.0,
                                                      "phase": 0.0})
        assert r.status_code == 200          # allowed with the output off...
        r = client.post("/rigol/api/ch/2/output", json={"on": True})
        assert r.status_code == 409          # ...but never onto the chopper's input
        assert "EXT REF IN" in r.json()["detail"]


def test_ch2_drives_the_simulated_chopper_into_lock(panel):
    link = panel.state.chopper_link
    with TestClient(panel) as client:
        r = client.post("/chopper/api/settings", json={"reference": "EXT-INNER"})
        assert r.status_code == 200, r.text
        r = client.post("/chopper/api/reference", json={"frequency": 300, "on": True})
        assert r.status_code == 200, r.text
        ref = r.json()
        assert ref["on"] and ref["function"] == "square" and ref["safe"]
        assert ref["envelope_emf"] == [0.0, 5.0]
        st = client.post("/chopper/api/start", json={"wait_lock": 15}).json()
        assert st["running"] and st["locked"], st
        assert st["ext_input_hz"] == pytest.approx(300, abs=1)
        assert st["chop_hz"]["inner"] == pytest.approx(300, abs=1)
        # Retuning while it runs keeps CH2 on and changes only the frequency.
        r = client.post("/chopper/api/reference", json={"frequency": 400})
        assert r.status_code == 200 and r.json()["on"] and r.json()["frequency"] == 400
        # Never outside 0-5 V at the input, at any point.
        assert not link.chopper.sim.input_faults


def test_the_reference_waits_for_a_burst(panel):
    with TestClient(panel) as client:
        rig = _mounted(panel, "/experiment").state.rig
        client.post("/chopper/api/settings", json={"reference": "EXT-INNER"})
        assert rig.action_lock.acquire(blocking=False)
        try:
            r = client.post("/chopper/api/reference", json={"frequency": 300, "on": True})
            assert r.status_code == 409 and "burst" in r.json()["detail"]
        finally:
            rig.action_lock.release()
        assert client.post("/chopper/api/reference",
                           json={"frequency": 300, "on": True}).status_code == 200


def test_the_chopper_reaches_the_records(panel):
    with TestClient(panel):
        rig = _mounted(panel, "/experiment").state.rig
        link = panel.state.chopper_link
        link.refresh()
        cond = rig.conditions()
        assert cond["chopper"]["available"] and cond["chopper"]["sim"]
        assert cond["chopper"]["blade"] == "MC1F10HP"
        assert _lean(cond)["chopper"] == cond["chopper"]


def test_every_daq_file_gets_a_chopper_module(panel):
    with TestClient(panel):
        link = panel.state.chopper_link
        scope = _mounted(panel, "/scope").state.controller
        assert scope.daq.extra_modules == link.daq_modules
        link.refresh()
        mod = link.daq_modules()["Chopper"]
        assert mod["instrument"] == "Thorlabs MC2000B" and mod["blade"] == "MC1F10HP"
        # HDF5 attributes: scalars only, nothing nested, nothing None.
        assert all(isinstance(v, (bool, int, float, str)) for v in mod.values()), mod


def test_a_chopper_left_unplugged_still_has_a_record():
    link = chopper_link.ChopperLink(None, None)
    assert link.summary()["available"] is False
    assert link.daq_modules()["Chopper"]["instrument"] == "Thorlabs MC2000B"


def test_the_wiring_refuses_the_nebulizer_channel():
    with pytest.raises(ValueError):
        chopper_link.wiring({"nebulizer": {"rigol_channel": 2},
                             "chopper": {"ext_ref_rigol_channel": 2}})
    assert chopper_link.wiring(None)["ext_ref_rigol_channel"] == 2
    assert chopper_link.wiring(None)["ref_out_scope_input"] == "E"


def test_off_stub_explains_itself():
    app, ctrl = _chopper_app("off")
    assert ctrl is None
    with TestClient(app) as client:
        r = client.get("/")
        assert r.status_code == 503 and "disabled with --chopper off" in r.text
