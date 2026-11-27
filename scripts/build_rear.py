"""Build the rear section: STEP for every part, DXF for the top brace, STLs for rendering, part list and checks
(valid single solids, sharp edges left, no interference at ride height, full compression and full droop).

The rear section is the front one turned by 180 deg: diff housing, bearing caps, top brace and hinge pins are the
same parts. New are the two rear wishbones and the hub carrier. Everything is built in the coordinates of the
front bulkhead and turned at the end: in the exported assembly the pinion points forward (+y), the shocks sit
on the rear face.

usage: python3 scripts/build_rear.py [outdir]
"""
import sys, os, json, itertools, math
import cadquery as cq
from cqkit import solid, R, T, edge_kinds
import params as P
import bulkhead as B, wishbones as W, hub_carrier as H, context as CX

OUT = sys.argv[1] if len(sys.argv) > 1 else "out_rear"
for d in ("step", "stl", "dxf", "stl_bump", "stl_droop"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)
    for f in os.listdir(f"{OUT}/{d}"):              # no leftovers from parts that no longer exist
        if f.endswith((".stl", ".step", ".dxf")):
            os.remove(f"{OUT}/{d}/{f}")

SAME = " - same part as on the front bulkhead"
cap, lo, up, hc = solid(B.bearing_cap()), solid(W.rear_lower_wishbone()), solid(W.rear_upper_wishbone()), solid(H.hub_carrier())
PARTS = {
    "diff_housing":        (solid(B.housing()), "pa12", 1, "MJF PA12" + SAME),
    "bearing_cap":         (cap, "pa12", 2, "MJF PA12" + SAME),
    "rear_lower_wishbone": (lo, "pa12", 2, "MJF PA12"),
    "rear_upper_wishbone": (up, "pa12", 2, "MJF PA12"),
    "hub_carrier":         (hc, "pa12", 2, "MJF PA12 (or metal print)"),
    "top_brace":           (solid(B.top_brace()), "carbon", 1, "3 mm carbon plate, 2D cut" + SAME),
    "chassis_plate":       (solid(B.chassis_plate()), "carbon", 1, "4 mm carbon plate, 2D cut (rear section only)"),
}
# every instance in the assembly, in the coordinates of the front bulkhead: (name, render group, shape, designed).
# Sides are named as they end up in the car: x > 0 here is the LEFT side after turning.
TURN = R("z", 180)
MIR = lambda w: solid(w.mirror("YZ"))                                   # noqa: E731
body, spring, rod = CX.shocks()
tyre, rim = CX.wheel()
INST = [
    ("diff_housing", "pa12", PARTS["diff_housing"][0], True),
    ("bearing_cap_L", "cap", cap, True),
    ("bearing_cap_R", "cap", cap.moved(R("z", 180)), True),
    ("lower_wishbone_L", "arm", lo.moved(T(P.HINGE_X, 0, P.Z_LO)), True),
    ("lower_wishbone_R", "arm", lo.moved(T(-P.HINGE_X, 0, P.Z_LO) * R("y", 180)), True),      # same part, turned over
    ("upper_wishbone_L", "arm", up.moved(T(P.HINGE_X, 0, P.Z_UP)), True),
    ("upper_wishbone_R", "arm", up.moved(T(-P.HINGE_X, 0, P.Z_UP) * R("y", 180)), True),
    ("hub_carrier_L", "knuckle", hc, True),
    ("hub_carrier_R", "knuckle", hc.moved(R("z", 180)), True),                                # same part, turned around
    ("top_brace", "carbon", PARTS["top_brace"][0], True),
    ("chassis_plate", "carbon", PARTS["chassis_plate"][0], True),
    ("diff", "steel", solid(CX.diff_unit()), False),
    ("bearings", "bearing", solid(CX.bearings()), False),
    ("screws", "hardware", solid(CX.screws()), False),
]
for nm, grp, w in (("pins", "pin", CX.pins()), ("outer_pins", "pin", CX.outer_pins()),
                   ("shock_ball_screw", "pin", CX.shock_ball_screw()),
                   ("driveshaft", "steel", CX.driveshafts()), ("axle", "steel", CX.axle()),
                   ("hub_bearings", "bearing", CX.hub_bearings()),
                   ("shock_body", "shock", body), ("shock_spring", "spring", spring), ("shock_rod", "steel", rod),
                   ("tyre", "tyre", tyre), ("rim", "rim", rim)):
    INST += [(nm + "_L", grp, solid(w), False), (nm + "_R", grp, MIR(w), False)]
WITH_CARRIER = ("hub_carrier_L", "outer_pins_L", "axle_L", "hub_bearings_L", "tyre_L", "rim_L")   # move with the wheel
WITH_ARM = {"lower_wishbone_L": P.Z_LO, "shock_ball_screw_L": P.Z_LO, "upper_wishbone_L": P.Z_UP}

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
    print(f"  {name:20s} x{qty}  {vol:6.1f} cm3  {vol * P.RHO[mat]:5.0f} g  {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}  "
          f"{'ok' if good else 'INVALID'}  sharp edges left: {long_straight} straight > 2 mm, {sharp['straight_short']} short, "
          f"{sharp['round']} round")
