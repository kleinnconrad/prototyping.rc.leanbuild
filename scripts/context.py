"""Context geometry (nothing here is manufactured): diff, driveshafts, axles, pivot balls, pins, bolts, shocks,
wheels. All shapes are simple envelopes."""
import math
from cqkit import *
import params as P

C = (0, P.Z_AX)


def ring(axis, c, od, idd, a, b):
    return cyl(axis, c, od / 2, a, b).cut(cyl(axis, c, idd / 2, a - 1, b + 1))


def _v(p):
    return p if isinstance(p, Vector) else Vector(*p)


def pin_dir(d):
    """direction of the cross pin of a ball on a shaft along d: square to the shaft, upright (in the vertical
    plane through the shaft), so that it lies in the slots of the cups"""
    d = _v(d).normalized()
    return (Vector(0, 0, 1) - d * d.z).normalized()


def ball(p, d, b):
    """ball (diameter b) at p on a shaft along d, with its cross pin (BONE_PIN)"""
    p, w = _v(p), pin_dir(d) * (P.BONE_PIN[1] / 2)
    return sphere(p.toTuple(), b / 2).union(cyl2((p - w).toTuple(), (p + w).toTuple(), P.BONE_PIN[0] / 2))


def cup_cut(axis, c, joint, end, b):
    """inside of a joint cup along a main axis: the bore for a ball (diameter b) from the open end (at end) to a
    round bottom around the joint, and the two slots for the cross pin (upright, through both walls), CUP_PLUNGE
    deeper than the pin"""
    r, s = b / 2 + P.CUP_PLAY / 2, 1 if end > joint else -1
    jp = {"x": (joint, c[0], c[1]), "y": (c[0], joint, c[1])}[axis]
    bore = cyl(axis, c, r, min(joint, end + s), max(joint, end + s)).union(sphere(jp, r))
    deep = joint - s * (P.BONE_PIN[0] / 2 + P.CUP_PLUNGE)
    a, e, h = min(deep, end + s), max(deep, end + s), P.CUP_SLOT / 2
    slot = (box(a, e, c[0] - h, c[0] + h, c[1] - 10, c[1] + 10) if axis == "x" else
            box(c[0] - h, c[0] + h, a, e, c[1] - 10, c[1] + 10))
    return bore.union(slot)


def diff_unit():
    """diff case, 42T ring gear, outdrives with joint cups, pinion with input cup (T410R dimensions)"""
    cx = P.CAV_X
    rx0, rx1 = P.RING_X
    gear = bevel_gear("x", C, P.DIFF_RING_T, P.RING_OD / 2, P.RING_OD / 2 - 2.5, rx1, rx0)          # ring gear
    py0, py1 = P.PINION_Y
    pin = bevel_gear("y", C, P.DIFF_PINION_T, P.PINION_OD / 2, P.PINION_OD / 2 - 2.0, py0, py1)    # input gear
    x0, x1, h = P.DIFF_LIP_X - 0.2, P.CVD_IN_X + P.CUP_L / 2, P.CUP_D / 2
    head = box(x0, x1, -h, h, P.Z_AX - h, P.Z_AX + h).intersect(cyl("x", C, P.OUTDRIVE_TURN / 2, x0, x1))
    outdrive = cyl("x", C, P.DIFF_BRG[0] / 2, cx, x0).union(head).cut(cup_cut("x", C, P.CVD_IN_X, x1, P.CVD_BALL_D))
    y0, y1 = P.PIN_END_Y - P.CUP_L - 0.5, P.PIN_END_Y - 0.5                     # input cup, open end at y0
    inp = cyl("y", C, P.CUP_D / 2, y0, y1).cut(cup_cut("y", C, P.DIFF_IN_Y, y0, P.BONE_C[2]))
    return union(
        cyl("x", C, P.DIFF_CASE_R, -cx, cx), gear,
        mirror_x(outdrive),                                                     # outdrives ARAC4011, slotted
        pin, cyl("y", C, P.PIN_BRG[0] / 2, P.PIN_END_Y, py0), inp,
    )


