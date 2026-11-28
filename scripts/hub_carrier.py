"""Rear hub carrier (MJF PA12, or metal print): the wheel does not steer, so the carrier hangs on hinge pins.

- a rectangular plate inboard of the wheel, as wide as the diff housing and as tall as the distance between
  the wishbones,
- four rectangular ears on its inboard side, like the ears of the housing: two at the bottom, two at the top.
  The outer hinge barrel of a wishbone sits between each pair; the hinge pin is the same pin as the lower one
  in the housing. Every ear has a stabilising triangle at its foot and a small one in the corner beside it,
- a square barrel on the wheel side for the wheel bearings of the ARRMA rear axle (it reaches into the rim): a
  6702 (15 x 21 x 4) on the cup of the axle, pressed in from the inboard side through the plate, and a 688
  (8 x 16 x 5) on the stub, pressed in from the wheel side; each against a lip 1 mm high.
Both hinge axes are parallel to the ones in the housing, so the carrier moves up and down without turning:
no toe link is needed. Toe-in: the bearing block and its bores are turned by REAR_TOE about the vertical through
the centre of the dogbone joint (RJ_X); plate and ears stay square to the car. Camber is 0.
Built for the x > 0 side of the front bulkhead coordinates (= the left side of the car, the rear section is
turned by 180 deg): the front of the wheel is at -y there. The other side is the mirrored part.
"""
from shapely.geometry import box as sbox
from cqkit import *
import params as P
import bulkhead as B

X0, X1 = P.HC_X0, P.HC_X1                             # inboard / wheel side of the plate
PLATE_SCREW_X = (X0 + X1) / 2                         # screw of a pin plate: in the plate of the carrier


def hub_carrier():
    bi, bo = P.HUB_BRG_IN, P.HUB_BRG_OUT
    oy, cy, h, e, t = P.OUT_Y, P.CAV_Y, P.HC_EAR, 2.0, P.HC_TRI
    b, za = bi[1] / 2 + 3.0, P.AXLE_Z                                          # barrel: 3 mm around the 6702
    z0, z1 = P.Z_LO - h, P.Z_UP + h
    (i0, i1), (o0, o1) = P.HC_BRG_IN, P.HC_BRG_OUT
    bx1 = o1 - P.BRG_PROUD                                                     # end of the barrel: the hex clears it
    lip = P.BRG_LIP[0]
    xe = P.RP_X - h                                                            # inboard edge of the ears
    toe = lambda w: w.rotate((P.RJ_X, 0, 0), (P.RJ_X, 0, 1), -P.REAR_TOE)  # noqa: E731  front of the wheel (-y) inward
    parts = [
        chbox(X0, X1, -oy, oy, z0, z1),                                        # plate
        toe(chbox(X1 - e, bx1, -b, b, za - b, za + b)),                        # barrel of the wheel bearings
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
        toe(chole("x", (0, za), bi[1] / 2, X0 - 0.5, i1, cb=0)),               # 6702, from inboard through the plate
        toe(cyl("x", (0, za), bi[1] / 2 - P.BRG_LIP[1], i1 - 1, o0 - lip)),    # its lip
        toe(cyl("x", (0, za), bo[1] / 2 - P.BRG_LIP[1], o0 - lip - 1, o0 + 1)),    # lip of the 688
        toe(chole("x", (0, za), bo[1] / 2, o0, bx1 + 1, ca=0)),                # 688, from the wheel side
    ]
    for zp in (P.Z_LO, P.Z_UP):                                                # hinge pins: lead-in on every ear face
        for ya, yb in ((cy, oy), (-oy, -cy)):
            cuts.append(chole("y", (P.RP_X, zp), P.PIN_D / 2, ya, yb))
    for sy in (1, -1):                                                         # inserts for the pin plates
        cuts.append(chole("y", (PLATE_SCREW_X, B.PIN_SCREW_Z), P.INSERT_D / 2, *sorted((sy * oy, sy * (oy - P.INSERT_L))),
                          ca=0.4 if sy < 0 else 0, cb=0.4 if sy > 0 else 0))
    return s.cut(union(*cuts))


def pin_plate_2d():
    """pin plate of the hub carrier (carbon), in the plane of its front face: u = x, v = z. It covers the ends of
    both outer hinge pins and is screwed to the plate of the carrier"""
    h = P.HC_EAR
    return bevel2d(sbox(P.RP_X - h, P.Z_LO - h, X1, P.Z_UP + h), 1.5)


def pin_plate_holes():
    return [(PLATE_SCREW_X, B.PIN_SCREW_Z, P.SCREW_D)]


def pin_plate():
    """in place on the front face (+y) of the carrier"""
    return B.flat_plate(pin_plate_2d(), pin_plate_holes(), P.PIN_PLATE[1], P.OUT_Y)
