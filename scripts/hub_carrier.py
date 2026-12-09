"""Rear hub carrier (MJF PA12, or metal print): the wheel does not steer, so the carrier hangs on hinge pins.

A flat H in the plane of the two outer hinge pins, with the bearing barrel standing on its crossbar:
- two posts, one in front of the wishbones and one behind them, where the ears of the housing are (same width,
  same pin length: the outer hinge pin is the same pin as the lower one in the housing). Each post has a square
  pin eye at the bottom and at the top and a slim web between them (triangles where the eyes run into it). The
  outer hinge barrel of a wishbone sits between the two eyes of one height,
- a crossbar between the webs, above the wheel axle (a triangle in each corner): it arches over the driveshaft,
- an octagonal barrel on the wheel side of the crossbar for the wheel bearings of the ARRMA rear axle (it reaches
  into the rim): a 6702 (15 x 21 x 4) on the cup of the axle, pressed in from the inboard side through the
  crossbar, and a 688 (8 x 16 x 5) on the stub, pressed in from the wheel side; each against a lip 1 mm high.
  Beyond the 6702 the barrel tapers to a slimmer nose. Its underside rises to the crossbar at 45 deg, like a
  mitred tube: below the axle the H is open, for the hinge barrel of the lower wishbone and the driveshaft,
- the pin plates are the ones of the housing (bulkhead.pin_plate): one on the outer face of each post, its screw
  in an insert in the web, between the pins. The plate is 1 mm wider than the eyes on each side: the eyes stay
  clear of the shock lug of the lower wishbone when it swings.
Both hinge axes are parallel to the ones in the housing, so the carrier moves up and down without turning:
no toe link is needed. Toe-in: the barrel and its bores are turned by REAR_TOE about the vertical through the
centre of the dogbone joint (RJ_X); the H stays square to the car. Camber is 0.
Built for the x > 0 side of the front bulkhead coordinates (= the left side of the car, the rear section is
turned by 180 deg): the front of the wheel is at -y there. The other side is the mirrored part.
"""
import math
from cqkit import *
import params as P
import bulkhead as B

PX = P.RP_X                                           # the plane of the outer hinge pins
X0, X1 = PX - P.HC_T / 2, PX + P.HC_T / 2             # inboard / wheel side of webs and crossbar


def _octagon(x, r):
    """regular octagon around the wheel axle in the plane x, r = half its width across the flats"""
    k = r * math.tan(math.pi / 8)
    pts = [(k, r), (-k, r), (-r, k), (-r, -k), (-k, -r), (k, -r), (r, -k), (r, k)]
    return cq.Wire.makePolygon([Vector(x, y, P.AXLE_Z_R + z) for y, z in pts], close=True)


def _break(s, on):
    """edge break on the sharp straight edges of s whose middle fulfils on(point)"""
    sel = [ed for ed, kind, straight in edge_kinds(solid(s)) if straight and kind == "convex" and on(ed.positionAt(0.5))]
    return wp(solid(s).chamfer(CH, None, sel)) if sel else s


def _post(sy):
    """post on the side sy: two square pin eyes, a web between them"""
    hx = hz = P.HC_EAR
    w, zl, zu = P.HC_T / 2, P.Z_LO, P.Z_UP
    s = hx - w
    pts = [(-hx, zl - hz), (hx, zl - hz), (hx, zl + hz), (w, zl + hz + s), (w, zu - hz - s), (hx, zu - hz),
           (hx, zu + hz), (-hx, zu + hz), (-hx, zu - hz), (-w, zu - hz - s), (-w, zl + hz + s), (-hx, zl + hz)]
    return prism("xz", [(PX + x, z) for x, z in pts], *sorted((sy * P.CAV_Y, sy * P.OUT_Y))).edges().chamfer(CH)


