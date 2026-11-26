"""Voxel interference check for the v0.3 front section (all parts + ghost parts).
usage: python3 cad/check_interference.py"""
import sys
sys.argv = ["x", "0.8", "/tmp/sdf_scratch"]
from front_section_v03 import *

st = 0.5
g = Grid.box((-66, -100, -1), (66, 72, 72), st)
sh = (len(g.x), len(g.y), len(g.z))
solids = {n: np.broadcast_to(f(g), sh) for n, f in [("plate", plate), ("housing", housing), ("posts", posts),
          ("brace", brace), ("guard", guard), ("diff caps", diff_cap), ("input cap", in_cap)]}
movers = {n: np.broadcast_to(f(g), sh) for n, f in [("steel", steel), ("arms", arms_g), ("cranks", cranks), ("pins", pins)]}
bad = 0
names = list(solids)
for i, a in enumerate(names + list(movers)):
    da = solids.get(a, movers.get(a))
    for b in names[i + 1:] if a in solids else names:
        n = int(((da < -0.3) & (solids[b] < -0.3)).sum())
        if n:
            bad += 1
            print(f"OVERLAP {a} x {b}: {n * st ** 3:.1f} mm3")
print("overlapping pairs:", bad)
for n, dm in movers.items():
    print(f"{n:7s} min gap to housing {float(solids['housing'][dm < 0].min()):.2f} mm, plate {float(solids['plate'][dm < 0].min()):.2f} mm")
