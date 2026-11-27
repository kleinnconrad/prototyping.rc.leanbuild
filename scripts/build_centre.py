"""Build the centre section: STEP for every designed part, DXF for the top brace, STLs for rendering,
part list and checks (valid single solids, sharp edges left, no interference over the whole pinion range).

usage: python3 scripts/build_centre.py [outdir]
"""
import sys, os, json, itertools
import cadquery as cq
from cqkit import solid, R, edge_kinds
import params as P
import bulkhead as B, centre as M

OUT = sys.argv[1] if len(sys.argv) > 1 else "out_centre"
for d in ("step", "stl", "dxf"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)
    for f in os.listdir(f"{OUT}/{d}"):              # no leftovers from parts that no longer exist
        if f.endswith((".stl", ".step", ".dxf")):
            os.remove(f"{OUT}/{d}/{f}")

cap = solid(B.bearing_cap())                        # the same part as on the front bulkhead
PARTS = {
    "centre_housing":   (solid(M.housing()), "pa12", 1, "MJF PA12 or metal print (motor heat)"),
    "bearing_cap":      (cap, "pa12", 2, "MJF PA12 - same part as on the front bulkhead"),
    "centre_top_brace": (solid(M.top_brace()), "carbon", 1, "3 mm carbon plate, 2D cut"),
    "chassis_plate":    (solid(M.chassis_plate()), "carbon", 1, "4 mm carbon plate, 2D cut (centre section only)"),
}


def instances(teeth):
    can, drive, bolts = M.motor(teeth)
    return [
        ("centre_housing", "pa12", PARTS["centre_housing"][0], True),
        ("bearing_cap_F", "cap", cap.moved(R("z", 90)), True),
        ("bearing_cap_B", "cap", cap.moved(R("z", -90)), True),
        ("centre_top_brace", "carbon", PARTS["centre_top_brace"][0], True),
        ("centre_plate", "carbon", PARTS["chassis_plate"][0], True),
        ("spool", "steel", solid(M.spool()), False),
        ("spool_bearings", "bearing", solid(M.spool_bearings()), False),
        ("dogbones", "steel", solid(M.dogbones()), False),
        ("motor", "motor", solid(can), False),
        ("motor_pinion", "steel", solid(drive), False),
        ("motor_bolts", "hardware", solid(bolts), False),
        ("centre_screws", "hardware", solid(M.screws()), False),
    ]


INST = instances(P.PINION_NOM)
ok, rows = True, []
for name, (s, mat, qty, proc) in PARTS.items():
    good = s.isValid() and len(s.Solids()) == 1
    ok &= good
    vol, bb = s.Volume() / 1000, s.BoundingBox()
    k = [(e, kind, st) for e, kind, st in edge_kinds(s) if kind != "smooth"]
    long_straight = sum(1 for e, kind, st in k if st and e.Length() > 2.0)
    sharp = dict(straight_over_2mm=long_straight, straight_short=sum(1 for e, _k, st in k if st) - long_straight,
                 round=sum(1 for _e, _k, st in k if not st))
    rows.append(dict(part=name, qty=qty, process=proc, volume_cm3=round(vol, 1), mass_g=round(vol * P.RHO[mat]),
                     size_mm=[round(bb.xlen), round(bb.ylen), round(bb.zlen)], valid_single_solid=good, sharp_edges=sharp))
    cq.exporters.export(cq.Workplane("XY").newObject([s]), f"{OUT}/step/{name}.step")
    print(f"  {name:17s} x{qty}  {vol:6.1f} cm3  {vol * P.RHO[mat]:5.0f} g  {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}  "
          f"{'ok' if good else 'INVALID'}  sharp edges left: {long_straight} straight > 2 mm, {sharp['straight_short']} short, "
          f"{sharp['round']} round")
M.write_dxf(f"{OUT}/dxf/centre_top_brace.dxf")
assy = cq.Assembly(name="centre_section")
for name, group, s, designed in INST:
    if designed:
        assy.add(s, name=name, color=cq.Color(0.06, 0.06, 0.07) if group == "carbon" else cq.Color(0.6, 0.6, 0.62))
    s.exportStl(f"{OUT}/stl/{group}__{name}.stl", tolerance=0.02, angularTolerance=0.1)
assy.export(f"{OUT}/step/centre_section_assembly.step")


def expected(a, b):
    """overlaps that are intended in this envelope model"""
    if a[1] == "steel" and b[1] == "steel":                     # gear mesh, driveshaft ends in the cups
        return True
    return {a[0], b[0]} in ({"motor", "motor_pinion"}, {"motor", "motor_bolts"})


gaps = {}
for teeth in sorted({P.PINION_T[0], P.PINION_NOM, P.PINION_T[1]}):          # the motor slides with the pinion size
    inst = instances(teeth)
    bad = []
    for a, b in itertools.combinations(inst, 2):
        if expected(a, b):
            continue
        v = a[2].intersect(b[2]).Volume()
        if abs(v) > 0.5:
            bad.append((a[0], b[0], round(v, 1)))
    d = {n: s for n, _g, s, _d in inst}
    gaps[teeth] = dict(motor_to_spool=round(d["motor"].distance(d["spool"]), 1),
                       motor_to_housing=round(d["motor"].distance(d["centre_housing"]), 1),
                       motor_to_plate=round(d["motor"].distance(d["centre_plate"]), 1),
                       motor_to_brace=round(d["motor"].distance(d["centre_top_brace"]), 1),
                       pinion_to_housing=round(d["motor_pinion"].distance(d["centre_housing"]), 1))
    print(f"pinion {teeth}T (centre distance {P.SPUR_R + teeth * P.SPUR_MOD / 2:.1f}): {len(bad)} overlapping pairs {bad or ''}; "
          f"gaps {gaps[teeth]}")
    ok &= not bad
json.dump(dict(parts=rows, pinion_range=P.PINION_T, gaps_mm=gaps, top_z=P.Z_TOP), open(f"{OUT}/parts.json", "w"), indent=1)
print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
