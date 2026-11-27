"""Small CadQuery helpers: axis-aligned primitives with explicit coordinates."""
import math
import cadquery as cq
from cadquery import Vector, Location

AX = {"x": Vector(1, 0, 0), "y": Vector(0, 1, 0), "z": Vector(0, 0, 1)}


def wp(shape):
    return cq.Workplane("XY").newObject([shape])


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r, edges="|Z"):
    """box with the edges parallel to one axis rounded"""
    return box(x0, x1, y0, y1, z0, z1).edges(edges).fillet(r)


def cbox(x0, x1, y0, y1, z0, z1, r, c=0.8):
    """box with rounded vertical edges and an edge break around the top face"""
    return rbox(x0, x1, y0, y1, z0, z1, r).faces(">Z").edges().chamfer(c)


def cyl(axis, c, r, a, b):
    """cylinder along a main axis from a to b; c = position in the two other axes (x, y, z order)"""
    p = {"x": (a, c[0], c[1]), "y": (c[0], a, c[1]), "z": (c[0], c[1], a)}[axis]
    return wp(cq.Solid.makeCylinder(r, b - a, Vector(*p), AX[axis]))


def cyl2(p0, p1, r):
    """cylinder between two points"""
    d = Vector(*p1) - Vector(*p0)
    return wp(cq.Solid.makeCylinder(r, d.Length, Vector(*p0), d.normalized()))


def sphere(c, r):
    return cq.Workplane("XY").sphere(r).translate(c)


def prism(plane, pts, lo, hi, r=0.0):
    """extrude a polygon given in a main plane ('xy', 'xz', 'yz') from lo to hi along the third axis;
    r rounds the corners of the polygon"""
    s = cq.Workplane("XY").polyline(pts).close().extrude(hi - lo)
    if r:
        s = s.edges("|Z").fillet(r)
    if plane == "xy":
        return s.translate((0, 0, lo))
    if plane == "xz":                               # local (x, y, z) -> (x, -z, y)
        return s.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, hi, 0))
    return s.rotate((0, 0, 0), (1, 1, 1), 120).translate((lo, 0, 0))    # 'yz': local (x, y, z) -> (z, x, y)


def slot(axis, c0, c1, r, a, b):
    """obround slot: hull of two cylinders along a main axis"""
    s = cyl(axis, c0, r, a, b).union(cyl(axis, c1, r, a, b))
    d = (c1[0] - c0[0], c1[1] - c0[1])
    n = math.hypot(*d)
    nx, ny = -d[1] / n * r, d[0] / n * r
    pts = [(c0[0] + nx, c0[1] + ny), (c1[0] + nx, c1[1] + ny), (c1[0] - nx, c1[1] - ny), (c0[0] - nx, c0[1] - ny)]
    plane = {"x": "yz", "y": "xz", "z": "xy"}[axis]
    return s.union(prism(plane, pts, a, b))


def union(*parts):
    s = parts[0]
    for p in parts[1:]:
        s = s.union(p)
    return s


def mirror_x(s):
    return s.union(s.mirror("YZ"))


def T(x=0, y=0, z=0):
    return Location(Vector(x, y, z))


def R(axis, deg, about=(0, 0, 0)):
    return Location(Vector(*about)) * Location(Vector(0, 0, 0), AX[axis], deg) * Location(-Vector(*about))


def solid(s):
    """Workplane -> single Shape"""
    v = s.vals()
    return v[0] if len(v) == 1 else cq.Compound.makeCompound(v)
