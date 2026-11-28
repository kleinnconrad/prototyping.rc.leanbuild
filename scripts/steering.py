"""Steering of the front section: steering posts, bell cranks, steering bridge, post bridge, servo mounts and the
kinematics of the linkage. The layout follows the steering of Conrad's other car (prototyping.rc.speedrun,
generic_parts/steering), adjusted to the principles of this build - see params.py, section steering.

- two steering posts (MJF PA12 or metal) stand on the chassis plate behind the front diff housing: square
  columns that lift the bell cranks above the centre driveshaft, each with a pin for two bearings,
- a bell crank (MJF PA12) turns on each post in two bearings 688, one pressed in from below and one from above,
  divided by a lip of 1 x 1 mm. A plain rectangle with two equal arms and three holes in line: no front and
  rear, the same part on both sides. Front arm: ball screw for the steering link. Rear arm: joint of the bridge,
- the post bridge (carbon) lies across the tops of the two pins. One M3 countersunk screw from below goes
  through chassis plate, post and post bridge to a locknut on top. The pins end 0.2 mm above the bearings, so
  the post bridge is clamped on the pins: it keeps bearings and bell cranks in place without touching them, and
  it ties the two posts together,
- the steering bridge (MJF PA12) is a bar across the car with a square tower at each end. Each tower turns on
  two flanged sintered bronze bushes, one from below and one from above; together they stand 0.5 mm proud of
  the tower, so the screw clamps the bushes to the rear arm of the bell crank and the bridge moves freely
  between the two flanges. Both bell cranks always turn by the same angle (a parallelogram),
- the ball screw for the servo link sits in the middle of the rear face of the bridge, on a boss with a
  stabilising triangle on each side,
- the servo lies across the car behind the bridge, right of the centre, its output shaft pointing forward and
  its horn pointing up, between two servo mounts (MJF PA12 blocks, one M3 screw from below each),
- the two steering links and the servo link are each a turnbuckle with a rod end at both ends; the rod ends
  snap onto ball screws.
The steering bridge passes above the centre driveshaft; the top brace is not involved.

Geometry:
- no bump steer: the ball on a bell crank sits where a wishbone as long as the real ones would hinge, so the
  steering link moves exactly like the wishbones;
- Ackermann: the steering links run outward and forward from the bell cranks to the steering arms, so the inner
  wheel turns more than the outer one (see ackermann()).

Angles: + = left turn. Coordinates: those of the front bulkhead (x right, y forward, origin = diff centre).
"""
import math
from shapely.geometry import box as sbox
from cqkit import *
import params as P

ARM = P.BELL_ARM
PX, PY = P.POST_X, P.POST_Y
Z_BELL = (P.BELL_Z, P.BELL_Z + P.BELL_H)
Z_BRIDGE = (P.BRIDGE_Z, P.BRIDGE_Z + P.BRIDGE_BAR[1])                   # bar and towers of the steering bridge
Z_PIN = Z_BELL[1] + P.POST_PROUD                      # top of the pins of the posts
Z_PBR = (Z_PIN, Z_PIN + P.POST_BRIDGE[1])             # post bridge
Y_BRIDGE = PY - ARM                                   # pivots of the bridge (straight ahead)
Y_BOSS = Y_BRIDGE - P.BRIDGE_BAR[0] / 2 - P.BRIDGE_BOSS[1]            # end face of the boss
Y_LINK = Y_BOSS - P.TIE_BALL_H                        # the servo link lies in this plane
Z_LINK = (Z_BRIDGE[0] + Z_BRIDGE[1]) / 2              # ball on the bridge: half the height of the bar
# servo: across the car, output shaft along +y at (SERVO_X, SERVO_ZS), horn in front of the case, pointing up
HORN_R, HORN_T, HORN_GAP = P.SERVO_HORN
SERVO_ZS = P.T_PLATE + P.SERVO_LIFT + P.SERVO_W / 2
SERVO_X = math.sqrt(P.SERVO_LINK ** 2 - (SERVO_ZS + HORN_R - Z_LINK) ** 2)
HORN_Y = (Y_LINK - P.TIE_BALL_H - HORN_T, Y_LINK - P.TIE_BALL_H)      # arm of the servo horn
SERVO_Y1 = HORN_Y[0] - HORN_GAP                       # output face of the case; the case lies behind it
SERVO_Y0 = SERVO_Y1 - P.SERVO_H
SERVO_XB = SERVO_X + P.SERVO_SHAFT                    # outer end of the case
SERVO_XA = SERVO_XB - P.SERVO_L                       # inner end
SERVO_Z = (P.T_PLATE + P.SERVO_LIFT, P.T_PLATE + P.SERVO_LIFT + P.SERVO_W)
EAR_Y = (SERVO_Y1 - P.SERVO_EAR[2], SERVO_Y1 - P.SERVO_EAR[2] + P.SERVO_EAR[1])   # ears of the servo; their
                                                      # underside (rear face) lies on the mounts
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
    x, y, _ = _rot((0.0, ARM, 0.0), (0, 0, 1), -theta)
    return (side * PX + x, PY + y, P.TIE_Z)


