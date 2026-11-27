"""Steering of the front section: steering posts, bell cranks, steering bridge, servo mounts and the kinematics
of the linkage.

- two steering posts (MJF PA12 or metal) stand on the chassis plate behind the front diff housing; one M3
  countersunk screw from below goes through plate and post to a locknut on top,
- a bell crank (MJF PA12) turns on each post in two bearings. Its front arm carries the ball stud for the tie
  rod, its rear arm the pivot of the steering bridge. The same part left and right (turned over),
- the steering bridge (carbon) joins the two rear arms: the bell cranks always turn by the same angle,
- the servo lies on the chassis plate on the right side, its shaft pointing forward, between two servo mounts
  (MJF PA12 blocks, one M3 screw from below each). A link runs from its horn to the right end of the bridge,
- one tie rod runs from each bell crank to the ball stud under the steering arm of the knuckle.
Everything sits between the chassis plate and the centre driveshaft; the top brace is not involved.

Geometry:
- no bump steer: the ball stud of a bell crank sits where a wishbone as long as the real ones would hinge, so the
  tie rod moves exactly like the wishbones;
- Ackermann: the tie rods run outward and forward from the bell cranks to the steering arms, so the inner wheel
  turns more than the outer one; a small sideways offset of the ball stud on the bell crank (BELL_T) tunes it
  (see ackermann()).

Angles: + = left turn. Coordinates: those of the front bulkhead (x right, y forward, origin = diff centre).
"""
import math
from shapely.geometry import Polygon, box as sbox
from cqkit import *
import params as P

TX, TY = P.BELL_T
PX, PY = P.POST_X, P.POST_Y
Z_BELL = (P.BELL_Z, P.BELL_Z + P.BELL_H)
Z_BRIDGE = (P.BRIDGE_Z, P.BRIDGE_Z + P.BRIDGE_T)
Y_LINK = PY - P.BELL_B                                # the servo link lies in this plane (servo straight)
Z_LINK = Z_BRIDGE[1] + P.TIE_BALL_H                   # ball stud on the bridge
HORN_T = 3.0
# servo: on its side on the chassis plate, shaft along +y at (SERVO_X, SERVO_ZS), horn in front of it
SERVO_ZS = P.T_PLATE + P.SERVO_W / 2
SERVO_X = PX + P.BRIDGE_BALL + math.sqrt(P.SERVO_LINK ** 2 - (SERVO_ZS + P.SERVO_HORN_R - Z_LINK) ** 2)
HORN_Y = (Y_LINK - P.TIE_BALL_H - HORN_T, Y_LINK - P.TIE_BALL_H)      # arm of the servo horn
SERVO_Y1 = HORN_Y[0] - 1.0                            # case top (spline side); the case lies behind it
SERVO_Y0 = SERVO_Y1 - P.SERVO_H
SERVO_XA, SERVO_XB = SERVO_X - P.SERVO_SHAFT, SERVO_X - P.SERVO_SHAFT + P.SERVO_L      # the case, inner / outer end
EAR_Y = (SERVO_Y1 - P.SERVO_EAR[2] - P.SERVO_EAR[1], SERVO_Y1 - P.SERVO_EAR[2])        # ears of the servo
KD = (0.0, -math.sin(math.radians(P.CASTER)), math.cos(math.radians(P.CASTER)))        # kingpin direction
ARM_R = P.KP_X - P.HINGE_X


def _rot(v, k, deg):
    """turn vector v about the unit axis k"""
    a = math.radians(deg)
    ca, sa, d = math.cos(a), math.sin(a), sum(x * y for x, y in zip(v, k))
    cr = (k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0])
    return tuple(v[i] * ca + cr[i] * sa + k[i] * d * (1 - ca) for i in range(3))


def _solve(f, lo, hi, what):
    if f(lo) * f(hi) > 0:
        raise ValueError(f"the linkage cannot reach this position: {what}")
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if f(lo) * f(m) <= 0 else (m, hi)
    return (lo + hi) / 2


# ---------------------------------------------------------------- kinematics
def post(side):
    return (side * PX, PY)


def bell_ball(side, theta=0.0):
    """ball stud for the tie rod on the bell crank (side = +1 right, -1 left), bell cranks turned by theta"""
    x, y, _ = _rot((side * TX, TY, 0.0), (0, 0, 1), -theta)
    return (side * PX + x, PY + y, P.TIE_Z)


