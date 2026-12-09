"""Rear hub carrier (MJF PA12, or metal print): the wheel does not steer, so the carrier hangs on hinge pins.

A slim upright, 40 mm wide:
- two posts in the plane of the two outer hinge pins, one in front of the wishbone tips and one behind them. Each
  post has a square pin eye at the bottom and at the top and a slim web between them (triangles where the eyes
  run into it). The tip of a wishbone - a short hinge barrel - sits between the two eyes of one height,
- a short crossbar between the webs, above the wheel axle (a triangle in each corner),
- an octagonal barrel along the wheel axle for the wheel bearings of the ARRMA rear axle. It leaves the webs on
  the wheel side (triangles around it) and reaches into the rim: a 6702 (15 x 21 x 4) on the cup of the axle,
  pressed in from the inboard side between the posts, and a 688 (8 x 16 x 5) on the stub, pressed in from the
  wheel side; each against a lip 1 mm high. Beyond the 6702 the barrel tapers to a slimmer nose. Between the
  posts its underside rises to the crossbar at 45 deg, like a mitred tube (a triangle along each post): the
  carrier is open there, for the tip of the lower wishbone and the driveshaft,
- the pin plates are the ones of the housing (bulkhead.pin_plate): one on the outer face of each post, its screw
  in an insert in the web, between the pins. The plate is 1 mm wider than the eyes on each side.
Both hinge axes are parallel to the ones in the housing, so the carrier moves up and down without turning:
no toe link is needed. Toe-in: the barrel and its bores are turned by REAR_TOE about the vertical through the
centre of the dogbone joint (RJ_X); the posts stay square to the car. Camber is 0.
Built for the x > 0 side of the front bulkhead coordinates (= the left side of the car, the rear section is
turned by 180 deg): the front of the wheel is at -y there. The other side is the mirrored part.
"""
import math
from cqkit import *
import params as P
import bulkhead as B

PX = P.RP_X                                           # the plane of the outer hinge pins
X0, X1 = PX - P.HC_T / 2, PX + P.HC_T / 2             # inboard / wheel side of the webs
HY, CY = P.HC_Y, P.HC_Y - P.HC_T                      # outer / inner faces of the posts


def toe(w):
    """turn about the vertical through the dogbone joint: the front of the wheel (-y) inward"""
    return w.rotate((P.RJ_X, 0, 0), (P.RJ_X, 0, 1), -P.REAR_TOE)


def _octagon(x, r):
    """regular octagon around the wheel axle in the plane x, r = half its width across the flats"""
    k = r * math.tan(math.pi / 8)
    pts = [(k, r), (-k, r), (-r, k), (-r, -k), (-k, -r), (k, -r), (r, -k), (r, k)]
    return cq.Wire.makePolygon([Vector(x, y, P.AXLE_Z_R + z) for y, z in pts], close=True)


def _post(sy):
    """post on the side sy: two square pin eyes, a web between them"""
    hx = hz = P.HC_EAR
    w, zl, zu = P.HC_T / 2, P.Z_LO, P.Z_UP
    s = hx - w
    pts = [(-hx, zl - hz), (hx, zl - hz), (hx, zl + hz), (w, zl + hz + s), (w, zu - hz - s), (hx, zu - hz),
           (hx, zu + hz), (-hx, zu + hz), (-hx, zu - hz), (-w, zu - hz - s), (-w, zl + hz + s), (-hx, zl + hz)]
    return prism("xz", [(PX + x, z) for x, z in pts], *sorted((sy * CY, sy * HY))).edges().chamfer(CH)


def hub_carrier():
    bi, bo = P.HUB_BRG_IN, P.HUB_BRG_OUT
    e, za = 2.0, P.AXLE_Z_R
    b = bi[1] / 2 + P.HC_WALL[0]                                               # barrel, across the flats
    bn = bi[1] / 2 - P.BRG_LIP[1] + P.HC_WALL[1]                               # ... and its nose
    (i0, i1), (o0, o1) = P.HC_BRG_IN, P.HC_BRG_OUT
    bx1 = o1 - P.BRG_PROUD                                                     # end of the barrel: the hex clears it
    xs = i1 + P.BRG_LIP[0]                                                     # the nose begins behind the lip of the 6702
    lip = P.BRG_LIP[0]
    zt = za + b                                                                # crossbar: as high as the barrel
    barrel = wp(cq.Solid.makeLoft([_octagon(X0 + 1.3, b), _octagon(xs, b), _octagon(xs + b - bn, bn),
                                   _octagon(bx1, bn)], True)).faces(">X").edges().chamfer(CH)
    foot = wp(cq.Solid.makeLoft([_octagon(X1 - e, b + TRI + e), _octagon(X1 + TRI, b)], True))    # triangles: barrel <->
    body = union(                                                                                 # webs and crossbar
        chbox(X0, X1, -CY - e, CY + e, za - TRI, zt),                          # crossbar: up to the top of the barrel
        toe(barrel),
        toe(foot).intersect(box(X0, bx1, -HY, HY, 0, zt)),                     # ... not above the crossbar
    )
    # between the posts the underside rises to the inboard face at 45 deg: x + z = X0 + za
    at = lambda w: w.rotate((0, 0, 0), (0, 1, 0), 45).translate((X0, 0, za))   # noqa: E731  x -> down the mitre
    body = body.cut(at(box(-2 * b, 4 * b, -CY, CY, -4 * b, 0)))
    parts = [_post(1), _post(-1), body]
    for sy in (1, -1):                                                         # triangles: crossbar and mitre <-> posts
        parts += [tri_prism("x", (sy * CY, zt), (-sy, 1), TRI, X0, X1),
                  at(tri_prism("x", (sy * CY, 0), (-sy, -1), 2.0, -2 * TRI, (X1 + 1 - X0) * math.sqrt(2), ends="b"))
                  .intersect(box(X0, bx1, -CY, CY, 0, 99))]
    s = union(*parts)
    cuts = [
        toe(chole("x", (0, za), bi[1] / 2, X0, i1, cb=0)),                     # 6702, from inboard between the posts
        toe(cyl("x", (0, za), bi[1] / 2 - P.BRG_LIP[1], i1 - 1, o0 - lip)),    # its lip
        toe(cyl("x", (0, za), bo[1] / 2 - P.BRG_LIP[1], o0 - lip - 1, o0 + 1)),    # lip of the 688
        toe(chole("x", (0, za), bo[1] / 2, o0, bx1 + 1, ca=0)),                # 688, from the wheel side
    ]
    for zp in (P.Z_LO, P.Z_UP):                                                # hinge pins: lead-in on every eye face
        for ya, yb in ((CY, HY), (-HY, -CY)):
            cuts.append(chole("y", (PX, zp), P.PIN_D / 2, ya, yb))
    for sy in (1, -1):                                                         # inserts for the pin plates
        cuts.append(chole("y", (PX, B.PIN_SCREW_Z), P.INSERT_D / 2, *sorted((sy * HY, sy * (HY - P.INSERT_L))),
                          ca=0.4 if sy < 0 else 0, cb=0.4 if sy > 0 else 0))
    return s.cut(union(*cuts))


def pin_plate():
    """the pin plate of the housing, in place on the front face (+y) of the carrier"""
    return B.pin_plate(PX, HY)
