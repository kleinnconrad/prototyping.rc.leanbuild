"""Centre section: spool housing with motor mount (MJF PA12 or metal print), closed by a carbon top brace,
standing on the carbon chassis plate. Same principles as the front bulkhead:

- rectangular walls, open at the top and at the bottom; chassis plate and top brace close the housing,
- the spool bearings sit in the front and rear wall, each under a bearing cap in a pocket of the wall. The caps
  are the SAME part as on the front bulkhead and the top brace clamps them (same height Z_TOP),
- the front wall continues sideways as the motor plate, with a stabilising rectangle at its foot on both sides
  of the motor. The motor slides sideways in three long slots to set the gear mesh (pinion range PINION_T),
- the side toward the motor is open: the pinion reaches the spur gear there,
- M3 countersunk screws from below, M3 screws from the top through brace and caps,
- every outer edge chamfered, a stabilising triangle in every inside corner.

Coordinates: spool axis = y axis at height Z_AX, origin = spool centre, +y = front of the car, motor at x < 0.
"""
from shapely.geometry import Polygon
from cqkit import *
import params as P
import bulkhead as B

Z0 = P.T_PLATE
C0, O0 = P.CAV_X, P.OUT_X               # inner / outer face of the bearing walls (|y|)
XL, XR, XC = P.MOTOR_PLATE_X, P.MID_OUT_X, P.MID_CAV_X


def rot(w, deg=90):
    """turn a shape of the front bulkhead (diff axis along x) to the spool axis (along y)"""
    return w.rotate((0, 0, 0), (0, 0, 1), deg)


def both_walls(w):
    """a feature of the +x wall of the bulkhead on the front and on the rear wall of the spool housing"""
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
        rot(B.bearing_bores()),
        both_walls(chole("x", (0, za), P.DIFF_LIP_D / 2, P.DIFF_LIP_X, O0, ca=0)),     # lead-in at the outer faces
        rot(B.cap_insert_holes()),
        chslot_y(xa, xb, za, P.MOTOR_BOSS_D / 2, C0, O0),                              # motor shaft
        chslot_y(xa, xb, za + hp, P.MOTOR_BOLT_D / 2, C0, O0),                         # 2 x M3
        chslot_y(xa, xb, za - hp, P.MOTOR_BOLT_D / 2, C0, O0),
        # the screw heads are sunk into the plate: big pinions run right behind it
        chslot_y(xa, xb, za + hp, P.MOTOR_HEAD_D / 2, C0, C0 + P.MOTOR_HEAD_SINK, ends="a"),
        chslot_y(xa, xb, za - hp, P.MOTOR_HEAD_D / 2, C0, C0 + P.MOTOR_HEAD_SINK, ends="a"),
    ]
    cuts += [chole("z", p, P.INSERT_D / 2, Z0, Z0 + P.INSERT_L, cb=0) for p in P.MID_BASE_SCREWS]
    cuts += [chole("z", p, P.INSERT_D / 2, zt - P.INSERT_L, zt, ca=0) for p in P.MID_BRACE_SCREWS]
    return s.cut(union(*cuts))


def cap_screws():
    x, y = P.CAP_SCREWS[0]              # bulkhead: (along the axis, across) -> here (across, along the axis)
    return [(sx * y, sy * x) for sx in (1, -1) for sy in (1, -1)]


def brace_2d():
    """C-shaped top brace: front strip over front wall and motor plate, side, rear strip. The open middle shows
    spur gear and pinion from above."""
    yo, yi, xo = O0 + 3.5, C0 - 2.0, XC - 4.0
    outline = Polygon([(XL, yo), (XR, yo), (XR, -yo), (-XC, -yo), (-XC, -yi), (xo, -yi), (xo, yi), (XL, yi)])
    return bevel2d(outline, 2.0, TRI)


def brace_holes():
    return cap_screws() + list(P.MID_BRACE_SCREWS)


def top_brace():
    z0, z1 = P.Z_TOP, P.Z_TOP + P.T_BRACE
    s = extrude2d(brace_2d(), z0, z1, 0.4)
    return s.cut(union(*[chole("z", p, P.SCREW_D / 2, z0, z1) for p in brace_holes()]))


