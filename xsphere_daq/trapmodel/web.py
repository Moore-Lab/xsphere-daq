"""The trap page: the dipole model of the magnetic trap, for people and for the bench AI.

Mounted by the DAQ panel at /trap (panel.py), or run on its own:

    python -m xsphere_daq.trapmodel serve --port 8022

API (JSON), all read-only (the model touches nothing on the rig):
    GET  api/info                      what the model is, where its numbers come from, its limits, whether the map is built
    GET  api/predict?d=65[&z=48][&lean=2.49][&measured=1]
                                       a xenon drop of diameter d: rest place, f_x / f_y / f_z, |B| over it, depth (free drop);
                                       z = the measured place along the slot when the laser holds it there
    POST api/size {fx?, fy?, fz?, z?, measured?}
                                       the diameter that fits measured frequencies
    GET  api/curve[?z=..][&lean=..][&step=5]
                                       f_x / f_y / f_z, place and depth against diameter (free, or held at z)
    GET  builder                       magnetism-suite's 3D page with our four tips in it (builder.py); it calculates in the browser
"""

# No `from __future__ import annotations` here: FastAPI must resolve the endpoint annotations at definition time.

import math
import threading
from typing import Optional

from .model import TrapModel, shared


def _num(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return round(v, 4) if math.isfinite(v) else None


def _rest(r):
    return None if r is None else {k: _num(v) for k, v in r.items()}


def create_app(model: Optional[TrapModel] = None, warm: bool = True):
    from fastapi import Body, FastAPI, HTTPException
    from fastapi.responses import HTMLResponse

    m = model or shared()
    app = FastAPI(title="Trap model")
    app.state.model = m
    if warm and m._map is None and not getattr(m, "_warming", False):   # build the map once, on one thread, without holding the GIL
        m._warming = True
        threading.Thread(target=m.field_map, name="trapmodel-map", daemon=True).start()

    @app.get("/api/info")
    def info():
        return {**m.info, "map_ready": m._map is not None}

    @app.get("/api/predict")
    def predict(d: float, z: Optional[float] = None, lean: Optional[float] = None, measured: bool = True):
        if not 0 <= d <= 200:
            raise HTTPException(400, "d is the drop diameter in um, 0 to 200")
        p = m.predict(d, z, lean, measured)
        out = {k: _num(v) for k, v in p.items() if k != "rest"}
        out["rest"] = _rest(p["rest"])
        out["held"] = p["rest"] is not None
        if not out["held"]:
            out["why"] = "no stable rest place for this drop" + (" at that place along the slot" if z is not None else "")
        return out

    @app.post("/api/size")
    def size(body: dict = Body(...)):
        try:
            s = m.size_from_freqs(fx=body.get("fx"), fy=body.get("fy"), fz=body.get("fz"), z_um=body.get("z"),
                                  measured=bool(body.get("measured", True)), lean=body.get("lean"))
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        if s is None:
            return {"found": False, "why": "no drop size from 0 to 170 um is held there"}
        return {"found": True, "d_um": _num(s["d_um"]), "d_range_um": [_num(a) for a in s["d_range_um"]],
                "model_D_um": _num(s["model_D_um"]), "chi2": _num(s["chi2"]), "used": s["used"],
                "held_at_z": _num(s["held_at_z"]), "measured": s["measured"], "rest": _rest(s["rest"])}

    @app.get("/api/curve")
    def curve(z: Optional[float] = None, lean: Optional[float] = None, step: float = 5.0, measured: bool = True):
        step = min(max(step, 1.0), 20.0); rows = []; d = 0.0
        while d <= 170.0 + 1e-9:
            p = m.predict(d, z, lean, measured); r = p["rest"]
            rows.append({"d_um": d, "held": r is not None, **({k: _num(r[k]) for k in ("x", "y", "z", "fx", "fy", "fz", "B")} if r else {}),
                         **({"depth_um_of_height": _num(p["depth_um_of_height"])} if "depth_um_of_height" in p else {})})
            d += step
        return {"held_at_z": z, "lean_deg": lean if lean is not None else m.lean, "rows": rows}

    @app.get("/", response_class=HTMLResponse)
    def page():
        return PAGE

    @app.get("/builder", response_class=HTMLResponse)
    def builder():
        from . import builder as b
        if getattr(app.state, "builder", None) is None:
            app.state.builder = b.page(m)
        return app.state.builder

    return app


PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Trap model</title>
<style>body{font:14px system-ui,sans-serif;margin:24px;color:#33322e;max-width:980px}h1{font-size:20px;margin:0 0 4px}
.note{color:#8a8780;font-size:12.5px}fieldset{border:1px solid #e6e4de;border-radius:6px;margin:14px 0;padding:10px 14px}
legend{font-weight:600}label{margin-right:14px}input{width:80px;padding:3px}button{padding:4px 12px}
table{border-collapse:collapse;margin-top:8px}td,th{padding:3px 10px;text-align:right;border-bottom:1px solid #eee}th{color:#8a8780;font-weight:500}
.out{font-variant-numeric:tabular-nums;margin-top:6px}</style></head><body>
<h1>Trap model</h1><div class="note">Diameters and places are as the cameras measure them (the 17 Dec fit's corrections, -0.6 um - 0.6 % in size, are applied); frequencies are f<sub>trap</sub>. Pure calculation: nothing here touches the rig. <a href="builder" target="_blank">The trap in 3D</a>: move the tips and see what the drop does.</div><div class="note" id="info">loading...</div>
<fieldset><legend>A xenon drop</legend>
<label>diameter (um) <input id="d" value="65"></label><label>held at z (um, empty = free) <input id="z" value=""></label>
<label>lean (deg) <input id="lean" value="2.49"></label><button onclick="pred()">Predict</button>
<div class="out" id="pout"></div></fieldset>
<fieldset><legend>Size from measured frequencies</legend>
<label>f<sub>x</sub> <input id="fx" value="119.5"></label><label>f<sub>y</sub> <input id="fy" value="128.5"></label>
<label>f<sub>z</sub> <input id="fz" value=""></label><label>z (um, empty = free) <input id="sz" value=""></label><button onclick="size()">Fit size</button>
<div class="out" id="sout"></div></fieldset>
<fieldset><legend>Against diameter</legend><button onclick="curve()">Table, every 10 um</button><div class="out" id="cout"></div></fieldset>
<script>
const v=id=>document.getElementById(id).value.trim(), f=(x,n=1)=>x==null?'-':(+x).toFixed(n);
fetch('api/info').then(r=>r.json()).then(i=>{document.getElementById('info').innerHTML=i.what+'<br>'+i.against_data+'<br>Limits: '+i.limits+'<br>'+i.f_trap_note+(i.map_ready?'':'<br>(the field map is still being built: the first answer takes a few seconds)')});
function pred(){let q='api/predict?d='+v('d')+(v('z')?'&z='+v('z'):'')+(v('lean')?'&lean='+v('lean'):'');
 document.getElementById('pout').textContent='...';fetch(q).then(r=>r.json()).then(p=>{const r=p.rest;
 document.getElementById('pout').innerHTML=r?`rests at x ${f(r.x)}, y ${f(r.y)}, z ${f(r.z)} um; f<sub>x</sub> ${f(r.fx,2)}, f<sub>y</sub> ${f(r.fy,2)}, f<sub>z</sub> ${f(r.fz,2)} Hz; |B| over the drop ${f(r.B,3)} T`+(p.depth_um_of_height!=null?`; depth ${f(p.depth_um_of_height)} um of height`:''):(p.why||p.detail)})}
function size(){const b={fx:+v('fx')||null,fy:+v('fy')||null,fz:+v('fz')||null}; if(v('sz'))b.z=+v('sz');
 document.getElementById('sout').textContent='... (about 5 s)';fetch('api/size',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}).then(r=>r.json()).then(s=>{
 document.getElementById('sout').innerHTML=s.found?`diameter ${f(s.d_um)} um (${f(s.d_range_um[0])} to ${f(s.d_range_um[1])}), chi<sup>2</sup> ${f(s.chi2,2)} from ${s.used.join(', ')}; there it rests at z ${f(s.rest.z)} um with ${f(s.rest.fx,2)} / ${f(s.rest.fy,2)} / ${f(s.rest.fz,2)} Hz`:(s.why||s.detail)})}
function curve(){document.getElementById('cout').textContent='...';fetch('api/curve?step=10').then(r=>r.json()).then(c=>{
 let h='<table><tr><th>d (um)</th><th>z</th><th>y</th><th>f<sub>x</sub></th><th>f<sub>y</sub></th><th>f<sub>z</sub></th><th>depth</th></tr>';
 for(const r of c.rows)h+=r.held?`<tr><td>${r.d_um}</td><td>${f(r.z)}</td><td>${f(r.y)}</td><td>${f(r.fx)}</td><td>${f(r.fy)}</td><td>${f(r.fz,2)}</td><td>${f(r.depth_um_of_height)}</td></tr>`:`<tr><td>${r.d_um}</td><td colspan=6>not held</td></tr>`;
 document.getElementById('cout').innerHTML=h+'</table>'})}
</script></body></html>"""
