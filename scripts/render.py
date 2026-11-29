"""Cycles renders of the modules and of the whole car (uses Blender as a Python module: pip install bpy).

usage: python3 scripts/render.py <stl_dir> <out.png> <view> [WxH] [samples]
views: hero, rear, top, front, wheels, knuckle, knucklein, detail, exploded, steering; steer, steertop, steerlink (use
       out/stl_steer);
       electronics (the car with its electronics, built by electronics.py; elecbrace and elecright are close-ups);
       car, carbare (the same without tyres and rims), carrear, carchassis, cartop, carside, battery (use the STLs of build_car.py; cartop is a portrait image, e.g.
       1070x1600; out_car/stl_steer holds the car at full lock);
       centre, centrerear, centretop, centrehousing, centreexploded (use the STLs of build_centre.py);
       rearhero, rearfront, reartop, rearback, rearwheels, rearcarrier, rearcarrierin, rearexploded
       (use the STLs of build_rear.py; out_rear/stl_bump and stl_droop hold the left wheel at the travel limits)
"""
import sys, math, os, glob
import bpy
from mathutils import Vector

SRC, OUT, VIEW = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = (int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else "1800x1100").split("x"))
SPP = int(sys.argv[5]) if len(sys.argv) > 5 else 64
S = 0.01

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene


def mat(name, base, rough=0.5, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if coat:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = 0.1
    return m


def _math(nt):
    """op(operation, a, b): a math node; a / b are sockets or numbers"""
    def op(o, a, b=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = o
        for k, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[k].default_value = v
            else:
                nt.links.new(v, n.inputs[k])
        return n.outputs[0]
    return op


def carbon(tow=2.8):
    """carbon plate: 2x2 twill of 3K tows (tow width in mm) under a glossy clear coat. The weave lies in the plane
    of each face (object coordinates in mm); warp and weft catch the light differently (colour, roughness and the
    direction of the anisotropic highlight)"""
    m = mat("carbon", (0.02, 0.02, 0.022), rough=0.35, coat=1.0)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Coat Roughness"].default_value = 0.05
    op = _math(nt)
    lerp = lambda f, a, b: op("ADD", a, op("MULTIPLY", f, op("SUBTRACT", b, a)))   # noqa: E731  f = 0 -> a, 1 -> b
    tc = nt.nodes.new("ShaderNodeTexCoord")
    pos, nrm = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], pos.inputs[0])
    nt.links.new(tc.outputs["Normal"], nrm.inputs[0])
    x, y, z = pos.outputs
    flat = op("GREATER_THAN", op("ABSOLUTE", nrm.outputs[2]), 0.5)          # face of the plate: weave in x-y
    side_x = op("GREATER_THAN", op("ABSOLUTE", nrm.outputs[0]), 0.5)        # edge square to x: weave in y-z
    u = lerp(flat, lerp(side_x, x, y), x)
    v = lerp(flat, z, y)
    iu, iv = op("FLOOR", op("DIVIDE", u, tow)), op("FLOOR", op("DIVIDE", v, tow))
    fu, fv = op("FRACT", op("DIVIDE", u, tow)), op("FRACT", op("DIVIDE", v, tow))
    k = op("FLOORED_MODULO", op("SUBTRACT", iv, iu), 4.0)                   # 2x2 twill: warp on top in 2 of 4 cells
    warp = op("LESS_THAN", k, 1.5)                                          # warp runs along v, weft along u
    across = lerp(warp, fv, fu)                                             # position across the tow on top
    along = lerp(warp, op("MULTIPLY", op("ADD", op("SUBTRACT", 3.0, k), fu), 0.5), op("MULTIPLY", op("ADD", k, fv), 0.5))
    bulge = op("MULTIPLY", op("POWER", op("SINE", op("MULTIPLY", across, math.pi)), 0.5),
               op("POWER", op("SINE", op("MULTIPLY", along, math.pi)), 0.3))
    shade = op("MULTIPLY", bulge, lerp(warp, 0.55, 1.0))
    nt.links.new(op("ADD", 0.005, op("MULTIPLY", shade, 0.038)), p.inputs["Base Color"])
    nt.links.new(op("SUBTRACT", 0.5, op("MULTIPLY", shade, 0.25)), p.inputs["Roughness"])
    tan = nt.nodes.new("ShaderNodeCombineXYZ")                              # fibre direction (on the faces)
    nt.links.new(op("SUBTRACT", 1.0, warp), tan.inputs[0])
    nt.links.new(warp, tan.inputs[1])
    nt.links.new(tan.outputs[0], p.inputs["Tangent"])
    nt.links.new(op("MULTIPLY", flat, 0.8), p.inputs["Anisotropic"])
    return m


