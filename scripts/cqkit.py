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


def sphere(c, r, axis=None):
    """sphere; give the axis of the hole it is cut along (its poles then lie outside the cut)"""
    if axis:
        return wp(cq.Solid.makeSphere(r, Vector(*c), AX[axis], -90, 90, 360))
    return cq.Workplane("XY").sphere(r).translate(c)


def prism(plane, pts, lo, hi, r=0.0):
    """extrude a polygon given in a main plane ('xy', 'xz', 'yz') from lo to hi along the third axis;
    r rounds the corners of the polygon"""
    s = cq.Workplane("XY").polyline(pts).close().extrude(hi - lo)
    if r:
        s = s.edges("|Z").fillet(r)
    return _place(s, plane, lo, hi)


def _place(s, plane, lo, hi):
    """a solid extruded along local z (0 .. hi - lo) -> along the third axis of a main plane, from lo to hi"""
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


# ---------------------------------------------------------------- edge treatment
def edge_kinds(shape, straight_only=False):
    """classify every edge of a solid: 'convex' (outer edge), 'concave' (inside corner) or 'smooth'.
    returns [(edge, kind, is_straight)]"""
    from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
    from OCP.TopExp import TopExp
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
    m = TopTools_IndexedDataMapOfShapeListOfShape()
    TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_EDGE, TopAbs_FACE, m)
    out = []
    for i in range(1, m.Extent() + 1):
        e = cq.Edge(m.FindKey(i))
        faces = [cq.Face(f) for f in m.FindFromIndex(i)]
        straight = e.geomType() == "LINE"
        if len(faces) != 2 or (straight_only and not straight):
            continue
        p = e.positionAt(0.5)
        try:
            n1, n2 = faces[0].normalAt(p), faces[1].normalAt(p)
        except Exception:
            continue
        if n1.dot(n2) > 0.25:                   # dihedral above ~105 deg: already broken (chamfer) or tangent
            out.append((e, "smooth", straight))
            continue
        q = p + (n1 - n2).normalized() * 0.05   # outside face 1, inside face 2: only material at an inside corner
        out.append((e, "concave" if shape.isInside(q, 1e-4) else "convex", straight))
    return out


def sharp_edges(shape):
    """count the edges that are still sharp: (convex, concave)"""
    k = edge_kinds(shape)
    return sum(1 for _e, kind, _s in k if kind == "convex"), sum(1 for _e, kind, _s in k if kind == "concave")


CH = 0.6        # edge break on every outer edge of the printed parts
TRI = 3.0       # leg of the stabilising triangle in an inside corner
_PLANE = {"z": "xy", "x": "yz", "y": "xz"}


def chbox(x0, x1, y0, y1, z0, z1, c=CH):
    """box with all 12 edges chamfered"""
    return box(x0, x1, y0, y1, z0, z1).edges().chamfer(c)


def chcyl(axis, c, r, a, b, ch=CH):
    """cylinder with both end edges chamfered"""
    return cyl(axis, c, r, a, b).edges().chamfer(ch)


def tri_prism(axis, corner, dirs, t, a, b, c=CH, ends="ab"):
    """stabilising triangle: a prism along `axis` (from a to b) that fills the inside corner at `corner`
    (the two coordinates across the axis, x-y-z order). dirs = (su, sv): the free quadrant. Legs t.
    It reaches 2 mm into both walls (deeper than their edge breaks). Free ends ('a', 'b') get an edge break
    on the sloping face."""
    (u, v), (su, sv), e = corner, dirs, 2.0
    pts = [(u + su * t, v), (u, v + sv * t), (u - su * e, v + sv * t), (u - su * e, v - sv * e), (u + su * t, v - sv * e)]
    s = prism(_PLANE[axis], pts, a, b)
    i = "xyz".index(axis)
    sel = []
    for ed in s.edges().vals():
        if ed.geomType() != "LINE":
            continue
        d = (ed.endPoint() - ed.startPoint()).normalized().toTuple()
        if sum(1 for x in d if abs(x) > 0.2) == 2:                  # the sloping edges of the two end faces
            m = ed.positionAt(0.5).toTuple()[i]
            if ("a" in ends and abs(m - a) < 1e-6) or ("b" in ends and abs(m - b) < 1e-6):
                sel.append(ed)
    return wp(s.val().chamfer(c, None, sel)) if sel and c else s


def fillet_prism(axis, corner, dirs, r, a, b, c=CH, ends="ab"):
    """rounded inside corner (for milled parts, r = radius of the end mill): like tri_prism, but the free face is
    a quarter round of radius r, tangent to both walls. Free ends ('a', 'b') get an edge break on the round."""
    (u, v), (su, sv), e = corner, dirs, 2.0
    k = r * (1 - math.sqrt(0.5))
    s = (cq.Workplane("XY").moveTo(u + su * r, v - sv * e).lineTo(u + su * r, v)
         .threePointArc((u + su * k, v + sv * k), (u, v + sv * r))
         .lineTo(u - su * e, v + sv * r).lineTo(u - su * e, v - sv * e).close().extrude(b - a))
    s = _place(s, _PLANE[axis], a, b)
    i = "xyz".index(axis)
    sel = [ed for ed in s.edges().vals() if ed.geomType() == "CIRCLE"
           and any(x in ends and abs(ed.positionAt(0.5).toTuple()[i] - w) < 1e-6 for x, w in (("a", a), ("b", b)))]
    return wp(s.val().chamfer(c, None, sel)) if sel and c else s


