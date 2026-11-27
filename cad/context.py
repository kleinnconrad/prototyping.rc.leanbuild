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
    p0, p1 = (P.DONOR_CVD_IN_X, 0, P.Z_AX), (P.HINGE_X + P.ARM_LO_L - 4, 0, P.Z_AX + 2)
    return mirror_x(union(cyl2(p0, p1, 4.0), sphere(p0, 7.5), sphere(p1, 9.5)))


def pins():
    oy = P.OUT_Y
    s = union(cyl("y", (P.HINGE_X, P.Z_LO), P.PIN_D / 2 - 0.02, -oy - 3, oy + 3),
              cyl("y", (P.HINGE_X, P.Z_UP), P.PIN_D / 2 - 0.02, -oy - 3, oy + 3),
              cyl("y", (P.HINGE_X + P.SHOCK_RUN, P.Z_LO), 1.5, -P.CAV_Y - 2, P.CAV_Y + 2))   # shock cross pin
    return mirror_x(s)


def bolts():
    x, y = P.BOLTS[0]
    z1 = P.Z_TOP + P.T_BRACE + 5
    s = cyl("z", (x, y), 2.0, 0.3, z1).union(
        wp(cq.Workplane("XY").polygon(6, 8.0).extrude(3.2).val()).translate((x, y, z1 - 4.2)))
    s = s.union(s.mirror("YZ"))
    return s.union(s.mirror("XZ"))


def wishbone(length, z, nose):
    """placeholder: two straight legs between the ears, a tapered nose, one ball joint"""
    hx, y0, y1 = P.HINGE_X, P.CAV_Y - P.BOSS_W, P.CAV_Y
    xs = hx + length - nose                       # where the straight legs end
    xb = hx + length
    leg = box(hx, xs, y0, y1, z - 4, z + 4).union(cyl("y", (hx, z), P.BOSS_R, y0 + 0.2, y1 - 0.2))
    s = union(leg, leg.mirror("XZ"),
              prism("xy", [(xs, y1), (xs, -y1), (xb + 8, -8), (xb + 8, 8)], z - 4, z + 4),
              cyl("z", (xb, 0), 8, z - 4, z + 4))
    s = s.cut(prism("xy", [(xs - 8, y0), (xs - 8, -y0), (xb - 9, -7), (xb - 9, 7)], z - 5, z + 5))
    return mirror_x(s.cut(cyl("y", (hx, z), P.PIN_D / 2, -y1 - 1, y1 + 1)))


def wishbones():
    return wishbone(P.ARM_LO_L, P.Z_LO, 12.0).union(wishbone(P.ARM_UP_L, P.Z_UP, 16.0))


def shocks():
    """body, spring, rod + eyes: upper eye on the upper hinge pin, lower eye on the cross pin"""
    y = P.SHOCK_Y
    a, b = Vector(P.HINGE_X, y, P.Z_UP), Vector(P.HINGE_X + P.SHOCK_RUN, y, P.Z_LO)
    d = (b - a).normalized()
    body = cyl2((a + d * 8).toTuple(), (a + d * 48).toTuple(), P.DONOR_SHOCK_BODY_R)
    spring = cyl2((a + d * 18).toTuple(), (b - d * 11).toTuple(), P.DONOR_SHOCK_SPRING_R).cut(
        cyl2((a + d * 17).toTuple(), (b - d * 10).toTuple(), P.DONOR_SHOCK_SPRING_R - 2.2))
    rod = union(cyl2((a + d * 4).toTuple(), (b - d * 4).toTuple(), 2.0),
                cyl("y", (a.x, a.z), 5.0, y - 4, y + 4).cut(cyl("y", (a.x, a.z), P.PIN_D / 2, y - 5, y + 5)),
                cyl("y", (b.x, b.z), 4.5, y - 3.5, y + 3.5).cut(cyl("y", (b.x, b.z), 1.5, y - 5, y + 5)))
    return mirror_x(body), mirror_x(spring), mirror_x(rod)