def bridge_shift(theta=0.0):
    """how far the bridge has moved (x, y)"""
    x, y, _ = _rot((0.0, -ARM, 0.0), (0, 0, 1), -theta)
    return (x, y + ARM)


def bridge_ball(theta=0.0):
    """ball for the servo link behind the middle of the bridge"""
    dx, dy = bridge_shift(theta)
    return (dx, Y_LINK + dy, Z_LINK)


def horn_ball(phi=0.0):
    """ball stud on the servo horn, servo turned by phi"""
    a = math.radians(phi)
    return (SERVO_X - HORN_R * math.sin(a), Y_LINK, SERVO_ZS + HORN_R * math.cos(a))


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
    """post of the right bell crank, in place: a square column on the chassis plate, a cone as the shoulder for
    the inner ring of the lower bearing, a pin for the two bearings that ends just above them; the M3 screw from
    below goes through its whole length"""
    hw, r, zs = P.POST_W, P.BELL_BRG[0] / 2, Z_BELL[0]
    rs = r + 0.8                                                               # shoulder: inside the inner ring (9.65)
    zc = zs - (hw - CH - rs)                                                   # top of the column
    cone = wp(cq.Solid.makeCone(hw - CH, rs, zs - zc, Vector(PX, PY, zc), AX["z"]))
    pin = cyl("z", (PX, PY), r, zc - 2.0, Z_PIN).faces(">Z").edges().chamfer(0.4)
    s = union(chbox(PX - hw, PX + hw, PY - hw, PY + hw, P.T_PLATE, zc), cone, pin)
    return s.cut(chole("z", (PX, PY), P.SCREW_D / 2, P.T_PLATE, Z_PIN))


def bell_2d():
    """outline of a bell crank, post at the origin: one rectangle, its corners cut flat.
    Symmetric front to rear and left to right."""
    h, ln = P.BELL_W, ARM + P.BELL_END
    return bevel2d(sbox(-h, -ln, h, ln), 1.5)


def bell_crank():
    """right bell crank, in place (straight ahead). Every bell crank is the same part, whichever way round."""
    z0, z1 = Z_BELL
    w, zm = P.BELL_BRG[2], (z0 + z1) / 2
    s = extrude2d(bell_2d(), z0, z1, CH)
    cuts = [chole("z", (0, 0), P.BELL_BRG[1] / 2, z0, z0 + w, cb=0),           # lower bearing, from below
            chole("z", (0, 0), P.BELL_BRG[1] / 2, z1 - w, z1, ca=0),           # upper bearing, from above
            cyl("z", (0, 0), P.BELL_BRG[1] / 2 - P.BRG_LIP[1], zm - 1, zm + 1),    # opening of the lip between them
            chole("z", (0, ARM), P.SCREW_D / 2, z0, z1),                       # ball screw of the steering link
            chole("z", (0, -ARM), P.SCREW_D / 2, z0, z1)]                      # joint of the bridge
    return s.cut(union(*cuts)).translate((PX, PY, 0))


