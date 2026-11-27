"""Context geometry (nothing here is manufactured): diff, driveshafts, axles, pivot balls, pins, bolts, shocks,
wheels. All shapes are simple envelopes."""
import math
from cqkit import *
import params as P

C = (0, P.Z_AX)


def ring(axis, c, od, idd, a, b):
    return cyl(axis, c, od / 2, a, b).cut(cyl(axis, c, idd / 2, a - 1, b + 1))


def diff_unit():
    """diff case, 42T ring gear, outdrives with joint cups, pinion with input cup (T410R dimensions)"""
    cx = P.CAV_X
    rx0, rx1 = P.RING_X
    gear = wp(cq.Solid.makeCone(P.RING_OD / 2, P.RING_OD / 2 - 2.5, rx1 - rx0, Vector(rx1, 0, P.Z_AX), Vector(-1, 0, 0)))
    py0, py1 = P.PINION_Y
    pin = wp(cq.Solid.makeCone(P.PINION_OD / 2, P.PINION_OD / 2 - 2.0, py1 - py0, Vector(0, py0, P.Z_AX), AX["y"]))
    cup_x = P.CVD_IN_X + P.CUP_L / 2
    return union(
        cyl("x", C, P.DIFF_CASE_R, -cx, cx), gear,
        mirror_x(cyl("x", C, P.DIFF_BRG[0] / 2, cx, cup_x)),                   # outdrive + joint cup (10 mm)
        pin, cyl("y", C, P.PIN_BRG[0] / 2, P.PIN_END_Y, py0),
        cyl("y", C, P.CUP_D / 2, P.PIN_END_Y - P.CUP_L - 0.5, P.PIN_END_Y - 0.5),   # input cup
    )


def bearings():
    idd, od, w = P.DIFF_BRG
    s = mirror_x(ring("x", C, od, idd, P.CAV_X, P.CAV_X + w))
    idd, od, w = P.PIN_BRG
    y1 = P.PIN_SEAT_Y - w
    s = s.union(ring("y", C, od, idd, y1, P.PIN_SEAT_Y))
    return s.union(ring("y", C, od, idd, y1 - P.PIN_RIB[0] - w, y1 - P.PIN_RIB[0]))


def cvd_points():
    return (P.CVD_IN_X, 0, P.Z_AX), (P.KP_AXLE_X, 0, P.AXLE_Z)


def driveshafts():
    """3 mm driveshaft with 6 mm end balls: outdrive cup -> joint cup of the axle, on the kingpin axis (x > 0 side)"""
    p0, p1 = cvd_points()
    return union(cyl2(p0, p1, P.CVD_D / 2), sphere(p0, P.CVD_BALL_D / 2), sphere(p1, P.CVD_BALL_D / 2))


def axle():
    """stub axle with joint cup, hex hub and wheel nut (x > 0 side); steers with the knuckle"""
    c = (0, P.AXLE_Z)
    x0, x1 = P.KN_BRG_X, P.KN_BRG_X + P.KN_BARREL_L
    af, hw = P.DONOR_HEX
    hexhub = wp(cq.Workplane("YZ").polygon(6, af / math.cos(math.pi / 6)).extrude(hw).val()).translate((x1, 0, P.AXLE_Z))
    return union(cyl("x", c, P.CUP_D / 2, P.KP_AXLE_X - P.CUP_L / 2, x0),
                 cyl("x", c, P.DONOR_HUB_BRG[0] / 2, x0, x1 + hw + 14), hexhub)


def hub_bearings():
    idd, od, w = P.DONOR_HUB_BRG
    c = (0, P.AXLE_Z)
    x0, x1 = P.KN_BRG_X, P.KN_BRG_X + P.KN_BARREL_L
    return ring("x", c, od, idd, x0, x0 + w).union(ring("x", c, od, idd, x1 - w, x1))


def pivot_balls():
    """10 mm balls on vertical M4 studs (x > 0 side): above the lower wishbone, below the upper wishbone"""
    r, t2 = P.BALL_D / 2 - 0.03, P.ARM_T / 2
    lo = union(sphere((P.KP_LO_X, 0, P.BALL_LO_Z), r),
               cyl("z", (P.KP_LO_X, 0), 2.0, P.Z_LO - t2 - 4, P.BALL_LO_Z),
               cyl("z", (P.KP_LO_X, 0), 3.5, P.Z_LO + t2, P.Z_LO + t2 + 1.5))          # collar on the arm
    up = union(sphere((P.KP_UP_X, 0, P.BALL_UP_Z), r),
               cyl("z", (P.KP_UP_X, 0), 2.0, P.BALL_UP_Z, P.Z_UP + t2 + 4),
               cyl("z", (P.KP_UP_X, 0), 3.5, P.Z_UP - t2 - 1.5, P.Z_UP - t2))
    return lo.union(up)


