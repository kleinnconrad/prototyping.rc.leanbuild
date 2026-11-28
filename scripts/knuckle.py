"""Steering knuckle (MJF PA12, or metal print): ARRMA-style pivot ball upright made of rectangles and triangles.

- a vertical plate inboard of the wheel, as tall as the distance between the wishbones,
- a socket for a pivot ball at the bottom and at the top. The balls are screwed horizontally into the wishbone
  tips. On the wheel side each socket is as wide as the ball: the ball goes in from there and a square retainer
  cap with two screws holds it. On the inboard side only the stud passes, through a slim bore,
- a square block around the two wheel bearings in the middle, on the wheel side,
- a steering arm behind the axle.
The kingpin axis runs through the two ball centres; the centre of the outer CVD joint lies on it.

Steering angle: the knuckle turns around the fixed studs of the pivot balls. Two things make room for that:
- the bore for the stud on the inboard side of each socket is slim at the ball and widens toward the wishbone
  like a fan (stud_bore). Around it the socket stays closed and holds the ball,
- the plate is wedge-shaped in plan: narrow at its inboard face, full width at the ball plane, so its
  corners stay clear of the wishbone tips.
Built for the x > 0 side in car coordinates; the other side is the mirrored part.
"""
import math
from shapely.geometry import Polygon
from cqkit import *
import params as P

RB = P.BALL_D / 2
# Caster: the knuckle is built upright and then tilted about the wheel axle, so that the line through the two
# ball centres leans back by CASTER. Along that line the balls are further apart than their heights differ.
ZL = P.AXLE_Z - (P.AXLE_Z - P.Z_LO) / math.cos(math.radians(P.CASTER))        # lower / upper ball centre
ZU = P.AXLE_Z + (P.Z_UP - P.AXLE_Z) / math.cos(math.radians(P.CASTER))        # in the upright knuckle
X0, X1 = P.KP_X - P.KN_IN, P.KP_X + P.KN_OUT          # inboard / outboard face of the plate
XS = X0 + P.KN_FLANK                                  # the plate has its full width from here outward


def stud_bore(z):
    """cutter: the bore for the stud of a pivot ball on the inboard side of its socket. The ball goes into the
    socket from the wheel side; on the inboard side only its stud passes. The bore is slim at the ball and
    widens toward the wishbone like a fan, so the knuckle can turn around the fixed stud: sideways by
    SLOT_STEER both ways for the steering, up and down by GROOVE_FLARE for the suspension travel.
    Its section is a rectangle with a triangle in each of the four inside corners."""
    r, t = P.BALL_NECK_D / 2 + P.SLOT_PLAY, 1.0
    a, f = math.radians(P.SLOT_STEER), math.radians(P.GROOVE_FLARE)

    def section(d):                                   # d = distance from the ball centre toward the wishbone
        w, h = r / math.cos(a) + d * math.tan(a), r + 0.3 + d * math.tan(f)
        pts = [(w, h - t), (w - t, h), (t - w, h), (-w, h - t), (-w, t - h), (t - w, -h), (w - t, -h), (w, t - h)]
        return cq.Wire.makePolygon([Vector(P.KP_X - d, y, z + dz) for y, dz in pts], close=True)
    return wp(cq.Solid.makeLoft([section(0.0), section(P.KN_IN + 1.0)], True))