def _uvw(axis, u, v, w):
    """point from the two coordinates across a main axis (x-y-z order) and the one along it"""
    return {"z": Vector(u, v, w), "x": Vector(w, u, v), "y": Vector(u, w, v)}[axis]


def rrect_wire(axis, u0, u1, v0, v1, w, corners=(), r=0.0):
    """rectangle across a main axis at w; the corners listed as (su, sv) (+1 = the u1 / v1 side) rounded with r"""
    pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    wire = cq.Wire.makePolygon([_uvw(axis, u, v, w) for u, v in pts], close=True)
    if r and corners:
        at = [_uvw(axis, u1 if su > 0 else u0, v1 if sv > 0 else v0, w) for su, sv in corners]
        wire = wire.fillet2D(r, [vx for vx in wire.Vertices() if any((vx.Center() - p).Length < 1e-6 for p in at)])
    return wire


def rim_chamfer(axis, w, d, u0, u1, v0, v1, corners, r, c, ext=1.0):
    """cutter that chamfers (c) the rim of a rectangular opening with rounded corners: the face of the part lies at
    w across `axis`, d = +1 / -1 points out of the material. Follows the rounded corners (r) around."""
    inner = rrect_wire(axis, u0, u1, v0, v1, w - d * c, corners, r)
    outer = rrect_wire(axis, u0 - c, u1 + c, v0 - c, v1 + c, w, corners, r + c)
    top = rrect_wire(axis, u0 - c, u1 + c, v0 - c, v1 + c, w + d * ext, corners, r + c)
    return wp(cq.Solid.makeLoft([inner, outer], True)).union(wp(cq.Solid.makeLoft([outer, top], True)))


def edge_cut(axis, corner, dirs, c, a, b):
    """cutter that breaks one outer edge: the edge runs along `axis` at `corner`, dirs point into the material"""
    (u, v), (su, sv), e = corner, dirs, 1.0
    pts = [(u + su * (c + e), v - sv * e), (u - su * e, v + sv * (c + e)), (u - su * e, v - sv * e)]
    return prism(_PLANE[axis], pts, a, b)


def sunk_hole(p, t, d=3.3):
    """hole through a plate (z 0..t) for a countersunk screw from below (90 deg countersink in the underside)"""
    k = d * 1.9
    return chole("z", p, d / 2, 0, t, ca=0).union(
        wp(cq.Solid.makeCone(k / 2, d / 2, (k - d) / 2, Vector(p[0], p[1], 0), AX["z"])))


def chole(axis, c, r, a, b, ca=0.4, cb=0.4):
    """hole cutter from face a to face b with a lead-in chamfer at each open end (ca / cb = 0: blind end)"""
    i = "xyz".index(axis)
    d = AX[axis]

    def pt(w):
        p = list({"x": (0, c[0], c[1]), "y": (c[0], 0, c[1]), "z": (c[0], c[1], 0)}[axis])
        p[i] = w
        return Vector(*p)
    s = cyl(axis, c, r, a, b)
    if ca:
        s = s.union(wp(cq.Solid.makeCone(r + ca, r, ca, pt(a), d))).union(cyl(axis, c, r + ca, a - 1, a))
    if cb:
        s = s.union(wp(cq.Solid.makeCone(r, r + cb, cb, pt(b - cb), d))).union(cyl(axis, c, r + cb, b, b + 1))
    return s


def chslot_y(xa, xb, z, r, a, b, ch=0.4, ends="ab"):
    """cutter: slot through a wall along y (from face a to face b), long in x from xa to xb at height z,
    with a lead-in chamfer around the mouths listed in `ends` (an end not listed is blind)"""
    s = slot("y", (xa, z), (xb, z), r, a - 1 if "a" in ends else a, b + 1 if "b" in ends else b)
    for face, d in [fd for fd, e in (((a, 1), "a"), ((b, -1), "b")) if e in ends]:
        prof = [(face - d, z - r - ch), (face, z - r - ch), (face + d * ch, z - r), (face + d * ch, z + r),
                (face, z + r + ch), (face - d, z + r + ch)]
        s = s.union(prism("yz", prof, xa, xb))
        for x in (xa, xb):
            p = Vector(x, face if d > 0 else face - ch, z)
            cone = cq.Solid.makeCone(r + ch, r, ch, p, AX["y"]) if d > 0 else cq.Solid.makeCone(r, r + ch, ch, p, AX["y"])
            s = s.union(wp(cone)).union(cyl("y", (x, z), r + ch, *sorted((face, face - d))))
    return s