def bearings():
    idd, od, w = P.DIFF_BRG
    s = mirror_x(ring("x", C, od, idd, P.CAV_X, P.CAV_X + w))
    idd, od, w = P.PIN_BRG
    y1 = P.PIN_SEAT_Y - w
    s = s.union(ring("y", C, od, idd, y1, P.PIN_SEAT_Y))
    return s.union(ring("y", C, od, idd, y1 - P.PIN_RIB[0] - w, y1 - P.PIN_RIB[0]))


def cvd_points():
    return (P.CVD_IN_X, 0, P.Z_AX), (P.KP_X, 0, P.AXLE_Z)


def driveshafts(outer=None):
    """front CVD (ARRMA ARAC3983, x > 0 side): the ball with its cross pin in the outdrive cup of the diff, the
    shaft, the head in the cup of the axle at the outer joint, on the kingpin axis.
    outer = position of the outer joint when the wheel is not at ride height (the inner ball slides in its cup)"""
    p0, p1 = cvd_points()
    p0, p1 = Vector(*p0), _v(outer) if outer is not None else Vector(*p1)
    d = (p1 - p0).normalized()
    _kp, kd = kingpin()
    r, bl = P.CVD_HEAD_D / 2, P.CVD_BARREL[1] / 2
    xd = (d - kd * d.dot(kd)).normalized()                                      # head frame: z = barrel, x = shaft

    def w(x=0.0):
        return cq.Workplane(cq.Plane(origin=(p1 + xd * x).toTuple(), xDir=xd.toTuple(), normal=kd.toTuple()))
    head = (w().sphere(r).intersect(w().box(2 * r + 1, 2 * r + 1, 2 * bl))     # ball, flat at the barrel ends
            .cut(w().cylinder(2 * bl + 2, P.CVD_BARREL[0] / 2 + 0.1))           # bore for the barrel
            .cut(w((r + 1 - 3.2) / 2).box(r + 4.2, 2 * r + 2, P.CUP_SLOT)))     # slot for the pin (steering)
    return union(cyl2(p0.toTuple(), (p1 - d * 3.6).toTuple(), P.CVD_SHAFT_D / 2), ball(p0, d, P.CVD_BALL_D), head)


def rear_points():
    return (P.CVD_IN_X, 0, P.Z_AX), (P.RJ_X, 0, P.AXLE_Z_R)


def rear_dogbone(outer=None):
    """rear dogbone (ARRMA ARAC4031, x > 0 side): outdrive cup of the diff -> cup of the rear axle.
    outer = position of the outer joint when the wheel is not at ride height (the dogbone slides in its cups)"""
    p0, p1 = rear_points()
    p1 = tuple(outer) if outer is not None else p1
    _l, d, b = P.BONE_R
    v = Vector(*p1) - Vector(*p0)
    return union(cyl2(p0, p1, d / 2), ball(p0, v, b), ball(p1, v, b))


