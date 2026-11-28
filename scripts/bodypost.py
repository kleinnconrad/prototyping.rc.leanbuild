"""Body posts (Conrad: where the ARRMA Infraction 6S has them, so its bodies fit). The posts are ARRMA's own
(Body Post Set ARAC3476: post and oval platform); they stand on a body post plate at each end of the car.

body post plate (3 mm carbon, 2D cut): lies on the top brace over the front of the diff housing and reaches in front
    of it - a bar across the car with two strips back over the bearing-cap screws, a stabilising triangle in each
    inside corner. The two outer cap screws of the housing hold it (3 mm longer screws). The SAME part at both
    ends: it has the holes of the front pair and of the rear pair; the rear section turns it with everything else.
posts: pushed down through the plate, their cross lug rests on it, a body clip under the plate holds them. The
    oval platform sits at the height of the Infraction's platform above the ground.

Module coordinates (front bulkhead): origin = diff centre, y forward (the rear section: toward the rear of the car).
"""
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.geometry import box as sbox
from cqkit import *
import params as P

Z0 = P.Z_TOP + P.T_BRACE                 # underside of the plate = top of the top brace
Z1 = Z0 + P.BODY_PLATE_T


def plate_2d():
    bx, by0, by1 = P.BODY_PLATE_BAR
    sx0, sx1, sy0 = P.BODY_PLATE_STRIP
    t = P.BODY_PLATE_TRI
    right = [(sx0, sy0), (sx1, sy0), (sx1, by0 - t), (sx1 + t, by0), (bx, by0), (bx, by1)]
    left = [(-x, y) for x, y in reversed(right)]
    inner = [(-sx0, by0 - t), (-sx0 + t, by0), (sx0 - t, by0), (sx0, by0 - t)]  # notch between the strips
    return bevel2d(Polygon(right + left + inner), 3.0)


def post_holes():
    """(x, y) of all four post holes: the front pair and the rear pair"""
    return [(sx * x, y) for x, y, _z in (P.POST_F, P.POST_R) for sx in (1, -1)]


def screw_holes():
    x, y = P.CAP_SCREWS[0]
    return [(x, y), (-x, y)]


def holes_dxf():
    return [(x, y, P.POST_D + 0.5) for x, y in post_holes()] + [(x, y, P.SCREW_D) for x, y in screw_holes()]


def plate():
    s = extrude2d(plate_2d(), Z0, Z1, 0.4)
    cut = [chole("z", p, (P.POST_D + 0.5) / 2, Z0, Z1) for p in post_holes()]
    cut += [chole("z", p, P.SCREW_D / 2, Z0, Z1) for p in screw_holes()]
    return s.cut(union(*cut))


# ---------------------------------------------------------------- context: the ARRMA posts
def posts(rear=False):
    """the pair of posts of one end with their platforms; the platform at the Infraction's height above the ground"""
    hx, y, h = P.POST_R if rear else P.POST_F
    zp = h - (P.RIDE_H_R if rear else P.RIDE_H)             # top of the platform above the underside of the plate
    pl, pw, pt = P.POST_PAD
    out = []
    for x in (hx, -hx):
        stem = cyl("z", (x, y), P.POST_D / 2, Z1 - P.BODY_PLATE_T - P.POST_BELOW, zp + P.POST_TOP - P.POST_D / 2)
        top = sphere((x, y, zp + P.POST_TOP - P.POST_D / 2), P.POST_D / 2)
        lug = cyl("y", (x, Z1 + P.POST_LUG[0] / 2), P.POST_LUG[0] / 2, y - P.POST_LUG[1] / 2, y + P.POST_LUG[1] / 2)
        pad = wp(cq.Solid.makeBox(pw - 0.01, pl - pw, pt, Vector(x - pw / 2, y - (pl - pw) / 2, zp - pt))).union(
            cyl("z", (x, y - (pl - pw) / 2), pw / 2, zp - pt, zp)).union(cyl("z", (x, y + (pl - pw) / 2), pw / 2, zp - pt, zp))
        pad = pad.cut(cyl("z", (x, y), P.POST_D / 2 + 0.3, zp - pt - 1, zp + 1))
        out.append(union(stem, top, lug, pad))
    return union(*out)