def aluminium():
    """machined aluminium: bright metal, the roughness varies a little over the part"""
    m = mat("alu", (0.91, 0.92, 0.925), rough=0.3, metal=1.0)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    op = _math(nt)
    tc, nz = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.06
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(op("ADD", 0.2, op("MULTIPLY", nz.outputs["Fac"], 0.16)), p.inputs["Roughness"])
    return m


MATS = {
    "carbon": carbon(),
    "pa12": mat("pa12", (0.33, 0.34, 0.36), rough=0.7),
    "cap": mat("pa12cap", (0.50, 0.51, 0.53), rough=0.7),
    "steel": mat("steel", (0.55, 0.56, 0.58), rough=0.3, metal=1.0),
    "bearing": mat("bearing", (0.75, 0.76, 0.78), rough=0.2, metal=1.0),
    "pin": mat("pin", (0.80, 0.80, 0.82), rough=0.2, metal=1.0),
    "hardware": mat("hardware", (0.10, 0.10, 0.11), rough=0.35, metal=1.0),
    "rodend": mat("rodend", (0.012, 0.012, 0.013), rough=0.45),
    "alu": aluminium(),
    "shock": mat("shock", (0.10, 0.10, 0.11), rough=0.3, metal=1.0),
    "spring": mat("spring", (0.9, 0.28, 0.04), rough=0.4, metal=0.6),
    "arm": mat("pa12arm", (0.33, 0.34, 0.36), rough=0.7),
    "knuckle": mat("pa12kn", (0.50, 0.51, 0.53), rough=0.7),
    "motor": mat("motor", (0.15, 0.16, 0.18), rough=0.35, metal=1.0),
    "tyre": mat("tyre", (0.015, 0.015, 0.016), rough=0.85),
    "rim": mat("rim", (0.08, 0.08, 0.09), rough=0.4, metal=0.8),
}
DESIGNED = ("carbon", "pa12", "cap", "arm", "knuckle", "alu")
# Conrad: drawn in aluminium (the look of the renders only; part lists and masses stay as designed)
ALU_LOOK = ("diff_housing", "centre_housing", "wishbone", "servo_mount", "steering_bridge", "steering_post", "bell_crank",
            "hub_carrier", "knuckle")
