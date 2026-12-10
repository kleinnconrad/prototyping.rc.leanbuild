"""What every build script shares: the part lists and the instances of the three modules, the two plates that
join them, the poses of the front suspension and steering, and the export / check helpers.

An instance is (name, render group, shape, designed). Module coordinates:
  front  - front bulkhead coordinates (origin = front diff centre),
  centre - car coordinates (origin = spool centre),
  rear   - built in front bulkhead coordinates and turned by 180 deg (TURN) when it is placed.
"""
import os, math, itertools, functools
import cadquery as cq
from cqkit import solid, R, T, cyl, union, edge_kinds
import params as P
import bulkhead as B, wishbones as W, knuckle as K, hub_carrier as H, centre as M, steering as S, chassis as C
import splitter as SP, bodypost as BP, battery as BT
import context as CX

TURN = R("z", 180)
MIR = lambda w: solid(w.mirror("YZ"))                                   # noqa: E731
SAME = " - same part as on the front bulkhead"


# ---------------------------------------------------------------- the two plates of the whole car
@functools.lru_cache(maxsize=None)
def car_parts():
    return {"top_brace":     (solid(C.top_brace()), "carbon", 1, "3 mm carbon plate, 2D cut"),
            "chassis_plate": (solid(C.chassis_plate()), "carbon", 1, "4 mm carbon plate, 2D cut"),
            "battery_tray":  (solid(BT.tray()), "pa12", 2, "MJF PA12, the same part left and right")}


def _battery_at():
    cx, cy = BT.place()
    return [(side, T(x, cy, P.T_PLATE)) for side, x in (("R", cx), ("L", -cx))]


def battery_instances(parts):
    """the two battery trays on the outer ends of the chassis plate"""
    return [(f"battery_tray_{side}", "pa12", parts["battery_tray"][0].moved(at), True) for side, at in _battery_at()]


def battery_check():
    """the two LiPos and their velcro straps: only for the interference check of the car (Conrad: not part of the
    car, so they are neither exported nor rendered)"""
    return [(f"{n}_{side}", "check", solid(f()).moved(at), False)
            for side, at in _battery_at() for n, f in (("battery", BT.battery), ("battery_straps", BT.straps))]


def plate_sections(module):
    """(top brace, chassis plate) cut to one module, in the coordinates the module is built in"""
    cp = car_parts()
    return C.section(cp["top_brace"][0], module), C.section(cp["chassis_plate"][0], module)


# ---------------------------------------------------------------- front
def front_parts():
    return {
        "diff_housing":       (solid(B.housing()), "pa12", 1, "MJF PA12"),
        "bearing_cap":        (solid(B.bearing_cap()), "pa12", 2, "MJF PA12"),
        "lower_wishbone":     (solid(W.lower_wishbone()), "pa12", 2, "MJF PA12"),
        "upper_wishbone":     (solid(W.upper_wishbone()), "pa12", 2, "MJF PA12"),
        "steering_knuckle_R": (solid(K.knuckle()), "pa12", 1, "MJF PA12 (or metal print)"),
        "steering_knuckle_L": (solid(K.knuckle().mirror("YZ")), "pa12", 1, "MJF PA12 (or metal print), mirrored"),
        "retainer_cap":       (solid(K.retainer_cap()), "pa12", 4, "MJF PA12 (or metal print)"),
        "steering_post":      (solid(S.steering_post()), "pa12", 2, "MJF PA12 (or metal print)"),
        "bell_crank":         (solid(S.bell_crank()), "pa12", 2, "MJF PA12"),
        "steering_bridge":    (solid(S.steering_bridge()), "pa12", 1, "MJF PA12"),
        "post_bridge":        (solid(S.post_bridge()), "carbon", 1, "3 mm carbon plate, 2D cut"),
        "servo_mount":        (solid(S.servo_mount()), "pa12", 2, "MJF PA12"),
        "pin_plate":          (solid(B.pin_plate()), "carbon", 4, "2 mm carbon plate, 2D cut"),
        "splitter":           (solid(SP.splitter()), "carbon", 1, "4 mm carbon plate (the sheet of the chassis plate), 2D cut"),
        "splitter_mount":     (solid(SP.mount()), "carbon", 1, "4 mm carbon plate, 2D cut"),
        "body_post_plate":    (solid(BP.plate()), "carbon", 1, "3 mm carbon plate, 2D cut"),
    }


