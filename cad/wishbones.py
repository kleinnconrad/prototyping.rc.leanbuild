"""Wishbones (MJF PA12): flat plates made of rectangles and triangles.

lower wishbone: one rectangle with two triangular windows.
                A tapered lug on the front edge carries the ball head screw of the shock.
upper wishbone: short rectangle + triangle.
Both end in a block with an M6 thread: the pivot ball is screwed in horizontally, as on the ARRMA arms.
Both are symmetric about their mid plane, so the same part fits left and right (turned over).

Part coordinates: hinge axis = y axis, tip face at x = ARM_L, +y = front of the car.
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


def _wishbone(rect, lug):
    """rect = length of the full-width rectangle; the lower wishbone (lug) is rectangular over its whole length"""
    ln, ty, tz, tl = P.ARM_L, P.TIP_Y, P.TIP_Z, P.TIP_L
    if lug:
        raw = Polygon([(0, W), (ln, W), (ln, -W), (0, -W)])
        r, lw, ly = P.SHOCK_RUN, P.LUG_W, P.LUG_Y                              # shock lug: wide foot, narrow seat
        outline = raw.union(Polygon([(r - lw - 9, W - 1), (r + lw, W - 1), (r + lw - 3, ly), (r - lw + 3, ly)]))
        x1 = ln - tl - RIM / 2
    else:
        raw = Polygon([(0, W), (rect, W), (ln - tl, ty), (ln, ty), (ln, -ty), (ln - tl, -ty), (rect, -W), (0, -W)])
        outline = raw
        x1 = ln - tl - RIM / 2
    plate = bevel2d(outline, 1.5, TRI).difference(_windows(raw, P.BOSS_R + 3.5, x1, diagonal=lug))
    s = union(
        extrude2d(plate, -T2, T2, CH),                                         # plate
        chcyl("y", (0, 0), P.BOSS_R, -W, W),                                   # hinge barrel
        chbox(ln - tl, ln, -ty, ty, -tz, tz),                                  # block for the pivot ball thread
        tri_prism("y", (ln - tl, T2), (-1, 1), tz - T2, -ty, ty),              # triangles: block <-> plate
        tri_prism("y", (ln - tl, -T2), (-1, -1), tz - T2, -ty, ty),
    )
    if lug:                                                                    # the plate is wider than the block here:
        t, xc = tz - T2, ln - tl / 2                                           # triangles all round = a flat pyramid
        up = frustum("z", (xc, 0), (tl / 2 + t + 2, ty + t + 2), (tl / 2 + CH, ty + CH), T2 - 2, tz - CH)
        s = s.union(up.union(up.mirror("XY")).cut(box(ln, ln + 20, -30, 30, -20, 20)))
        s = s.cut(union(edge_cut("y", (ln, tz), (-1, -1), CH, -ty, ty), edge_cut("y", (ln, -tz), (-1, 1), CH, -ty, ty)))
    cuts = [
        chole("y", (0, 0), P.PIN_D / 2, -W, W),                                # hinge pin
        chole("x", (0, 0), P.BALL_THREAD_D / 2 - 0.5, ln - P.BALL_THREAD_L - 1, ln, ca=0),   # M6 for the pivot ball
        # the inboard corners make room for the stabilising triangles at the ears
        edge_cut("z", (-P.BOSS_R, W), (1, -1), EAR_RELIEF, -P.BOSS_R - 1, P.BOSS_R + 1),
        edge_cut("z", (-P.BOSS_R, -W), (1, 1), EAR_RELIEF, -P.BOSS_R - 1, P.BOSS_R + 1),
    ]
    if lug:
        cuts.append(chole("y", (P.SHOCK_RUN, 0), P.INSERT_D / 2, P.LUG_Y - P.INSERT_L - 1, P.LUG_Y, ca=0))   # M3 insert
    return s.cut(union(*cuts))


EAR_RELIEF = TRI - 0.4      # 45 deg cut on the inboard corners of the hinge barrel


def lower_wishbone():
    return _wishbone(P.ARM_L, lug=True)


def upper_wishbone():
    return _wishbone(P.ARM_UP_RECT, lug=False)