NO_WHEELS = lambda g, n: g not in ("tyre", "rim")                      # noqa: E731
# view: (filter, camera, target, lens)
VIEWS = {
    "hero":     (NO_WHEELS, (345, 470, 335), (0, 30, 30), 50),
    "rear":     (NO_WHEELS, (-320, -400, 270), (0, 0, 40), 50),
    "top":      (NO_WHEELS, (0, 35, 600), (0, 35, 0), 0),
    "front":    (NO_WHEELS, (0, 600, 45), (0, 0, 45), 0),
    "wheels":   (None, (380, 650, 300), (0, 30, 30), 50),
    "knuckle":  (lambda g, n: g not in ("tyre", "rim") and not n.endswith("_L"), (330, -200, 150), (88, 0, 42), 50),
    "knucklein": (lambda g, n: n in ("knuckle_R", "retainer_caps_R", "pivot_ball_lo_R", "pivot_ball_up_R"),
                 (-45, -150, 105), (97, 0, 43), 50),          # the inboard side of the knuckle: bores for the studs
    "steer":    (lambda g, n: g not in ("tyre", "rim") and not n.endswith("_L"), (330, -260, 210), (80, 0, 42), 50),
    "steertop": (lambda g, n: not n.endswith("_L"), (70, 0, 600), (70, 0, 0), 0),
    "steering": (lambda g, n: g not in ("tyre", "rim") and n != "top_brace", (230, -360, 250), (30, -60, 20), 50),
    "steerlink": (lambda g, n: n != "top_brace", (0, -40, 600), (0, -40, 0), 0),
    # whole car (use the STLs of scripts/build_car.py)
    "car":        (None, (650, 740, 500), (0, 0, 30), 50),
    "carbare":    (NO_WHEELS, (650, 740, 500), (0, 0, 30), 50),        # the same picture without tyres and rims
    "carrear":    (None, (-650, -740, 500), (0, 0, 30), 50),
    "carchassis": (NO_WHEELS, (-545, 650, 465), (0, 0, 35), 50),
    "cartop":     (None, (0, 0, 800), (0, 0, 0), 0),
    "carside":    (None, (-800, 0, 40), (0, 0, 40), 0),
    "battery":    (None, (420, 282, 240), (112, 62, 4), 50),           # right battery tray
    # the car with its electronics (electronics.py): the detailed motor and servo replace the envelopes
    "electronics": (lambda g, n: n not in ("motor", "front_servo"), (360, 790, 880), (0, 22, 0), 50),
    "elecbrace":   (lambda g, n: n not in ("motor", "front_servo"), (-300, 180, 340), (0, -20, 55), 50),   # checks
    "elecright":   (lambda g, n: n not in ("motor", "front_servo"), (380, 20, 300), (80, -70, 15), 50),
    # centre section (use the STLs of scripts/build_centre.py)
    "centre":         (None, (-250, 330, 250), (-25, 30, 40), 50),
    "centrerear":     (None, (250, -300, 240), (-20, 10, 40), 50),
    "centretop":      (None, (-25, 50, 600), (-25, 50, 0), 0),
    "centrehousing":  (lambda g, n: n in ("centre_housing", "centre_plate", "bearing_cap_F", "bearing_cap_B", "spool",
                                          "spool_bearings"), (-230, -260, 260), (-20, 0, 42), 50),
    "centreexploded": (lambda g, n: n != "dogbones", (-500, 660, 560), (-25, 45, 125), 50),
    # rear section (use the STLs of scripts/build_rear.py): pinion toward +y, shocks on the rear face
    "rearhero":      (NO_WHEELS, (345, -470, 335), (0, -30, 30), 50),
    "rearfront":     (NO_WHEELS, (-320, 400, 270), (0, 0, 40), 50),
    "reartop":       (NO_WHEELS, (0, -35, 600), (0, -35, 0), 0),
    "rearback":      (NO_WHEELS, (0, -600, 45), (0, 0, 45), 0),
    "rearwheels":    (None, (380, -650, 300), (0, -30, 30), 50),
    "rearcarrier":   (lambda g, n: g not in ("tyre", "rim") and not n.endswith("_R"), (-330, -200, 150), (-88, 0, 42), 50),
    "rearcarrierin": (lambda g, n: g not in ("tyre", "rim") and not n.endswith("_R") and n not in ("diff_housing", "top_brace",
                      "diff", "bearings", "screws", "bearing_cap_L", "bearing_cap_R"), (40, -210, 170), (-88, 0, 42), 50),
    "rearexploded":  (lambda g, n: g in DESIGNED or n in ("diff", "bearings", "screws") or n.startswith(("pins", "outer_pins", "shock_ball")),
                      (520, -690, 520), (0, 0, 130), 50),
    "jointout": (lambda g, n: n in ("driveshaft_R", "axle_R"), (78, -40, 82), (117, 0, 40), 50),   # outer CVD joint
    "jointin":  (lambda g, n: n in ("diff", "driveshaft_R"), (62, -48, 78), (27, 0, 38), 50),       # CVD in the outdrive
    "rearjoints": (lambda g, n: n in ("driveshaft_L", "axle_L"), (-70, 50, 80), (-110, 0, 35), 50),  # dogbone in the axle
    "splitter":   (None, (300, 520, 150), (0, 75, 8), 50),                  # front splitter and its mount
    "rearsplitter": (None, (-300, -520, 150), (0, -75, 8), 50),
    "detail":   (lambda g, n: n in ("diff_housing", "chassis_plate", "bearing_cap_R", "bearing_cap_L", "diff", "bearings"),
                 (150, -85, 150), (20, 0, 52), 60),
    "exploded": (lambda g, n: g in DESIGNED or n in ("diff", "bearings", "screws", "servo", "servo_screws", "servo_horn", "servo_link", "servo_link_ends", "bridge_joints") or n.startswith(("pivot_ball", "pins", "shock_ball", "tie_rod", "post_hardware")),
                 (520, 690, 520), (0, 0, 130), 50),
}


