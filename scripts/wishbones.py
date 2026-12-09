"""Wishbones (MJF PA12): flat plates made of rectangles and triangles.

front, lower: rectangle + triangle, two triangular windows. A tapered lug on the front edge of the rectangle
              carries the ball head screw of the shock.
front, upper: short rectangle + triangle.
Both narrow toward the tip: the knuckle sits inside the wheel, and at full lock the rim swings in beside the tips.
Both end in a block with an M6 thread: the pivot ball is screwed in horizontally, as on the ARRMA arms.

rear: the wheel does not steer, so the outer end is a second hinge. The rear wishbones follow the front ones:
      the same full-width rectangles, then they narrow to a slim tip. The tip is a short hinge barrel that sits
      between the two pin eyes of the hub carrier. The lower one has the same shock lug as at the front.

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
    """rect = length of the full-width rectangle; from there the wishbone narrows to the block of the tip.
    tip_y = position of the pivot ball across the wishbone: with caster the lower ball sits in front of the
    middle, the upper one behind it"""
    ln, ty, tz, tl, tc = P.ARM_L, P.TIP_Y, P.TIP_Z, P.TIP_L, P.TIP_CUT
    raw = Polygon([(0, W), (rect, W), (ln - tl, tip_y + ty), (ln, tip_y + ty), (ln, tip_y - ty), (ln - tl, tip_y - ty),
                   (rect, -W), (0, -W)])
    outline = raw
    x1 = ln - tl - RIM / 2
    if lug:
        r, lw, ly = P.SHOCK_RUN, P.LUG_W, P.LUG_Y                              # shock lug: wide foot, narrow seat
        outline = raw.union(Polygon([(r - lw - 9, W - 1), (r + lw, W - 1), (r + lw - 3, ly), (r - lw + 3, ly)]))
    plate = bevel2d(outline, 1.5, TRI).difference(_windows(raw, P.BOSS_R + 3.5, x1, diagonal=lug))
    s = union(
        extrude2d(plate, -T2, T2, CH),                                         # plate
        chcyl("y", (0, 0), P.BOSS_R, -W, W),                                   # hinge barrel
        prism("yz", [(tip_y + sy * y, z) for sy, y, z in (
            (1, ty, tz - tc), (1, ty - tc, tz), (-1, ty - tc, tz), (-1, ty, tz - tc), (-1, ty, tc - tz), (-1, ty - tc, -tz),
            (1, ty - tc, -tz), (1, ty, tc - tz))], ln - tl, ln).edges().chamfer(CH),   # block for the pivot ball thread:
                                                                               # its long edges cut off (TIP_CUT)
        tri_prism("y", (ln - tl, T2), (-1, 1), tz - T2, tip_y - ty + tc, tip_y + ty - tc),   # triangles: block <-> plate
        tri_prism("y", (ln - tl, -T2), (-1, -1), tz - T2, tip_y - ty + tc, tip_y + ty - tc),
    )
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
    return _wishbone(P.ARM_LO_RECT, lug=True, tip_y=P.BALL_Y_LO)


def upper_wishbone():
    return _wishbone(P.ARM_UP_RECT, lug=False, tip_y=P.BALL_Y_UP)


def _rear_wishbone(rect, lug):
    """rect = length of the full-width rectangle (x = 0: hinge barrel in the housing); from there the wishbone
    narrows to its tip, a hinge barrel between the pin eyes of the hub carrier (x = REAR_ARM_L)"""
    ln, br, wt, tl = P.REAR_ARM_L, P.BOSS_R, P.REAR_TIP_Y, P.REAR_TIP_L
    raw = Polygon([(0, W), (rect, W), (ln - tl, wt), (ln, wt), (ln, -wt), (ln - tl, -wt), (rect, -W), (0, -W)])
    outline = raw
    if lug:                                         # the lug of the front wishbone, at the same place (same shock
        r, lw, ly = P.SHOCK_RUN, P.LUG_W, P.LUG_Y   # geometry); its outboard foot ends where the tip begins
        outline = raw.union(Polygon([(r - lw - 9, W - 1), (min(r + lw, ln - tl), W - 1), (r + lw - 3, ly), (r - lw + 3, ly)]))
    # the windows end a frame member before the tip
    plate = bevel2d(outline, 1.5, TRI).difference(_windows(raw, br + 3.5, ln - tl - RIM - 0.5, diagonal=lug))
    s = union(extrude2d(plate, -T2, T2, CH),
              chcyl("y", (0, 0), br, -W, W), chcyl("y", (ln, 0), br, -wt, wt))   # hinge barrels
    cuts = [chole("y", (0, 0), P.PIN_D / 2, -W, W), chole("y", (ln, 0), P.PIN_D / 2, -wt, wt),
            # the inboard corners make room for the stabilising triangles at the ears of the housing
            edge_cut("z", (-br, W), (1, -1), EAR_RELIEF, -br - 1, br + 1),
            edge_cut("z", (-br, -W), (1, 1), EAR_RELIEF, -br - 1, br + 1)]
    if lug:
        cuts.append(chole("y", (P.SHOCK_RUN, 0), P.INSERT_D / 2, P.LUG_Y - P.INSERT_L - 1, P.LUG_Y, ca=0))   # M3 insert
    return s.cut(union(*cuts))


def rear_lower_wishbone():
    return _rear_wishbone(P.ARM_LO_RECT, lug=True)


def rear_upper_wishbone():
    return _rear_wishbone(P.ARM_UP_RECT, lug=False)
