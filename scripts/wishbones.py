"""Wishbones (MJF PA12): flat plates made of rectangles and triangles.

front, lower: one rectangle with two triangular windows.
              A tapered lug on the front edge carries the ball head screw of the shock.
front, upper: short rectangle + triangle.
Both end in a block with an M6 thread: the pivot ball is screwed in horizontally, as on the ARRMA arms.

rear: the wheel does not steer, so the outer end is a second hinge, the same as the inner one. Both rear
      wishbones are a plain rectangle with a hinge barrel at each end and two triangular windows; the lower one
      has the same shock lug as at the front.

All are symmetric about their mid plane, so the same part fits left and right (turned over).

Part coordinates: hinge axis = y axis, tip face (front) or outer hinge axis (rear) at x = length, +y = shock side.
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


def _wishbone(rect, lug, tip_y=0.0):
    """rect = length of the full-width rectangle; the lower wishbone (lug) is rectangular over its whole length.
    tip_y = position of the pivot ball across the wishbone: with caster the lower ball sits in front of the
    middle, the upper one behind it"""
    ln, ty, tz, tl = P.ARM_L, P.TIP_Y, P.TIP_Z, P.TIP_L
    if lug:
        raw = Polygon([(0, W), (ln, W), (ln, -W), (0, -W)])
        r, lw, ly = P.SHOCK_RUN, P.LUG_W, P.LUG_Y                              # shock lug: wide foot, narrow seat
        outline = raw.union(Polygon([(r - lw - 9, W - 1), (r + lw, W - 1), (r + lw - 3, ly), (r - lw + 3, ly)]))
        x1 = ln - tl - RIM / 2
    else:
        raw = Polygon([(0, W), (rect, W), (ln - tl, tip_y + ty), (ln, tip_y + ty), (ln, tip_y - ty), (ln - tl, tip_y - ty),
                       (rect, -W), (0, -W)])
        outline = raw
        x1 = ln - tl - RIM / 2
    plate = bevel2d(outline, 1.5, TRI).difference(_windows(raw, P.BOSS_R + 3.5, x1, diagonal=lug))
    s = union(
        extrude2d(plate, -T2, T2, CH),                                         # plate
        chcyl("y", (0, 0), P.BOSS_R, -W, W),                                   # hinge barrel
        chbox(ln - tl, ln, tip_y - ty, tip_y + ty, -tz, tz),                   # block for the pivot ball thread
        tri_prism("y", (ln - tl, T2), (-1, 1), tz - T2, tip_y - ty, tip_y + ty),      # triangles: block <-> plate
        tri_prism("y", (ln - tl, -T2), (-1, -1), tz - T2, tip_y - ty, tip_y + ty),
    )
    if lug:                                                                    # the plate is wider than the block here:
        t, xc = tz - T2, ln - tl / 2                                           # triangles all round = a flat pyramid
        up = frustum("z", (xc, tip_y), (tl / 2 + t + 2, ty + t + 2), (tl / 2 + CH, ty + CH), T2 - 2, tz - CH)
        s = s.union(up.union(up.mirror("XY")).cut(box(ln, ln + 20, -30, 30, -20, 20)))
        s = s.cut(union(edge_cut("y", (ln, tz), (-1, -1), CH, tip_y - ty, tip_y + ty),
                        edge_cut("y", (ln, -tz), (-1, 1), CH, tip_y - ty, tip_y + ty)))
    cuts = [
        chole("y", (0, 0), P.PIN_D / 2, -W, W),                                # hinge pin
        chole("x", (tip_y, 0), P.BALL_THREAD_D / 2 - 0.5, ln - P.BALL_THREAD_L - 1, ln, ca=0),   # M6 for the pivot ball
        # the inboard corners make room for the stabilising triangles at the ears
        edge_cut("z", (-P.BOSS_R, W), (1, -1), EAR_RELIEF, -P.BOSS_R - 1, P.BOSS_R + 1),
        edge_cut("z", (-P.BOSS_R, -W), (1, 1), EAR_RELIEF, -P.BOSS_R - 1, P.BOSS_R + 1),
    ]
    if lug:
        cuts.append(chole("y", (P.SHOCK_RUN, 0), P.INSERT_D / 2, P.LUG_Y - P.INSERT_L - 1, P.LUG_Y, ca=0))   # M3 insert
    return s.cut(union(*cuts))


EAR_RELIEF = TRI + 0.4      # 45 deg cut on the corners of the hinge barrels: they stay clear of the triangles at
                            # the ears over the whole suspension travel (the cut turns with the wishbone)


def lower_wishbone():
    return _wishbone(P.ARM_L, lug=True, tip_y=P.BALL_Y_LO)


def upper_wishbone():
    return _wishbone(P.ARM_UP_RECT, lug=False, tip_y=P.BALL_Y_UP)


def _rear_wishbone(lug):
    """rectangle with a hinge barrel at each end (x = 0: housing, x = REAR_ARM_L: hub carrier)"""
    ln, br = P.REAR_ARM_L, P.BOSS_R
    raw = Polygon([(0, W), (ln, W), (ln, -W), (0, -W)])
    outline = raw
    if lug:                                         # the lug of the front wishbone, at the same place (same shock
        r, lw, ly = P.SHOCK_RUN, P.LUG_W, P.LUG_Y   # geometry); its outboard foot stays clear of the ear of the carrier
        xo = min(r + lw, ln - P.HC_EAR - 1.5 - TRI)
        outline = raw.union(Polygon([(r - lw - 9, W - 1), (xo, W - 1), (r + lw - 3, ly), (r - lw + 3, ly)]))
    plate = bevel2d(outline, 1.5, TRI).difference(_windows(raw, br + 3.5, ln - br - 3.5, diagonal=True))
    s = union(extrude2d(plate, -T2, T2, CH),
              chcyl("y", (0, 0), br, -W, W), chcyl("y", (ln, 0), br, -W, W))   # hinge barrels
    cuts = [chole("y", (0, 0), P.PIN_D / 2, -W, W), chole("y", (ln, 0), P.PIN_D / 2, -W, W)]
    for x, sx in ((-br, 1), (ln + br, -1)):         # the corners make room for the triangles at the ears
        cuts += [edge_cut("z", (x, W), (sx, -1), EAR_RELIEF, -br - 1, br + 1),
                 edge_cut("z", (x, -W), (sx, 1), EAR_RELIEF, -br - 1, br + 1)]
    if lug:
        cuts.append(chole("y", (P.SHOCK_RUN, 0), P.INSERT_D / 2, P.LUG_Y - P.INSERT_L - 1, P.LUG_Y, ca=0))   # M3 insert
    return s.cut(union(*cuts))


def rear_lower_wishbone():
    return _rear_wishbone(lug=True)


def rear_upper_wishbone():
    return _rear_wishbone(lug=False)
