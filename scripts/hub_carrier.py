"""Rear hub carrier (MJF PA12, or metal print): the wheel does not steer, so the carrier hangs on hinge pins.

- a rectangular plate inboard of the wheel, as wide as the diff housing and as tall as the distance between
  the wishbones,
- four rectangular ears on its inboard side, like the ears of the housing: two at the bottom, two at the top.
  The outer hinge barrel of a wishbone sits between each pair; the hinge pin is the same pin as the lower one
  in the housing. Every ear has a stabilising triangle at its foot and a small one in the corner beside it,
- a square block around the two wheel bearings in the middle, on the wheel side.
Both hinge axes are parallel to the ones in the housing, so the carrier moves up and down without turning:
no toe link is needed. Toe-in: the bearing block and its bores are turned by REAR_TOE about the vertical through
the centre of the driveshaft joint; plate and ears stay square to the car. Camber is 0.
Built for the x > 0 side of the front bulkhead coordinates (= the left side of the car, the rear section is
turned by 180 deg): the front of the wheel is at -y there. The other side is the mirrored part.
"""
from cqkit import *
import params as P

X0, X1 = P.HC_X0, P.HC_X1                             # inboard / wheel side of the plate


def hub_carrier():
    hb = P.DONOR_HUB_BRG
    oy, cy, h, e, t = P.OUT_Y, P.CAV_Y, P.HC_EAR, 2.0, P.HC_TRI
    b, za = P.KN_BARREL, P.AXLE_Z
    z0, z1 = P.Z_LO - h, P.Z_UP + h
    bx0, bx1 = P.KN_BRG_X, P.KN_BRG_X + P.KN_BARREL_L
    xe = P.RP_X - h                                                            # inboard edge of the ears
    toe = lambda w: w.rotate((P.KP_X, 0, 0), (P.KP_X, 0, 1), -P.REAR_TOE)  # noqa: E731  front of the wheel (-y) inward
    parts = [
        chbox(X0, X1, -oy, oy, z0, z1),                                        # plate
        toe(chbox(X1 - e, bx1, -b, b, za - b, za + b)),                        # bearing block
        toe(frustum("x", (0, za), (b + TRI + e, b + TRI + e), (b, b), X1 - e, X1 + TRI)),   # triangles around it
    ]
    for zp, sz in ((P.Z_LO, 1), (P.Z_UP, -1)):
        zf = zp + sz * h                                                       # face of the ear toward the axle
        zo = zp - sz * h                                                       # ... and its outer face = end of the plate
        # everything below the sloping face of the stabilising triangle (the small triangles end on it)
        under = prism("xz", [(X0 + 3, zo - sz), (xe - 1, zo - sz), (xe - 1, zf), (X0 - t, zf), (X0, zf + sz * t),
                             (X0 + 3, zf + sz * t)], -oy - 1, oy + 1)
        for sy in (1, -1):
            ya, yb = sorted((sy * cy, sy * oy))
            za_, zb_ = sorted((zo, zf + sz * t))
            parts += [chbox(xe, X0 + e, ya, yb, zp - h, zp + h),               # ear
                      tri_prism("y", (X0, zf), (-1, sz), t, ya, yb),                 # stabilising triangle
                      tri_prism("z", (X0, sy * cy), (-1, -sy), TRI, za_, zb_, ends="a" if sz > 0 else "b").intersect(under)]
    s = union(*parts)
    cuts = [
        toe(chole("x", (0, za), hb[1] / 2, X0 - 0.5, bx0 + hb[2], cb=0)),      # inner wheel bearing, from inboard
        toe(chole("x", (0, za), hb[1] / 2, bx1 - hb[2], bx1, ca=0)),           # outer wheel bearing, from the wheel side
        toe(cyl("x", (0, za), hb[1] / 2 - P.BRG_LIP[1], bx0 + hb[2] - 1, bx1 - hb[2] + 1)),    # lip between them
    ]
    for zp in (P.Z_LO, P.Z_UP):                                                # hinge pins: lead-in on every ear face
        for ya, yb in ((cy, oy), (-oy, -cy)):
            cuts.append(chole("y", (P.RP_X, zp), P.PIN_D / 2, ya, yb))
    return s.cut(union(*cuts))
