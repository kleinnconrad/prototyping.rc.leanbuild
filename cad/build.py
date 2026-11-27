"""Build the front bulkhead: STEP for every designed part, DXF for the top brace, STLs for rendering,
part list and checks (valid single solids, no interference with the donor / context parts).

usage: python3 cad/build.py [outdir]
"""
import sys, os, json, itertools
import cadquery as cq
from cqkit import solid, R, T, edge_kinds
import params as P
import bulkhead as B, wishbones as W, knuckle as K, context as CX

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
for d in ("step", "stl", "dxf"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)

# designed parts: name -> (shape, material, quantity, process)
cap, lo, up = solid(B.bearing_cap()), solid(W.lower_wishbone()), solid(W.upper_wishbone())
kn_r = solid(K.knuckle())
kn_l = solid(K.knuckle().mirror("YZ"))
rcap = solid(K.retainer_cap())
PARTS = {
    "diff_housing":     (solid(B.housing()), "pa12", 1, "MJF PA12"),
    "bearing_cap":      (cap, "pa12", 2, "MJF PA12"),
    "lower_wishbone":   (lo, "pa12", 2, "MJF PA12"),
    "upper_wishbone":   (up, "pa12", 2, "MJF PA12"),
    "steering_knuckle_R": (kn_r, "pa12", 1, "MJF PA12 (or metal print)"),
    "steering_knuckle_L": (kn_l, "pa12", 1, "MJF PA12 (or metal print), mirrored"),
    "retainer_cap":     (rcap, "pa12", 4, "MJF PA12 (or metal print)"),
    "top_brace":        (solid(B.top_brace()), "carbon", 1, "3 mm carbon plate, 2D cut"),
    "chassis_plate":    (solid(B.chassis_plate()), "carbon", 1, "4 mm carbon plate, 2D cut (front section only)"),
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
    ("knuckle_R", "knuckle", kn_r, True), ("knuckle_L", "knuckle", kn_l, True),
    ("retainer_caps_R", "cap", cq.Compound.makeCompound([rcap.moved(T(P.KP_X, 0, z)) for z in (P.Z_LO, P.Z_UP)]), True),
    ("retainer_caps_L", "cap", cq.Compound.makeCompound([rcap.moved(T(-P.KP_X, 0, z) * R("z", 180)) for z in (P.Z_LO, P.Z_UP)]), True),
    ("top_brace", "carbon", PARTS["top_brace"][0], True),
    ("chassis_plate", "carbon", PARTS["chassis_plate"][0], True),
    ("diff", "steel", solid(CX.diff_unit()), False),
    ("bearings", "bearing", solid(CX.bearings()), False),
    ("screws", "hardware", solid(CX.screws()), False),
]
for nm, grp, w in (("pins", "pin", CX.pins()), ("shock_ball_screw", "pin", CX.shock_ball_screw()),
                   ("driveshaft", "steel", CX.driveshafts()), ("axle", "steel", CX.axle()),
                   ("hub_bearings", "bearing", CX.hub_bearings()), ("pivot_balls", "pin", CX.pivot_balls()),
                   ("shock_body", "shock", body), ("shock_spring", "spring", spring), ("shock_rod", "steel", rod),
                   ("tyre", "tyre", tyre), ("rim", "rim", rim)):
    INST += [(nm + "_R", grp, solid(w), False), (nm + "_L", grp, MIR(w), False)]
STEERED = ("knuckle_R", "retainer_caps_R", "axle_R", "hub_bearings_R", "tyre_R", "rim_R")      # turn about the right kingpin

