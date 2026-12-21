"""The panel's lens Z stage: the Mega's link, /lens/api, the card on the Tip-tilt tab.

Pins the seam this repo owns (pololu-a4988 tests its own link and simulator):

- create_panel's default is "off", so no test reaches for the real Mega on COM4;
  the command line defaults to "auto";
- positions are mm from the MIN switch: nothing absolute is allowed before
  homing, and the API explains why;
- the API's refusals are 409 with the board's reason in words, bad input 422,
  no board 503;
- release lets the port go (for flashing) and reconnect takes it back with
  the homing kept (the board is never reset);
- every command and outcome is logged under the data root;
- the Tip-tilt page carries the card.

Hardware-free: the simulated firmware on a manual clock.
"""
import inspect
import json
import os

import pytest
from fastapi.testclient import TestClient

from xsphere_daq import lens as lens_mod
from xsphere_daq import panel as panel_mod
from xsphere_daq.panel import create_panel
from camera_dock import webapp  # noqa: E402  (panel wires sys.path on import)
from a4988 import LensZ, ManualClock, SimBoard  # noqa: E402


def _sessions():
    return {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim")}


@pytest.fixture
def stage(tmp_path):
    clock = ManualClock()
    board = SimBoard(clock=clock, start_mm=(6.0, 6.0), max_at=(24.2, 24.2))
    lz = lens_mod.Lens(LensZ(sim=board), log_dir=lambda: str(tmp_path), poll=False)
    lz.start()
    client = TestClient(lens_mod.create_app(lz))

    def settle(limit_s=200.0):
        for _ in range(int(limit_s / 0.5)):
            clock.advance(0.5)
            if not lz.refresh()["moving"]:
                return client.get("/api/state").json()
        raise AssertionError("still moving")

    return client, lz, board, settle, tmp_path


def test_panel_default_is_off_and_command_line_is_auto():
    assert inspect.signature(create_panel).parameters["lens"].default == "off"
    assert inspect.signature(panel_mod.serve).parameters["lens"].default == "auto"
    app = create_panel(_sessions(), rigol="off", scope="off", slow="off")
    c = TestClient(app)
    s = c.get("/lens/api/state").json()
    assert s["connected"] is False and "--lens off" in s["error"]
    assert c.post("/lens/api/home").status_code == 503


def test_not_homed_refuses_absolute_moves(stage):
    c, _, _, _, _ = stage
    s = c.get("/api/state").json()
    assert s["connected"] and s["homed"] is False and s["axes"] == 1
    assert "MIN switch" in s["unit"]
    r = c.post("/api/move", json={"z": 3.0})
    assert r.status_code == 409 and "home first" in r.json()["detail"]


def test_home_then_positions_from_min(stage):
    c, _, board, settle, _ = stage
    r = c.post("/api/home")
    assert r.status_code == 200 and r.json()["activity"] == "homing"
    s = settle()
    assert s["homed"] and s["z"]["z1"]["mm"] == pytest.approx(0.5)
    assert s["last_outcome"]["kind"] == "homed"
    assert board.x[0] == pytest.approx(0.5, abs=0.01)      # 0.5 mm from the switch, truly
    assert c.post("/api/move", json={"z": 3.0}).status_code == 200
    s = settle()
    assert s["z"]["z1"]["mm"] == pytest.approx(3.0)
    assert c.post("/api/step", json={"mm": 0.010}).status_code == 200   # "both" is Z1 on one motor
    s = settle()
    assert s["z"]["z1"]["mm"] == pytest.approx(3.010)
    assert c.post("/api/step", json={"axis": "z1", "mm": -0.25}).status_code == 200
    assert settle()["z"]["z1"]["mm"] == pytest.approx(2.760)


def test_refusals_and_bad_input(stage):
    c, _, _, settle, _ = stage
    c.post("/api/home")
    settle()
    r = c.post("/api/move", json={"z": 0.1})
    assert r.status_code == 409 and "down to 0.5000 mm from MIN" in r.json()["detail"]
    assert c.post("/api/step", json={"mm": 6}).status_code == 422          # > MAX_STEP_MM
    assert c.post("/api/step", json={"mm": "x"}).status_code == 422
    assert c.post("/api/move", json={}).status_code == 422
    r = c.post("/api/move", json={"z1": 1.0, "z2": 2.0})
    assert r.status_code == 409 and "Z2 is not fitted" in r.json()["detail"]
    c.post("/api/move", json={"z": 10.0})
    r = c.post("/api/move", json={"z": 5.0})
    assert r.status_code == 409 and "still moving" in r.json()["detail"]
    assert c.post("/api/stop").status_code == 200
    assert c.get("/api/state").json()["moving"] is False


def test_speed_is_clamped_by_the_board(stage):
    c, _, _, _, _ = stage
    r = c.post("/api/speed", json={"mm_s": 2.0})
    assert r.status_code == 200 and r.json()["speed_mm_s"] == pytest.approx(0.625)
    assert c.post("/api/speed", json={"mm_s": 0}).status_code == 422


def test_travel_reports_max(stage):
    c, _, _, settle, _ = stage
    c.post("/api/home")
    settle()
    assert c.post("/api/travel").status_code == 200
    s = settle()
    assert s["z"]["z1"]["travel_mm"] == pytest.approx(24.2, abs=0.01)
    assert s["z"]["z1"]["soft"][1] == pytest.approx(23.7, abs=0.01)


def test_release_and_reconnect_keep_the_homing(stage):
    c, lz, board, settle, _ = stage
    c.post("/api/home")
    settle()
    s = c.post("/api/release").json()
    assert s["connected"] is False and s["released"] is True
    r = c.post("/api/move", json={"z": 2.0})
    assert r.status_code == 503 and "reconnect" in r.json()["detail"]
    s = c.post("/api/reconnect").json()
    assert s["connected"] and s["homed"] and s["z"]["z1"]["mm"] == pytest.approx(0.5)
    assert board.received.count("ping") == 2              # opened twice, never reset


def test_every_command_and_outcome_is_logged(stage):
    c, _, _, settle, logdir = stage
    c.post("/api/home")
    settle()
    c.post("/api/move", json={"z": 0.2})                   # refused
    lines = [json.loads(l) for f in os.listdir(logdir)
             for l in open(os.path.join(logdir, f), encoding="utf-8")]
    actions = [e["action"] for e in lines]
    assert "connect" in actions and "home" in actions and "refused" in actions
    homed = [e for e in lines if e["action"] == "outcome" and e.get("kind") == "homed"]
    assert homed and homed[0]["pos"]["z1"] == pytest.approx(0.5)


def test_snapshot_for_acquisitions(stage):
    c, lz, _, settle, _ = stage
    c.post("/api/home")
    settle()
    snap = lz.snapshot()
    assert snap["homed"] and snap["z"] == {"z1": pytest.approx(0.5)} and snap["unit"] == "mm from MIN"


def test_panel_mounts_lens_and_tiptilt_page_has_the_card():
    app = create_panel(_sessions(), rigol="off", scope="off", slow="off", lens="sim")
    with TestClient(app) as c:
        s = c.get("/lens/api/state").json()
        assert s["connected"] and s["port"] == "SIM" and s["firmware"] == "1.4"
        assert app.state.lens is not None
        assert c.get("/static/lensz.js").status_code == 200
    page = open(os.path.join(os.path.dirname(lens_mod.__file__), "static", "tiptilt.html"),
                encoding="utf-8").read()
    assert 'src="../static/lensz.js"' in page and 'id="lens"' in page and "makeLensZ" in page


# --- the range: MAX at 11.2725 mm on Z1 (Lucas, 2026-11-25) ------------------------------
@pytest.fixture
def short_stage(tmp_path):
    """The real stage's range: MAX trips at 11.2725 mm."""
    clock = ManualClock()
    board = SimBoard(clock=clock, start_mm=(6.0, 6.0), max_at=(11.2725, 24.2))
    lz = lens_mod.Lens(LensZ(sim=board), log_dir=lambda: str(tmp_path), poll=False)
    lz.start()
    client = TestClient(lens_mod.create_app(lz))

    def settle(limit_s=200.0):
        for _ in range(int(limit_s / 0.5)):
            clock.advance(0.5)
            if not lz.refresh()["moving"]:
                return client.get("/api/state").json()
        raise AssertionError("still moving")

    client.post("/api/home")
    settle()
    return client, lz, board, settle, tmp_path


def test_known_range_is_in_the_state(short_stage):
    c, _, _, _, _ = short_stage
    z1 = c.get("/api/state").json()["z"]["z1"]
    assert z1["travel_mm"] == pytest.approx(11.2725)
    assert z1["range"] == [pytest.approx(0.5), pytest.approx(10.7725)]
    assert "11.2725" in z1["travel_from"]


def test_min_and_max_go_to_the_ends(short_stage):
    c, _, board, settle, _ = short_stage
    assert c.post("/api/move", json={"z": "max"}).status_code == 200
    s = settle()
    assert s["z"]["z1"]["mm"] == pytest.approx(10.7725) and not s["z"]["z1"]["max"]
    assert board.x[0] == pytest.approx(10.7725, abs=0.01)  # 0.5 mm short of the switch, truly
    assert c.post("/api/move", json={"z": "MIN"}).status_code == 200
    assert settle()["z"]["z1"]["mm"] == pytest.approx(0.5)


def test_typed_targets_past_the_range_are_refused(short_stage):
    c, _, _, settle, _ = short_stage
    r = c.post("/api/move", json={"z": 11.0})
    assert r.status_code == 409 and "up to 10.7725" in r.json()["detail"] and "11.2725" in r.json()["detail"]
    assert c.post("/api/move", json={"z": 7.25}).status_code == 200
    assert settle()["z"]["z1"]["mm"] == pytest.approx(7.25)


def test_steps_stop_at_the_range_but_may_come_back_into_it(short_stage):
    c, lz, board, settle, _ = short_stage
    c.post("/api/move", json={"z": "max"})
    settle()
    r = c.post("/api/step", json={"mm": 0.1})
    assert r.status_code == 409 and "up to 10.7725" in r.json()["detail"]
    # sitting on MAX (as after the 11-25 stepping): a step back toward the range is allowed
    board.x[0] = board.pos[0] = 11.2725
    lz.refresh()
    assert c.post("/api/step", json={"mm": -0.1}).status_code == 200
    assert settle()["z"]["z1"]["mm"] == pytest.approx(11.1725)


def test_a_travel_measurement_replaces_the_range_and_is_kept(short_stage):
    c, lz, _, settle, tmp = short_stage
    board_link = lz.link
    c.post("/api/travel")
    s = settle(120)
    assert s["z"]["z1"]["travel_mm"] == pytest.approx(11.2725, abs=0.01)
    assert "measured by travel" in s["z"]["z1"]["travel_from"]
    doc = json.load(open(os.path.join(tmp, "travel.json"), encoding="utf-8"))
    assert set(doc["travel_mm"]) == {"z1"}                 # Z2 is not fitted: not recorded
    again = lens_mod.Lens(board_link, log_dir=lambda: str(tmp), poll=False)
    assert again.travel_mm["z1"] == pytest.approx(doc["travel_mm"]["z1"])