def steering_bridge():
    """in place (straight ahead): bar across the car, a square tower at each end with a triangle in each corner
    to the bar, the boss for the ball screw of the servo link behind its middle with a triangle on each side.
    Each tower has a plain bore for the two flanged bushes."""
    z0, z1 = Z_BRIDGE
    hb, t, e = P.BRIDGE_BAR[0] / 2, P.BRIDGE_TOWER, 2.0
    bw, y = P.BRIDGE_BOSS[0] / 2, Y_BRIDGE
    parts = [chbox(-PX, PX, y - hb, y + hb, z0, z1),                                           # bar
             chbox(-bw, bw, Y_BOSS, y - hb + e, z0, z1)]                                       # boss
    cuts = [chole("y", (0, Z_LINK), 1.25, Y_BOSS, Y_BOSS + 8.0, ca=0, cb=0.4)]                 # M3 thread for the ball screw
    for sx in (1, -1):
        x = sx * PX
        parts.append(chbox(x - t, x + t, y - t, y + t, z0, z1))                                # tower
        for sy in (1, -1):
            parts.append(tri_prism("z", (x - sx * t, y + sy * hb), (-sx, sy), t - hb, z0, z1))     # tower <-> bar
        parts.append(tri_prism("z", (sx * bw, y - hb), (sx, -1), P.BRIDGE_TRI, z0, z1))        # boss <-> bar
        cuts.append(chole("z", (x, y), P.BRIDGE_BUSH[1] / 2 + 0.05, z0, z1))                   # bore for the two bushes
    return union(*parts).cut(union(*cuts))


def post_bridge_2d():
    """post bridge: a strip across the two posts, its corners cut flat"""
    hw, _, e = P.POST_BRIDGE
    return bevel2d(sbox(-PX - e, PY - hw, PX + e, PY + hw), 2.0)


def post_bridge_holes():
    return [(-PX, PY, P.SCREW_D), (PX, PY, P.SCREW_D)]


def post_bridge():
    """in place: lies on the pins of the two posts, 0.2 mm above the bearings and the bell cranks"""
    z0, z1 = Z_PBR
    s = extrude2d(post_bridge_2d(), z0, z1, 0.4)
    return s.cut(union(*[chole("z", (x, y), d / 2, z0, z1, ca=0.3, cb=0.3) for x, y, d in post_bridge_holes()]))


def mount_x():
    """centre of the two servo mounts across the car (inner, outer) = position of the mounting holes"""
    return SERVO_XA - P.SERVO_HOLE[0], SERVO_XB + P.SERVO_HOLE[0]


def servo_mount(outer=False):
    """servo mount, in place: a rectangular block behind one ear of the servo, beside the end of the case. Two M3
    inserts for the servo screws in its front face, one in its base for the screw from below. The servo hangs on
    the two mounts, clear of the chassis plate. Both mounts are the same part."""
    w, d = P.SERVO_MOUNT
    x = mount_x()[1 if outer else 0]
    y1, z0, z1 = EAR_Y[0], P.T_PLATE, SERVO_Z[1]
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
    """standard-size servo across the car: case, ears, boss, spline"""
    el = P.SERVO_EAR[0]
    z0, z1 = SERVO_Z
    yb = SERVO_Y1 + P.SERVO_BOSS[1]
    return union(box(SERVO_XA, SERVO_XB, SERVO_Y0, SERVO_Y1, z0, z1),
                 box(SERVO_XA - el, SERVO_XB + el, EAR_Y[0], EAR_Y[1], z0, z1),
                 cyl("y", (SERVO_X, SERVO_ZS), P.SERVO_BOSS[0] / 2, SERVO_Y1, yb),
                 cyl("y", (SERVO_X, SERVO_ZS), P.SERVO_SPLINE[0] / 2, yb, yb + P.SERVO_SPLINE[1]))


