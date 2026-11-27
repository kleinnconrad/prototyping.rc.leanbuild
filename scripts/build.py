"""Build the front section: STEP for every designed part, DXF for the steering bridge, STLs for rendering, part
list and checks (valid single solids, sharp edges left, no interference with the donor / context parts, steering
lock, suspension travel, steering linkage).

usage: python3 scripts/build.py [outdir]
"""
import sys, json
import params as P
import assembly as A, steering as S, chassis as C

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
A.prepare(OUT, ("step", "stl", "dxf", "stl_steer"))
PARTS = A.front_parts()
INST = A.front_instances(PARTS)
ok, rows = A.export_parts(PARTS, OUT)
C.write_dxf(f"{OUT}/dxf/steering_bridge.dxf", S.bridge_2d(), S.bridge_holes())
A.export_assembly(INST, f"{OUT}/step/front_bulkhead_assembly.step", "front_section")
A.export_stl(None, INST, f"{OUT}/stl")
SUMMARY = dict(parts=rows, upper_pin_z=P.Z_UP, top_z=P.Z_TOP, arm_hinge_to_tip=P.ARM_L, kingpin_x=P.KP_X)

bad = A.overlaps(INST)
for b in bad:
    print("  OVERLAP", *b)
ok &= not bad
print(f"interference, straight ahead: {len(bad)} overlapping pairs")

# 1. room for the knuckle: the right wheel turned by STEER_LOCK both ways, whatever the servo does
for ang in (P.STEER_LOCK, -P.STEER_LOCK):
    inst = A.front_posed(INST, ang)
    bad = A.overlaps(inst)
    moved = [i for i in inst if i[0] in A.STEERED]
    fixed = [i for i in inst if i[0] not in A.STEERED and i[0] not in ("diff", "bearings", "screws", "chassis_plate", "top_brace")]
    gaps = sorted(((round(m[2].distance(f[2]), 1), m[0], f[0]) for m in moved for f in fixed
                   if not A.expected(m, f) and not (m[0] in ("knuckle_R", "retainer_caps_R") and f[0].startswith("pivot_ball"))))[:4]
    print(f"steering {ang:+.0f} deg: {len(bad)} overlapping pairs {bad or ''}; smallest gaps {gaps}")
    ok &= not bad
for bump, label in ((P.TRAVEL_BUMP, "full compression"), (-P.TRAVEL_DROOP, "full droop")):
    for ang in (0.0, P.STEER_LOCK, -P.STEER_LOCK):
        bad = A.overlaps(A.front_posed(INST, ang, bump))
        print(f"{label} ({bump:+.1f} mm), steering {ang:+.0f} deg: {len(bad)} overlapping pairs {bad or ''}")
        ok &= not bad
free = {}
for sgn in (1, -1):                                         # how far could it turn before something touches?
    a = P.STEER_LOCK
    while a < 60 and not A.overlaps(A.front_posed(INST, sgn * (a + 2.5))):
        a += 2.5
    free[sgn] = a
print(f"free steering angle at ride height: +{free[1]:.1f} / -{free[-1]:.1f} deg (step 2.5)")

# 2. the steering linkage: servo -> link -> bridge -> bell cranks -> tie rods -> knuckles
print(f"steering linkage: tie rods {S.rod_length():.1f} mm between the ball centres, servo travel +-{P.STEER_PHI:.0f} deg")
table = []
for phi in (10.0, 20.0, 30.0, P.STEER_PHI, -10.0, -20.0, -30.0, -P.STEER_PHI):
    theta = S.bell_angle(phi)
    inner, outer, ideal, pct = S.ackermann(theta)
    table.append(dict(servo_deg=phi, bell_crank_deg=round(theta, 1), inner_deg=round(inner, 1), outer_deg=round(outer, 1),
                      ideal_outer_deg=round(ideal, 1), ackermann_pct=round(pct)))
    print(f"  servo {phi:+3.0f} deg ({'left' if phi > 0 else 'right'} turn): bell cranks {theta:+5.1f}, inner wheel {inner:4.1f}, "
          f"outer wheel {outer:4.1f} deg (ideal outer {ideal:4.1f}) -> Ackermann {pct:.0f} %")
lock = max(S.ackermann(S.bell_angle(f)) for f in (P.STEER_PHI, -P.STEER_PHI))
ok &= lock[0] <= free[-1] and lock[1] <= free[1]            # the linkage stays inside the free angles
toe = {f"{b:+.1f} mm": round(S.steer_angle(1, 0.0, b), 2) for b in (3.0, -3.0, P.TRAVEL_BUMP, -P.TRAVEL_DROOP)}
print(f"  toe change of one wheel over the travel, servo centred (deg): {toe}")
for bump, label in ((0.0, "ride height"), (P.TRAVEL_BUMP, "full compression"), (-P.TRAVEL_DROOP, "full droop")):
    for phi in (0.0, P.STEER_PHI, -P.STEER_PHI):
        inst, steer = A.front_linked(INST, S.bell_angle(phi), bump)
        bad = A.overlaps(inst)
        d = {n: s for n, _g, s, _d in inst}
        gap = sorted((round(d["tie_rod_R"].distance(s), 1), n) for n, g, s, _d in inst
                     if n not in ("tie_rod_R", "knuckle_R", "bell_crank_R"))[:2]
        print(f"  {label}, servo {phi:+.0f} deg (wheel {steer:+.1f}): {len(bad)} overlapping pairs {bad or ''}; tie rod nearest {gap}")
        ok &= not bad
# the same assembly at full lock to the right: right wheel = inner wheel
A.export_stl(A.front_both(INST, -P.STEER_PHI), INST, f"{OUT}/stl_steer")
SUMMARY.update(steering_checked_deg=P.STEER_LOCK, travel_checked_mm=[P.TRAVEL_BUMP, -round(P.TRAVEL_DROOP, 1)],
               steering_free_deg=[free[1], free[-1]], servo_travel_deg=P.STEER_PHI, tie_rod_mm=round(S.rod_length(), 1),
               caster_deg=P.CASTER, ackermann=table, toe_change_deg=toe)
json.dump(SUMMARY, open(f"{OUT}/parts.json", "w"), indent=1)
print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
