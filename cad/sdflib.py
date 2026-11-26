"""Tiny signed-distance-field modelling kit (numpy + shapely + skimage).

Shapes are functions g -> distance array, where g is a Grid holding broadcastable
coordinate axes. Smooth unions give organic blends; plain differences keep
functional features (bores, slots, mating faces) exact."""
from functools import reduce
import numpy as np
import shapely
from skimage.measure import marching_cubes
import trimesh

F = np.float32


class Grid:
    def __init__(self, x, y, z):
        self.x, self.y, self.z = x.astype(F), y.astype(F), z.astype(F)
        self.X, self.Y, self.Z = self.x[:, None, None], self.y[None, :, None], self.z[None, None, :]

    @classmethod
    def box(cls, lo, hi, step):
        off = (0.2913, 0.3371, 0.2719)  # keep model planes off the grid nodes
        return cls(*(np.arange(a - o * step, b + step, step) for a, b, o in zip(lo, hi, off)))

    def mirx(self):
        return Grid(np.abs(self.x), self.y, self.z)

    def miry(self):
        return Grid(self.x, np.abs(self.y), self.z)


def length(*c):
    return np.sqrt(reduce(lambda a, b: a + b, (ci * ci for ci in c)))


# ---------------------------------------------------------------- booleans
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def U(*fs):
    return lambda g: reduce(np.minimum, (f(g) for f in fs))


def SU(k, *fs):
    def f(g):
        d = fs[0](g)
        for h in fs[1:]:
            d = smin(d, h(g), k)
        return d
    return f


def D(a, *bs):
    cut = U(*bs)
    return lambda g: np.maximum(a(g), -cut(g))


def SD(k, a, b):
    """smooth subtraction"""
    return lambda g: -smin(-a(g), b(g), k)


def I(*fs):
    return lambda g: reduce(np.maximum, (f(g) for f in fs))


def MX(f):
    return lambda g: f(g.mirx())


def MY(f):
    return lambda g: f(g.miry())


def MXY(f):
    return lambda g: f(g.mirx().miry())


def T(f, dx=0, dy=0, dz=0):
    return lambda g: f(Grid(g.x - dx, g.y - dy, g.z - dz))


# ---------------------------------------------------------------- primitives
def box(lo, hi, r=0.0):
    c = [(a + b) / 2 for a, b in zip(lo, hi)]
    h = [(b - a) / 2 for a, b in zip(lo, hi)]

    def f(g):
        q = [np.abs(P - ci) - (hh - r) for P, ci, hh in zip((g.X, g.Y, g.Z), c, h)]
        return (length(*[np.maximum(qi, 0) for qi in q])
                + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r)
    return f


def _axes(g, axis):
    return {"x": (g.X, g.Y, g.Z), "y": (g.Y, g.X, g.Z), "z": (g.Z, g.X, g.Y)}[axis]


def cyl(axis, c, r, lo, hi, re=0.0):
    """capped cylinder along axis; c = centre in the other two axes (x,y,z order)"""
    def f(g):
        w, u, v = _axes(g, axis)
        dr = length(u - c[0], v - c[1]) - (r - re)
        dw = np.abs(w - (lo + hi) / 2) - ((hi - lo) / 2 - re)
        return length(np.maximum(dr, 0), np.maximum(dw, 0)) + np.minimum(np.maximum(dr, dw), 0) - re
    return f


def sphere(c, r):
    return lambda g: length(g.X - c[0], g.Y - c[1], g.Z - c[2]) - r


def ellipsoid(c, r):
    def f(g):
        p = (g.X - c[0], g.Y - c[1], g.Z - c[2])
        k0 = length(*(pi / ri for pi, ri in zip(p, r)))
        k1 = length(*(pi / (ri * ri) for pi, ri in zip(p, r)))
        return k0 * (k0 - 1) / k1
    return f