def servo_horn(phi=0.0):
    """aluminium clamp horn (Savox SH-82): hub on the spline, tapered arm with the row of holes, the ball screw
    in the hole used and its locknut behind the arm; servo turned by phi"""
    y0, y1 = HORN_Y
    rh, tip, w0, w1 = P.SERVO_HORN_HUB
    arm = prism("xz", [(-w0 / 2, 0), (w0 / 2, 0), (w1 / 2, tip - w1 / 2), (-w1 / 2, tip - w1 / 2)], y0, y1)
    arm = arm.union(cyl("y", (0, tip - w1 / 2), w1 / 2, y0, y1)).union(cyl("y", (0, 0), rh, SERVO_Y1 + P.SERVO_BOSS[1] + 0.5, y1))
    holes = union(*[cyl("y", (0, r), 0.8, y0 - 1, y1 + 1) for r in P.SERVO_HORN_HOLES if r != HORN_R])
    horn = arm.cut(holes).union(cyl("y", (0, HORN_R), 3.0, y0 - 2.4, y0))             # locknut of the ball screw
    return horn.rotate((0, 0, 0), (0, 1, 0), -phi).translate((SERVO_X, 0, SERVO_ZS))


def servo_screws():
    """4 x M3 through the ears into the servo mounts, and the screws from below into the mounts"""
    out = [cyl("y", (x, SERVO_ZS + sz * P.SERVO_HOLE[1]), 1.5, EAR_Y[0] - P.INSERT_L + 1, EAR_Y[1]).union(
        cyl("y", (x, SERVO_ZS + sz * P.SERVO_HOLE[1]), 2.7, EAR_Y[1], EAR_Y[1] + 2.0)) for x in mount_x() for sz in (1, -1)]
    out += [cyl("z", p, 1.5, 0.2, P.T_PLATE + P.INSERT_L - 0.5) for p in chassis_holes()[2:]]
    return union(*out)


def post_hardware(side=1):
    """M3 screw from below through plate, post and post bridge with its locknut on top; the two bearings of the
    bell crank"""
    x, y = post(side)
    idd, od, w = P.BELL_BRG
    z0, z1 = Z_BELL
    zt = Z_PBR[1]
    ring = lambda a, b: cyl("z", (x, y), od / 2, a, b).cut(cyl("z", (x, y), idd / 2, a - 1, b + 1))      # noqa: E731
    return union(cyl("z", (x, y), 1.45, 0.2, zt + 4.0), cyl("z", (x, y), 3.0, zt, zt + 4.0), ring(z0, z0 + w), ring(z1 - w, z1))


def _rod_end(ball, toward, axis):
    """rod end on a ball: a round head around the ball (its axis = the axis of the ball screw) and a shank
    toward the turnbuckle"""
    ht, sd, ln, _ = P.ROD_END
    ball, toward = Vector(*ball), Vector(*toward)
    ax = Vector(*axis).normalized()
    d = (toward - ball).normalized()
    head = wp(cq.Solid.makeCylinder(P.TIE_END_R, ht, ball - ax * (ht / 2), ax))
    return head.union(cyl2((ball + d * 2.0).toTuple(), (ball + d * ln).toTuple(), sd / 2))


def _link(p0, p1, axis0, axis1, ends=False):
    """turnbuckle with a rod end at each end, between two ball centres; axis0 / axis1 = axes of the ball screws.
    ends=False: the turnbuckle (steel); ends=True: the two rod ends (black plastic)"""
    a, b = Vector(*p0), Vector(*p1)
    d = (b - a).normalized()
    ln, mid = P.ROD_END[2], (a + b) * 0.5
    if ends:
        return _rod_end(p0, p1, axis0).union(_rod_end(p1, p0, axis1))
    return union(cyl2((a + d * (ln - 1)).toTuple(), (b - d * (ln - 1)).toTuple(), P.TIE_ROD_D / 2),      # turnbuckle
                 cyl2((mid - d * 3.0).toTuple(), (mid + d * 3.0).toTuple(), 2.3))                        # its wrench flats


