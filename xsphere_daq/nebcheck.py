"""Is the nebulizer misting, drumming or dry? Scored from a burst record, no pictures needed (2026-11-05).

Lucas's rule (11-05): when a burst makes no mist, look at the nebulizer camera. Drum modes (rings over the disc, no
mist) mean too much xenon; nothing at all means too little. The bench already stores, per camera, a diffuse score
(the whole view brightening: mist) and a spot score (a local change: rings on the disc). On 11-05, 897 bursts split
cleanly on the nebulizer camera (IDS 4103060615, which the panel still calls "qpdview"):

    mist     diffuse contrast 21-41 on the nebulizer camera, 21-31 on the trap close-up
    drums    diffuse 0.5-1.3 and 0.1-0.7, with the spot score over its threshold (rings on the disc)
    nothing  no diffuse and no spot change (no example yet with these cameras: provisional)

Cameras are found by serial (cell_conditions.json "cameras"), so stale role names do not matter.

The band is found on Setra #4 true (the cube), which every burst record has carried since 2026-11-25. Older days only
have Setra #1 raw. Setra #1 reads the BALLAST since 2026-12-21 (Lucas moved it), so from then on it is never used.

    python -m xsphere_daq.nebcheck score burst_20261105_043021 [more ids]
    python -m xsphere_daq.nebcheck day                 # today's bursts: verdict timeline and the mist split
    python -m xsphere_daq.nebcheck day --date 20261105 --since 0300 --until 0500
    python -m xsphere_daq.nebcheck fire                # one 1 s burst through the bench (by "ai"), then score it

`fire` goes through the panel's bench, so the operator's arming, budget and readiness gate apply. The others only read.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time
import urllib.error
import urllib.request
from typing import Optional

from . import xecell

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OBS = os.path.join(REPO, "runs", "obs")
SETRA1_ON_BALLAST = "2026-12-21"   # burst records from this day on: Setra #1 (p_xe_cube) is the ballast, not the line
API = "http://127.0.0.1:8000/experiment/api"

MIST_DIFFUSE = 5.0       # diffuse contrast on the nebulizer or trap camera; mist scored >= 21, drums <= 1.3
DRUM_Z = 2.5             # spot (peak - baseline) / noise on the nebulizer camera; every 11-05 flood burst was 2.9-53


def _cam(rec: dict, serial: str) -> Optional[dict]:
    for c in (rec.get("cameras") or {}).values():
        if (c or {}).get("camera") == serial:
            return c
    return None


def _num(x) -> Optional[float]:
    return float(x) if isinstance(x, (int, float)) else None


def score(rec: dict, cond: Optional[dict] = None) -> dict:
    """Verdict for one burst record (the bench's shot.json)."""
    c = cond or xecell.load()
    cams = c["cameras"]
    neb, trap = _cam(rec, cams["nebulizer"]), _cam(rec, cams["trap"])
    nd = _num(((neb or {}).get("diffuse") or {}).get("contrast"))
    ns = (neb or {}).get("spot") or {}
    td = _num(((trap or {}).get("diffuse") or {}).get("contrast"))
    z = None
    if _num(ns.get("noise")) and _num(ns.get("peak")) is not None and _num(ns.get("baseline")) is not None:
        z = round((ns["peak"] - ns["baseline"]) / ns["noise"], 1)
    sig = ((rec.get("conditions_before") or {}).get("signals") or {})
    started = str(rec.get("started") or "")
    out = {"id": rec.get("id"), "started": rec.get("started"), "neb_s": (rec.get("spec") or {}).get("nebulize_s"),
           "p4": _num(sig.get("p_chamber_setra4")),
           "p1_raw": None if started[:10] >= SETRA1_ON_BALLAST else _num(sig.get("p_xe_cube")),
           "neb_diffuse": nd, "neb_spot": _num(ns.get("contrast")),
           "neb_spot_detected": ns.get("detected"), "neb_spot_z": z, "trap_diffuse": td}
    if (rec.get("nebulizer") or {}).get("amplitude") is not None:
        out["vpp"] = rec["nebulizer"]["amplitude"]
    misty = [x for x in (nd, td) if x is not None]
    if not misty:
        out["verdict"], out["why"] = "unknown", "neither the nebulizer nor the trap camera is in the record"
    elif max(misty) >= MIST_DIFFUSE:
        out["verdict"] = "mist"
        out["why"] = f"diffuse {max(misty):.1f} >= {MIST_DIFFUSE:g}"
        if td is not None and td < MIST_DIFFUSE <= (nd or 0):
            out["why"] += " on the nebulizer camera, but none at the trap"
    elif neb is None:
        out["verdict"], out["why"] = "no mist", "no mist at the trap; drums or dry not told without the nebulizer camera"
    elif ns.get("detected") or (z is not None and z >= DRUM_Z):
        out["verdict"] = "drums"
        out["why"] = f"no mist (diffuse {nd:.1f}); rings on the disc (spot {z:.1f} x noise)"
    else:
        out["verdict"] = "nothing"
        out["why"] = (f"no mist and no change on the disc (diffuse {nd}, spot {z} x noise): dry, frozen or dark "
                      "(provisional: no dry example with these cameras yet)")
    return out


def load_obs(obs_id: str) -> dict:
    with open(os.path.join(OBS, obs_id, "shot.json"), encoding="utf-8") as fh:
        return json.load(fh)


def split(rows) -> dict:
    """Where the film flooded and recovered: on Setra #4 true when every record has it (since 11-25), else on
    Setra #1 raw (older days; never from 12-21, when Setra #1 went to the ballast).

    The split is a band with hysteresis (11-05): falling, the film keeps misting a little below the line before it
    floods; rising after a flood, drums last a little above it. So the transitions are what calibrate it: the last
    mist before each flood gives the band's bottom, the last drums before mist returns its top."""
    key, gauge = (("p4", "Setra #4 true") if rows and all(r.get("p4") is not None for r in rows)
                  else ("p1_raw", "Setra #1 raw"))
    floods, backs = [], []
    for prev, cur in zip(rows, rows[1:]):
        if prev[key] is None or cur[key] is None:
            continue
        if prev["verdict"] == "mist" and cur["verdict"] == "drums":
            floods.append((cur["started"][11:19], prev[key], cur[key]))
        if prev["verdict"] == "drums" and cur["verdict"] == "mist":
            backs.append((cur["started"][11:19], prev[key], cur[key]))
    out = {"gauge": gauge,
           "floods": [{"at": t, "last_mist": round(a, 1), "first_drums": round(b, 1)} for t, a, b in floods],
           "recoveries": [{"at": t, "last_drums": round(a, 1), "first_mist": round(b, 1)} for t, a, b in backs]}
    if floods:
        out["band_lo"] = round(min(a for _, a, _ in floods), 1)
    if backs:
        out["band_hi"] = round(max(a for _, a, _ in backs), 1)    # the highest drums while recovering
    return out


def _post(body: dict, timeout: float = 120):
    req = urllib.request.Request(API + "/burst", data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except Exception:
            return e.code, {"error": str(e)}


def _line(r: dict) -> str:
    t = (r.get("started") or "")[11:19]
    if r.get("p4") is not None:
        p = f"P4true {r['p4']:7.1f}"
    else:
        p = f"P1raw {r['p1_raw']:>7.1f}" if r.get("p1_raw") else "P ?"
    return f"{t} {r.get('neb_s')} s  {p}  {r['verdict']:8s} {r['why']}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.nebcheck", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_s = sub.add_parser("score")
    p_s.add_argument("ids", nargs="+")
    p_d = sub.add_parser("day")
    p_d.add_argument("--date", default=time.strftime("%Y%m%d"))
    p_d.add_argument("--since", default="0000")
    p_d.add_argument("--until", default="2400")
    p_d.add_argument("--all", action="store_true", help="print every burst, not only the changes")
    p_f = sub.add_parser("fire")
    p_f.add_argument("--neb", type=float, default=1.0)
    p_f.add_argument("--note", default="nebcheck: mist, drums or dry?")
    a = ap.parse_args(argv)
    c = xecell.load()

    if a.cmd == "score":
        for i in a.ids:
            print(_line(score(load_obs(i), c)) + f"  [{i}]")
        return 0

    if a.cmd == "day":
        rows = []
        for d in sorted(glob.glob(os.path.join(OBS, f"burst_{a.date}_*"))):
            hm = os.path.basename(d)[15:19]
            if not (a.since <= hm < a.until):
                continue
            try:
                rows.append(score(load_obs(os.path.basename(d)), c))
            except (OSError, ValueError):
                continue
        if not rows:
            print("no bursts")
            return 1
        prev = None
        for r in rows:
            if a.all or r["verdict"] != prev:
                print(_line(r))
            prev = r["verdict"]
        n = {v: sum(1 for r in rows if r["verdict"] == v) for v in ("mist", "drums", "nothing", "no mist", "unknown")}
        print("counts:", ", ".join(f"{k} {v}" for k, v in n.items() if v))
        s = split(rows)
        g = s["gauge"]
        for f in s["floods"]:
            print(f"  flooded {f['at']}: last mist at {g} {f['last_mist']}, drums at {f['first_drums']}")
        for b in s["recoveries"]:
            print(f"  mist back {b['at']}: drums until {g} {b['last_drums']}, mist at {b['first_mist']}")
        lo, hi = s.get("band_lo"), s.get("band_hi")
        if lo is None and hi is None:
            print("no flood and no recovery in these bursts, so no band from them")
        elif g == "Setra #4 true":
            print(f"band on Setra #4 true: {lo} (lowest mist before a flood) - {hi} (highest drums before mist "
                  "returned): write it into cell_conditions.json 'film' (band_lo / band_hi, gauge setra4_true)")
        elif lo is not None or hi is not None:
            print(f"band on Setra #1 raw: {lo} - {hi}. These records carry no Setra #4 (before 11-25), and the live "
                  "Setra #1 reads the ballast since 12-21, so it cannot convert them: take Setra #4 at the bursts' "
                  "times from a drive or hold log")
        return 0

    if a.cmd == "fire":
        code, r = _post({"nebulize_s": a.neb, "pre_s": 1.0, "post_s": 3.0, "until_quiet_s": None, "by": "ai",
                         "record": False, "wait": True, "note": a.note})
        if code != 200:
            print(f"REFUSED ({code}): {json.dumps(r)[:300]}")
            return 2
        oid = r.get("id")
        for _ in range(40):
            if oid and os.path.exists(os.path.join(OBS, oid, "shot.json")):
                break
            time.sleep(0.5)
        try:
            print(_line(score(load_obs(oid), c)) + f"  [{oid}]")
        except Exception as exc:
            print("burst fired but its record is not readable yet:", oid, exc)
            return 1
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