ok, rows = True, []
for name, (s, mat, qty, proc) in PARTS.items():
    good = s.isValid() and len(s.Solids()) == 1
    ok &= good
    vol, bb = s.Volume() / 1000, s.BoundingBox()
    rows.append(dict(part=name, qty=qty, process=proc, volume_cm3=round(vol, 1), mass_g=round(vol * P.RHO[mat]),
                     size_mm=[round(bb.xlen), round(bb.ylen), round(bb.zlen)], valid_single_solid=good))
    cq.exporters.export(cq.Workplane("XY").newObject([s]), f"{OUT}/step/{name}.step")
    # edges that are still sharp: long straight ones are a defect, round ones are bearing seats / hole bottoms
    k = [(e, kind, st) for e, kind, st in edge_kinds(s) if kind != "smooth"]
    long_straight = sum(1 for e, kind, st in k if st and e.Length() > 2.0)
    rows[-1]["sharp_edges"] = dict(straight_over_2mm=long_straight, straight_short=sum(1 for e, _k, st in k if st) - long_straight,
                                   round=sum(1 for _e, _k, st in k if not st))
    print(f"  {name:18s} x{qty}  {vol:6.1f} cm3  {vol * P.RHO[mat]:5.0f} g  "
          f"{bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}  {'ok' if good else 'INVALID'}  sharp edges left: "
          f"{long_straight} straight > 2 mm, {rows[-1]['sharp_edges']['straight_short']} short, {rows[-1]['sharp_edges']['round']} round")
B.write_dxf(f"{OUT}/dxf/top_brace.dxf")
assy = cq.Assembly(name="front_bulkhead")
for name, group, s, designed in INST:
    if designed:
        assy.add(s, name=name, color=cq.Color(0.06, 0.06, 0.07) if group == "carbon" else cq.Color(0.6, 0.6, 0.62))
    s.exportStl(f"{OUT}/stl/{group}__{name}.stl", tolerance=0.02, angularTolerance=0.1)
assy.export(f"{OUT}/step/front_bulkhead_assembly.step")
json.dump(dict(parts=rows, upper_pin_z=P.Z_UP, top_z=P.Z_TOP, arm_hinge_to_tip=P.ARM_L, kingpin_x=P.KP_X), open(f"{OUT}/parts.json", "w"), indent=1)


def expected(a, b):
    """overlaps that are intended in this envelope model"""
    na, nb = a[0], b[0]
    if a[1] == "steel" and b[1] == "steel":                     # joints in cups, gear mesh
        return True
    if "shock" in na and "shock" in nb:                         # parts of one shock, cup on its ball head
        return True
    if "shock_rod" in na + nb and "pins" in na + nb:            # upper cup on the ball head of the hinge pin
        return True
    if {a[1], b[1]} == {"tyre", "rim"}:
        return True
    return "axle" in na + nb and "rim" in na + nb               # the wheel sits on the axle


def overlaps(inst):
    bad = []
    for a, b in itertools.combinations(inst, 2):
        if expected(a, b):
            continue
        if a[2].BoundingBox().xmin > b[2].BoundingBox().xmax or b[2].BoundingBox().xmin > a[2].BoundingBox().xmax:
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

# steering lock: turn knuckle, axle and wheel of the right side about the kingpin, both ways
kp, kd = CX.kingpin()
for ang in (P.STEER_LOCK, -P.STEER_LOCK):
    loc = cq.Location(kp) * cq.Location(cq.Vector(0, 0, 0), kd, ang) * cq.Location(-kp)
    inst = [(n, g, s.moved(loc) if n in STEERED else s, d) for n, g, s, d in INST if not n.endswith("_L")]
    bad = overlaps(inst)
    moved = [i for i in inst if i[0] in STEERED]
    fixed = [i for i in inst if i[0] not in STEERED and i[0] not in ("diff", "bearings", "screws", "chassis_plate", "top_brace")]
    gaps = sorted(((round(m[2].distance(f[2]), 1), m[0], f[0]) for m in moved for f in fixed
                   if not expected(m, f) and not (m[0] in ("knuckle_R", "retainer_caps_R") and f[0] == "pivot_balls_R")))[:4]
    print(f"steering {ang:+.0f} deg: {len(bad)} overlapping pairs {bad or ''}; smallest gaps {gaps}")
    ok &= not bad
print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