def frustum(axis, c, half0, half1, a, b):
    """rectangular frustum along a main axis: half sizes (hu, hv) at a and at b; c = centre across the axis"""
    w0 = cq.Workplane("XY").rect(2 * half0[0], 2 * half0[1]).workplane(offset=b - a).rect(2 * half1[0], 2 * half1[1]).loft()
    if axis == "z":
        return w0.translate((c[0], c[1], a))
    if axis == "y":                                     # local (x, y, z) -> (x, z, y): u = x, v = z
        return w0.rotate((0, 0, 0), (1, 0, 0), -90).mirror("XY").translate((c[0], a, c[1]))
    return w0.rotate((0, 0, 0), (1, 1, 1), 120).translate((a, c[0], c[1]))      # local (x, y, z) -> (z, x, y)


def bevel2d(g, convex=0.0, concave=0.0):
    """2D outline (shapely): cut convex corners flat (legs = convex), fill inside corners with triangles (legs = concave)"""
    if convex:
        g = g.buffer(-convex, join_style="mitre").buffer(convex, join_style="bevel")
    if concave:
        g = g.buffer(concave, join_style="mitre").buffer(-concave, join_style="bevel")
    return g


def extrude2d(g, z0, z1, c=0.0):
    """extrude a shapely polygon (with holes) from z0 to z1; c = edge break around both faces"""
    out = None
    for poly in getattr(g, "geoms", [g]):
        outer = cq.Wire.makePolygon([Vector(x, y, z0) for x, y in list(poly.exterior.coords)[:-1]], close=True)
        inner = [cq.Wire.makePolygon([Vector(x, y, z0) for x, y in list(r.coords)[:-1]], close=True) for r in poly.interiors]
        sol = cq.Solid.extrudeLinear(cq.Face.makeFromWires(outer, inner), Vector(0, 0, z1 - z0))
        if c:
            ed = [e for e in sol.Edges() if abs(e.positionAt(0.5).z - z0) < 1e-6 or abs(e.positionAt(0.5).z - z1) < 1e-6]
            sol = sol.chamfer(c, None, ed)
        out = wp(sol) if out is None else out.union(wp(sol))
    return out


# ---------------------------------------------------------------- gears (context parts: diff, spool, motor pinion)
def gear_profile(z, m, phase=0.0, pa=20.0, n=5):
    """outline of an involute spur gear in its plane, centred on the origin: [(u, v)]. Tooth 0 points along +u,
    turned by `phase` (rad). Module m, pressure angle pa; root at 1.25 m below the pitch circle."""
    r = z * m / 2
    rb, ra, rf = r * math.cos(math.radians(pa)), r + m, r - 1.25 * m
    inv = lambda a: math.tan(a) - a                                             # noqa: E731
    half = lambda rho: math.pi / (2 * z) + inv(math.radians(pa)) - inv(math.acos(min(1.0, rb / rho)))  # noqa: E731
    r0 = max(rb, rf)
    radii = [r0 + (ra - r0) * i / n for i in range(n + 1)]
    pol = lambda rho, a: (rho * math.cos(a), rho * math.sin(a))                 # noqa: E731
    pts = []
    for k in range(z):
        c = phase + 2 * math.pi * k / z
        if rf < rb:
            pts.append(pol(rf, c - half(rb)))
        pts += [pol(rho, c - half(rho)) for rho in radii]
        pts += [pol(rho, c + half(rho)) for rho in reversed(radii)]
        if rf < rb:
            pts.append(pol(rf, c + half(rb)))
        pts.append(pol(rf, c + math.pi / z))                                   # middle of the gap
    return pts


def _plane_point(axis, c, u, v, w):
    """a point of a gear in the plane across `axis` (u, v as in prism) at position w along the axis"""
    return {"x": Vector(w, c[0] + u, c[1] + v), "y": Vector(c[0] + u, w, c[1] + v), "z": Vector(c[0] + u, c[1] + v, w)}[axis]


def spur_gear(axis, c, z, m, a, b, phase=0.0):
    """involute spur gear along a main axis from a to b, centred at c (the two other coordinates, x-y-z order)"""
    w = cq.Wire.makePolygon([_plane_point(axis, c, u, v, a) for u, v in gear_profile(z, m, phase)], close=True)
    return wp(cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), AX[axis] * (b - a)))


def bevel_gear(axis, c, z, r_big, r_small, a_big, a_small, phase=0.0):
    """bevel gear along a main axis: tip radius r_big at a_big, r_small at a_small; the teeth taper to the apex"""
    m = 2 * r_big / (z + 2)
    prof = gear_profile(z, m, phase)
    k = r_small / r_big
    w0 = cq.Wire.makePolygon([_plane_point(axis, c, u, v, a_big) for u, v in prof], close=True)
    w1 = cq.Wire.makePolygon([_plane_point(axis, c, u * k, v * k, a_small) for u, v in prof], close=True)
    return wp(cq.Solid.makeLoft([w0, w1], True))
