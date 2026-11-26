"""Exact (low-poly) STLs for the 2D carbon parts: extrude the shapely outlines.
usage: python3 cad/plate_stl.py <outdir>"""
import sys
import numpy as np, shapely, trimesh
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else "out"
sys.argv = ["x", "0.8", "/tmp/sdf_scratch"]
from front_section_v03 import plate2d, plate_holes, brace2d, PLATE_T, TOP_Z, BRACE_T, unary_union


def extrude(geom, z0, t):
    meshes = []
    for poly in getattr(geom, "geoms", [geom]):
        poly = shapely.set_precision(poly.simplify(0.01), 1e-4)
        tris = [tr for tr in shapely.constrained_delaunay_triangles(poly).geoms if poly.contains(tr.representative_point())]
        V, F = [], []
        for tr in tris:
            c = np.array(tr.exterior.coords)[:3, :2]
            d1, d2 = c[1] - c[0], c[2] - c[0]
            if d1[0] * d2[1] - d1[1] * d2[0] < 0:
                c = c[::-1]
            n = len(V)
            V += [(x, y, z0 + t) for x, y in c] + [(x, y, z0) for x, y in c]
            F += [(n, n + 1, n + 2), (n + 3, n + 5, n + 4)]
        for outer, ring in [(True, poly.exterior)] + [(False, r) for r in poly.interiors]:
            c = np.array(ring.coords)[:, :2]
            ccw = shapely.LinearRing(ring).is_ccw
            if ccw != outer:                    # outward-facing walls
                c = c[::-1]
            for a, b in zip(c[:-1], c[1:]):
                n = len(V)
                V += [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z0 + t), (a[0], a[1], z0 + t)]
                F += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
        m = trimesh.Trimesh(np.array(V), np.array(F), process=True)
        m.merge_vertices()
        meshes.append(m)
    return trimesh.util.concatenate(meshes)


if __name__ == "__main__":
    out = OUT_DIR
    for name, g, z0, t in (("chassis_plate", plate2d.difference(unary_union(plate_holes)), 0.0, PLATE_T),
                           ("top_brace", brace2d, TOP_Z, BRACE_T)):
        m = extrude(g, z0, t)
        if m.volume < 0:
            m.invert()
        m.export(f"{out}/{name}.stl")
        print(name, len(m.faces), "watertight", m.is_watertight, "vol", round(m.volume / 1000, 1), "cm3")