def axle(rear=False):
    """ARRMA axle with its joint cup (front: CVD axle ARAC3980, rear: wheel axle ARAC9420), the hex (pinned) with
    its outer thread and the wheel nut, x > 0 side. Built from the outer end of the stub inward (u)."""
    a, end, hx = (P.AXLE_R, P.AXLE_END_R, P.HEX_R) if rear else (P.AXLE_F, P.AXLE_END_F, P.HEX_F)
    az = P.AXLE_Z_R if rear else P.AXLE_Z
    c = (0, az)
    x = lambda u: end - u                                                       # noqa: E731
    seat_d = P.HUB_BRG_IN[0]
    flare = wp(cq.Solid.makeCone(4.0, seat_d / 2, a["seat"][0] - a["stub"], Vector(x(a["stub"]), 0, az),
                                 Vector(-1, 0, 0)))
    ln, fl, col = hx
    hin, hout = a["pin"] + fl / 2, a["pin"] - fl / 2                            # the flats of the hex, u
    hexf = wp(cq.Workplane("YZ").polygon(6, P.HEX_AF / math.cos(math.pi / 6)).extrude(fl).val()).translate(
        (x(hin), 0, az))
    nut = wp(cq.Workplane("YZ").polygon(6, P.HEX_AF / math.cos(math.pi / 6)).extrude(6.0).val()).translate(
        (x(hout) + 0.2, 0, az))                                           # wheel nut on the thread, on the rim
    body = union(cyl("x", c, 4.0, x(a["stub"]), x(0)), flare,
                 cyl("x", c, seat_d / 2, x(a["seat"][1]), x(a["seat"][0])),    # bearing seat
                 cyl("x", c, a["flange"][1] / 2, x(a["flange"][0]), x(a["seat"][1])),
                 cyl("x", c, a["cup_d"] / 2, x(a["L"]), x(a["flange"][0])))    # cup
    j = Vector(x(a["joint"]), 0, az)
    if rear:                                                                    # slotted cup for the dogbone ball
        body = body.cut(cup_cut("x", c, j.x, x(a["L"]), P.BONE_R[2]))
        cvd = []
    else:                                                                       # outer CVD joint (ARAC3990)
        _kp, kd = kingpin()
        pd = Vector(1, 0, 0).cross(kd).normalized() * (P.CVD_PIN[1] / 2)       # the pin: square to axle and barrel
        r, bd, bl = P.CVD_CUP_BORE / 2, P.CVD_BARREL[0] / 2, P.CVD_BARREL[1] / 2
        body = body.cut(cyl("x", c, r, x(a["L"]) - 1, j.x).union(sphere(j.toTuple(), r))).cut(
            cyl2((j - pd * 1.2).toTuple(), (j + pd * 1.2).toTuple(), P.CVD_PIN[0] / 2 + 0.15))   # holes for the pin
        cvd = [cyl2((j - pd).toTuple(), (j + pd).toTuple(), P.CVD_PIN[0] / 2),
               cyl2((j - kd * bl).toTuple(), (j + kd * bl).toTuple(), bd)]
    parts = [body, hexf, cyl("x", c, P.HEX_THREAD_D / 2, x(hout), x(hin - ln + col)), nut] + cvd
    if col:
        parts.append(cyl("x", c, P.HEX_AF / 2 - 0.5, x(hin + col), x(hin)))     # collar of the rear hex
    return union(*parts)


def hub_bearings(rear=False):
    """the two wheel bearings: 6702 (15 x 21 x 4) on the cup of the axle, 688 (8 x 16 x 5) on the stub"""
    c = (0, P.AXLE_Z_R if rear else P.AXLE_Z)
    (i0, i1), (o0, o1) = (P.HC_BRG_IN, P.HC_BRG_OUT) if rear else (P.KN_BRG_IN, P.KN_BRG_OUT)
    idd, od, _w = P.HUB_BRG_IN
    s = ring("x", c, od, idd, i0, i1)
    idd, od, _w = P.HUB_BRG_OUT
    return s.union(ring("x", c, od, idd, o0, o1))


def pivot_ball(z, y=0.0):
    """14 mm pivot ball (x > 0 side), screwed horizontally into the tip of the wishbone at height z;
    y = its position across the wishbone (caster)"""
    xt = P.HINGE_X + P.ARM_L                      # tip face of the wishbones
    r = P.BALL_D / 2 - 0.03
    hexagon = wp(cq.Workplane("YZ").polygon(6, 5.0 / math.cos(math.pi / 6)).extrude(4.0).val()).translate((P.KP_X + r - 3.5, y, z))
    return union(sphere((P.KP_X, y, z), r).cut(hexagon),                               # ball with its hex socket
                 cyl("x", (y, z), P.BALL_NECK_D / 2, xt, P.KP_X),                      # neck
                 cyl("x", (y, z), P.BALL_NECK_D / 2 + 1.5, xt, xt + 2.0),              # collar on the tip face
                 cyl("x", (y, z), P.BALL_THREAD_D / 2 - 0.55, xt - P.BALL_THREAD_L, xt))    # M6 thread


def kingpin():
    """point on the kingpin axis and its direction (lower pivot ball -> upper pivot ball)"""
    a, b = Vector(P.KP_X, P.BALL_Y_LO, P.Z_LO), Vector(P.KP_X, P.BALL_Y_UP, P.Z_UP)
    return a, (b - a).normalized()


