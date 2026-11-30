"""Build the front section: STEP and STL for every designed part, DXF for the post bridge, STLs for rendering, part
list and checks (valid single solids, sharp edges left, no interference with the donor / context parts, steering
lock, suspension travel, steering linkage).

usage: python3 scripts/build.py [outdir]
"""
import sys, json, math
import params as P
import assembly as A, steering as S, chassis as C, bulkhead as B, splitter as SP, bodypost as BP

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
A.prepare(OUT, ("step", "stl_parts", "dxf", "stl", "stl_steer"))
PARTS = A.front_parts()
INST = A.front_instances(PARTS)
ok, rows = A.export_parts(PARTS, OUT)
C.write_dxf(f"{OUT}/dxf/post_bridge.dxf", S.post_bridge_2d(), S.post_bridge_holes())      # the flat carbon parts
C.write_dxf(f"{OUT}/dxf/pin_plate.dxf", B.pin_plate_2d(), B.pin_plate_holes())
C.write_dxf(f"{OUT}/dxf/splitter.dxf", SP.splitter_2d(), [(x, y, P.SCREW_D) for x, y in SP.splitter_holes()])
C.write_dxf(f"{OUT}/dxf/splitter_mount.dxf", SP.mount_2d(), [(x, y, P.TAP_D) for x, y in SP.mount_holes()])   # aluminium
C.write_dxf(f"{OUT}/dxf/body_post_plate.dxf", BP.plate_2d(), BP.holes_dxf())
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
# the splitter in front of the tyre (as the wheel arches of the chassis plate: 5 mm at full lock and full droop)
split_gap = min(round({n: s for n, _g, s, _d in A.front_posed(INST, a, b)}["tyre_R"].distance(PARTS["splitter"][0]), 1)
                for b in (0.0, P.TRAVEL_BUMP, -P.TRAVEL_DROOP) for a in (0.0, P.STEER_LOCK + 1, -P.STEER_LOCK - 1))
print(f"splitter: at least {split_gap} mm from the tyre (steering +-{P.STEER_LOCK + 1:.0f} deg, over the whole travel)")
ok &= split_gap >= 5.0
SUMMARY.update(splitter_to_tyre_mm=split_gap)
# the knuckle inside the rim of the wheel (it turns with the wheel: one check at rest covers every pose)
d0 = {n: s for n, _g, s, _d in INST}
rim_gap = round(min(d0[n].distance(d0["rim_R"]) for n in ("knuckle_R", "retainer_caps_R")), 1)
print(f"knuckle: {rim_gap} mm inside the rim of the wheel (rim {P.RIM_ID:.0f} mm inside = {P.RIM_OD:.0f} outside - 2 x "
      f"{P.RIM_WALL} wall; at least {P.RIM_CLEAR})")
ok &= rim_gap >= P.RIM_CLEAR
SUMMARY.update(knuckle_to_rim_mm=rim_gap, rim_inside_mm=P.RIM_ID)
free = {}
for sgn in (1, -1):                                         # how far could it turn before something touches?
    a = P.STEER_LOCK
    while a < 60 and not A.overlaps(A.front_posed(INST, sgn * (a + 2.5))):
        a += 2.5
    free[sgn] = a
print(f"free steering angle at ride height: +{free[1]:.1f} / -{free[-1]:.1f} deg (step 2.5)")

# 2. the steering linkage: servo -> link -> bridge -> bell cranks -> tie rods -> knuckles
print(f"steering linkage: tie rods {S.rod_length():.1f} mm between the ball centres, bell cranks +-{P.STEER_BELL:.0f} deg")
table = []
for theta in (8.0, 16.0, P.STEER_BELL):
    inner, outer, ideal, pct = S.ackermann(theta)
    left, right = S.servo_angle(theta), S.servo_angle(-theta)
    table.append(dict(bell_crank_deg=theta, inner_deg=round(inner, 1), outer_deg=round(outer, 1), ideal_outer_deg=round(ideal, 1),
                      ackermann_pct=round(pct), servo_left_deg=round(left, 1), servo_right_deg=round(right, 1),
                      bridge_mm=round(abs(S.bridge_shift(theta)[0]), 1)))
    print(f"  bell cranks {theta:2.0f} deg: inner wheel {inner:4.1f}, outer wheel {outer:4.1f} deg (ideal outer {ideal:4.1f}) -> Ackermann "
          f"{pct:.0f} %; bridge {abs(S.bridge_shift(theta)[0]):.1f} mm; servo {left:+.1f} (left turn) / {right:+.1f} deg (right turn)")
