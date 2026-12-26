"""Command line for the gas-network simulator.

    python -m xsphere_daq.gasnet show     [--state S.json]     the state: valves, zones, LN2, sensors
    python -m xsphere_daq.gasnet valves   [--state S.json]     every valve and what it separates
    python -m xsphere_daq.gasnet volumes  [--state S.json]     every volume, by zone, with S = sum V/T
    python -m xsphere_daq.gasnet run SCENARIO.json [--csv F] [--png F]
    python -m xsphere_daq.gasnet curve [--gas xenon] T [T ...]  vapour pressure over the condensed gas
    python -m xsphere_daq.gasnet serve [--port 8020] [--panel URL]  the gas page beside a running panel

--rig picks a rig under gasnet/rigs (default R3-xenon); --netlist/--params load any netlist.
A state file is a scenario's "initial" block on its own (see flow-suite's sim/scenario.py).
Another project's netlist: ``python -m flowsuite.cli.main sim`` in flow-suite.
"""

from __future__ import annotations

import argparse
import json
import sys

from . import get_substance, load, load_rig
from .scenario import apply, run_file


def _sim(a):
    if a.netlist:
        sim = load(a.netlist, a.params, gas=a.gas, room_k=a.room_k)
    else:
        sim = load_rig(a.rig, gas=a.gas, room_k=a.room_k)
    if getattr(a, "state", None):
        with open(a.state, encoding="utf-8") as f:
            st = json.load(f)
        apply(sim, st.get("initial", st))
    return sim


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="python -m xsphere_daq.gasnet",
                                description="Where the gas goes in a P&ID netlist.")
    p.add_argument("--rig", default="R3-xenon")
    p.add_argument("--netlist")
    p.add_argument("--params")
    p.add_argument("--gas")
    p.add_argument("--room-k", type=float, dest="room_k")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("show", "valves", "volumes"):
        s = sub.add_parser(name)
        s.add_argument("--state", help="JSON: a scenario 'initial' block")
        s.add_argument("--json", action="store_true", help="print the state as JSON")
    r = sub.add_parser("run")
    r.add_argument("scenario")
    r.add_argument("--csv")
    r.add_argument("--png")
    r.add_argument("--quiet", action="store_true")
    c = sub.add_parser("curve")
    c.add_argument("temps", nargs="+", type=float)
    w = sub.add_parser("serve", help="the gas page on its own, reading a running panel's registers")
    w.add_argument("--port", type=int, default=8020)
    w.add_argument("--host", default="127.0.0.1")
    w.add_argument("--panel", default="http://127.0.0.1:8000",
                   help="the DAQ panel whose registers it reads (read-only)")
    w.add_argument("--hand", help="JSON file of hand-set states (default: the rig's, on D:)")
    a = p.parse_args(argv)

    if a.cmd == "curve":
        g = get_substance(a.gas or "xenon")
        for t in a.temps:
            ps = g.psat(t)
            print(f"{g.name} at {t:g} K: {g.phase(t)}, "
                  + ("no condensate above the critical point" if ps == float("inf")
                     else f"P_sat = {ps:.4g} mbar"))
        return 0
    if a.cmd == "serve":
        from .web import serve
        serve(port=a.port, panel=a.panel, host=a.host, hand_path=a.hand, rig=a.rig)
        return 0
    if a.cmd == "run":
        _, _, checks = run_file(a.scenario, a.csv, a.png, quiet=a.quiet)
        return 1 if any(not ok for _, ok in checks) else 0
    sim = _sim(a)
    if getattr(a, "json", False):
        print(json.dumps(sim.snapshot(), indent=1, default=str))
    elif a.cmd == "show":
        print(sim.report())
    elif a.cmd == "valves":
        for row in sim.valve_states():
            extra = "".join(f"  [{k}: {row[k]}]" for k in ("register", "normally") if k in row)
            print(f"{row['tag']:<7} {row['type']:<16} {row['state']:<34} "
                  f"{row.get('sides') or 'feeds ' + row.get('feeds', '')}{extra}")
    elif a.cmd == "volumes":
        print(sim.volumes())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