def chassis_plate():
    """section of the chassis plate under the centre module (placeholder outline)"""
    from shapely.geometry import box as sbox
    x0, x1, y0, y1 = P.MID_PLATE
    s = extrude2d(bevel2d(sbox(x0, y0, x1, y1), 5.0), 0, P.T_PLATE, 0.4)
    d = P.SCREW_D * 1.9                                                        # 90 deg countersink, underside
    holes = [chole("z", p, P.SCREW_D / 2, 0, P.T_PLATE, ca=0).union(
        wp(cq.Solid.makeCone(d / 2, P.SCREW_D / 2, (d - P.SCREW_D) / 2, Vector(p[0], p[1], 0), AX["z"])))
        for p in P.MID_BASE_SCREWS]
    return s.cut(union(*holes))


def write_dxf(path):
    """2D cutting outline of the centre top brace"""
    import ezdxf
    doc = ezdxf.new()
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    msp.add_lwpolyline(list(brace_2d().exterior.coords)[:-1], close=True)
    for x, y in brace_holes():
        msp.add_circle((x, y), P.SCREW_D / 2)
    doc.saveas(path)


# ---------------------------------------------------------------- context (not manufactured)
def spool():
    """centre spool with spur gear and outdrive cups (envelope)"""
    c = (0, P.Z_AX)
    y_cup = P.CVD_IN_X + P.CUP_L / 2
    return union(cyl("y", c, P.DIFF_BRG[0] / 2, -y_cup, y_cup),                # journals + outdrives + cups
                 cyl("y", c, P.SPOOL_BODY_R, -C0, P.SPUR_Y[0]),
                 cyl("y", c, P.SPUR_R + P.SPUR_MOD, *P.SPUR_Y))


def spool_bearings():
    idd, od, w = P.DIFF_BRG
    c = (0, P.Z_AX)
    r = lambda a, b: cyl("y", c, od / 2, a, b).cut(cyl("y", c, idd / 2, a - 1, b + 1))   # noqa: E731
    return r(C0, C0 + w).union(r(-C0 - w, -C0))


def dogbones():
    """ends of the two centre driveshafts in the cups"""
    c, y0 = (0, P.Z_AX), P.CVD_IN_X
    return union(cyl("y", c, 3.75, y0, y0 + 45), cyl("y", c, 3.75, -y0 - 45, -y0),
                 sphere((0, y0, P.Z_AX), P.CVD_BALL_D / 2), sphere((0, -y0, P.Z_AX), P.CVD_BALL_D / 2))


def motor(teeth=P.PINION_NOM, can_d=P.MOTOR_D, can_l=P.MOTOR_L):
    """motor can + shaft with pinion for a given pinion (and can size)"""
    x = -(P.SPUR_R + teeth * P.SPUR_MOD / 2)
    c = (x, P.Z_AX)
    can = cyl("y", c, can_d / 2, O0, O0 + can_l).edges().chamfer(2.0)
    drive = cyl("y", c, P.MOTOR_SHAFT_D / 2, P.SPUR_Y[0], O0).union(
        cyl("y", c, teeth * P.SPUR_MOD / 2 + P.SPUR_MOD, *P.SPUR_Y))
    hp = P.MOTOR_BOLT_PITCH / 2
    rs = P.MOTOR_BOLT_D / 2 - 0.2
    bolts = union(*[cyl("y", (x, P.Z_AX + s * hp), rs, C0 + 0.3, O0 + 6).union(
        cyl("y", (x, P.Z_AX + s * hp), P.MOTOR_HEAD_D / 2 - 0.25, C0 + 0.3, C0 + P.MOTOR_HEAD_SINK)) for s in (1, -1)])
    return can, drive, bolts


def screws():
    zt = P.Z_TOP + P.T_BRACE
    out = [cyl("z", p, 1.5, 0.2, P.T_PLATE + P.INSERT_L - 0.5) for p in P.MID_BASE_SCREWS]
    out += [cyl("z", p, 1.5, zt - 45.0, zt).union(cyl("z", p, 2.7, zt, zt + 3.0)) for p in cap_screws()]
    out += [cyl("z", p, 1.5, zt - 9.0, zt).union(cyl("z", p, 2.7, zt, zt + 3.0)) for p in P.MID_BRACE_SCREWS]
    return union(*out)