def splitter_instances(parts):
    """splitter, its mount and their four screws: the same at the front and (turned) at the rear"""
    return [("splitter", "carbon", parts["splitter"][0], True), ("splitter_mount", "carbon", parts["splitter_mount"][0], True),
            ("splitter_screws", "hardware", solid(SP.screws()), False)]


def body_post_instances(parts, rear=False):
    """body post plate and the two ARRMA body posts of one end"""
    return [("body_post_plate", "carbon", parts["body_post_plate"][0], True),
            ("body_posts", "rodend", solid(BP.posts(rear)), False)]


def pin_plates(plate):
    """the four pin plates of a housing (or of the two hub carriers): built on the front face of the +x side"""
    return cq.Compound.makeCompound([plate, plate.mirror("YZ"), plate.mirror("XZ"), plate.mirror("YZ").mirror("XZ")])


def front_instances(parts, plates=True):
    cap, lo, up, rcap = (parts[n][0] for n in ("bearing_cap", "lower_wishbone", "upper_wishbone", "retainer_cap"))
    body, spring, rod = CX.shocks()
    tyre, rim = CX.wheel()
    post, bell = parts["steering_post"][0], parts["bell_crank"][0]
    inst = [
        ("diff_housing", "pa12", parts["diff_housing"][0], True),
        ("bearing_cap_R", "cap", cap, True),
        ("bearing_cap_L", "cap", cap.moved(R("z", 180)), True),
        ("lower_wishbone_R", "arm", lo.moved(T(P.HINGE_X, 0, P.Z_LO)), True),
        ("lower_wishbone_L", "arm", lo.moved(T(-P.HINGE_X, 0, P.Z_LO) * R("y", 180)), True),      # same part, turned over
        ("upper_wishbone_R", "arm", up.moved(T(P.HINGE_X, 0, P.Z_UP)), True),
        ("upper_wishbone_L", "arm", up.moved(T(-P.HINGE_X, 0, P.Z_UP) * R("y", 180)), True),
        ("knuckle_R", "knuckle", parts["steering_knuckle_R"][0], True),
        ("knuckle_L", "knuckle", parts["steering_knuckle_L"][0], True),
        # the retainer caps are tilted with the knuckle (caster); on the left the same cap sits a quarter turn further
        ("retainer_caps_R", "cap", cq.Compound.makeCompound([rcap.moved(T(P.KP_X, y, z) * R("x", P.CASTER)) for y, z in BALLS]), True),
        ("retainer_caps_L", "cap", cq.Compound.makeCompound(
            [rcap.moved(T(-P.KP_X, y, z) * R("x", P.CASTER) * R("z", 180) * R("x", 90)) for y, z in BALLS]), True),
        ("steering_post_R", "cap", post, True), ("steering_post_L", "cap", post.mirror("YZ"), True),
        ("bell_crank_R", "arm", bell, True), ("bell_crank_L", "arm", bell.mirror("YZ"), True),        # same part, turned over
        ("steering_bridge", "knuckle", parts["steering_bridge"][0], True),
        ("post_bridge", "carbon", parts["post_bridge"][0], True),
        ("servo_mount_in", "cap", parts["servo_mount"][0], True),
        ("servo_mount_out", "cap", solid(S.servo_mount(outer=True)), True),
        ("pin_plates", "carbon", pin_plates(parts["pin_plate"][0]), True),
        *splitter_instances(parts), *body_post_instances(parts),
        ("diff", "steel", solid(CX.diff_unit()), False),
        ("bearings", "bearing", solid(CX.bearings()), False),
        ("screws", "hardware", solid(CX.screws()), False),
        ("servo", "motor", solid(S.servo()), False),
        ("servo_horn", "hardware", solid(S.servo_horn()), False),
        ("servo_screws", "hardware", solid(S.servo_screws()), False),
        ("servo_link", "pin", solid(S.servo_link()), False),
        ("servo_link_ends", "rodend", solid(S.servo_link(ends=True)), False),
        ("bridge_joints", "hardware", solid(S.bridge_joints()), False),
    ]
    if plates:
        brace, plate = plate_sections("front")
        inst += [("top_brace", "carbon", brace, True), ("chassis_plate", "carbon", plate, True),
                 ("dogbone", "steel", solid(CX.dogbone_end()), False)]
    for nm, grp, w in (("pins", "pin", CX.pins()), ("shock_ball_screw", "pin", CX.shock_ball_screw()),
                       ("driveshaft", "steel", CX.driveshafts()), ("axle", "steel", CX.axle()),
                       ("hub_bearings", "bearing", CX.hub_bearings()),
                       ("pivot_ball_lo", "pin", CX.pivot_ball(P.Z_LO, P.BALL_Y_LO)),
                       ("pivot_ball_up", "pin", CX.pivot_ball(P.Z_UP, P.BALL_Y_UP)),
                       ("tie_rod", "pin", S.tie_rod()), ("tie_rod_ends", "rodend", S.tie_rod(ends=True)),
                       ("post_hardware", "bearing", S.post_hardware()),
                       ("shock_body", "shock", body), ("shock_spring", "spring", spring), ("shock_rod", "steel", rod),
                       ("tyre", "tyre", tyre), ("rim", "rim", rim)):
        inst += [(nm + "_R", grp, solid(w), False), (nm + "_L", grp, MIR(w), False)]
    return inst


