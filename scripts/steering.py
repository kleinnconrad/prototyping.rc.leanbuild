"""Steering of the front section: servo mount (MJF PA12), steering plate (carbon) and the kinematics of the linkage.

Direct steering with Ackermann geometry:
- the servo hangs under the top brace on the centre line of the car, behind the diff housing, its shaft pointing
  down. Its bottom sits in a rectangular opening of the brace, flush with the top,
- the servo mount is a rectangular frame between the top brace and the ears of the servo. Four M3 screws go
  through brace, mount and ears,
- a triangular steering plate is screwed under the arm of the servo horn. It carries two ball studs behind the
  shaft, 2 x STEER_S apart,
- one tie rod runs from each ball stud to the ball stud on the steering arm of a knuckle. The tie rods are
  horizontal at ride height, as the wishbones.
The position of the two ball studs on the plate gives the Ackermann geometry: the inner wheel turns more than
the outer one (see ackermann()).

Coordinates: those of the front bulkhead (x right, y forward, origin = diff centre).
"""
import math
from shapely.geometry import Polygon, Point
from cqkit import *
import params as P

Y0, Y1 = P.SERVO_Y0, P.SERVO_Y0 - P.SERVO_L           # front / rear end of the servo case
YP = P.SERVO_YP                                       # shaft
HW = P.SERVO_W / 2
Z_CASE = P.SERVO_Z - P.SERVO_H                        # the case top (spline side) points down
Z_EAR = (Z_CASE + P.SERVO_EAR[2], Z_CASE + P.SERVO_EAR[2] + P.SERVO_EAR[1])    # ears of the servo
MOUNT_Z = (Z_EAR[1], P.Z_TOP)                         # the mount fills the gap between ears and top brace
OPEN_X = HW + P.SERVO_GAP                             # opening for the case, in the mount and in the brace
OPEN_Y = (Y1 - P.SERVO_GAP, Y0 + P.SERVO_GAP)
OPEN_TRI = 1.2                                        # triangles in the corners of that opening
PLATE_Z = (P.STEER_PLATE_Z, P.STEER_PLATE_Z + P.STEER_PLATE_T)
HORN_T = 2.5                                          # arm of the servo horn (bought), on top of the steering plate


def mount_holes():
    """the four M3 screws through top brace, servo mount and servo ears"""
    d, x = P.SERVO_HOLE
    return [(sx * x, y) for y in (Y0 + d, Y1 - d) for sx in (1, -1)]


# ---------------------------------------------------------------- kinematics
def inner_ball(side, phi=0.0):
    """ball stud on the steering plate (side = +1 right, -1 left) with the servo turned by phi (deg, + = left turn)"""
    p = math.radians(phi)
    vx, vy = side * P.STEER_S, -P.STEER_R
    return (vx * math.cos(p) - vy * math.sin(p), YP + vx * math.sin(p) + vy * math.cos(p), P.TIE_Z)


def arm_travel(bump):
    """sideways shift of the knuckle when the wheel moves up by bump (equal parallel wishbones)"""
    ln = P.KP_X - P.HINGE_X
    return -ln * (1 - math.cos(math.asin(bump / ln)))


def outer_ball(side, steer=0.0, bump=0.0):
    """ball stud on the steering arm of the knuckle, steered by `steer` (deg) and with the wheel moved up by bump"""
    d = math.radians(steer)
    kx = side * (P.KP_X + arm_travel(bump))
    ax, ay = side * (P.STEER_BALL[0] - P.KP_X), P.STEER_BALL[1]
    return (kx + ax * math.cos(d) - ay * math.sin(d), ax * math.sin(d) + ay * math.cos(d), P.TIE_Z + bump)


def rod_length(side=1):
    return math.dist(inner_ball(side), outer_ball(side))


def steer_angle(side, phi, bump=0.0):
    """steering angle of one wheel (deg, + = left turn) for a servo angle and a wheel travel: the length of the
    tie rod stays the same"""
    ln, i = rod_length(side), inner_ball(side, phi)
    f = lambda d: math.dist(outer_ball(side, d, bump), i) - ln                 # noqa: E731
    lo, hi = -60.0, 60.0
    if f(lo) * f(hi) > 0:
        raise ValueError(f"tie rod cannot reach: servo {phi} deg, wheel travel {bump} mm")
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if f(lo) * f(m) <= 0 else (m, hi)
    return (lo + hi) / 2


def ackermann(phi):
    """(inner wheel angle, outer wheel angle, ideal outer angle, Ackermann in percent) for a servo angle"""
    a, b = abs(steer_angle(1, phi)), abs(steer_angle(-1, phi))
    inner, outer = max(a, b), min(a, b)
    ideal = math.degrees(math.atan(1 / (1 / math.tan(math.radians(inner)) + 2 * P.KP_X / P.WHEELBASE)))
    return inner, outer, ideal, 100 * (inner - outer) / (inner - ideal)


