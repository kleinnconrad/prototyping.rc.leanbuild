"""Wishbones (MJF PA12): flat plates made of rectangles and triangles.

lower wishbone: rectangle (hinge barrel -> shock cross pin) + short taper + square pad for the pivot ball.
                A tapered lug on the front edge carries the ball head screw of the shock.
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


def _windows(outline, x0, x1, diagonal):
    """triangular windows: inset outline, optionally split by one diagonal brace; every corner cut flat"""
    g = outline.buffer(-RIM, join_style="mitre").intersection(sbox(x0, -99, x1, 99))
    if diagonal:
        a, b, c, d = g.bounds
        ex, ey = (c - a) * 0.3, (d - b) * 0.3                   # the brace runs through the whole window
        g = g.difference(LineString([(a - ex, b - ey), (c + ex, d + ey)]).buffer(RIM / 2, cap_style="flat"))
    return g.buffer(-2, join_style="mitre").buffer(2, join_style="bevel")


def _wishbone(length, rect, lug):
    tip = P.TIP
    raw = Polygon([(0, W), (rect, W), (length - tip, tip), (length + tip, tip),
                   (length + tip, -tip), (length - tip, -tip), (rect, -W), (0, -W)])
    outline = raw
    if lug:                                                                    # shock lug: wide foot, narrow seat
        r, lw, ly = P.SHOCK_RUN, P.LUG_W, P.LUG_Y
        outline = raw.union(Polygon([(r - lw - 9, W - 1), (r + lw + 2, W - 1), (r + lw - 3, ly), (r - lw + 3, ly)]))
    x1 = length - tip - RIM / 2 if not lug else P.SHOCK_RUN - RIM / 2
    plate = bevel2d(outline, 1.5, TRI).difference(_windows(raw, P.BOSS_R + 3.5, x1, diagonal=lug))
    s = extrude2d(plate, -T2, T2, CH).union(chcyl("y", (0, 0), P.BOSS_R, -W, W))      # plate + hinge barrel
    cuts = [
        chole("y", (0, 0), P.PIN_D / 2, -W, W),                                # hinge pin
        chole("z", (length, 0), 2.1, -T2, T2),                                 # M4 stud of the pivot ball
        # the inboard corners make room for the stabilising triangles at the ears
        edge_cut("z", (-P.BOSS_R, W), (1, -1), EAR_RELIEF, -P.BOSS_R - 1, P.BOSS_R + 1),
        edge_cut("z", (-P.BOSS_R, -W), (1, 1), EAR_RELIEF, -P.BOSS_R - 1, P.BOSS_R + 1),
    ]
    if lug:
        cuts.append(chole("y", (P.SHOCK_RUN, 0), P.INSERT_D / 2, P.LUG_Y - P.INSERT_L - 1, P.LUG_Y, ca=0))   # M3 insert
    return s.cut(union(*cuts))


EAR_RELIEF = TRI - 0.4      # 45 deg cut on the inboard corners of the hinge barrel


def lower_wishbone():
    return _wishbone(P.ARM_LO_L, P.ARM_LO_RECT, lug=True)


def upper_wishbone():
    return _wishbone(P.ARM_UP_L, P.ARM_UP_RECT, lug=False)
