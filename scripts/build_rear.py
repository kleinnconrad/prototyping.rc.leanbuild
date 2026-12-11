"""Build the rear section: STEP and STL for every part, STLs for rendering, part list and checks
(valid single solids, sharp edges left, no interference at ride height, full compression and full droop).

The rear section is the front one turned by 180 deg: diff housing, bearing caps and hinge pins are the same
parts. New are the two rear wishbones and the hub carrier. Everything is built in the coordinates of the
front bulkhead and turned at the end: in the exported assembly the pinion points forward (+y), the shocks sit
on the rear face.

usage: python3 scripts/build_rear.py [outdir]
"""
import sys, json, math
from cqkit import solid, R, T
import params as P
import assembly as A, context as CX, chassis as C, splitter as SP, bodypost as BP

OUT = sys.argv[1] if len(sys.argv) > 1 else "out_rear"
A.prepare(OUT, ("step", "stl_parts", "dxf", "stl", "stl_bump", "stl_droop"))
PARTS = A.rear_parts()
INST = A.rear_instances(PARTS)
TURN, overlaps = A.TURN, A.overlaps
WITH_CARRIER = ("hub_carrier_L", "outer_pins_L", "axle_L", "hub_bearings_L", "tyre_L", "rim_L")   # move with the wheel
WITH_ARM = {"lower_wishbone_L": P.Z_LO, "shock_ball_screw_L": P.Z_LO, "upper_wishbone_L": P.Z_UP}
ok, rows = A.export_parts(PARTS, OUT)
C.write_dxf(f"{OUT}/dxf/splitter.dxf", SP.splitter_2d(), [(x, y, P.SCREW_D) for x, y in SP.splitter_holes()])          # the flat carbon parts
C.write_dxf(f"{OUT}/dxf/splitter_mount.dxf", SP.mount_2d(), [(x, y, P.SCREW_D) for x, y in SP.mount_holes()])
C.write_dxf(f"{OUT}/dxf/body_post_plate.dxf", BP.plate_2d(), BP.holes_dxf())
A.export_assembly(INST, f"{OUT}/step/rear_section_assembly.step", "rear_section", TURN)
A.export_stl(None, INST, f"{OUT}/stl", TURN)

bad = overlaps(INST)
for b in bad:
    print("  OVERLAP", *b)
ok &= not bad
print(f"interference at ride height: {len(bad)} overlapping pairs")


def posed(bump):
    """one side with the wheel moved up (bump > 0) or down: the wishbones swing about the hinge pins in the
    housing, the hub carrier follows them (equal parallel wishbones: it only translates), shock and driveshaft
    follow"""
    rad = math.asin(bump / P.REAR_ARM_L)
    th = math.degrees(rad)
    dx = -P.REAR_ARM_L * (1 - math.cos(rad))
    body_, spring_, rod_ = CX.shocks((P.HINGE_X + P.SHOCK_RUN * math.cos(rad), P.SHOCK_Y, P.Z_LO + P.SHOCK_RUN * math.sin(rad)),
                                     rear=True)
    new = {"shock_body_L": solid(body_), "shock_spring_L": solid(spring_), "shock_rod_L": solid(rod_),
           "driveshaft_L": solid(CX.rear_dogbone((P.RJ_X + dx, 0, P.AXLE_Z_R + bump)))}
    out = []
    for n, g, s, d in INST:
        if n.endswith("_R"):
            continue
        if n in new:
            s = new[n]
        elif n in WITH_CARRIER:
            s = s.moved(T(dx, 0, bump))
        elif n in WITH_ARM:
            s = s.moved(R("y", -th, about=(P.HINGE_X, 0, WITH_ARM[n])))
        out.append((n, g, s, d))
    return out, dx


NUTS = solid(CX.outer_pin_nuts())


