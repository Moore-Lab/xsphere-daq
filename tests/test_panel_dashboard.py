"""The dashboard page: served by the panel, and wired to the shell.

The page itself is client-side (packing, streams, the generator cards) and was
exercised in a browser against the simulators. What this pins down is the seam
this repo owns: the panel serves it beside its assets, both /dashboard aliases
land on it, and the shell lists it, tells it when its pane is hidden, and says
which cameras are popped out.

Hardware-free: one simulated camera, no generator, no scope, and no lifespan,
so nothing is opened at all.
"""
import os

import pytest
from fastapi.testclient import TestClient

from xsphere_daq.panel import create_panel
from camera_dock import webapp  # noqa: E402  (panel wires sys.path on import)

STATIC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "xsphere_daq", "static")


@pytest.fixture
def client():
    sessions = {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"))}
    # Not used as a context manager: the lifespan (which connects cameras) is
    # not needed to serve pages.
    return TestClient(create_panel(sessions, rigol="off", scope="off"))


def test_dashboard_is_served_uncached_from_static(client):
    # From static/, read per request: it reaches a panel started before it
    # existed, without the restart that would switch the generator outputs off.
    resp = client.get("/static/dashboard.html")
    assert resp.status_code == 200
    assert 'src="dashboard.js"' in resp.text
    # Same policy as the shell: a stale script silently reverts a fix.
    assert resp.headers.get("cache-control") == "no-cache"


@pytest.mark.parametrize("asset", ["dashboard.js", "dashboard.css"])
def test_dashboard_assets_resolve(client, asset):
    resp = client.get("/static/" + asset)
    assert resp.status_code == 200
    assert resp.content


@pytest.mark.parametrize("alias", ["/dashboard", "/dashboard/"])
def test_aliases_land_on_the_page(client, alias):
    # Both relative redirects must resolve to /static/dashboard.html; from the
    # trailing-slash form a naive "static/..." would land in /dashboard/static/.
    resp = client.get(alias, follow_redirects=False)
    assert resp.status_code in (301, 302, 307, 308)
    resp = client.get(alias)
    assert resp.status_code == 200
    assert str(resp.url).endswith("/static/dashboard.html")


def test_shell_lists_the_dashboard_and_can_suspend_it():
    with open(os.path.join(STATIC, "shell.js"), encoding="utf-8") as f:
        shell = f.read()
    with open(os.path.join(STATIC, "dashboard.js"), encoding="utf-8") as f:
        dash = f.read()
    assert 'id: "dashboard"' in shell
    # Hidden panes must stop streaming; the dashboard streams every camera, so
    # the hand-off on both sides is what keeps a hidden pane from costing N
    # streams.
    for hook in ("paneSuspend", "paneResume"):
        assert hook in shell and f"window.{hook}" in dash
    # And it must be able to ask which cameras are already popped out, or a
    # pop-out plus the dashboard can exhaust the browser's six connections.
    assert "window.shellPopped" in shell and "shellPopped" in dash
