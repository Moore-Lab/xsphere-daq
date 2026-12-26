"""python -m xsphere_daq.cad build | check | diff OLD NEW | changes (see __init__.py)."""

import argparse
import json
import sys


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.cad", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="the Fusion export + asbuilt.json -> the as-built parts and STEP (needs OCP, build123d)")
    b.add_argument("--out", default=None)
    b.add_argument("--no-step", action="store_true", help="skip writing the STEP (a minute or two)")
    c = sub.add_parser("check", help="gaps and overlaps between the cold parts of the built assembly")
    c.add_argument("--out", default=None)
    d = sub.add_parser("diff", help="compare two STEP exports part by part")
    d.add_argument("old")
    d.add_argument("new")
    sub.add_parser("changes", help="list the changes the as-built applies to the Fusion export")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        from .asbuilt import build
        build(out=a.out, step_file=not a.no_step)
    elif a.cmd == "check":
        from .check import pairs
        pairs(out=a.out)
    elif a.cmd == "diff":
        from .check import diff
        diff(a.old, a.new)
    elif a.cmd == "changes":
        from .asbuilt import config
        for ch in config()["changes"]:
            print(f"{ch['id']}{' (in Fusion)' if ch.get('in_fusion') else ''}: {ch['what']}")
            for k, v in ch.get("status", {}).items():
                print(f"    {k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