def hub_carrier():
    bi, bo = P.HUB_BRG_IN, P.HUB_BRG_OUT
    oy, cy, e, za = P.OUT_Y, P.CAV_Y, 2.0, P.AXLE_Z_R
    b = bi[1] / 2 + P.HC_WALL[0]                                               # barrel, across the flats
    bn = bi[1] / 2 - P.BRG_LIP[1] + P.HC_WALL[1]                               # ... and its nose
    zt = za + b                                                                # crossbar: as high as the barrel
    (i0, i1), (o0, o1) = P.HC_BRG_IN, P.HC_BRG_OUT
    bx1 = o1 - P.BRG_PROUD                                                     # end of the barrel: the hex clears it
    xs = i1 + P.BRG_LIP[0]                                                     # the nose begins behind the lip of the 6702
    lip = P.BRG_LIP[0]
    toe = lambda w: w.rotate((P.RJ_X, 0, 0), (P.RJ_X, 0, 1), -P.REAR_TOE)  # noqa: E731  front of the wheel (-y) inward
    barrel = wp(cq.Solid.makeLoft([_octagon(X1 - e, b), _octagon(xs, b), _octagon(xs + b - bn, bn),
                                   _octagon(bx1, bn)], True)).faces(">X").edges().chamfer(CH)
    foot = wp(cq.Solid.makeLoft([_octagon(X1 - e, b + TRI + e), _octagon(X1 + TRI, b)], True))    # triangles around it
    barrel = barrel.union(foot.intersect(box(X0, bx1, -oy, oy, 0, zt)))        # ... not above the crossbar
    # the underside rises to the underside of the crossbar at 45 deg (it begins 2 mm inside the crossbar)
    barrel = _break(barrel.cut(box(0, 2 * b, -oy, oy, -2 * b, 0).rotate((0, 0, 0), (0, 1, 0), 45).translate((X1 - e, 0, za))),
                    lambda p: abs(p.x - X1 + e + p.z - za) < 1e-4 and p.x > X1)
    parts = [
        _post(1), _post(-1),
        chbox(X0, X1, -cy - e, cy + e, za, zt),                                # crossbar: from the axle to the top of the barrel
        toe(barrel),
    ]
    for sy in (1, -1):                                                         # triangles: crossbar <-> posts
        parts += [tri_prism("x", (sy * cy, zt), (-sy, 1), TRI, X0, X1), tri_prism("x", (sy * cy, za), (-sy, -1), TRI, X0, X1)]
    s = union(*parts)
    cuts = [
        toe(chole("x", (0, za), bi[1] / 2, X0 - 2, i1, cb=0)),                 # 6702, from inboard through the crossbar
        toe(cyl("x", (0, za), bi[1] / 2 - P.BRG_LIP[1], i1 - 1, o0 - lip)),    # its lip
        toe(cyl("x", (0, za), bo[1] / 2 - P.BRG_LIP[1], o0 - lip - 1, o0 + 1)),    # lip of the 688
        toe(chole("x", (0, za), bo[1] / 2, o0, bx1 + 1, ca=0)),                # 688, from the wheel side
    ]
    for sy in (1, -1):                                                         # edge break where the arch begins
        cuts.append(toe(edge_cut("x", (sy * bi[1] / 2, za), (sy, 1), CH, X0 - 1, X1 - e)))
    for zp in (P.Z_LO, P.Z_UP):                                                # hinge pins: lead-in on every eye face
        for ya, yb in ((cy, oy), (-oy, -cy)):
            cuts.append(chole("y", (PX, zp), P.PIN_D / 2, ya, yb))
    for sy in (1, -1):                                                         # inserts for the pin plates
        cuts.append(chole("y", (PX, B.PIN_SCREW_Z), P.INSERT_D / 2, *sorted((sy * oy, sy * (oy - P.INSERT_L))),
                          ca=0.4 if sy < 0 else 0, cb=0.4 if sy > 0 else 0))
    return s.cut(union(*cuts))


def pin_plate():
    """the pin plate of the housing, in place on the front face (+y) of the carrier"""
    return B.pin_plate(PX)
