"""Splitters (Conrad: like the ARRMA Limitless, but by the principles of this car; the splitter a carbon plate, the
mount an aluminium plate - cheap to make). The same two parts at the front and at the rear: the rear section is
the front one turned by 180 deg, so are its splitter and mount.

splitter (4 mm carbon, the sheet of the chassis plate): a rectangle as wide as the car, lying in the plane of the
    chassis plate, so the floor goes on under it. Its rear edge butts against the end of the chassis plate, 5 mm in
    front of the tyre at full lock and full droop (SPLIT_Y); the outer front corners are cut off at an angle, as
    on the Limitless splitter (ARA320718).
mount (4 mm aluminium plate, 2D cut, 4 threads M3): a T lying flat on top of both plates, across the joint - the
    stem on the end of the chassis plate in front of the diff housing, as wide as the housing; the bar across the
    splitter. Both plates are 4 mm thick, so it lies flat on both. A stabilising triangle in each inside corner.
    M3 countersunk screws from below, through the chassis plate (2) and through the splitter (2) into the mount.

Module coordinates (front bulkhead): origin = diff centre, y forward, z = 0 = underside of the chassis plate.
"""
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


# ---------------------------------------------------------------- mount (aluminium)
def mount_2d():
    """a T: stem on the chassis plate, bar on the splitter, a triangle in each inside corner"""
    sw, s0 = P.MOUNT_STEM
    bw, bd = P.MOUNT_BAR
    y0, t = P.SPLIT_Y, P.MOUNT_TRI
    right = [(sw, s0), (sw, y0 - t), (sw + t, y0), (bw, y0), (bw, y0 + bd)]
    q = right + [(-x, y) for x, y in reversed(right)]
    return bevel2d(Polygon(q), 3.0)


def mount_holes():
    """threads M3 (tap drill TAP_D): two over the chassis plate, two over the splitter"""
    return _mirror(P.MOUNT_SCREWS)


def mount():
    z0 = P.T_PLATE
    s = extrude2d(mount_2d(), z0, z0 + P.MOUNT_T, 0.4)
    return s.cut(union(*[chole("z", p, P.TAP_D / 2, z0, z0 + P.MOUNT_T) for p in mount_holes()]))


# ---------------------------------------------------------------- context
def screws():
    """the four M3 countersunk screws from below (8 mm: through 4 mm of carbon into 4 mm of thread)"""
    return union(*[cyl("z", p, P.TAP_D / 2 - 0.05, 0.2, P.T_PLATE + P.MOUNT_T - 0.2) for p in mount_holes()])
