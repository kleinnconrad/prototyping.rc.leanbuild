"""Build the front bulkhead: STEP for every designed part, DXF for the top brace, STLs for rendering,
part list and checks (valid single solids, no interference with the donor / context parts).

usage: python3 cad/build.py [outdir]
"""
import sys, os, json, itertools
import cadquery as cq
from cqkit import solid, R
import params as P
import bulkhead as B, context as CX

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
for d in ("step", "stl", "dxf"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)

# designed parts: name -> (shape, material, quantity, process)
cap = solid(B.bearing_cap())
PARTS = {
    "diff_housing":  (solid(B.housing()), "pa12", 1, "MJF PA12"),
    "bearing_cap":   (cap, "pa12", 2, "MJF PA12"),
    "top_brace":     (solid(B.top_brace()), "carbon", 1, "3 mm carbon plate, 2D cut"),
    "chassis_plate": (solid(B.chassis_plate()), "carbon", 1, "4 mm carbon plate, 2D cut (front section only)"),
}
# every instance in the assembly: (name, render group, shape, designed)
body, spring, rod = CX.shocks()
INST = [
    ("diff_housing", "pa12", PARTS["diff_housing"][0], True),
    ("bearing_cap_R", "cap", cap, True),
    ("bearing_cap_L", "cap", cap.moved(R("z", 180)), True),
    ("top_brace", "carbon", PARTS["top_brace"][0], True),
    ("chassis_plate", "carbon", PARTS["chassis_plate"][0], True),
    ("diff", "steel", solid(CX.diff_unit()), False),
    ("bearings", "bearing", solid(CX.bearings()), False),
    ("driveshafts", "steel", solid(CX.driveshafts()), False),
    ("pins", "pin", solid(CX.pins()), False),
    ("bolts", "hardware", solid(CX.bolts()), False),
    ("wishbones", "placeholder", solid(CX.wishbones()), False),
    ("shock_body", "shock", solid(body), False),
    ("shock_spring", "spring", solid(spring), False),
    ("shock_rod", "steel", solid(rod), False),
]

ok, rows = True, []
for name, (s, mat, qty, proc) in PARTS.items():
    good = s.isValid() and len(s.Solids()) == 1
    ok &= good
    vol, bb = s.Volume() / 1000, s.BoundingBox()
    rows.append(dict(part=name, qty=qty, process=proc, volume_cm3=round(vol, 1), mass_g=round(vol * P.RHO[mat]),
                     size_mm=[round(bb.xlen), round(bb.ylen), round(bb.zlen)], valid_single_solid=good))
    cq.exporters.export(cq.Workplane("XY").newObject([s]), f"{OUT}/step/{name}.step")
    print(f"  {name:14s} x{qty}  {vol:6.1f} cm3  {vol * P.RHO[mat]:5.0f} g  "
          f"{bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}  {'ok' if good else 'INVALID'}")
B.write_dxf(f"{OUT}/dxf/top_brace.dxf")
assy = cq.Assembly(name="front_bulkhead")
for name, group, s, designed in INST:
    if designed:
        assy.add(s, name=name, color=cq.Color(0.06, 0.06, 0.07) if group == "carbon" else cq.Color(0.6, 0.6, 0.62))
    s.exportStl(f"{OUT}/stl/{group}__{name}.stl", tolerance=0.02, angularTolerance=0.1)
assy.export(f"{OUT}/step/front_bulkhead_assembly.step")
json.dump(dict(parts=rows, upper_pin_z=P.Z_UP, top_z=P.Z_TOP), open(f"{OUT}/parts.json", "w"), indent=1)


def expected(a, b):
    """overlaps that are intended in this envelope model"""
    pair = {a[0], b[0]}
    if a[1] == "steel" and b[1] == "steel":
        return True
    if "shock" in a[0] and "shock" in b[0]:
        return True
    return pair in ({"pins", "wishbones"}, {"pins", "shock_rod"})


bad = []
for a, b in itertools.combinations(INST, 2):
    if expected(a, b):
        continue
    v = a[2].intersect(b[2]).Volume()
    if abs(v) > 0.5:
        bad.append((a[0], b[0], round(v, 1)))
for b in bad:
    print("  OVERLAP", *b)
ok &= not bad
print(f"interference: {len(bad)} overlapping pairs")
print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
