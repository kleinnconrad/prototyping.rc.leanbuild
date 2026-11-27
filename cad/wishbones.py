"""Wishbones (MJF PA12): flat plates made of rectangles and triangles.

lower wishbone: rectangle (hinge barrel -> shock cross pin) + short taper + square pad for the pivot ball.
                A rectangular lug on the front edge carries the prolonged shock pin.
upper wishbone: short rectangle + triangle + square pad for the pivot ball.
The pivot balls sit on vertical M4 studs: above the lower wishbone, below the upper one.
Both are symmetric about their mid plane, so the same part fits left and right (turned over).

Part coordinates: hinge axis = y axis, ball joint at (length, 0, 0), +y = front of the car.
Lengths are derived in params.py from the Limitless track width and wheel size.
"""
from shapely.geometry import Polygon, LineString, box as sbox
from cqkit import *
import params as P

T2 = P.ARM_T / 2
RIM = 7.0                       # width of the frame members
W = P.ARM_Y - 0.2               # half width at the hinge (0.2 mm play to the ears)


def _prism2d(g, z0, z1):
    out = None
    for poly in getattr(g, "geoms", [g]):
        p = prism("xy", list(poly.exterior.coords)[:-1], z0, z1)
        out = p if out is None else out.union(p)
    return out


def _windows(outline, x0, x1, diagonal):
    """triangular windows: inset outline, optionally split by one diagonal brace"""
    g = outline.buffer(-RIM, join_style="mitre").intersection(sbox(x0, -99, x1, 99))
    if diagonal:
        a, b, c, d = g.bounds
        g = g.difference(LineString([(a, b), (c, d)]).buffer(RIM / 2, cap_style="flat"))
    return g.buffer(-2, join_style="mitre").buffer(2, quad_segs=6)


def _wishbone(length, rect, lug):
    tip = P.TIP
    outline = Polygon([(0, W), (rect, W), (length - tip, tip), (length + tip, tip),
                       (length + tip, -tip), (length - tip, -tip), (rect, -W), (0, -W)])
    s = union(
        _prism2d(outline, -T2, T2),
        cyl("y", (0, 0), P.BOSS_R, -W, W),                                     # hinge barrel
    )
    x1 = length - tip - RIM / 2 if not lug else P.SHOCK_RUN - 5.5
    cuts = [
        _prism2d(_windows(outline, P.BOSS_R + 3.5, x1, diagonal=lug), -T2 - 1, T2 + 1),
        cyl("y", (0, 0), P.PIN_D / 2, -W - 1, W + 1),                          # hinge pin
        cyl("z", (length, 0), 2.1, -T2 - 1, T2 + 1),                           # M4 stud of the pivot ball
    ]
    if lug:
        r = P.SHOCK_RUN
        ly = P.LUG_Y
        s = s.union(box(r - 5, r + 5, W - 1, ly, -T2, T2))                     # shock lug
        s = s.union(box(r - 5 - P.STEP + 2, r - 4, W - 1, W + 6, -T2, T2))     # stabilising rectangle at its foot
        cuts.append(cyl("y", (r, 0), P.PIN_D / 2, -W - 1, ly + 1))             # shock cross pin
    return s.cut(union(*cuts))


def lower_wishbone():
    return _wishbone(P.ARM_LO_L, P.ARM_LO_RECT, lug=True)


def upper_wishbone():
    return _wishbone(P.ARM_UP_L, P.ARM_UP_RECT, lug=False)
