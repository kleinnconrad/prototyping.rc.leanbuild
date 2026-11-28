"""Build the whole car: the three modules on one chassis plate and under one top brace.

Exports the two plates (STEP, STL and DXF) and the assembly of all designed parts, STLs for rendering (straight ahead
and at full steering lock) and checks: valid single solids, no interference between any two parts of the whole
car - straight ahead and with the bell cranks at both ends of their travel.

usage: python3 scripts/build_car.py [outdir]
"""
import sys, json, math
import cadquery as cq
from cqkit import solid, T, cyl, sphere, union
import params as P
import assembly as A, chassis as C, steering as S

OUT = sys.argv[1] if len(sys.argv) > 1 else "out_car"
A.prepare(OUT, ("step", "stl_parts", "stl", "dxf", "stl_steer"))
PARTS = dict(A.car_parts())
ok, rows = A.export_parts(PARTS, OUT)
C.write_dxf(f"{OUT}/dxf/top_brace.dxf", C.brace_2d(), [(x, y, P.SCREW_D) for x, y in C.brace_holes()])
C.write_dxf(f"{OUT}/dxf/chassis_plate.dxf", C.plate_2d(), [(x, y, P.SCREW_D) for x, y in C.plate_holes()])

FRONT, REAR = T(0, P.FRONT_Y, 0), T(0, P.REAR_Y, 0) * A.TURN
front = A.front_instances(A.front_parts(), plates=False)
centre = A.centre_instances(A.centre_parts(), plates=False)
rear = A.rear_instances(A.rear_parts(), plates=False)

# centre driveshafts: from the cups of the spool to the input cups of the two diffs
y_in = P.CVD_IN_X                                                # joint centre in a cup of the spool
y_diff = P.FRONT_Y + P.PIN_END_Y - 0.5 - P.CUP_L * 0.75          # joint centre in the input cup of the front diff
c = (0, P.Z_AX)
dogbones = union(cyl("y", c, 3.75, y_in, y_diff), cyl("y", c, 3.75, -y_diff, -y_in),
                 *[sphere((0, y, P.Z_AX), P.CVD_BALL_D / 2) for y in (y_in, y_diff, -y_in, -y_diff)])


def car(front_shapes=None):
    """every instance of the car in car coordinates; front_shapes = {name: shape} poses the front section"""
    inst = [("top_brace", "carbon", PARTS["top_brace"][0], True), ("chassis_plate", "carbon", PARTS["chassis_plate"][0], True),
            ("centre_dogbones", "steel", solid(dogbones), False)]
    inst += [("front_" + n, g, (front_shapes or {}).get(n, s).moved(FRONT), d) for n, g, s, d in front]
    inst += [(n, g, s, d) for n, g, s, d in centre]
    inst += [("rear_" + n, g, s.moved(REAR), d) for n, g, s, d in rear]
    return inst


INST = car()
A.export_assembly(INST, f"{OUT}/step/car_assembly.step", "car", sections=True)
A.export_stl(None, INST, f"{OUT}/stl")
bad = A.overlaps(INST)
for b in bad:
    print("  OVERLAP", *b)
ok &= not bad
print(f"interference, straight ahead: {len(bad)} overlapping pairs ({len(INST)} parts)")
for theta in (P.STEER_BELL, -P.STEER_BELL):
    inst = car(A.front_both(front, theta))
    bad = A.overlaps(inst)
    d = {n: s for n, _g, s, _d in inst}
    gaps = {f"tyre {side} - chassis plate": round(d[f"front_tyre_{side}"].distance(d["chassis_plate"]), 1) for side in "RL"}
    print(f"bell cranks {theta:+.0f} deg: {len(bad)} overlapping pairs {bad or ''}; {gaps}")
    ok &= not bad
    if theta < 0:
        A.export_stl({n: s for n, _g, s, _d in inst}, INST, f"{OUT}/stl_steer")

d = {n: s for n, _g, s, _d in INST}
gaps = {"servo - motor": round(d["front_servo"].distance(d["motor"]), 1),
        "steering bridge - centre driveshaft": round(d["front_steering_bridge"].distance(d["centre_dogbones"]), 1),
        "largest pinion - top brace": round(P.Z_TOP - (P.Z_AX + P.PINION_T[1] * P.SPUR_MOD / 2 + P.SPUR_MOD), 1),
        "motor - top brace": round(d["motor"].distance(d["top_brace"]), 1),
        "motor - chassis plate": round(d["motor"].distance(d["chassis_plate"]), 1)}
print("gaps:", gaps)
bb = cq.Compound.makeCompound([s for _n, _g, s, _d in INST]).BoundingBox()
designed = {}
for prefix, parts in (("front", A.front_parts()), ("centre", A.centre_parts()), ("rear", A.rear_parts()), ("car", PARTS)):
    designed[prefix] = round(sum(s.Volume() / 1000 * P.RHO[mat] * qty for s, mat, qty, _p in parts.values()))
bone = y_diff - y_in
print(f"car: {bb.xlen:.0f} wide, {bb.ylen:.0f} long, {bb.zlen:.0f} tall (with wheels), wheelbase {P.WHEELBASE:.0f}; "
      f"designed parts {sum(designed.values())} g {designed}")
print(f"centre driveshafts: {bone:.1f} mm between the joint centres in this model")
json.dump(dict(parts=rows, wheelbase=P.WHEELBASE, size_mm=[round(bb.xlen), round(bb.ylen), round(bb.zlen)],
               mass_designed_parts_g=designed, gaps_mm=gaps, centre_driveshaft_joint_to_joint_mm=round(bone, 1),
               top_z=P.Z_TOP, screws_top_brace=len(C.brace_holes()), screws_chassis_plate=len(C.plate_holes())),
          open(f"{OUT}/parts.json", "w"), indent=1)
print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