def lift(group, name):
    """z offset in the exploded view"""
    return {"chassis_plate": 0, "diff_housing": 35, "lower_wishbone_R": 35, "lower_wishbone_L": 35,
            "upper_wishbone_R": 35, "upper_wishbone_L": 35, "pivot_ball_lo_R": 35, "pivot_ball_lo_L": 35,
            "pivot_ball_up_R": 35, "pivot_ball_up_L": 35,
            "knuckle_R": 35, "knuckle_L": 35, "retainer_caps_R": 35, "retainer_caps_L": 35, "diff": 95, "bearings": 95,
            "bearing_cap_R": 150, "bearing_cap_L": 150, "top_brace": 200, "screws": 235,
            "steering_post_R": 35, "steering_post_L": 35, "bell_crank_R": 70, "bell_crank_L": 70, "post_hardware_R": 70,
            "post_hardware_L": 70, "steering_bridge": 100, "bridge_joints": 125, "post_bridge": 130, "servo_mount_in": 35, "servo_mount_out": 35,
            "servo": 35, "servo_screws": 35, "servo_horn": 35, "servo_link": 100, "servo_link_ends": 100, "tie_rod_R": 70, "tie_rod_L": 70,
            "tie_rod_ends_R": 70, "tie_rod_ends_L": 70,
            "centre_plate": 0, "centre_housing": 35, "spool": 95, "spool_bearings": 95, "bearing_cap_F": 150,
            "bearing_cap_B": 150, "centre_top_brace": 200, "centre_screws": 235, "motor": 35, "motor_pinion": 35,
            "motor_bolts": 35,
            "hub_carrier_R": 35, "hub_carrier_L": 35, "outer_pins_R": 35, "outer_pins_L": 35,
            "pin_plates": 35, "carrier_pin_plates_L": 35, "carrier_pin_plates_R": 35,
            "pins_R": 35, "pins_L": 35, "shock_ball_screw_R": 35, "shock_ball_screw_L": 35,
            "splitter": 0, "splitter_mount": 18, "body_post_plate": 215, "body_posts": 245}.get(name, 0)


def shift(group, name):
    """x offset in the exploded view: wishbones and knuckles pulled off sideways"""
    d = {"lower_wishbone": 35, "upper_wishbone": 35, "pivot_ball_lo": 35, "pivot_ball_up": 35, "shock_ball_screw": 35, "knuckle": 75,
         "retainer_caps": 105, "hub_carrier": 75, "outer_pins": 75}.get(name[:-2], 0)
    return d if name.endswith("_R") else -d


flt, cam_pos, target, lens = VIEWS[VIEW]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from params import SF                                                   # noqa: E402  the spool turned end for end
if VIEW.startswith("centre"):                                           # the centre views look at the motor side
    cam_pos, target = (cam_pos[0], SF * cam_pos[1], cam_pos[2]), (target[0], SF * target[1], target[2])