BALLS = ((P.BALL_Y_LO, P.Z_LO), (P.BALL_Y_UP, P.Z_UP))             # (y, z) of the two pivot balls
STEERED = ("knuckle_R", "retainer_caps_R", "axle_R", "hub_bearings_R", "tyre_R", "rim_R")      # turn about the right kingpin
WITH_ARM = {"lower_wishbone_R": P.Z_LO, "pivot_ball_lo_R": P.Z_LO, "shock_ball_screw_R": P.Z_LO,
            "upper_wishbone_R": P.Z_UP, "pivot_ball_up_R": P.Z_UP}
ARM_R = P.KP_X - P.HINGE_X


def front_posed(inst, steer, bump=0.0):
    """right side of the front section with the wheel steered (deg, + = left turn) and moved up (bump > 0) or
    down: the wishbones (with their pivot balls) swing about the hinge pins, the knuckle follows them (equal
    parallel wishbones: it only translates) and turns about the kingpin; shock and driveshaft follow.
    The tie rod is left out: this pose is not tied to the servo (see front_linked)."""
    kp, kd = CX.kingpin()
    rad = math.asin(bump / ARM_R)
    th = math.degrees(rad)
    dx = -ARM_R * (1 - math.cos(rad))
    k = kp + cq.Vector(dx, 0, bump)
    kloc = cq.Location(k) * cq.Location(cq.Vector(0, 0, 0), kd, steer) * cq.Location(-k) * T(dx, 0, bump)
    new = {}
    if bump:
        body_, spring_, rod_ = CX.shocks((P.HINGE_X + P.SHOCK_RUN * math.cos(rad), P.SHOCK_Y,
                                          P.Z_LO + P.SHOCK_RUN * math.sin(rad)))
        new = {"shock_body_R": solid(body_), "shock_spring_R": solid(spring_), "shock_rod_R": solid(rod_),
               "driveshaft_R": solid(CX.driveshafts((P.KP_X + dx, 0, P.AXLE_Z + bump)))}
    out = []
    for n, g, s, d in inst:
        if n.endswith("_L") or n in ("tie_rod_R", "tie_rod_ends_R"):
            continue
        if n in new:
            s = new[n]
        elif n in STEERED:
            s = s.moved(kloc)
        elif n in WITH_ARM and bump:
            s = s.moved(R("y", -th, about=(P.HINGE_X, 0, WITH_ARM[n])))
        out.append((n, g, s, d))
    return out


def front_linked(inst, theta, bump=0.0):
    """right side and the middle of the steering with the bell cranks turned by theta (deg, + = left turn) and
    the right wheel moved by bump: the bridge shifts, servo horn and link follow, the tie rod sets the angle of
    the knuckle. Returns (instances, wheel angle)."""
    steer = S.steer_angle(1, theta, bump)
    phi = S.servo_angle(theta)
    dx, dy = S.bridge_shift(theta)
    new = {"bell_crank_R": lambda s: s.moved(R("z", -theta, about=(S.PX, S.PY, 0))),
           "steering_bridge": lambda s: s.moved(T(dx, dy, 0)), "bridge_joints": lambda s: s.moved(T(dx, dy, 0)),
           "servo_horn": lambda s: solid(S.servo_horn(phi)), "servo_link": lambda s: solid(S.servo_link(phi, theta)),
           "servo_link_ends": lambda s: solid(S.servo_link(phi, theta, ends=True))}
    out = [(n, g, new[n](s) if n in new else s, d) for n, g, s, d in front_posed(inst, steer, bump)]
    out.append(("tie_rod_R", "pin", solid(S.tie_rod(1, theta, steer, bump)), False))
    out.append(("tie_rod_ends_R", "rodend", solid(S.tie_rod(1, theta, steer, bump, ends=True)), False))
    return out, steer


