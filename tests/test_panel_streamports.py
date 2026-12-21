"""Extra ports for camera streams, viewed from another machine.

A browser keeps at most six connections per host and port, and every MJPEG
camera stream holds one, so six cameras starve every poll behind them. On the
rig PC the pages give each stream a <camera>.localhost name; from another
machine they spread the streams over extra ports that serve the same app.

Pins:
- 'auto' adds port+1..port+8 only when the panel listens beyond this PC (sim
  panels on 127.0.0.1 never take each other's ports);
- GET /streamports tells the pages which ports answer;
- serve() really listens on them, with one app behind every port, and a busy
  extra port is skipped rather than fatal;
- the pages carry the remote branch (dashboard and shell must agree).
"""
import os
import socket
import threading
import time
import urllib.request

import pytest
from fastapi.testclient import TestClient

from xsphere_daq import panel as panel_mod
from xsphere_daq.panel import _listen_socket, create_panel, stream_port_list
from camera_dock import webapp  # noqa: E402  (panel wires sys.path on import)

STATIC = os.path.join(os.path.dirname(panel_mod.__file__), "static")


def _sessions():
    return {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim")}


def test_auto_only_when_reachable_from_elsewhere():
    assert stream_port_list("auto", "127.0.0.1", 8000) == []
    assert stream_port_list("auto", "localhost", 8000) == []
    assert stream_port_list("auto", "::1", 8000) == []
    assert stream_port_list("auto", "0.0.0.0", 8000) == list(range(8001, 8009))
    assert stream_port_list("", "0.0.0.0", 8030) == list(range(8031, 8039))


def test_off_and_explicit_ranges():
    assert stream_port_list("off", "0.0.0.0", 8000) == []
    assert stream_port_list("8101-8104", "127.0.0.1", 8000) == [8101, 8102, 8103, 8104]
    assert stream_port_list("8000-8002", "0.0.0.0", 8000) == [8001, 8002]   # never the main port
    for bad in ("many", "9-", "8010-8001", "1-100"):
        with pytest.raises(SystemExit):
            stream_port_list(bad, "0.0.0.0", 8000)


def test_the_route_reports_the_ports():
    app = create_panel(_sessions(), rigol="off", scope="off")
    with TestClient(app) as client:
        assert client.get("/streamports").json() == {"ports": []}
        app.state.stream_ports = [8001, 8002]
        assert client.get("/streamports").json() == {"ports": [8001, 8002]}


def test_a_port_in_use_is_refused_not_shared():
    first = _listen_socket("127.0.0.1", 0)
    try:
        port = first.getsockname()[1]
        first.listen(1)
        with pytest.raises(OSError):
            _listen_socket("127.0.0.1", port)
    finally:
        first.close()


def _free_run(n):
    """n consecutive free loopback ports."""
    for base in range(23100, 40000, 37):
        held = []
        try:
            for p in range(base, base + n):
                held.append(_listen_socket("127.0.0.1", p))
            return base
        except OSError:
            continue
        finally:
            for s in held:
                s.close()
    pytest.skip("no free run of ports")


def _get(url):
    with urllib.request.urlopen(url, timeout=2) as r:
        return r.read().decode()


def test_serve_listens_on_every_port_and_skips_a_busy_one(monkeypatch):
    base = _free_run(4)
    blocker = _listen_socket("127.0.0.1", base + 2)      # someone else's port
    blocker.listen(1)
    made = {}
    real = panel_mod.create_panel

    def capture(*a, **k):
        made["app"] = real(*a, **k)
        return made["app"]

    monkeypatch.setattr(panel_mod, "create_panel", capture)
    off = dict(rigol="off", scope="off", slow="off", chopper="off", laser="off",
               wfg="off", kcube="off", tiptilt="off")
    th = threading.Thread(target=panel_mod.serve, args=(["sim"],),
                          kwargs=dict(host="127.0.0.1", port=base,
                                      stream_ports=f"{base + 1}-{base + 3}", **off),
                          daemon=True)
    th.start()
    try:
        deadline = time.time() + 30
        while True:
            try:
                body = _get(f"http://127.0.0.1:{base}/streamports")
                break
            except OSError:
                if time.time() > deadline:
                    raise
                time.sleep(0.2)
        assert made["app"].state.stream_ports == [base + 1, base + 3]
        assert str(base + 1) in body and str(base + 2) not in body
        for p in (base + 1, base + 3):                    # the same app on each
            assert _get(f"http://127.0.0.1:{p}/streamports") == body
            assert "sim" in _get(f"http://127.0.0.1:{p}/cameras/cameras")
    finally:
        server = made.get("app") and made["app"].state.server
        if server:
            server.should_exit = True
        th.join(20)
        blocker.close()
    assert not th.is_alive()


def test_both_pages_spread_remote_streams_over_the_ports():
    for page in ("dashboard.js", "shell.js"):
        src = open(os.path.join(STATIC, page), encoding="utf-8").read()
        assert "async function findStreamPorts()" in src, page
        assert "/streamports" in src and 'mode: "no-cors"' in src, page
        assert "location.hostname}:${p}" in src, page
        assert "findStreamPorts().then(" in src, page
