"""Steering knuckle (MJF PA12, or metal print): three rectangular blocks and a steering arm.

- a square block around the two wheel bearings, outboard of the CVD joint,
- a socket block on the lower pivot ball (it sits on the ball from above) and one under the upper pivot ball,
- a steering arm behind the axle.
The kingpin axis runs through the two ball centres; the centre of the outer CVD joint lies on it. The knuckle
turns on the balls, so the steering angle is not limited by the joints.
Built for the x > 0 side in car coordinates; the other side is the mirrored part.
"""
from cqkit import *
import params as P

R = P.BALL_D / 2
S = P.SOCKET


def socket_block(x, zc, up):
    """block around a pivot ball; `up` = the block sits above the ball's opening (lower ball)"""
    z0, z1 = (zc - P.SOCKET_OPEN, zc + S) if up else (zc - S, zc + P.SOCKET_OPEN)
    return box(x - S, x + S, -S, S, z0, z1), z0, z1


def knuckle():
    hb = P.DONOR_HUB_BRG
    bx0, bx1 = P.KN_BRG_X, P.KN_BRG_X + P.KN_BARREL_L
    b = P.KN_BARREL
    lo, lz0, lz1 = socket_block(P.KP_LO_X, P.BALL_LO_Z, up=True)
    up, uz0, uz1 = socket_block(P.KP_UP_X, P.BALL_UP_Z, up=False)
    ay, at = P.STEER_ARM
    s = union(
        rbox(bx0, bx1, -b, b, P.AXLE_Z - b, P.AXLE_Z + b, 2, "|X"),            # bearing block
        lo, up,
        box(P.KP_LO_X, bx0 + 4, -S, S, lz0, lz1),                              # webs: socket blocks -> bearing block
        box(P.KP_UP_X, bx0 + 4, -S, S, uz0, uz1),
        rbox(bx0 - 4, bx0 + 4, ay - 5, -b + 1, P.AXLE_Z - at / 2, P.AXLE_Z + at / 2, 2),   # steering arm
    )
    cuts = union(
        cyl("x", (0, P.AXLE_Z), hb[1] / 2, bx0 - 1, bx0 + hb[2]),              # inner wheel bearing
        cyl("x", (0, P.AXLE_Z), hb[1] / 2, bx1 - hb[2], bx1 + 1),              # outer wheel bearing
        cyl("x", (0, P.AXLE_Z), hb[1] / 2 - 2, bx0 - 1, bx1 + 1),
        cyl("x", (0, P.AXLE_Z), P.CUP_D / 2 + 1.5, P.KP_AXLE_X - 12, bx0),     # room for the joint cup of the axle
        sphere((P.KP_LO_X, 0, P.BALL_LO_Z), R), sphere((P.KP_UP_X, 0, P.BALL_UP_Z), R),   # sockets
        cyl("z", (bx0, ay), 1.6, 0, 99),                                       # M3 for the tie rod ball
    )
    return s.cut(cuts)
