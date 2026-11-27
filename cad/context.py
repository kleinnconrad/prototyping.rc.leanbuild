"""Context geometry (nothing here is manufactured): ARRMA donor parts, pins, bolts and PLACEHOLDER wishbones
that only show how the shock sits between the hinge pins."""
import math
from cqkit import *
import params as P

C = (0, P.Z_AX)


def ring(axis, c, od, idd, a, b):
    return cyl(axis, c, od / 2, a, b).cut(cyl(axis, c, idd / 2, a - 1, b + 1))


def diff_unit():
    cx = P.DONOR_DIFF_CASE_X
    rx0, rx1 = P.DONOR_RING_X
    gear = wp(cq.Solid.makeCone(P.DONOR_RING_R, P.DONOR_RING_R - 5, rx1 - rx0, Vector(rx1, 0, P.Z_AX), Vector(-1, 0, 0)))
    py0, py1 = P.DONOR_PINION_Y
    pin = wp(cq.Solid.makeCone(P.DONOR_PINION_R, P.DONOR_PINION_R - 3.5, py1 - py0, Vector(0, py0, P.Z_AX), AX["y"]))
    return union(
        cyl("x", C, P.DONOR_DIFF_CASE_R, -cx, cx), gear,
        mirror_x(cyl("x", C, P.DONOR_DIFF_BRG[0] / 2, cx, P.DONOR_OUT_CUP_X[0])),
        mirror_x(cyl("x", C, P.DONOR_OUT_CUP_R, *P.DONOR_OUT_CUP_X)),
        pin, cyl("y", C, P.DONOR_PIN_BRG[0] / 2, P.DONOR_IN_CUP_Y[1], py0),
        cyl("y", C, P.DONOR_IN_CUP_R, *P.DONOR_IN_CUP_Y),
    )


def bearings():
    idd, od, w = P.DONOR_DIFF_BRG
    x0 = P.DONOR_DIFF_BRG_X
    s = mirror_x(ring("x", C, od, idd, x0, x0 + w))
    idd, od, w = P.DONOR_PIN_BRG
    for yc in P.DONOR_PIN_BRG_Y:
        s = s.union(ring("y", C, od, idd, yc - w / 2, yc + w / 2))
    return s


def driveshafts():
    """inner joint in the outdrive cup -> outer joint on the kingpin line at axle height"""
    t = (P.AXLE_Z - P.Z_LO) / (P.Z_UP - P.Z_LO)
    p0, p1 = (P.DONOR_CVD_IN_X, 0, P.Z_AX), (P.KP_LO_X + t * (P.KP_UP_X - P.KP_LO_X), 0, P.AXLE_Z)
    return mirror_x(union(cyl2(p0, p1, 4.0), sphere(p0, 7.5), sphere(p1, 9.5)))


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
    """point on the kingpin axis and its direction (lower ball joint -> upper ball joint)"""
    a, b = Vector(P.KP_LO_X, 0, P.Z_LO), Vector(P.KP_UP_X, 0, P.Z_UP)
    return a, (b - a).normalized()


def wheel():
    """tyre and rim (x > 0 side), straight ahead"""
    d, w = P.DONOR_TYRE
    x0, c = P.WHEEL_IN_X, (0, P.AXLE_Z)
    r_rim = P.DONOR_RIM_OD / 2
    tyre = cyl("x", c, d / 2, x0, x0 + w).edges().fillet(5).cut(cyl("x", c, r_rim, x0 - 1, x0 + w + 1))
    rim = ring("x", c, 2 * r_rim, 2 * r_rim - 7, x0, x0 + w).union(
        ring("x", c, 2 * r_rim - 6, 12.0, P.WHEEL_X - 3, P.WHEEL_X + 1))
    return tyre, rim