def bridge_shift(theta=0.0):
    """how far the bridge has moved (x, y)"""
    x, y, _ = _rot((0.0, -P.BELL_B, 0.0), (0, 0, 1), -theta)
    return (x, y + P.BELL_B)


def bridge_ball(theta=0.0):
    """ball stud for the servo link on the right end of the bridge"""
    dx, dy = bridge_shift(theta)
    return (PX + P.BRIDGE_BALL + dx, Y_LINK + dy, Z_LINK)


def horn_ball(phi=0.0):
    """ball stud on the servo horn, servo turned by phi"""
    a = math.radians(phi)
    return (SERVO_X - P.SERVO_HORN_R * math.sin(a), Y_LINK, SERVO_ZS + P.SERVO_HORN_R * math.cos(a))


def bell_angle(phi):
    """angle of the bell cranks for a servo angle: the servo link keeps its length"""
    ln = math.dist(horn_ball(), bridge_ball())
    return _solve(lambda t: math.dist(horn_ball(phi), bridge_ball(t)) - ln, -60.0, 60.0, f"servo {phi} deg")


def servo_angle(theta):
    """the servo angle that puts the bell cranks at theta"""
    ln = math.dist(horn_ball(), bridge_ball())
    return _solve(lambda f: math.dist(horn_ball(f), bridge_ball(theta)) - ln, -75.0, 75.0, f"bell cranks {theta} deg")


def knuckle_ball(side, steer=0.0, bump=0.0):
    """ball stud under the steering arm of the knuckle, wheel steered by `steer` and moved up by bump:
    the knuckle turns about the kingpin, which leans back by the caster angle"""
    dx = -ARM_R * (1 - math.cos(math.asin(bump / ARM_R)))
    arm = (side * (P.TIE_OUT[0] - P.KP_X), P.TIE_OUT[1], P.TIE_OUT[2] - P.AXLE_Z)
    x, y, z = _rot(arm, KD, steer)
    return (side * (P.KP_X + dx) + x, y, P.AXLE_Z + bump + z)


def rod_length(side=1):
    return math.dist(bell_ball(side), knuckle_ball(side))


def steer_angle(side, theta, bump=0.0):
    """steering angle of one wheel for a bell crank angle and a wheel travel: the tie rod keeps its length"""
    ln, i = rod_length(side), bell_ball(side, theta)
    return _solve(lambda d: math.dist(knuckle_ball(side, d, bump), i) - ln, -60.0, 60.0,
                  f"bell cranks {theta} deg, wheel travel {bump} mm")


def ackermann(theta):
    """(inner wheel angle, outer wheel angle, ideal outer angle, Ackermann in percent) for a bell crank angle"""
    a, b = abs(steer_angle(1, theta)), abs(steer_angle(-1, theta))
    inner, outer = max(a, b), min(a, b)
    ideal = math.degrees(math.atan(1 / (1 / math.tan(math.radians(inner)) + 2 * P.KP_X / P.WHEELBASE)))
    return inner, outer, ideal, 100 * (inner - outer) / (inner - ideal)


# ---------------------------------------------------------------- designed parts
def steering_post():
    """post of the right bell crank, in place: square foot on the chassis plate, a cone as the seat of the lower
    bearing, a 10 mm pin for the two bearings; the M3 screw from below goes through its whole length"""
    hf, zf = P.POST_FOOT[0], P.T_PLATE + P.POST_FOOT[1]
    r, zs = P.BELL_BRG[0] / 2, Z_BELL[0]
    cone = wp(cq.Solid.makeCone(r + 1.0 + (zs - zf), r + 1.0, zs - zf, Vector(PX, PY, zf), AX["z"]))
    pin = cyl("z", (PX, PY), r, zf - 2.0, Z_BELL[1]).faces(">Z").edges().chamfer(CH)
    s = union(chbox(PX - hf, PX + hf, PY - hf, PY + hf, P.T_PLATE, zf), cone, pin)
    return s.cut(chole("z", (PX, PY), P.SCREW_D / 2, P.T_PLATE, Z_BELL[1]))


def bell_2d():
    """outline of the right bell crank, post at the origin: a square around the bearings, a triangle forward to
    the ball stud of the tie rod, a triangle back to the pivot of the bridge"""
    h, e, b = P.BELL_BRG[1] / 2 + 3.5, 5.0, P.BELL_B
    return bevel2d(Polygon([(-h, -4), (-h, 4), (TX - e, TY), (TX - e, TY + e), (TX + e, TY + e), (TX + e, TY), (h, 4), (h, -4),
                            (e, -b), (e, -b - e), (-e, -b - e), (-e, -b)]), 1.5)


