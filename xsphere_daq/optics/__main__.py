"""python -m xsphere_daq.optics serve | solve | live (see __init__.py)."""
import argparse
import json
import sys


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.optics", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve", help="the Optics page on its own, reading a running panel")
    s.add_argument("--port", type=int, default=8023)
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--panel", default="http://127.0.0.1:8000")
    q = sub.add_parser("solve", help="powers, QPD signals and push for given settings")
    q.add_argument("settings", nargs="*", help="e.g. laser_a=2 plate_deg=75 drop_um=65")
    lv = sub.add_parser("live", help="the rig's readings against the model")
    lv.add_argument("--panel", default="http://127.0.0.1:8000")
    a = ap.parse_args(argv)
    if a.cmd == "serve":
        from .web import serve
        serve(port=a.port, panel=a.panel, host=a.host)
        return 0
    from .model import OpticsModel
    m = OpticsModel()
    if a.cmd == "solve":
        given = {}
        for x in a.settings:
            k, _, v = x.partition("=")
            try:
                given[k] = float(v)
            except ValueError:
                given[k] = v
        try:
            r = m.solve(given)
        except ValueError as exc:
            print(exc, file=sys.stderr)
            return 2
        print(f"IR {r['ir_mw']:.1f} mW and green {r['green_mw']:.2f} mW at the droplet")
        print(f"pick-off QPD  A {r['pickoff']['A_v']:.2f} V  B/A {r['pickoff']['x']:+.3f}  C/A {r['pickoff']['y']:+.3f}")
        print(f"readout QPD   F {r['readout']['F_v']:.2f} V  G {r['readout']['G_v']:+.3f} V  H {r['readout']['H_v']:+.3f} V")
        if r["droplet"]:
            d, p = r["droplet"], r["push"]
            print(f"droplet {d['d_um']:.0f} um: push {p['along_pn']:.1f} pN along the beam, moves it {p['move_um']['z']:.1f} um; "
                  + ", ".join(f"{k} {v:.1f} Hz (Q {d['q'][k]:.1f})" for k, v in d["f_hz"].items()))
        return 0
    from ..laserpower import data_dir
    from .live import Live, http_sources
    r = Live(m, http_sources(a.panel), data_dir).get()
    print(json.dumps(r["readings"], indent=1))
    for c in r["checks"]:
        print(f"[{c['level']}] {c['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