def _nut(y, x, z, af=5.5, h=2.4):
    """hexagon with its axis along y"""
    return wp(cq.Workplane("XZ").polygon(6, af / math.cos(math.pi / 6)).extrude(-h).val()).translate((x, y, z))


def hinge_pin(x, z):
    """plain hinge pin 4 x 60 (x > 0 side): from the outer face of one ear to the other; the pin plates hold it"""
    return cyl("y", (x, z), P.PIN_D / 2 - 0.02, -P.PIN_L / 2, P.PIN_L / 2)


def _sleeve(x, z, y0, y1):
    return ring("y", (x, z), P.SHOCK_SLEEVE, P.PIN_THREAD + 0.2, y0, y1)


def _plate_screw(x, z, y_face, sign=1):
    """M3 countersunk screw of a pin plate: head in the plate (outer face at y_face), shank into the insert"""
    t = P.PIN_PLATE[1]
    d = P.SCREW_D * 1.9
    head = wp(cq.Solid.makeCone(1.5, d / 2 - 0.1, (d - P.SCREW_D) / 2, Vector(x, y_face - sign * (d - P.SCREW_D) / 2, z),
                                Vector(0, sign, 0)))
    y_in = y_face - sign * (t + P.INSERT_L - 1.0)
    return head.union(cyl("y", (x, z), 1.45, *sorted((y_in, y_face - sign * 0.5))))


def pins():
    """hinge pins of a housing (x > 0 side). Lower pin: plain 4 x 60. Upper pin: 4 x 60 with an M3 end on the
    shock side; on it a sleeve from the pin plate to the ball of the shock, a washer and a locknut. The nut clamps
    plate, sleeve and ball against the 4 mm shoulder of the pin (the ball itself is part of the shock)."""
    hx, zu, oy = P.HINGE_X, P.Z_UP, P.OUT_Y
    bw = P.SHOCK_BALL[1]
    y_ball = P.SHOCK_Y + bw / 2                                 # front face of the ball
    up = union(cyl("y", (hx, zu), P.PIN_D / 2 - 0.02, -oy, oy),
               cyl("y", (hx, zu), P.PIN_THREAD / 2 - 0.05, oy, y_ball + 0.8 + 4.0 + 1.0),         # M3 end
               _sleeve(hx, zu, oy + P.PIN_PLATE[1], P.SHOCK_Y - bw / 2),
               ring("y", (hx, zu), 6.0, 3.2, y_ball, y_ball + 0.8),                               # washer
               _nut(y_ball + 0.8 + 4.0, hx, zu, h=4.0))                                           # locknut
    plates = union(*[_plate_screw(hx, (P.Z_LO + P.Z_UP) / 2, sy * (oy + P.PIN_PLATE[1]), sy) for sy in (1, -1)])
    return union(hinge_pin(hx, P.Z_LO), up, plates)


def outer_pins():
    """rear section: the two hinge pins of the hub carrier (x > 0 side) - the same plain pin as the lower one in
    the housing - and the screws of its two pin plates"""
    x = (P.HC_X0 + P.HC_X1) / 2
    plates = union(*[_plate_screw(x, (P.Z_LO + P.Z_UP) / 2, sy * (P.OUT_Y + P.PIN_PLATE[1]), sy) for sy in (1, -1)])
    return union(hinge_pin(P.RP_X, P.Z_LO), hinge_pin(P.RP_X, P.Z_UP), plates)


def shock_ball_screw():
    """lower shock mount (x > 0 side): an M3 screw through the lower ball of the shock and a 2 mm sleeve into the
    insert of the lug of the lower wishbone, with a washer under its head"""
    x, z = P.HINGE_X + P.SHOCK_RUN, P.Z_LO
    bw = P.SHOCK_BALL[1]
    y_ball = P.SHOCK_Y + bw / 2
    return union(cyl("y", (x, z), P.PIN_THREAD / 2 - 0.05, P.LUG_Y - P.INSERT_L + 1, y_ball + 0.8),
                 _sleeve(x, z, P.LUG_Y, P.SHOCK_Y - bw / 2),
                 ring("y", (x, z), 6.0, 3.2, y_ball, y_ball + 0.8),                                # washer
                 cyl("y", (x, z), 2.85, y_ball + 0.8, y_ball + 0.8 + 1.65))                       # button head