lock = S.ackermann(P.STEER_BELL)
ok &= lock[0] <= free[-1] and lock[1] <= free[1]            # the linkage stays inside the free angles
toe = {f"{b:+.1f} mm": round(S.steer_angle(1, 0.0, b), 2) for b in (3.0, -3.0, P.TRAVEL_BUMP, -P.TRAVEL_DROOP)}
print(f"  toe change of one wheel over the travel, servo centred (deg): {toe}")
for bump, label in ((0.0, "ride height"), (P.TRAVEL_BUMP, "full compression"), (-P.TRAVEL_DROOP, "full droop")):
    for theta in (0.0, P.STEER_BELL, -P.STEER_BELL):
        inst, steer = A.front_linked(INST, theta, bump)
        bad = A.overlaps(inst)
        d = {n: s for n, _g, s, _d in inst}
        rod = d["tie_rod_R"].fuse(d["tie_rod_ends_R"])
        gap = sorted((round(rod.distance(s), 1), n) for n, g, s, _d in inst
                     if n not in ("tie_rod_R", "tie_rod_ends_R", "knuckle_R", "bell_crank_R"))[:2]
        sl = d["servo_link"].fuse(d["servo_link_ends"])
        link = sorted((round(sl.distance(s), 1), n) for n, g, s, _d in inst
                      if n not in ("servo_link", "servo_link_ends", "servo_horn", "steering_bridge"))[:2]
        print(f"  {label}, bell cranks {theta:+.0f} deg (wheel {steer:+.1f}): {len(bad)} overlapping pairs {bad or ''}; "
              f"tie rod nearest {gap}; servo link nearest {link}")
        ok &= not bad
# shock: the length it needs over the travel (the front donor shock is DONOR_SHOCK_L long, extended)
def shock_len(bump):
    rad = math.asin(bump / (P.KP_X - P.HINGE_X))
    return math.hypot(P.SHOCK_RUN * math.cos(rad), P.Z_UP - P.Z_LO - P.SHOCK_RUN * math.sin(rad))


sl = [round(shock_len(b), 1) for b in (P.TRAVEL_BUMP, 0.0, -P.TRAVEL_DROOP)]
print(f"shock: {sl[1]} mm at ride height, {sl[0]} at full compression, {sl[2]} at full droop: stroke used "
      f"{sl[2] - sl[0]:.1f} mm; from {P.DONOR_SHOCK_L:.0f} mm (extended) it must compress {P.DONOR_SHOCK_L - sl[0]:.1f} mm, "
      f"the droop limiter stops it {P.DONOR_SHOCK_L - sl[2]:.1f} mm short of full extension")
SUMMARY.update(shock_mm=dict(full_compression=sl[0], ride=sl[1], full_droop=sl[2]))

# 3. the servo (Conrad): it hangs on its mounts, at least SERVO_MIN_LIFT above the chassis plate; so does its horn,
# over the whole servo travel. The ball of the horn sits in one of the holes of the horn.
d0 = {n: s for n, _g, s, _d in INST}
servo_gap = round(d0["servo"].distance(d0["chassis_plate"]), 1)
horn_gap = min(round(A.solid(S.servo_horn(S.servo_angle(t))).distance(d0["chassis_plate"]), 1) for t in (0.0, P.STEER_BELL, -P.STEER_BELL))
print(f"servo: {servo_gap} mm above the chassis plate (at least {P.SERVO_MIN_LIFT}), its horn {horn_gap} mm; ball in the "
      f"{P.SERVO_HORN[0]:.0f} mm hole of the horn (holes {[int(h) for h in P.SERVO_HORN_HOLES]}), servo link level at {P.LINK_Z} mm")
ok &= servo_gap >= P.SERVO_MIN_LIFT and horn_gap >= P.SERVO_MIN_LIFT and P.SERVO_HORN[0] in P.SERVO_HORN_HOLES
SUMMARY.update(servo_above_plate_mm=servo_gap, servo_horn_above_plate_mm=horn_gap, servo_horn_hole_mm=P.SERVO_HORN[0])
# the same assembly at full lock to the right: right wheel = inner wheel
A.export_stl(A.front_both(INST, -P.STEER_BELL), INST, f"{OUT}/stl_steer")
SUMMARY.update(steering_checked_deg=P.STEER_LOCK, travel_checked_mm=[P.TRAVEL_BUMP, -round(P.TRAVEL_DROOP, 1)],
               steering_free_deg=[free[1], free[-1]], bell_crank_travel_deg=P.STEER_BELL, tie_rod_mm=round(S.rod_length(), 1),
               caster_deg=P.CASTER, ackermann=table, toe_change_deg=toe)
json.dump(SUMMARY, open(f"{OUT}/parts.json", "w"), indent=1)
print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