def bell_crank():
    """right bell crank, in place (straight ahead). The left one is the same part turned over."""
    z0, z1 = Z_BELL
    s = extrude2d(bell_2d(), z0, z1, CH)
    cuts = [chole("z", (0, 0), P.BELL_BRG[1] / 2, z0, z1),                     # two bearings, one from each side
            chole("z", (TX, TY), P.SCREW_D / 2, z0, z1),                       # ball stud of the tie rod
            chole("z", (0, -P.BELL_B), P.SCREW_D / 2, z0, z1)]                 # pivot screw of the bridge
    return s.cut(union(*cuts)).translate((PX, PY, 0))


def bridge_2d():
    """steering bridge, straight ahead: a strip from the left pivot to the ball stud right of the right pivot"""
    w = P.BRIDGE_W
    return bevel2d(sbox(-PX - w, Y_LINK - w, PX + P.BRIDGE_BALL + w, Y_LINK + w), 2.0)


def bridge_holes():
    return [(-PX, Y_LINK, P.SCREW_D), (PX, Y_LINK, P.SCREW_D), (PX + P.BRIDGE_BALL, Y_LINK, P.SCREW_D)]


def steering_bridge():
    z0, z1 = Z_BRIDGE
    s = extrude2d(bridge_2d(), z0, z1, 0.4)
    return s.cut(union(*[chole("z", (x, y), d / 2, z0, z1, ca=0.3, cb=0.3) for x, y, d in bridge_holes()]))


def mount_x():
    """centre of the two servo mounts along the servo (inner, outer) = position of the mounting holes"""
    return SERVO_XA - P.SERVO_HOLE[0], SERVO_XB + P.SERVO_HOLE[0]


def servo_mount(outer=False):
    """servo mount, in place: a rectangular block behind one ear of the servo. Two M3 inserts for the servo
    screws in its front face, one in its base for the screw from below. Both mounts are the same part."""
    w, d = P.SERVO_MOUNT
    x = mount_x()[1 if outer else 0]
    y1, z0, z1 = EAR_Y[0], P.T_PLATE, P.T_PLATE + P.SERVO_W
    s = chbox(x - w / 2, x + w / 2, y1 - d, y1, z0, z1)
    cuts = [chole("y", (x, SERVO_ZS + sz * P.SERVO_HOLE[1]), P.INSERT_D / 2, y1 - P.INSERT_L, y1, ca=0) for sz in (1, -1)]
    cuts.append(chole("z", (x, y1 - d + 4.5), P.INSERT_D / 2, z0, z0 + P.INSERT_L, cb=0))
    return s.cut(union(*cuts))


def chassis_holes():
    """screws from below for the steering: (x, y) of the two posts and the two servo mounts"""
    y = EAR_Y[0] - P.SERVO_MOUNT[1] + 4.5
    return [(PX, PY), (-PX, PY), (mount_x()[0], y), (mount_x()[1], y)]


# ---------------------------------------------------------------- context (bought parts)
def servo():
    """standard-size servo on its side: case, ears, spline"""
    el = P.SERVO_EAR[0]
    z0, z1 = P.T_PLATE, P.T_PLATE + P.SERVO_W
    return union(box(SERVO_XA, SERVO_XB, SERVO_Y0, SERVO_Y1, z0, z1),
                 box(SERVO_XA - el, SERVO_XB + el, EAR_Y[0], EAR_Y[1], z0, z1),
                 cyl("y", (SERVO_X, SERVO_ZS), P.SERVO_SPLINE[0] / 2, SERVO_Y1, SERVO_Y1 + P.SERVO_SPLINE[1]))


def servo_horn(phi=0.0):
    """servo horn: hub on the spline and an arm with the ball stud, servo turned by phi"""
    y0, y1 = HORN_Y
    hx, _, hz = horn_ball(phi)
    arm = cyl2((SERVO_X, (y0 + y1) / 2, SERVO_ZS), (hx, (y0 + y1) / 2, hz), HORN_T / 2)
    return union(cyl("y", (SERVO_X, SERVO_ZS), 4.5, SERVO_Y1 + 0.5, y1), arm,
                 cyl("y", (hx, hz), 3.5, y0, y1))


