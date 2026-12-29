"""Our trap in magnetism-suite's 3D page (served at /trap/builder): the fitted dipoles as four tips that can be moved, turned
and switched off, with the drop's rest place, frequencies and depth worked out in the browser. It changes nothing on the rig."""
from .model import TrapModel, ms

# the order and the number of dipoles of each tip in data/dipoles_xenon.npz
TIPS = (("front upper tip", 452), ("back upper tip", 200), ("front lower tip", 689), ("back lower tip", 599))
NOTE = ("<p>The four iron tips as the xenon fit has them, cut into 1,940 cells, each one a dipole fitted to the field "
        "simulation. x is across the slot (front at −x), y up, z along the slot, whose +z end is lower by the lean.</p>"
        "<p>Drag a tip by a few µm to see how much the gaps matter, or switch tips off. The iron here does not react when it is "
        "moved: for anything beyond a few µm the field has to be solved again.</p>"
        "<p>The box is long because the way out is far along +z. In a smaller box the depth reads “at least”.</p>"
        "<p>Sizes are the model's own. The Trap model page applies the corrections for camera sizes.</p>")


def arrangement(m: TrapModel) -> "ms.Arrangement":
    if sum(n for _, n in TIPS) != len(m.dipoles):
        raise ValueError("data/dipoles_xenon.npz has changed: bring TIPS up to date")
    objects = []; i = 0
    for name, n in TIPS:
        S, W = m.dipoles.S[i:i + n], m.dipoles.W[i:i + n]; i += n; mid = S.mean(0).round(1)       # it turns about its own middle
        o = ms.Arrangement.of(ms.Dipoles(S - mid, W), name=name, digits=7).model["objects"][0]
        o.update(id=len(objects) + 1, pos=[float(v) for v in mid]); objects.append(o)
    return ms.Arrangement(dict(version=1, name="Our trap: the four iron tips", note=NOTE, liquid="custom", K=m.K, D=65, lean=m.lean,
                               box=dict(x=[-72, 44], y=[-64, 64], z=[-700, 1300]), show=dict(asz="fixed", iso=True), objects=objects))


def page(m: TrapModel) -> str:
    from magsuite import tool
    return tool.page([arrangement(m)], title="Trap builder")
