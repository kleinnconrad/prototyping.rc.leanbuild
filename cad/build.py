"""Build the front bulkhead: STEP for every designed part, DXF for the top brace, STLs for rendering,
part list and checks (valid single solids, no interference with the donor / context parts).

usage: python3 cad/build.py [outdir]
"""
import sys, os, json, itertools
import cadquery as cq
from cqkit import solid, R, T
import params as P
import bulkhead as B, wishbones as W, context as CX

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
for d in ("step", "stl", "dxf"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)

# designed parts: name -> (shape, material, quantity, process)
cap, lo, up = solid(B.bearing_cap()), solid(W.lower_wishbone()), solid(W.upper_wishbone())
PARTS = {
    "diff_housing":   (solid(B.housing()), "pa12", 1, "MJF PA12"),
    "bearing_cap":    (cap, "pa12", 2, "MJF PA12"),
    "lower_wishbone": (lo, "pa12", 2, "MJF PA12"),
    "upper_wishbone": (up, "pa12", 2, "MJF PA12"),
    "top_brace":      (solid(B.top_brace()), "carbon", 1, "3 mm carbon plate, 2D cut"),
    "chassis_plate":  (solid(B.chassis_plate()), "carbon", 1, "4 mm carbon plate, 2D cut (front section only)"),
}
# every instance in the assembly: (name, render group, shape, designed)
MIR = lambda w: solid(w.mirror("YZ"))                                   # noqa: E731
body, spring, rod = CX.shocks()
tyre, rim = CX.wheel()
INST = [
    ("diff_housing", "pa12", PARTS["diff_housing"][0], True),
    ("bearing_cap_R", "cap", cap, True),
    ("bearing_cap_L", "cap", cap.moved(R("z", 180)), True),
    ("lower_wishbone_R", "arm", lo.moved(T(P.HINGE_X, 0, P.Z_LO)), True),
    ("lower_wishbone_L", "arm", lo.moved(T(-P.HINGE_X, 0, P.Z_LO) * R("y", 180)), True),      # same part, turned over
    ("upper_wishbone_R", "arm", up.moved(T(P.HINGE_X, 0, P.Z_UP)), True),
    ("upper_wishbone_L", "arm", up.moved(T(-P.HINGE_X, 0, P.Z_UP) * R("y", 180)), True),
    ("top_brace", "carbon", PARTS["top_brace"][0], True),
    ("chassis_plate", "carbon", PARTS["chassis_plate"][0], True),
    ("diff", "steel", solid(CX.diff_unit()), False),
    ("bearings", "bearing", solid(CX.bearings()), False),
    ("driveshafts", "steel", solid(CX.driveshafts()), False),
    ("pins", "pin", solid(CX.pins()), False),
    ("bolts", "hardware", solid(CX.bolts()), False),
    ("shock_body_R", "shock", solid(body), False), ("shock_body_L", "shock", MIR(body), False),
    ("shock_spring_R", "spring", solid(spring), False), ("shock_spring_L", "spring", MIR(spring), False),
    ("shock_rod_R", "steel", solid(rod), False), ("shock_rod_L", "steel", MIR(rod), False),
    ("tyre_R", "tyre", solid(tyre), False), ("tyre_L", "tyre", MIR(tyre), False),
    ("rim_R", "rim", solid(rim), False), ("rim_L", "rim", MIR(rim), False),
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
json.dump(dict(parts=rows, upper_pin_z=P.Z_UP, top_z=P.Z_TOP, lower_arm=P.ARM_LO_L, upper_arm=P.ARM_UP_L), open(f"{OUT}/parts.json", "w"), indent=1)


def expected(a, b):
    """overlaps that are intended in this envelope model"""
    if a[1] == "steel" and b[1] == "steel":
        return True
    if "shock" in a[0] and "shock" in b[0]:
        return True
    return {a[1], b[1]} == {"tyre", "rim"}


def overlaps(inst):
    bad = []
    for a, b in itertools.combinations(inst, 2):
        if expected(a, b) or not (a[3] or b[3] or "tyre" in a[0] + b[0]):
            continue
        v = a[2].intersect(b[2]).Volume()
        if abs(v) > 0.5:
            bad.append((a[0], b[0], round(v, 1)))
    return bad


bad = overlaps(INST)
for b in bad:
    print("  OVERLAP", *b)
ok &= not bad
print(f"interference, straight ahead: {len(bad)} overlapping pairs")

# steering lock: turn the right wheel about its kingpin, both ways, against everything on that side
kp, kd = CX.kingpin()
fixed = [i for i in INST if "tyre" not in i[0] and "rim" not in i[0] and i[0] != "driveshafts"]
for ang in (P.STEER_LOCK, -P.STEER_LOCK):
    loc = cq.Location(kp) * cq.Location(cq.Vector(0, 0, 0), kd, ang) * cq.Location(-kp)
    t = solid(tyre).moved(loc)
    hits = [(i[0], round(v, 1)) for i in fixed if (v := t.intersect(i[2]).Volume()) > 0.5]
    gaps = {i[0]: round(t.distToShape(i[2])[0] if hasattr(t, "distToShape") else t.distance(i[2]), 1)
            for i in fixed if i[0].endswith("_R") or i[0] == "pins"}
    near = sorted(gaps.items(), key=lambda kv: kv[1])[:3]
    print(f"steering {ang:+.0f} deg: tyre hits {hits or 'nothing'}; closest parts {near}")
    ok &= not hits
print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