def tie_rod(side=1, theta=0.0, steer=None, bump=0.0, ends=False):
    """steering link of one side with its two ball screws (one solid): a turnbuckle with two rod ends, from the
    bell crank turned by theta to the steering arm of the knuckle. steer = wheel angle; None: follows from theta.
    ends=True: only the two rod ends (drawn black, so that they stand out from the turnbuckle)"""
    steer = steer_angle(side, theta, bump) if steer is None else steer
    i, o = bell_ball(side, theta), knuckle_ball(side, steer, bump)
    # the ball screw on the knuckle stands on the steering arm and is tilted with the knuckle (caster, steering)
    up = _rot(_rot((0.0, 0.0, 1.0), (1, 0, 0), P.CASTER), KD, steer)
    if ends:
        return _link(i, o, (0, 0, 1), up, ends=True)
    low = tuple(o[k] - up[k] * (P.TIE_BALL_H + P.STEER_ARM[1] + 2.4) for k in range(3))
    z0, z1 = Z_BELL
    return union(_link(i, o, (0, 0, 1), up),
                 sphere(o, P.TIE_BALL_D / 2), cyl2(o, low, 1.45),                              # ball screw in the steering arm
                 sphere(i, P.TIE_BALL_D / 2), cyl("z", (i[0], i[1]), 1.45, z0 - 4.0, i[2]),    # ball screw in the bell crank
                 cyl("z", (i[0], i[1]), 2.75, z1, z1 + P.BELL_BALL_H - P.TIE_BALL_H + 1.5),            # spacer + collar
                 cyl("z", (i[0], i[1]), 3.0, z0 - 4.0, z0))                                            # locknut


def servo_link(phi=0.0, theta=None, ends=False):
    """servo link with its two ball screws: a turnbuckle with two rod ends, from the servo horn to the ball
    behind the bridge. Both ball screws point along the car. ends=True: only the two rod ends"""
    theta = bell_angle(phi) if theta is None else theta
    h, b = horn_ball(phi), bridge_ball(theta)
    if ends:
        return _link(h, b, (0, 1, 0), (0, 1, 0), ends=True)
    return union(_link(h, b, (0, 1, 0), (0, 1, 0)),
                 sphere(h, P.TIE_BALL_D / 2), cyl("y", (h[0], h[2]), 1.45, HORN_Y[0] - 2.4, h[1]),
                 sphere(b, P.TIE_BALL_D / 2), cyl("y", (b[0], b[2]), 1.2, b[1], b[1] + P.TIE_BALL_H + 7.0))


def bridge_joints(theta=0.0):
    """the two joints of the steering bridge: two flanged bushes end to end (one from below, one from above),
    M3 screw from the top through bushes and bell crank, washer and locknut below"""
    dx, dy = bridge_shift(theta)
    d1, d2, d3, ft, ln = P.BRIDGE_BUSH
    z0, z1 = Z_BELL
    zm = z1 + ln                                                               # where the two bushes meet
    out = []
    for sx in (1, -1):
        c = (sx * PX + dx, Y_BRIDGE + dy)
        bush = union(cyl("z", c, d3 / 2, z1 + 0.02, z1 + ft), cyl("z", c, d2 / 2 - 0.02, z1 + ft, zm),          # lower bush
                     cyl("z", c, d2 / 2 - 0.02, zm, zm + ln - ft), cyl("z", c, d3 / 2, zm + ln - ft, zm + ln))  # upper bush
        out += [bush.cut(cyl("z", c, d1 / 2 + 0.1, z1 - 1, zm + ln + 1)),
                cyl("z", c, 1.45, z0 - 4.6, zm + ln + 1.6), cyl("z", c, 2.8, zm + ln, zm + ln + 1.6),           # screw
                cyl("z", c, 3.5, z0 - 0.5, z0 - 0.02), cyl("z", c, 3.0, z0 - 4.6, z0 - 0.5)]                    # washer, locknut
    return union(*out)