def front_both(inst, theta):
    """the whole front section with the bell cranks turned by theta: {name: shape}. Both bell cranks turn by the
    same angle; the left side is the mirror image of the right side with the bell crank turned the other way."""
    shapes = {n: s for n, _g, s, _d in inst}
    right, _ = front_linked(inst, theta)
    left, _ = front_linked(inst, -theta)
    for n, _g, s, _d in right:
        shapes[n] = s
    for n, _g, s, _d in left:
        if n.endswith("_R"):
            shapes[n[:-2] + "_L"] = s.mirror("YZ")
    return shapes


# ---------------------------------------------------------------- centre
def centre_parts():
    return {"centre_housing": (solid(M.housing()), "pa12", 1, "MJF PA12 or CNC 6061 (motor heat)"),
            "bearing_cap":    (solid(B.bearing_cap()), "pa12", 2, "MJF PA12" + SAME)}


def centre_instances(parts, teeth=P.PINION_NOM, can_d=P.MOTOR_D, can_l=P.MOTOR_L, plates=True):
    can, drive, bolts = M.motor(teeth, can_d, can_l)
    cap = parts["bearing_cap"][0]
    inst = [
        ("centre_housing", "pa12", parts["centre_housing"][0], True),
        ("bearing_cap_F", "cap", cap.moved(R("z", 90) * T(M.DC, 0, 0)), True),
        ("bearing_cap_B", "cap", cap.moved(R("z", -90) * T(M.DC, 0, 0)), True),
        ("spool", "steel", solid(M.spool()), False),
        ("spool_bearings", "bearing", solid(M.spool_bearings()), False),
        ("motor", "motor", solid(can), False),
        ("motor_pinion", "steel", solid(drive), False),
        ("motor_bolts", "hardware", solid(bolts), False),
        ("centre_screws", "hardware", solid(M.screws()), False),
    ]
    if plates:
        brace, plate = plate_sections("centre")
        inst += [("centre_top_brace", "carbon", brace, True), ("centre_plate", "carbon", plate, True),
                 ("dogbones", "steel", solid(M.dogbones()), False)]
    return inst


# ---------------------------------------------------------------- rear (in front bulkhead coordinates, not turned)
def rear_parts():
    return {
        "diff_housing":        (solid(B.housing()), "pa12", 1, "MJF PA12" + SAME),
        "bearing_cap":         (solid(B.bearing_cap()), "pa12", 2, "MJF PA12" + SAME),
        "rear_lower_wishbone": (solid(W.rear_lower_wishbone()), "pa12", 2, "MJF PA12"),
        "rear_upper_wishbone": (solid(W.rear_upper_wishbone()), "pa12", 2, "MJF PA12"),
        "hub_carrier_L":       (solid(H.hub_carrier()), "pa12", 1, "MJF PA12 (or metal print)"),
        "hub_carrier_R":       (solid(H.hub_carrier().mirror("YZ")), "pa12", 1, "MJF PA12 (or metal print), mirrored"),
        "pin_plate":           (solid(B.pin_plate()), "carbon", 8, "2 mm carbon plate, 2D cut" + SAME),
        "splitter":            (solid(SP.splitter()), "carbon", 1, "4 mm carbon plate, 2D cut" + SAME),
        "splitter_mount":      (solid(SP.mount()), "carbon", 1, "4 mm carbon plate, 2D cut" + SAME),
        "body_post_plate":     (solid(BP.plate()), "carbon", 1, "3 mm carbon plate, 2D cut" + SAME),
    }


