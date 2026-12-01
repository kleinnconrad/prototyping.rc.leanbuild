"""Centre section: spool housing with motor mount (MJF PA12 or CNC milled 6061), closed by the carbon top brace,
standing on the carbon chassis plate (both plates: chassis.py). Same principles as the front bulkhead:

- rectangular walls, open at the top and at the bottom; chassis plate and top brace close the housing,
- the spool bearings sit in the front and rear wall, each under a bearing cap in a pocket of the wall. The caps
  are the SAME part as on the front bulkhead and the top brace clamps them (same height Z_TOP),
- the wall at the spur gear continues sideways as the motor plate, with a stabilising rectangle at its foot on
  both sides of the motor. The motor slides sideways in three long slots to set the gear mesh (pinion range
  PINION_T),
- the side toward the motor is open: the pinion reaches the spur gear there,
- M3 countersunk screws from below, M3 screws from the top through brace and caps,
- every outer edge chamfered, a stabilising triangle in every inside corner.

Coordinates: spool axis = y axis at height Z_AX, origin = spool centre, motor at x < 0. Everything is built in spool
coordinates (+y = the spur side, P.SPOOL) and mirrored into the car by `car` (Conrad: the spool turned end for end,
SPOOL_FLIP: the spur side and the motor plate at the rear, the motor behind the rear wall, its shaft forward).
"""
import math
from cqkit import *
import params as P
import bulkhead as B
import context as CX

Z0 = P.T_PLATE
C0 = P.SPOOL_BRG                        # inner face of the bearing walls (|y|): the bearings of the ARRMA spool
O0 = C0 + P.WALL_X                      # outer face; the walls are as thick as those of the diff housing
DC = C0 - P.CAV_X                       # the shared seat, cap pocket and cap sit this much further out than in
                                        # the diff housing
XL, XR, XC = P.MOTOR_PLATE_X, P.MID_OUT_X, P.MID_CAV_X


def car(w):
    """a shape in spool coordinates -> car coordinates (mirrored in y when the spool is turned)"""
    return w.mirror("XZ") if P.SF < 0 else w


def rot(w, deg=90):
    """turn a shape of the front bulkhead (diff axis along x) to the spool axis (along y)"""
    return w.rotate((0, 0, 0), (0, 0, 1), deg)


def both_walls(w):
    """a feature of the +x wall of the bulkhead on the front and on the rear wall of the spool housing"""
    w = w.translate((DC, 0, 0))
    return rot(w, 90).union(rot(w, -90))


def foot_blocks():
    fw, fd, fh = P.FOOT
    return [(XL, XL + fw), (XR - fw - 6.0, XR)], O0 + fd, Z0 + fh


def housing():
    zt, e = P.Z_TOP, 2.0
    feet, fy, fz = foot_blocks()
    s = union(
        chbox(XL, XR, C0, O0, Z0, zt),                                         # front wall + motor plate
        chbox(-XC, XR, -O0, -C0, Z0, zt),                                      # rear wall
        chbox(XC, XR, -C0 - e, C0 + e, Z0, zt),                                # side wall
        tri_prism("z", (XC, C0), (-1, -1), TRI - 0.5, Z0, zt),                 # triangles in the cavity corners
        tri_prism("z", (XC, -C0), (-1, 1), TRI - 0.5, Z0, zt),
    )
    tt = P.FOOT[1] - 4.0
    above = lambda x0, x1: prism("yz", [(O0 - 3, fz + tt + 3), (O0 + tt + 3, fz - 3), (O0 + tt + 3, fz + tt + 9),   # noqa: E731
                                        (O0 - 3, fz + tt + 9)], x0, x1)
    for (x0, x1), xi, sx in zip(feet, (feet[0][1], feet[1][0]), (1, -1)):      # stabilising rectangles at the foot
        s = s.union(chbox(x0, x1, O0 - e, fy, Z0, fz))                         # of the motor plate ...
        s = s.union(tri_prism("x", (O0, fz), (1, 1), tt, x0, x1))              # ... each with its triangle
        side = tri_prism("z", (xi, O0), (sx, 1), TRI, Z0, fz + tt, ends="a")   # ... and one in the corner beside it
        s = s.union(side.cut(above(xi - 5, xi + 5)))
    s = s.cut(both_walls(B.cap_pocket())).union(both_walls(B.cap_pocket_triangles()))
    hp = P.MOTOR_BOLT_PITCH / 2
    (xa, xb), za = P.MOTOR_X, P.Z_AX
    cuts = [
        both_walls(B.bearing_bore()),
        both_walls(chole("x", (0, za), P.DIFF_LIP_D / 2, P.DIFF_LIP_X, P.OUT_X, ca=0)),  # lead-in at the outer faces
        both_walls(B.cap_insert_hole_pair()),
        chslot_y(xa, xb, za, P.MOTOR_BOSS_D / 2, C0, O0),                              # motor shaft
        chslot_y(xa, xb, za + hp, P.MOTOR_BOLT_D / 2, C0, O0),                         # 2 x M3
        chslot_y(xa, xb, za - hp, P.MOTOR_BOLT_D / 2, C0, O0),
        # the screw heads are sunk into the plate: big pinions run right behind it
        chslot_y(xa, xb, za + hp, P.MOTOR_HEAD_D / 2, C0, C0 + P.MOTOR_HEAD_SINK, ends="a"),
        chslot_y(xa, xb, za - hp, P.MOTOR_HEAD_D / 2, C0, C0 + P.MOTOR_HEAD_SINK, ends="a"),
    ]
    cuts += [chole("z", p, P.INSERT_D / 2, Z0, Z0 + P.INSERT_L, cb=0) for p in P.MID_BASE_SCREWS]
    cuts += [chole("z", p, P.INSERT_D / 2, zt - P.INSERT_L, zt, ca=0) for p in P.MID_BRACE_SCREWS]
    return car(s.cut(union(*cuts)))


