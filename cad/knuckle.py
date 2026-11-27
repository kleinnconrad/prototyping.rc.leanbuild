"""Steering knuckle (MJF PA12, or metal print): ARRMA-style pivot ball upright made of rectangles and triangles.

- a vertical rectangular plate inboard of the wheel, as tall as the distance between the wishbones,
- a socket for a pivot ball at the bottom and at the top. The balls are screwed horizontally into the wishbone
  tips; they go into the sockets from the wheel side and a square retainer cap with two screws holds each one,
- a square block around the two wheel bearings in the middle, on the wheel side,
- a steering arm behind the axle.
The kingpin axis runs through the two ball centres; the centre of the outer CVD joint lies on it.
Every outer edge is chamfered, every inside corner has a stabilising triangle.
Built for the x > 0 side in car coordinates; the other side is the mirrored part.
"""
from cqkit import *
import params as P

RB = P.BALL_D / 2
X0, X1 = P.KP_X - P.KN_IN, P.KP_X + P.KN_OUT          # inboard / outboard face of the plate


def knuckle():
    hb = P.DONOR_HUB_BRG
    wy, b, e, t = P.KN_Y, P.KN_BARREL, 2.0, 2.5
    z0, z1 = P.Z_LO - P.KN_END, P.Z_UP + P.KN_END
    bx0, bx1 = P.KN_BRG_X, P.KN_BRG_X + P.KN_BARREL_L
    ay, at = P.STEER_ARM
    az0, az1 = P.AXLE_Z - at / 2, P.AXLE_Z + at / 2
    ax1 = X0 + at
    s = union(
        chbox(X0, X1, -wy, wy, z0, z1),                                        # the plate
        chbox(X1 - e, bx1, -wy, wy, P.AXLE_Z - b, P.AXLE_Z + b),               # bearing block, as wide as the plate
        tri_prism("y", (X1, P.AXLE_Z + b), (1, 1), TRI, -wy, wy),              # triangles: bearing block <-> plate
        tri_prism("y", (X1, P.AXLE_Z - b), (1, -1), TRI, -wy, wy),
        chbox(X0, ax1, ay - 5, -wy + e, az0, az1),                             # steering arm
        tri_prism("x", (-wy, az1), (-1, 1), t, X0, ax1),                       # triangles: steering arm <-> plate
        tri_prism("x", (-wy, az0), (-1, -1), t, X0, ax1),
        tri_prism("z", (ax1, -wy), (1, -1), t, az0, az1),
    )
    cuts = [
        chole("x", (0, P.AXLE_Z), hb[1] / 2, bx0, bx0 + hb[2], ca=0, cb=0),    # inner wheel bearing
        chole("x", (0, P.AXLE_Z), hb[1] / 2, bx1 - hb[2], bx1, ca=0),          # outer wheel bearing
        cyl("x", (0, P.AXLE_Z), hb[1] / 2 - 2, bx0 - 1, bx1 + 1),
        chole("x", (0, P.AXLE_Z), P.CUP_D / 2 + 1.5, X0, bx0, cb=0),           # room for the joint cup of the axle
        chole("z", ((X0 + ax1) / 2, ay), 1.6, az0, az1),                       # M3 for the tie rod ball
    ]
    k = P.KN_CAP_SCREW
    for z in (P.Z_LO, P.Z_UP):
        cuts += [
            sphere((P.KP_X, 0, z), RB, "x"),                                   # socket: the ball seats against a lip
            cyl("x", (0, z), RB + 0.1, P.KP_X, X1 + 1),                        # ... and goes in from the wheel side
            wp(cq.Solid.makeCone(RB + 1.6, RB - 1.4, P.KN_IN - 3.9, Vector(X0 - 0.01, 0, z), AX["x"])),   # stud swings here
            cyl("x", (0, z), RB + 1.6, X0 - 1, X0),
            chole("x", (k, z + k), P.INSERT_D / 2, X1 - P.INSERT_L, X1, ca=0),     # M3 inserts for the cap screws
            chole("x", (-k, z - k), P.INSERT_D / 2, X1 - P.INSERT_L, X1, ca=0),
        ]
    return s.cut(union(*cuts))


def retainer_cap():
    """square cap that holds a pivot ball in its socket. Part coordinates: ball centre at the origin,
    +x toward the wheel. The same part fits all four sockets."""
    x0, x1, h, k = P.KN_OUT, P.KN_OUT + P.KN_CAP_T, P.KN_Y, P.KN_CAP_SCREW
    s = chbox(x0, x1, -h, h, -h, h)
    d = P.SCREW_D * 1.9
    cuts = [sphere((0, 0, 0), RB, "x")]                                        # the ball seats in a shallow dish
    for y, z in ((k, k), (-k, -k)):
        cuts.append(cyl("x", (y, z), P.SCREW_D / 2, x0 - 1, x1 + 1))
        cuts.append(wp(cq.Solid.makeCone(P.SCREW_D / 2, d / 2, (d - P.SCREW_D) / 2,
                                         Vector(x1 - (d - P.SCREW_D) / 2, y, z), AX["x"])))   # countersink
    return s.cut(union(*cuts))
