"""Steering knuckle (MJF PA12, or metal print): a rectangular block, two jaws and a steering arm.

- a block around the two wheel bearings, outboard of the CVD joint, as tall as the distance between the balls,
- a jaw on the lower pivot ball (it sits on the ball from above) and one under the upper pivot ball,
- a steering arm behind the axle.
Every outer edge is chamfered, every inside corner has a stabilising triangle.
The kingpin axis runs through the two ball centres; the centre of the outer CVD joint lies on it. The knuckle
turns on the balls, so the steering angle is not limited by the joints.
Built for the x > 0 side in car coordinates; the other side is the mirrored part.
"""
from cqkit import *
import params as P

R = P.BALL_D / 2
S = P.SOCKET


def knuckle():
    hb = P.DONOR_HUB_BRG
    bx0, bx1 = P.KN_BRG_X, P.KN_BRG_X + P.KN_BARREL_L
    b, e = P.KN_BARREL, 2.0
    z0, z1 = P.BALL_LO_Z - P.SOCKET_OPEN, P.BALL_UP_Z + P.SOCKET_OPEN       # the block spans both pivot balls
    lz1, uz0 = P.BALL_LO_Z + S, P.BALL_UP_Z - S
    ay, at = P.STEER_ARM
    az0, az1 = P.AXLE_Z - at / 2, P.AXLE_Z + at / 2
    ax1 = bx0 + at
    t = 2.5
    s = union(
        chbox(bx0, bx1, -b, b, z0, z1),                                        # bearing block
        chbox(P.KP_LO_X - S, bx0 + e, -b, b, z0, lz1),                         # lower jaw: sits on the lower ball
        chbox(P.KP_UP_X - S, bx0 + e, -b, b, uz0, z1),                         # upper jaw: sits under the upper ball
        chbox(bx0, ax1, ay - 5, -b + e, az0, az1),                             # steering arm
        tri_prism("y", (bx0, lz1), (-1, 1), t, -b, b),                         # triangles: jaws <-> block
        tri_prism("y", (bx0, uz0), (-1, -1), t, -b, b),
        tri_prism("z", (ax1, -b), (1, -1), t, az0, az1),                       # triangles: steering arm <-> block
        tri_prism("x", (-b, az1), (-1, 1), t, bx0, ax1),
        tri_prism("x", (-b, az0), (-1, -1), t, bx0, ax1),
    )
    cuts = union(
        chole("x", (0, P.AXLE_Z), hb[1] / 2, bx0, bx0 + hb[2], cb=0),          # inner wheel bearing
        chole("x", (0, P.AXLE_Z), hb[1] / 2, bx1 - hb[2], bx1, ca=0),          # outer wheel bearing
        cyl("x", (0, P.AXLE_Z), hb[1] / 2 - 2, bx0 - 1, bx1 + 1),
        cyl("x", (0, P.AXLE_Z), P.CUP_D / 2 + 1.5, P.KP_AXLE_X - 12, bx0),     # room for the joint cup of the axle
        sphere((P.KP_LO_X, 0, P.BALL_LO_Z), R), sphere((P.KP_UP_X, 0, P.BALL_UP_Z), R),   # sockets
        chole("z", ((bx0 + ax1) / 2, ay), 1.6, az0, az1),                      # M3 for the tie rod ball
    )
    return s.cut(cuts)