B.write_dxf(f"{OUT}/dxf/top_brace.dxf")
assy = cq.Assembly(name="rear_section")
for name, group, s, designed in INST:
    if designed:
        assy.add(s.moved(TURN), name=name, color=cq.Color(0.06, 0.06, 0.07) if group == "carbon" else cq.Color(0.6, 0.6, 0.62))
    s.moved(TURN).exportStl(f"{OUT}/stl/{group}__{name}.stl", tolerance=0.02, angularTolerance=0.1)
assy.export(f"{OUT}/step/rear_section_assembly.step")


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
print(f"interference at ride height: {len(bad)} overlapping pairs")


def posed(bump):
    """one side with the wheel moved up (bump > 0) or down: the wishbones swing about the hinge pins in the
    housing, the hub carrier follows them (equal parallel wishbones: it only translates), shock and driveshaft
    follow"""
    rad = math.asin(bump / P.REAR_ARM_L)
    th = math.degrees(rad)
    dx = -P.REAR_ARM_L * (1 - math.cos(rad))
    body_, spring_, rod_ = CX.shocks((P.HINGE_X + P.SHOCK_RUN * math.cos(rad), P.SHOCK_Y, P.Z_LO + P.SHOCK_RUN * math.sin(rad)))
    new = {"shock_body_L": solid(body_), "shock_spring_L": solid(spring_), "shock_rod_L": solid(rod_),
           "driveshaft_L": solid(CX.driveshafts((P.KP_X + dx, 0, P.AXLE_Z + bump)))}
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


def gaps(inst):
    """smallest distances around the hub carrier and the wheel"""
    d = {n: s for n, _g, s, _d in inst}
    pairs = (("hub_carrier_L", "lower_wishbone_L"), ("hub_carrier_L", "upper_wishbone_L"), ("hub_carrier_L", "tyre_L"),
             ("hub_carrier_L", "shock_spring_L"), ("hub_carrier_L", "driveshaft_L"), ("outer_pins_L", "shock_rod_L"),
             ("tyre_L", "lower_wishbone_L"), ("tyre_L", "upper_wishbone_L"))
    return {f"{a[:-2]} - {b[:-2]}": round(d[a].distance(d[b]), 1) for a, b in pairs}


SUMMARY = dict(parts=rows, upper_pin_z=P.Z_UP, top_z=P.Z_TOP, outer_pin_x=P.RP_X, arm_hinge_to_hinge=P.REAR_ARM_L,
               gaps_mm={"ride height": gaps([i for i in INST if not i[0].endswith("_R")])}, travel_checked_mm=[])
print("gaps at ride height:", SUMMARY["gaps_mm"]["ride height"])
p0, p1 = CX.cvd_points()
len0 = math.dist(p0, p1)
for bump, label, folder in ((P.TRAVEL_BUMP, "full compression", "stl_bump"), (-P.REAR_TRAVEL_DROOP, "full droop", "stl_droop")):
    inst, dx = posed(bump)
    bad = overlaps(inst)
    g = gaps(inst)
    plunge = math.dist(p0, (P.KP_X + dx, 0, P.AXLE_Z + bump)) - len0
    print(f"{label} ({bump:+.1f} mm): {len(bad)} overlapping pairs {bad or ''}; driveshaft length {plunge:+.2f} mm; gaps {g}")
    ok &= not bad
    SUMMARY["gaps_mm"][label] = g
    SUMMARY["travel_checked_mm"].append(round(bump, 1))
    SUMMARY.setdefault("driveshaft_length_change_mm", {})[label] = round(plunge, 2)
    left = {n: sh for n, _g, sh, _d in inst}                    # the same assembly with the left wheel moved
    for name, group, sh, _d in INST:
        left.get(name, sh).moved(TURN).exportStl(f"{OUT}/{folder}/{group}__{name}.stl", tolerance=0.02, angularTolerance=0.1)
# beyond the ground: how far could the wheel go up if the chassis plate did not touch the ground first?
RESERVE = 20.0
inst, dx = posed(RESERVE)
bad = overlaps(inst)
rad = math.asin(RESERVE / P.REAR_ARM_L)
shock = math.hypot(P.SHOCK_RUN * math.cos(rad), P.Z_UP - P.Z_LO - P.SHOCK_RUN * math.sin(rad))
print(f"reserve: wheel +{RESERVE:.0f} mm (shock {P.DONOR_SHOCK_L - shock:.1f} mm shorter than extended): {len(bad)} overlapping pairs {bad or ''}")
ok &= not bad
SUMMARY["reserve_checked_mm"] = RESERVE
SUMMARY["shock_compression_mm"] = {"at full compression": round(P.DONOR_SHOCK_L - math.hypot(
    P.SHOCK_RUN * math.cos(math.asin(P.TRAVEL_BUMP / P.REAR_ARM_L)),
    P.Z_UP - P.Z_LO - P.SHOCK_RUN * math.sin(math.asin(P.TRAVEL_BUMP / P.REAR_ARM_L))), 1),
    "at the reserve": round(P.DONOR_SHOCK_L - shock, 1)}
json.dump(SUMMARY, open(f"{OUT}/parts.json", "w"), indent=1)
print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