def rear_instances(parts, plates=True):
    """sides are named as they end up in the car: x > 0 here is the LEFT side after turning"""
    cap, lo, up = (parts[n][0] for n in ("bearing_cap", "rear_lower_wishbone", "rear_upper_wishbone"))
    toe = lambda w: w.rotate((P.RJ_X, 0, 0), (P.RJ_X, 0, 1), -P.REAR_TOE)     # noqa: E731  as the bearings of the carrier
    body, spring, rod = CX.shocks(rear=True)
    tyre, rim = CX.wheel(rear=True)
    cpl = solid(H.pin_plate())
    inst = [
        ("diff_housing", "pa12", parts["diff_housing"][0], True),
        ("bearing_cap_L", "cap", cap, True),
        ("bearing_cap_R", "cap", cap.moved(R("z", 180)), True),
        ("lower_wishbone_L", "arm", lo.moved(T(P.HINGE_X, 0, P.Z_LO)), True),
        ("lower_wishbone_R", "arm", lo.moved(T(-P.HINGE_X, 0, P.Z_LO) * R("y", 180)), True),      # same part, turned over
        ("upper_wishbone_L", "arm", up.moved(T(P.HINGE_X, 0, P.Z_UP)), True),
        ("upper_wishbone_R", "arm", up.moved(T(-P.HINGE_X, 0, P.Z_UP) * R("y", 180)), True),
        ("hub_carrier_L", "knuckle", parts["hub_carrier_L"][0], True),
        ("hub_carrier_R", "knuckle", parts["hub_carrier_R"][0], True),                            # mirrored part
        ("pin_plates", "carbon", pin_plates(parts["pin_plate"][0]), True),
        ("carrier_pin_plates_L", "carbon", cq.Compound.makeCompound([cpl, cpl.mirror("XZ")]), True),   # the same pin plate
        ("carrier_pin_plates_R", "carbon", cq.Compound.makeCompound([cpl.mirror("YZ"), cpl.mirror("YZ").mirror("XZ")]), True),
        *splitter_instances(parts), *body_post_instances(parts, rear=True),
        ("diff", "steel", solid(CX.diff_unit()), False),
        ("bearings", "bearing", solid(CX.bearings()), False),
        ("screws", "hardware", solid(CX.screws()), False),
    ]
    if plates:
        brace, plate = plate_sections("rear")
        inst += [("top_brace", "carbon", brace, True), ("chassis_plate", "carbon", plate, True),
                 ("dogbone", "steel", solid(CX.dogbone_end()), False)]
    for nm, grp, w in (("pins", "pin", CX.pins()), ("outer_pins", "pin", CX.outer_pins()),
                       ("shock_ball_screw", "pin", CX.shock_ball_screw()),
                       ("driveshaft", "steel", CX.rear_dogbone()), ("axle", "steel", toe(CX.axle(rear=True))),
                       ("hub_bearings", "bearing", toe(CX.hub_bearings(rear=True))),
                       ("shock_body", "shock", body), ("shock_spring", "spring", spring), ("shock_rod", "steel", rod),
                       ("tyre", "tyre", toe(tyre)), ("rim", "rim", toe(rim))):         # axle and wheel: toed in
        inst += [(nm + "_L", grp, solid(w), False), (nm + "_R", grp, MIR(w), False)]
    return inst


# ---------------------------------------------------------------- whole car (car coordinates)
@functools.lru_cache(maxsize=None)
def car_modules():
    """(front, centre, rear) instances without their pieces of the two plates, each in its module coordinates"""
    return (front_instances(front_parts(), plates=False), centre_instances(centre_parts(), plates=False),
            rear_instances(rear_parts(), plates=False))


def centre_joints():
    """y of the joint centres of the centre dogbones: (rear cup of the spool, front cup of the spool, input cup of
    the front diff, input cup of the rear diff)"""
    yr, yf = P.SPOOL_JOINT
    return yr, yf, P.FRONT_Y + P.DIFF_IN_Y, P.REAR_Y - P.DIFF_IN_Y


@functools.lru_cache(maxsize=None)
def centre_dogbones():
    """centre dogbones (ARRMA ARAC4032): from the cups of the spool to the input cups of the two diffs"""
    yr, yf, df, dr = centre_joints()
    c, (_l, bd, bb) = (0, P.Z_AX), P.BONE_C
    return solid(union(cyl("y", c, bd / 2, yf, df), cyl("y", c, bd / 2, dr, yr),
                       *[CX.ball((0, y, P.Z_AX), (0, 1, 0), bb) for y in (yf, df, yr, dr)]))     # balls with cross pins


def car_instances(front_shapes=None):
    """every instance of the car in car coordinates; front_shapes = {name: shape} poses the front section"""
    parts = car_parts()
    front, centre, rear = car_modules()
    at_front, at_rear = T(0, P.FRONT_Y, 0), T(0, P.REAR_Y, 0) * TURN
    inst = [("top_brace", "carbon", parts["top_brace"][0], True), ("chassis_plate", "carbon", parts["chassis_plate"][0], True),
            ("centre_dogbones", "steel", centre_dogbones(), False), *battery_instances(parts)]
    inst += [("front_" + n, g, (front_shapes or {}).get(n, s).moved(at_front), d) for n, g, s, d in front]
    inst += list(centre)
    inst += [("rear_" + n, g, s.moved(at_rear), d) for n, g, s, d in rear]
    return inst


