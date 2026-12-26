"""python -m xsphere_daq.trapmodel predict 65 [--z 48]      one drop, printed
   python -m xsphere_daq.trapmodel size --fx 119.5 --fy 128.5  the diameter that fits
   python -m xsphere_daq.trapmodel serve [--port 8022]          the /trap page on its own (the panel mounts it at /trap)"""
from __future__ import annotations

import argparse
import json

from .model import TrapModel


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.trapmodel")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("predict"); p.add_argument("d", type=float); p.add_argument("--z", type=float); p.add_argument("--lean", type=float)
    s = sub.add_parser("size")
    for k in ("fx", "fy", "fz", "z"): s.add_argument("--" + k, type=float)
    v = sub.add_parser("serve"); v.add_argument("--port", type=int, default=8022); v.add_argument("--host", default="127.0.0.1")
    a = ap.parse_args(argv)
    if a.cmd == "serve":
        import uvicorn
        from .web import create_app
        uvicorn.run(create_app(), host=a.host, port=a.port, log_level="warning"); return
    m = TrapModel()
    r = m.predict(a.d, a.z, a.lean) if a.cmd == "predict" else m.size_from_freqs(a.fx, a.fy, a.fz, a.z)
    print(json.dumps(r, default=float, indent=1))


if __name__ == "__main__":
    main()