def knuckle():
    hb = P.DONOR_HUB_BRG
    wy, b, e, t = P.KN_Y, P.KN_BARREL, 2.0, 2.5
    z0, z1 = ZL - P.KN_END, ZU + P.KN_END
    bx0, bx1 = P.KN_BRG_X, P.KN_BRG_X + P.KN_BARREL_L
    ay, at = P.STEER_ARM
    az0, az1 = P.STEER_ARM_Z - at / 2, P.STEER_ARM_Z + at / 2               # the steering arm sits above the axle
    xa = X1 - at                                                                # steering arm: flush with the wheel side
    t_up = min(TRI, ZU - P.KN_Y - (P.AXLE_Z + b) - 0.35)                        # the upper retainer cap sits close above
    plan = Polygon([(X0, -P.KN_NOSE), (X0, P.KN_NOSE), (XS, wy), (X1, wy), (X1, -wy), (XS, -wy)])
    s = union(
        extrude2d(bevel2d(plan, 0.8), z0, z1, CH),                             # the plate: a wedge in plan
        chbox(X1 - e, bx1, -wy, wy, P.AXLE_Z - b, P.AXLE_Z + b),               # bearing block, as wide as the plate
        tri_prism("y", (X1, P.AXLE_Z + b), (1, 1), t_up, -wy, wy),            # triangles: bearing block <-> plate
        tri_prism("y", (X1, P.AXLE_Z - b), (1, -1), TRI, -wy, wy),
        chbox(xa, X1, ay - 5, -wy + e, az0, az1),                              # steering arm
        tri_prism("x", (-wy, az1), (-1, 1), t, xa, X1),                        # triangles: steering arm <-> plate
        tri_prism("x", (-wy, az0), (-1, -1), t, xa, X1),
        tri_prism("z", (X1, -wy), (1, -1), t, az0, min(az1, P.AXLE_Z + b)),    # ... and <-> bearing block
    )
    cuts = [
        chole("x", (0, P.AXLE_Z), hb[1] / 2, bx0, bx0 + hb[2], ca=0, cb=0),    # inner wheel bearing
        chole("x", (0, P.AXLE_Z), hb[1] / 2, bx1 - hb[2], bx1, ca=0),          # outer wheel bearing
        cyl("x", (0, P.AXLE_Z), hb[1] / 2 - P.BRG_LIP[1], bx0 - 1, bx1 + 1),              # the lip between the bearings
        chole("x", (0, P.AXLE_Z), hb[1] / 2 + 0.25, X0, bx0, cb=0),            # the inner bearing goes in from here;
                                                                               # room for the joint cup of the axle
        chole("z", ((xa + X1) / 2, ay), 1.6, az0, az1),                        # M3 for the tie rod ball
    ]
    k = P.KN_CAP_SCREW
    for z in (ZL, ZU):
        cuts += [
            sphere((P.KP_X, 0, z), RB, "x"),                                   # socket
            cyl("x", (0, z), RB + 0.1, P.KP_X, X1 + 1),                        # the ball goes in from the wheel side
            stud_bore(z),                                                      # slim bore for the stud
            chole("x", (k, z + k), P.INSERT_D / 2, X1 - P.INSERT_L, X1, ca=0),     # M3 inserts for the cap screws
            chole("x", (-k, z - k), P.INSERT_D / 2, X1 - P.INSERT_L, X1, ca=0),
        ]
    s = s.cut(union(*cuts))
    return s.rotate((0, 0, P.AXLE_Z), (1, 0, P.AXLE_Z), P.CASTER)             # caster: the top leans back


def retainer_cap():
    """square cap that holds a pivot ball in its socket: it stops the knuckle from sliding inward along the
    stud. A square opening in its middle shows the head of the pivot ball screw and lets a hex key reach it.
    Part coordinates: ball centre at the origin, +x toward the wheel. The same part fits all four sockets (on
    the left knuckle turned by a quarter turn: its two screws then sit on the other diagonal, as in the
    mirrored knuckle)."""
    x0, x1, h, k = P.KN_OUT, P.KN_OUT + P.KN_CAP_T, P.KN_Y, P.KN_CAP_SCREW
    s = chbox(x0, x1, -h, h, -h, h)
    d = P.SCREW_D * 1.9
    w, t = P.KN_CAP_WIN
    win = [(w, w - t), (w - t, w), (t - w, w), (-w, w - t), (-w, t - w), (t - w, -w), (w - t, -w), (w, t - w)]
    cuts = [sphere((0, 0, 0), RB, "x"),                                        # the ball seats in a shallow dish
            prism("yz", win, x0 - 1, x1 + 1),                                  # opening: square with corner triangles
            frustum("x", (0, 0), (w, w), (w + 0.9, w + 0.9), x1 - 0.4, x1 + 0.5)]   # its outer rim, broken
    for y, z in ((k, k), (-k, -k)):
        cuts.append(cyl("x", (y, z), P.SCREW_D / 2, x0 - 1, x1 + 1))
        cuts.append(wp(cq.Solid.makeCone(P.SCREW_D / 2, d / 2, (d - P.SCREW_D) / 2,
                                         Vector(x1 - (d - P.SCREW_D) / 2, y, z), AX["x"])))   # countersink
    return s.cut(union(*cuts))