def dogbone_end():
    """the end of the centre dogbone (ARAC4032) in the input cup of the diff"""
    y = P.DIFF_IN_Y
    _l, d, b = P.BONE_C
    return union(cyl("y", C, d / 2, P.FRONT_SPLIT_Y - P.FRONT_Y, y), ball((0, y, P.Z_AX), (0, 1, 0), b))


def screws():
    """M3 countersunk screws from below, M3 screws from the top through brace and caps"""
    out = None
    for sx in (1, -1):
        for sy in (1, -1):
            x, y = P.BASE_SCREWS[0]
            b = cyl("z", (sx * x, sy * y), 1.5, 0.2, P.T_PLATE + P.INSERT_L - 0.5)
            x, y = P.CAP_SCREWS[0]
            zt = P.Z_TOP + P.T_BRACE + (P.BODY_PLATE_T if sy > 0 else 0.0)   # the outer pair: through the body post plate
            t = cyl("z", (sx * x, sy * y), 1.5, zt - (P.CAP_SCREW_L_POST if sy > 0 else P.CAP_SCREW_L), zt).union(
                cyl("z", (sx * x, sy * y), 2.7, zt, zt + 3.0))
            out = b.union(t) if out is None else out.union(b).union(t)
    return out


def shock_points():
    y = P.SHOCK_Y
    return Vector(P.HINGE_X, y, P.Z_UP), Vector(P.HINGE_X + P.SHOCK_RUN, y, P.Z_LO)


def shocks(lower=None, rear=False):
    """body, spring, rod + ball cups (x > 0 side): both ends snap onto ball heads in front of the housing.
    lower = position of the lower ball head when the wishbone is not at ride height; rear: the longer rear shock"""
    y = P.SHOCK_Y
    a, b = shock_points()
    b = Vector(*lower) if lower is not None else b
    d = (b - a).normalized()
    bd, bw, bore = P.SHOCK_BALL
    eo, et = P.SHOCK_EYE
    body = cyl2((a + d * 8).toTuple(), (a + d * (7 + P.DONOR_SHOCK_BODY_L[rear])).toTuple(), P.DONOR_SHOCK_BODY_R)
    spring = cyl2((a + d * 18).toTuple(), (b - d * 11).toTuple(), P.DONOR_SHOCK_SPRING_R).cut(
        cyl2((a + d * 17).toTuple(), (b - d * 10).toTuple(), P.DONOR_SHOCK_SPRING_R - 2.2))
    ends = []
    for p in (a, b):                                    # ball ends: an eye with the composite ball pressed in
        eye = cyl("y", (p.x, p.z), eo / 2, y - et / 2, y + et / 2).cut(sphere(p.toTuple(), bd / 2))
        ball = sphere(p.toTuple(), bd / 2).intersect(box(p.x - bd, p.x + bd, y - bw / 2, y + bw / 2, p.z - bd, p.z + bd))
        ends += [eye, ball.cut(cyl("y", (p.x, p.z), bore / 2, y - bd, y + bd))]
    rod = union(cyl2((a + d * (eo / 2 - 1)).toTuple(), (b - d * (eo / 2 - 1)).toTuple(), 2.0), *ends)
    return body, spring, rod


def wheel(rear=False):
    """tyre and rim (x > 0 side), straight ahead. The hub of the rim sits on the flats of the hex: its disc ends at
    HUB_X, where the wheel nut clamps it"""
    d, w = P.TYRE
    x0, c = P.WHEEL_IN_X, (0, P.AXLE_Z_R if rear else P.AXLE_Z)
    r_rim = P.RIM_OD / 2
    xd = P.HUB_X - 4.0
    tyre = cyl("x", c, d / 2, x0, x0 + w).edges().fillet(5).cut(cyl("x", c, r_rim, x0 - 1, x0 + w + 1))
    rim = ring("x", c, 2 * r_rim, P.RIM_ID, x0, x0 + w).union(ring("x", c, P.RIM_ID + 1, P.HEX_AF, xd, xd + 4))
    return tyre, rim
