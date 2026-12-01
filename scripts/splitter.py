"""Splitters (Conrad: like the ARRMA Limitless, but by the principles of this car; splitter and mount carbon plates -
cheap to make). The same two parts at the front and at the rear: the rear section is
the front one turned by 180 deg, so are its splitter and mount.

splitter (4 mm carbon, the sheet of the chassis plate): a rectangle as wide as the car, lying in the plane of the
    chassis plate, so the floor goes on under it. Its rear edge butts against the end of the chassis plate, 5 mm in
    front of the tyre at full lock and full droop (SPLIT_Y); the outer front corners are cut off at an angle, as
    on the Limitless splitter (ARA320718).
mount (4 mm carbon plate, 2D cut): a T lying flat on top of both plates, across the joint - the stem on the end
    of the chassis plate in front of the diff housing, as wide as the housing; the bar across the splitter. Both
    plates are 4 mm thick, so it lies flat on both. A stabilising triangle in each inside corner.
    M3 x 12 countersunk screws from below, through the chassis plate (2) and through the splitter (2), through the
    mount into M3 locknuts on top (carbon takes no thread).

Module coordinates (front bulkhead): origin = diff centre, y forward, z = 0 = underside of the chassis plate.
"""
import math
from shapely.geometry import Polygon
from cqkit import *
import params as P


def _mirror(pts):
    return [(sx * x, y) for x, y in pts for sx in (1, -1)]


# ---------------------------------------------------------------- splitter (carbon)
def splitter_2d():
    y0, y1, w = P.SPLIT_Y, P.SPLIT_FRONT, P.SPLIT_X
    cx, cy = P.SPLIT_CUT
    q = [(-w, y0), (w, y0), (w, y1 - cy), (w - cx, y1), (-w + cx, y1), (-w, y1 - cy)]
    return bevel2d(Polygon(q), 3.0)


def splitter_holes():
    """countersunk from below; the screws go into the bar of the mount"""
    return _mirror(P.MOUNT_SCREWS[1:])


def splitter():
    s = extrude2d(splitter_2d(), 0, P.SPLIT_T, 0.4)
    return s.cut(union(*[sunk_hole(p, P.SPLIT_T, P.SCREW_D) for p in splitter_holes()]))


# ---------------------------------------------------------------- mount (carbon)
def mount_2d():
    """a T: stem on the chassis plate, bar on the splitter, a triangle in each inside corner"""
    sw, s0 = P.MOUNT_STEM
    bw, bd = P.MOUNT_BAR
    y0, t = P.SPLIT_Y, P.MOUNT_TRI
    right = [(sw, s0), (sw, y0 - t), (sw + t, y0), (bw, y0), (bw, y0 + bd)]
    q = right + [(-x, y) for x, y in reversed(right)]
    return bevel2d(Polygon(q), 3.0)


def mount_holes():
    """through holes M3: two over the chassis plate, two over the splitter"""
    return _mirror(P.MOUNT_SCREWS)


def mount():
    z0 = P.T_PLATE
    s = extrude2d(mount_2d(), z0, z0 + P.MOUNT_T, 0.4)
    return s.cut(union(*[chole("z", p, P.SCREW_D / 2, z0, z0 + P.MOUNT_T) for p in mount_holes()]))


# ---------------------------------------------------------------- context
def screws():
    """the four M3 x 12 countersunk screws from below, each with an M3 locknut on top of the mount"""
    af, h = P.MOUNT_NUT
    z = P.T_PLATE + P.MOUNT_T
    r = af / 2 / math.cos(math.radians(30))
    hexagon = [(r * math.cos(math.radians(60 * k)), r * math.sin(math.radians(60 * k))) for k in range(6)]
    out = []
    for x, y in mount_holes():
        out.append(cyl("z", (x, y), 1.45, 0.2, P.MOUNT_SCREW_L - 0.2))
        out.append(prism("xy", [(x + u, y + v) for u, v in hexagon], z + 0.05, z + h).cut(cyl("z", (x, y), 1.5, z, z + h + 1)))
    return union(*out)