def gaps(inst, dx=0.0, bump=0.0):
    """smallest distances around the hub carrier and the wheel (dx, bump: how far the carrier moved)"""
    d = {n: s for n, _g, s, _d in inst}
    pairs = (("hub_carrier_L", "lower_wishbone_L"), ("hub_carrier_L", "upper_wishbone_L"), ("hub_carrier_L", "tyre_L"),
             ("hub_carrier_L", "shock_spring_L"), ("hub_carrier_L", "driveshaft_L"), ("outer_pins_L", "shock_rod_L"),
             ("tyre_L", "lower_wishbone_L"), ("tyre_L", "upper_wishbone_L"))
    g = {f"{a[:-2]} - {b[:-2]}": round(d[a].distance(d[b]), 1) for a, b in pairs}
    g["tyre - splitter"] = round(d["tyre_L"].distance(d["splitter"]), 1)
    nuts = NUTS.moved(T(dx, 0, bump))
    for b in ("lower_wishbone_L", "upper_wishbone_L", "tyre_L"):
        g[f"outer pin nuts - {b[:-2]}"] = round(nuts.distance(d[b]), 1)
    return g


SUMMARY = dict(parts=rows, upper_pin_z=P.Z_UP, top_z=P.Z_TOP, outer_pin_x=P.RP_X, arm_hinge_to_hinge=P.REAR_ARM_L,
               gaps_mm={"ride height": gaps([i for i in INST if not i[0].endswith("_R")])}, travel_checked_mm=[])
print("gaps at ride height:", SUMMARY["gaps_mm"]["ride height"])
p0, p1 = CX.rear_points()
len0 = math.dist(p0, p1)
for bump, label, folder in ((P.REAR_TRAVEL_BUMP, "full compression", "stl_bump"), (-P.REAR_TRAVEL_DROOP, "full droop", "stl_droop")):
    inst, dx = posed(bump)
    bad = overlaps(inst)
    g = gaps(inst, dx, bump)
    plunge = math.dist(p0, (P.RJ_X + dx, 0, P.AXLE_Z_R + bump)) - len0
    print(f"{label} ({bump:+.1f} mm): {len(bad)} overlapping pairs {bad or ''}; driveshaft length {plunge:+.2f} mm; gaps {g}")
    ok &= not bad
    SUMMARY["gaps_mm"][label] = g
    SUMMARY["travel_checked_mm"].append(round(bump, 1))
    SUMMARY.setdefault("driveshaft_length_change_mm", {})[label] = round(plunge, 2)
    A.export_stl({n: sh for n, _g, sh, _d in inst}, INST, f"{OUT}/{folder}", TURN)   # the left wheel moved
# beyond the ground: how far could the wheel go up if the chassis plate did not touch the ground first?
RESERVE = 20.0
inst, dx = posed(RESERVE)
bad = overlaps([i for i in inst if not i[0].startswith("shock_")])   # the shock would have bottomed out long before
rad = math.asin(RESERVE / P.REAR_ARM_L)
shock = math.hypot(P.SHOCK_RUN * math.cos(rad), P.Z_UP - P.Z_LO - P.SHOCK_RUN * math.sin(rad))
print(f"reserve: wheel +{RESERVE:.0f} mm, shocks left out (they would be {P.DONOR_SHOCK_L_R - shock:.1f} mm shorter than "
      f"extended): {len(bad)} overlapping pairs {bad or ''}")
ok &= not bad
SUMMARY["reserve_checked_mm"] = RESERVE
SUMMARY["shock_compression_mm"] = {"at full compression": round(P.DONOR_SHOCK_L_R - math.hypot(
    P.SHOCK_RUN * math.cos(math.asin(P.REAR_TRAVEL_BUMP / P.REAR_ARM_L)),
    P.Z_UP - P.Z_LO - P.SHOCK_RUN * math.sin(math.asin(P.REAR_TRAVEL_BUMP / P.REAR_ARM_L))), 1),
    "at the reserve": round(P.DONOR_SHOCK_L_R - shock, 1)}
json.dump(SUMMARY, open(f"{OUT}/parts.json", "w"), indent=1)
print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