for path in sorted(glob.glob(os.path.join(SRC, "*.stl"))):
    group, name = os.path.basename(path)[:-4].split("__")
    if flt and not flt(group, name):
        continue
    bpy.ops.wm.stl_import(filepath=path)
    ob = bpy.context.selected_objects[0]
    ob.name = name
    ob.scale = (S, S, S)
    if VIEW in ("exploded", "centreexploded", "rearexploded"):
        ob.location.z = lift(group, name) * S
        ob.location.x = shift(group, name) * S
        ob.location.y = {"motor": 70, "motor_pinion": -45, "motor_bolts": -75}.get(name, 0) * S * SF
    ob.data.materials.append(MATS["alu"] if any(k in name for k in ALU_LOOK) else MATS[group])
    bpy.context.view_layer.objects.active = ob
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
    except Exception:
        bpy.ops.object.shade_flat()

if VIEW in ("electronics", "elecbrace", "elecright"):
    import electronics
    electronics.add(S)

# with wheels the car stands on its tyres: 10 mm under the plate at the front, 15 mm at the rear (the car STLs of
# build_car.py are raked: their front and rear tyres both stand on z = -10)
ground_z = {"wheels": -10.0, "splitter": -10.0, "battery": -10.0, "electronics": -10.0, "elecbrace": -10.0, "elecright": -10.0, "rearwheels": -15.0, "rearsplitter": -15.0, "car": -10.0, "carbare": -10.0, "carrear": -10.0,
            "cartop": -10.0, "carside": -10.0}.get(VIEW, 0.0)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, ground_z * S - 0.0005))
bpy.context.object.data.materials.append(mat("ground", (0.80, 0.81, 0.82), rough=0.9))

w = bpy.data.worlds.new("w")
scn.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.9, 0.91, 0.93, 1)
bg.inputs["Strength"].default_value = 0.45

tgt = bpy.data.objects.new("tgt", None)
tgt.location = Vector(target) * S
scn.collection.objects.link(tgt)


def light(name, loc, power, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = power, size, color
    lo = bpy.data.objects.new(name, ld)
    lo.location = Vector(loc) * S
    scn.collection.objects.link(lo)
    c = lo.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"


sgn = 1 if cam_pos[0] >= 0 else -1
ysgn = 1 if cam_pos[1] >= 0 else -1
light("key", (sgn * 250, ysgn * 200, 450), 260, 3.0, (1.0, 0.97, 0.93))
light("fill", (-sgn * 380, 120, 200), 90, 4.0, (0.92, 0.95, 1.0))
light("rim", (-sgn * 60, -420, 280), 170, 3.0)

cd = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cd)
scn.collection.objects.link(cam)
cam.location = Vector(cam_pos) * S
cd.clip_start, cd.clip_end = 0.01, 200
if lens:
    cd.lens = lens
else:
    cd.type = "ORTHO"
    cd.ortho_scale = 8.0 if VIEW in ("cartop", "carside") else 4.0 if VIEW in ("top", "reartop") else 3.2 if VIEW == "steerlink" else (2.2 if VIEW == "steertop" else 3.0)
c = cam.constraints.new("TRACK_TO")
c.target = tgt
c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
if VIEW in ("top", "steertop", "centretop", "reartop", "steerlink", "cartop"):
    cam.constraints.remove(c)
    cam.rotation_euler = (0, 0, 0)                          # front of the car at the top of the image
scn.camera = cam

scn.render.engine = "CYCLES"
scn.cycles.device = "CPU"
scn.cycles.samples = SPP
scn.cycles.use_adaptive_sampling = True
scn.cycles.adaptive_threshold = 0.03
try:
    scn.cycles.use_denoising = True
    scn.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    scn.cycles.use_denoising = False
scn.cycles.max_bounces = 5
scn.render.threads_mode = "AUTO"
scn.render.resolution_x, scn.render.resolution_y = W, H
scn.view_settings.view_transform = "AgX"
try:
    scn.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scn.render.filepath = os.path.abspath(OUT)
bpy.ops.render.render(write_still=True)
print("RENDERED", OUT)
