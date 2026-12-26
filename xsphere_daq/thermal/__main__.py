"""python -m xsphere_daq.thermal serve | steady | mesh | geometry (see __init__.py)."""

import argparse
import sys


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.thermal", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve", help="the Thermal page on its own, reading a running panel's registers")
    s.add_argument("--port", type=int, default=8021)
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--panel", default="http://127.0.0.1:8000")
    st = sub.add_parser("steady", help="heater power and temperatures for given walls and tree")
    st.add_argument("--tree", type=float, default=130.0)
    st.add_argument("--top", type=float, default=168.3)
    st.add_argument("--bottom", type=float, default=167.4)
    st.add_argument("--nozzle", type=float, default=169.2)
    sub.add_parser("mesh", help="rebuild cad/mesh.json and its binary from the BREPs (needs OCP)")
    sub.add_parser("geometry", help="rebuild geometry.json from the BREPs (needs OCP)")
    a = ap.parse_args(argv)
    if a.cmd == "serve":
        from .web import serve
        serve(port=a.port, panel=a.panel, host=a.host)
    elif a.cmd == "steady":
        from .sim import operating_point
        op = operating_point(a.tree, {"top": a.top, "bottom": a.bottom, "nozzle": a.nozzle})
        print(f"tree {a.tree:.2f} K; walls top {a.top} / bottom {a.bottom} / nozzle {a.nozzle} K (true)")
        for z, w in op["heater_W"].items():
            print(f"  heater {z:6s} {w:6.2f} W = {op['heater_pct'][z]:5.1f} %")
        b = op["budget"]
        print(f"  heaters {b['heaters_W']:.1f} W + from the chamber {b['from_room_W']:.1f} W "
              f"-> to the tree {b['to_tree_W']:.1f} W")
        for k, v in op["sensors"].items():
            print(f"  {k:22s} {v:8.2f} K")
    elif a.cmd == "mesh":
        from .cadmesh import build
        build()
    elif a.cmd == "geometry":
        from .geometry import main as gmain
        gmain()
    return 0


if __name__ == "__main__":
    sys.exit(main())