Y_PIN_END = P.SHOCK_Y + 8.0                 # front end of the prolonged pins


def pins():
    """lower hinge pin, prolonged upper hinge pin, prolonged shock cross pin; spacer sleeves next to the shock eyes"""
    oy, r = P.OUT_Y, P.PIN_D / 2 - 0.02
    xc = P.HINGE_X + P.SHOCK_RUN
    s = union(cyl("y", (P.HINGE_X, P.Z_LO), r, -oy - 3, oy + 3),
              cyl("y", (P.HINGE_X, P.Z_UP), r, -oy - 3, Y_PIN_END),
              cyl("y", (xc, P.Z_LO), r, -P.ARM_Y - 3, Y_PIN_END),
              ring("y", (P.HINGE_X, P.Z_UP), 8.0, P.PIN_D, oy + 0.1, P.SHOCK_Y - 4.1),      # sleeve
              ring("y", (xc, P.Z_LO), 8.0, P.PIN_D, P.LUG_Y + 0.1, P.SHOCK_Y - 3.6))
    return mirror_x(s)


def bolts():
    x, y = P.BOLTS[0]
    z1 = P.Z_TOP + P.T_BRACE + 5
    s = cyl("z", (x, y), 2.0, 0.3, z1).union(
        wp(cq.Workplane("XY").polygon(6, 8.0).extrude(3.2).val()).translate((x, y, z1 - 4.2)))
    s = s.union(s.mirror("YZ"))
    return s.union(s.mirror("XZ"))


def shock_points():
    y = P.SHOCK_Y
    return Vector(P.HINGE_X, y, P.Z_UP), Vector(P.HINGE_X + P.SHOCK_RUN, y, P.Z_LO)


def shocks():
    """body, spring, rod + eyes (x > 0 side): upper eye on the prolonged upper hinge pin, lower eye on the
    prolonged cross pin, both in front of the housing"""
    y = P.SHOCK_Y
    a, b = shock_points()
    d = (b - a).normalized()
    body = cyl2((a + d * 8).toTuple(), (a + d * 48).toTuple(), P.DONOR_SHOCK_BODY_R)
    spring = cyl2((a + d * 18).toTuple(), (b - d * 11).toTuple(), P.DONOR_SHOCK_SPRING_R).cut(
        cyl2((a + d * 17).toTuple(), (b - d * 10).toTuple(), P.DONOR_SHOCK_SPRING_R - 2.2))
    rod = union(cyl2((a + d * 4).toTuple(), (b - d * 4).toTuple(), 2.0),
                cyl("y", (a.x, a.z), 5.0, y - 4, y + 4).cut(cyl("y", (a.x, a.z), P.PIN_D / 2, y - 5, y + 5)),
                cyl("y", (b.x, b.z), 4.5, y - 3.5, y + 3.5).cut(cyl("y", (b.x, b.z), P.PIN_D / 2, y - 5, y + 5)))
    return body, spring, rod


def kingpin():
    """point on the kingpin axis and its direction (lower pivot ball -> upper pivot ball)"""
    a, b = Vector(P.KP_LO_X, 0, P.BALL_LO_Z), Vector(P.KP_UP_X, 0, P.BALL_UP_Z)
    return a, (b - a).normalized()


def wheel():
    """tyre and rim (x > 0 side), straight ahead; the wheel disc sits on the outer face of the hex"""
    d, w = P.DONOR_TYRE
    x0, c = P.WHEEL_IN_X, (0, P.AXLE_Z)
    r_rim = P.DONOR_RIM_OD / 2
    xd = P.KN_BRG_X + P.KN_BARREL_L + P.DONOR_HEX[1]
    tyre = cyl("x", c, d / 2, x0, x0 + w).edges().fillet(5).cut(cyl("x", c, r_rim, x0 - 1, x0 + w + 1))
    rim = ring("x", c, 2 * r_rim, P.RIM_ID, x0, x0 + w).union(ring("x", c, P.RIM_ID + 1, P.DONOR_HUB_BRG[0], xd, xd + 4))
    return tyre, rim
