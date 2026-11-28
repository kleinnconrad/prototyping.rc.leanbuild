"""Build the centre section: STEP and STL for every designed part, STLs for rendering, part list and checks (valid
single solids, sharp edges left, no interference over the whole pinion range).

usage: python3 scripts/build_centre.py [outdir]
"""
import sys, json
import params as P
import assembly as A

OUT = sys.argv[1] if len(sys.argv) > 1 else "out_centre"
A.prepare(OUT, ("step", "stl_parts", "stl"))
PARTS = A.centre_parts()
INST = A.centre_instances(PARTS)
ok, rows = A.export_parts(PARTS, OUT)
A.export_assembly(INST, f"{OUT}/step/centre_section_assembly.step", "centre_section")
A.export_stl(None, INST, f"{OUT}/stl")

# the motor slides with the pinion size: check both ends of its range and the middle
CASES = [(P.min_pinion(P.MOTOR_D), P.MOTOR_D, P.MOTOR_L), (P.PINION_NOM, P.MOTOR_D, P.MOTOR_L),
         (P.PINION_T[1], P.MOTOR_D, P.MOTOR_L)]
gaps = {}
for teeth, can_d, can_l in CASES:
    inst = A.centre_instances(PARTS, teeth, can_d, can_l)
    bad = A.overlaps(inst)
    d = {n: s for n, _g, s, _d in inst}
    key = f"{teeth}T, {can_d:.0f} mm can"
    gaps[key] = dict(centre_distance=P.SPUR_R + teeth * P.SPUR_MOD / 2,
                     motor_to_spool=round(d["motor"].distance(d["spool"]), 1),
                     motor_to_plate=round(d["motor"].distance(d["centre_plate"]), 1),
                     pinion_to_plate=round(d["motor_pinion"].distance(d["centre_plate"]), 1),
                     pinion_to_brace=round(d["motor_pinion"].distance(d["centre_top_brace"]), 1),
                     pinion_to_housing=round(d["motor_pinion"].distance(d["centre_housing"]), 1))
    print(f"pinion {key}: {len(bad)} overlapping pairs {bad or ''}; {gaps[key]}")
    ok &= not bad
smallest = {f"{d} mm can": P.min_pinion(d) for d in (36, 40, 42, 46, 50, 56)}
print("smallest pinion by can diameter:", smallest, "| slots:", P.PINION_T)
json.dump(dict(parts=rows, pinion_range=P.PINION_T, smallest_pinion=smallest, gaps_mm=gaps, top_z=P.Z_TOP), open(f"{OUT}/parts.json", "w"), indent=1)
print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