# ---------------------------------------------------------------- designed parts
def servo_mount():
    """rectangular frame between the top brace and the ears of the servo: a bar over each ear, joined by two
    rails beside the case; a triangle in every inside corner"""
    z0, z1 = MOUNT_Z
    xm, bar, e = P.SERVO_MOUNT_X, P.SERVO_MOUNT_BAR, 2.0
    ya, yb = OPEN_Y
    s = union(chbox(-xm, xm, yb, yb + bar, z0, z1), chbox(-xm, xm, ya - bar, ya, z0, z1),          # bars
              chbox(OPEN_X, xm, ya - e, yb + e, z0, z1), chbox(-xm, -OPEN_X, ya - e, yb + e, z0, z1))   # rails
    for sx in (1, -1):
        s = s.union(tri_prism("z", (sx * OPEN_X, yb), (-sx, -1), OPEN_TRI, z0, z1, c=0.3))
        s = s.union(tri_prism("z", (sx * OPEN_X, ya), (-sx, 1), OPEN_TRI, z0, z1, c=0.3))
    return s.cut(union(*[chole("z", p, P.SCREW_D / 2, z0, z1) for p in mount_holes()]))


def plate_2d():
    """steering plate, shaft at the origin: a triangle from the shaft to the two ball studs, corners cut flat"""
    r, s = P.STEER_R, P.STEER_S
    return bevel2d(Polygon([(-8, 8), (8, 8), (s + 5.5, -r), (s + 5.5, -r - 5), (-s - 5.5, -r - 5), (-s - 5.5, -r)]), 2.0)


def plate_holes():
    """(x, y, diameter): hub of the servo horn, two M3 screws into the horn arm (to be matched to the horn bought),
    two M3 ball studs"""
    return [(0, 0, 9.0), (0, -8.5, P.SCREW_D), (0, -13.5, P.SCREW_D), (P.STEER_S, -P.STEER_R, P.SCREW_D),
            (-P.STEER_S, -P.STEER_R, P.SCREW_D)]


def steering_plate():
    """in place: under the horn of the servo, straight ahead"""
    z0, z1 = PLATE_Z
    s = extrude2d(plate_2d(), z0, z1, 0.4)
    s = s.cut(union(*[chole("z", (x, y), d / 2, z0, z1, ca=0.3, cb=0.3) for x, y, d in plate_holes()]))
    return s.translate((0, YP, 0))


# ---------------------------------------------------------------- context (bought parts)
def servo():
    """low-profile servo, upside down: case, ears, spline"""
    el, et, _ = P.SERVO_EAR
    return union(box(-HW, HW, Y1, Y0, Z_CASE, P.SERVO_Z),
                 box(-HW, HW, Y1 - el, Y0 + el, Z_EAR[0], Z_EAR[1]),
                 cyl("z", (0, YP), P.SERVO_SPLINE[0] / 2, Z_CASE - P.SERVO_SPLINE[1], Z_CASE))


def servo_horn():
    """aluminium servo horn: hub on the spline, arm on top of the steering plate (straight ahead)"""
    zt = PLATE_Z[1]
    return union(cyl("z", (0, YP), 4.0, PLATE_Z[0] - 1.0, zt + HORN_T),
                 box(-4.0, 4.0, YP - P.STEER_R + 2.0, YP, zt, zt + HORN_T))


def servo_screws():
    """4 x M3 from the top through brace, mount and ears, with a nut under each ear"""
    zt = P.SERVO_Z
    return union(*[cyl("z", p, 1.5, Z_EAR[0] - 3.0, zt).union(cyl("z", p, 2.7, zt, zt + 3.0)).union(
        cyl("z", p, 3.0, Z_EAR[0] - 2.4, Z_EAR[0])) for p in mount_holes()])


def tie_rod(side=1, phi=0.0, steer=None, bump=0.0):
    """tie rod of one side with its two ball cups and the two ball studs (one solid): from the steering plate
    turned by phi to the steering arm of the knuckle. steer = wheel angle; None: follows from phi"""
    steer = steer_angle(side, phi, bump) if steer is None else steer
    i, o = inner_ball(side, phi), outer_ball(side, steer, bump)
    arm = P.STEER_ARM[1]
    return union(cyl2(i, o, P.TIE_ROD_D / 2), sphere(i, P.TIE_END_R), sphere(o, P.TIE_END_R),
                 cyl("z", (i[0], i[1]), 1.45, i[2], PLATE_Z[1]),                               # stud in the plate
                 cyl("z", (i[0], i[1]), 2.75, PLATE_Z[1], PLATE_Z[1] + 2.4),                   # ... with its nut
                 cyl("z", (o[0], o[1]), 1.45, o[2] - P.TIE_BALL_H - arm, o[2]),                # stud in the steering arm
                 cyl("z", (o[0], o[1]), 2.75, o[2] - P.TIE_BALL_H - arm - 2.4, o[2] - P.TIE_BALL_H - arm))