def servo_screws():
    """4 x M3 through the ears into the servo mounts, and the screws from below for posts and mounts"""
    out = [cyl("y", (x, SERVO_ZS + sz * P.SERVO_HOLE[1]), 1.5, EAR_Y[0] - P.INSERT_L + 1, EAR_Y[1]).union(
        cyl("y", (x, SERVO_ZS + sz * P.SERVO_HOLE[1]), 2.7, EAR_Y[1], EAR_Y[1] + 3.0)) for x in mount_x() for sz in (1, -1)]
    out += [cyl("z", p, 1.5, 0.2, P.T_PLATE + P.INSERT_L - 0.5) for p in chassis_holes()[2:]]
    return union(*out)


def post_hardware(side=1):
    """M3 screw from below through plate and post, washer and locknut on top; the two bearings of the bell crank"""
    x, y = post(side)
    idd, od, w = P.BELL_BRG
    z0, z1 = Z_BELL
    ring = lambda a, b: cyl("z", (x, y), od / 2, a, b).cut(cyl("z", (x, y), idd / 2, a - 1, b + 1))      # noqa: E731
    return union(cyl("z", (x, y), 1.45, 0.2, z1 + 4.5), cyl("z", (x, y), 5.5, z1, z1 + 0.5), cyl("z", (x, y), 3.0, z1 + 0.5, z1 + 4.5),
                 ring(z0, z0 + w), ring(z1 - w, z1))


def _stud(x, y, z_face, up, shank):
    """ball stud screwed to a face at z_face: ball above (up = 1) or below (up = -1), threaded shank through the
    part with a nut on the other side"""
    zb = z_face + up * P.TIE_BALL_H
    return union(sphere((x, y, zb), P.TIE_END_R),                                              # ball in its cup
                 cyl("z", (x, y), 1.45, *sorted((zb, z_face - up * (shank + 2.4)))),
                 cyl("z", (x, y), 2.75, *sorted((z_face - up * shank, z_face - up * (shank + 2.4)))))


def tie_rod(side=1, theta=0.0, steer=None, bump=0.0):
    """tie rod of one side with its two ball cups and the two ball studs (one solid): from the bell crank turned
    by theta to the steering arm of the knuckle. steer = wheel angle; None: follows from theta"""
    steer = steer_angle(side, theta, bump) if steer is None else steer
    i, o = bell_ball(side, theta), knuckle_ball(side, steer, bump)
    # the stud on the knuckle hangs below the steering arm and is tilted with the knuckle (caster, steering)
    up = _rot(_rot((0.0, 0.0, 1.0), (1, 0, 0), P.CASTER), KD, steer)
    top = tuple(o[k] + up[k] * (P.TIE_BALL_H + P.STEER_ARM[1] + 2.4) for k in range(3))
    return union(cyl2(i, o, P.TIE_ROD_D / 2), sphere(o, P.TIE_END_R), cyl2(o, top, 1.45),
                 _stud(i[0], i[1], Z_BELL[1], 1, P.BELL_H))


def servo_link(phi=0.0, theta=None):
    """link from the servo horn to the bridge, with its two ball cups and the ball stud on the bridge"""
    theta = bell_angle(phi) if theta is None else theta
    h, b = horn_ball(phi), bridge_ball(theta)
    return union(cyl2(h, b, P.TIE_ROD_D / 2), sphere(h, P.TIE_END_R), cyl("y", (h[0], h[2]), 1.45, HORN_Y[0], h[1]),
                 _stud(b[0], b[1], Z_BRIDGE[1], 1, P.BRIDGE_T))


def bridge_screws(theta=0.0):
    """the two pivot screws of the bridge: M3 from the top through bridge and bell crank, locknut below"""
    dx, dy = bridge_shift(theta)
    return union(*[cyl("z", (sx * PX + dx, Y_LINK + dy), 1.45, Z_BELL[0] - 3.0, Z_BRIDGE[1] + 2.0).union(
        cyl("z", (sx * PX + dx, Y_LINK + dy), 2.75, Z_BRIDGE[1], Z_BRIDGE[1] + 2.0)).union(
        cyl("z", (sx * PX + dx, Y_LINK + dy), 2.75, Z_BELL[0] - 3.0, Z_BELL[0])) for sx in (1, -1)])