def cap_screws():
    x, y = P.CAP_SCREWS[0]              # bulkhead: (along the axis, across) -> here (across, along the axis)
    return [(sx * y, sy * (x + DC)) for sx in (1, -1) for sy in (1, -1)]


# ---------------------------------------------------------------- context (not manufactured)
def spool():
    """ARRMA spool ARA311070 with the 34T spool gear ARA310944: long rear outdrive (the shaft), spacers, gear hub,
    front outdrive (sections from P.SPOOL)"""
    c = (0, P.Z_AX)
    spur = spur_gear("y", c, P.SPUR_T, P.SPUR_MOD, *P.SPUR_Y, phase=math.pi - math.pi / P.SPUR_T)   # a gap faces the pinion
    (yr, yf), b = P.SPOOL_JOINT_S, P.BONE_C[2]
    cups = CX.cup_cut("y", c, yr, P.SPOOL[0][0], b).union(CX.cup_cut("y", c, yf, P.SPOOL[-1][1], b))   # slotted cups
    return car(union(*[cyl("y", c, d / 2, s0, s1) for s0, s1, d in P.SPOOL], spur).cut(cups))


def spool_bearings():
    idd, od, w = P.DIFF_BRG
    c = (0, P.Z_AX)
    r = lambda a, b: cyl("y", c, od / 2, a, b).cut(cyl("y", c, idd / 2, a - 1, b + 1))   # noqa: E731
    return r(C0, C0 + w).union(r(-C0 - w, -C0))


def dogbones():
    """ends of the two centre dogbones (ARAC4032) in the cups of the spool"""
    c, (yr, yf) = (0, P.Z_AX), P.SPOOL_JOINT_S
    _l, d, b = P.BONE_C
    return car(union(cyl("y", c, d / 2, yf, yf + 45), cyl("y", c, d / 2, yr - 45, yr),
                     CX.ball((0, yf, P.Z_AX), (0, 1, 0), b), CX.ball((0, yr, P.Z_AX), (0, 1, 0), b)))


def motor(teeth=P.PINION_NOM, can_d=P.MOTOR_D, can_l=P.MOTOR_L):
    """motor can + shaft with pinion for a given pinion (and can size)"""
    x = -(P.SPUR_R + teeth * P.SPUR_MOD / 2)
    c = (x, P.Z_AX)
    can = cyl("y", c, can_d / 2, O0, O0 + can_l).edges().chamfer(2.0)
    drive = cyl("y", c, P.MOTOR_SHAFT_D / 2, P.SPUR_Y[0], O0).union(
        spur_gear("y", c, teeth, P.SPUR_MOD, *P.SPUR_Y))                       # pinion: a tooth faces the spur gear
    hp = P.MOTOR_BOLT_PITCH / 2
    rs = P.MOTOR_BOLT_D / 2 - 0.2
    bolts = union(*[cyl("y", (x, P.Z_AX + s * hp), rs, C0 + 0.3, O0 + 6).union(
        cyl("y", (x, P.Z_AX + s * hp), P.MOTOR_HEAD_D / 2 - 0.25, C0 + 0.3, C0 + P.MOTOR_HEAD_SINK)) for s in (1, -1)])
    return car(can), car(drive), car(bolts)


def screws():
    zt = P.Z_TOP + P.T_BRACE
    out = [cyl("z", p, 1.5, 0.2, P.T_PLATE + P.INSERT_L - 0.5) for p in P.MID_BASE_SCREWS]
    out += [cyl("z", p, 1.5, zt - P.CAP_SCREW_L, zt).union(cyl("z", p, 2.7, zt, zt + 3.0)) for p in cap_screws()]
    out += [cyl("z", p, 1.5, zt - 9.0, zt).union(cyl("z", p, 2.7, zt, zt + 3.0)) for p in P.MID_BRACE_SCREWS]
    return car(union(*out))