def capsule(a, b, r):
    a, b = np.array(a, F), np.array(b, F)
    ba = b - a
    bb = float(ba @ ba)

    def f(g):
        pa = (g.X - a[0], g.Y - a[1], g.Z - a[2])
        h = np.clip((pa[0] * ba[0] + pa[1] * ba[1] + pa[2] * ba[2]) / bb, 0, 1)
        return length(pa[0] - ba[0] * h, pa[1] - ba[1] * h, pa[2] - ba[2] * h) - r
    return f


def rcone(a, b, r1, r2):
    """round cone (tapered capsule) from a (radius r1) to b (radius r2) – iq"""
    a, b = np.array(a, F), np.array(b, F)
    ba = b - a
    l2 = float(ba @ ba)
    rr = r1 - r2
    a2 = l2 - rr * rr
    il2 = 1.0 / l2

    def f(g):
        pa = (g.X - a[0], g.Y - a[1], g.Z - a[2])
        y = pa[0] * ba[0] + pa[1] * ba[1] + pa[2] * ba[2]
        z = y - l2
        x2 = length(pa[0] * l2 - ba[0] * y, pa[1] * l2 - ba[1] * y, pa[2] * l2 - ba[2] * y) ** 2
        y2 = y * y * l2
        z2 = z * z * l2
        k = np.sign(rr) * rr * rr * x2
        d1 = np.sqrt(x2 + z2) * il2 - r2
        d2 = np.sqrt(x2 + y2) * il2 - r1
        d3 = (np.sqrt(x2 * a2 * il2) + y * rr) * il2 - r1
        return np.where(np.sign(z) * a2 * z2 > k, d1, np.where(np.sign(y) * a2 * y2 < k, d2, d3))
    return f


def prof(geom, plane, lo, hi, re=0.0):
    """extrude a shapely 2D shape. plane 'xy' (extrude z), 'xz' (extrude y), 'yz' (extrude x)."""
    gi = geom.buffer(-re, quad_segs=16) if re > 0 else geom
    bnd = gi.boundary
    shapely.prepare(gi)
    shapely.prepare(bnd)

    def f(g):
        if plane == "xy":
            a, b, w = g.x, g.y, g.Z
        elif plane == "xz":
            a, b, w = g.x, g.z, g.Y
        else:
            a, b, w = g.y, g.z, g.X
        A, B = np.meshgrid(a, b, indexing="ij")
        pts = shapely.points(A.ravel(), B.ravel())
        d2 = shapely.distance(pts, bnd)
        inside = shapely.contains_xy(gi, A.ravel(), B.ravel())
        d2 = np.where(inside, -d2, d2).reshape(A.shape).astype(F)
        d2 = {"xy": d2[:, :, None], "xz": d2[:, None, :], "yz": d2[None, :, :]}[plane]
        dw = np.abs(w - (lo + hi) / 2) - ((hi - lo) / 2 - re)
        return length(np.maximum(d2, 0), np.maximum(dw, 0)) + np.minimum(np.maximum(d2, dw), 0) - re
    return f


def halfspace(axis, value, keep="above"):
    """keep material above/below a plane"""
    i = "xyz".index(axis)

    def f(g):
        P = (g.X, g.Y, g.Z)[i]
        return (value - P) if keep == "above" else (P - value)
    return f


# ---------------------------------------------------------------- meshing
def mesh(f, lo, hi, step, smooth=0):
    g = Grid.box(lo, hi, step)
    vol = np.broadcast_to(f(g), (len(g.x), len(g.y), len(g.z))).astype(F)
    if vol.min() >= 0:
        raise ValueError("empty shape")
    vol[vol == 0] = 1e-6
    verts, faces, _, _ = marching_cubes(vol, 0.0, spacing=(step, step, step), allow_degenerate=False)
    verts += np.array([g.x[0], g.y[0], g.z[0]], F)
    m = trimesh.Trimesh(verts, faces[:, ::-1], process=True)
    if m.volume < 0:
        m.invert()
    if smooth:
        trimesh.smoothing.filter_taubin(m, iterations=smooth)
    return m