# ---------------------------------------------------------------- export + checks
def prepare(out, folders):
    for d in folders:
        os.makedirs(f"{out}/{d}", exist_ok=True)
        for f in os.listdir(f"{out}/{d}"):          # no leftovers from parts that no longer exist: the renders
            if f.endswith((".stl", ".step", ".dxf")):    # load every STL in the folder
                os.remove(f"{out}/{d}/{f}")


def export_parts(parts, out):
    """STEP and STL for every part (in the coordinates the part is built in, mm), with volume, mass, size,
    validity and the sharp edges left. Returns (ok, rows)."""
    ok, rows = True, []
    for name, (s, mat, qty, proc) in parts.items():
        good = s.isValid() and len(s.Solids()) == 1
        ok &= good
        vol, bb = s.Volume() / 1000, s.BoundingBox()
        # edges that are still sharp: long straight ones are a defect, round ones are bearing seats / hole bottoms
        k = [(e, kind, st) for e, kind, st in edge_kinds(s) if kind != "smooth"]
        long_straight = sum(1 for e, kind, st in k if st and e.Length() > 2.0)
        sharp = dict(straight_over_2mm=long_straight, straight_short=sum(1 for e, _k, st in k if st) - long_straight,
                     round=sum(1 for _e, _k, st in k if not st))
        rows.append(dict(part=name, qty=qty, process=proc, volume_cm3=round(vol, 1), mass_g=round(vol * P.RHO[mat]),
                         size_mm=[round(bb.xlen), round(bb.ylen), round(bb.zlen)], valid_single_solid=good, sharp_edges=sharp))
        cq.exporters.export(cq.Workplane("XY").newObject([s]), f"{out}/step/{name}.step")
        s.exportStl(f"{out}/stl_parts/{name}.stl", tolerance=0.01, angularTolerance=0.1)       # for printing / viewing
        print(f"  {name:20s} x{qty}  {vol:6.1f} cm3  {vol * P.RHO[mat]:5.0f} g  {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}  "
              f"{'ok' if good else 'INVALID'}  sharp edges left: {long_straight} straight > 2 mm, {sharp['straight_short']} short, "
              f"{sharp['round']} round")
    return ok, rows


def export_stl(shapes, inst, folder, move=None):
    """one STL per instance (render group in the file name); shapes = {name: shape} overrides the instances"""
    for name, group, s, _d in inst:
        s = shapes.get(name, s) if shapes else s
        (s.moved(move) if move else s).exportStl(f"{folder}/{group}__{name}.stl", tolerance=0.02, angularTolerance=0.1)


SECTIONS = ("top_brace", "chassis_plate", "centre_top_brace", "centre_plate")


def export_assembly(inst, path, name, move=None, sections=False):
    """STEP assembly of the designed parts. A module assembly leaves out its pieces of the two plates
    (sections=False): the plates are parts of the whole car."""
    assy = cq.Assembly(name=name)
    for n, group, s, designed in inst:
        if designed and (sections or n not in SECTIONS):
            assy.add(s.moved(move) if move else s, name=n,
                     color=cq.Color(0.06, 0.06, 0.07) if group == "carbon" else cq.Color(0.6, 0.6, 0.62))
    assy.export(path)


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
    if {na.replace("front_", ""), nb.replace("front_", "")} <= {"servo", "servo_horn", "servo_screws", "servo_link", "servo_link_ends"}:
        return True                                             # horn on the spline, screws in the ears, rod ends on the balls
    if "rodend" in (a[1], b[1]) and na.replace("_ends", "") == nb.replace("_ends", ""):
        return True                                             # rod ends on their balls and turnbuckle
    if "motor" in na and "motor" in nb:                         # shaft and screws in the motor
        return True
    return "axle" in na + nb and "rim" in na + nb               # the wheel sits on the axle


def overlaps(inst):
    """every pair of instances that share more than 0.5 mm3"""
    bad = []
    boxes = [i[2].BoundingBox() for i in inst]
    for (i, a), (j, b) in itertools.combinations(enumerate(inst), 2):
        if expected(a, b):
            continue
        p, q = boxes[i], boxes[j]
        if p.xmin > q.xmax or q.xmin > p.xmax or p.ymin > q.ymax or q.ymin > p.ymax or p.zmin > q.zmax or q.zmin > p.zmax:
            continue
        v = a[2].intersect(b[2]).Volume()
        if abs(v) > 0.5:
            bad.append((a[0], b[0], round(v, 1)))
    return bad
