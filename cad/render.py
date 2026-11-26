"""Blender (Cycles) renders of the v0.2 front module.
blender -b -P cad/render.py -- <stl_dir> <out.png> <view> [WxH] [samples]
views: hero, nobrace, exploded, housing, rear, top"""
import sys, math, os
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT, VIEW = argv[0], argv[1], argv[2]
W, H = (int(v) for v in (argv[3] if len(argv) > 3 else "1600x1100").split("x"))
SPP = int(argv[4]) if len(argv) > 4 else 64
S = 0.01  # 1 blender unit = 1 cm

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene


def mat(name, base, rough=0.5, metal=0.0, coat=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if coat:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = 0.08
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
    return m


def carbon():
    m = mat("carbon", (0.02, 0.02, 0.022), rough=0.32, coat=1.0)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (55, 55, 55)
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(45))
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Color1"].default_value = (0.010, 0.010, 0.012, 1)
    ck.inputs["Color2"].default_value = (0.045, 0.045, 0.05, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], p.inputs["Base Color"])
    return m


MATS = {
    "plate": carbon(),
    "housing": mat("pa12", (0.50, 0.51, 0.53), rough=0.62),
    "ring_guard": mat("pa12b", (0.50, 0.51, 0.53), rough=0.62),
    "diff_caps": mat("anod", (0.95, 0.33, 0.05), rough=0.32, metal=1.0),
    "input_cap": mat("anod2", (0.95, 0.33, 0.05), rough=0.32, metal=1.0),
    "posts": mat("anod3", (0.95, 0.33, 0.05), rough=0.32, metal=1.0),
    "brace": carbon(),
    "g_steel": mat("steel", (0.62, 0.63, 0.65), rough=0.3, metal=1.0),
    "g_bearings": mat("brg", (0.45, 0.52, 0.62), rough=0.25, metal=1.0),
    "g_pins": mat("pin", (0.8, 0.8, 0.82), rough=0.15, metal=1.0),
    "g_arms": mat("arms", (0.035, 0.036, 0.04), rough=0.5),
    "g_hubs": mat("hubs", (0.035, 0.036, 0.04), rough=0.5),
    "g_cranks": mat("crank", (0.25, 0.26, 0.28), rough=0.35, metal=1.0),
}
CORE = ["plate", "housing", "diff_caps", "input_cap", "posts", "brace", "ring_guard", "g_steel", "g_bearings", "g_pins"]
VIEWS = {
    "hero":     (list(MATS), (-310, 300, 230), (0, -18, 22), 52, False),
    "nobrace":  ([p for p in MATS if p not in ("brace", "ring_guard")], (280, 280, 300), (0, -18, 20), 52, False),
    "housing":  (["housing", "plate"], (260, 260, 280), (0, -14, 20), 56, False),
    "rear":     (["housing", "plate", "posts"], (-260, -330, 240), (0, -20, 20), 56, False),
    "exploded": (CORE + ["g_cranks"], (360, 360, 330), (0, -18, 70), 42, True),
    "top":      (["housing", "plate", "posts", "diff_caps", "input_cap"], (0, -15, 600), (0, -15, 0), 0, False),
}
LIFT = {"plate": 0, "posts": 18, "housing": 36, "g_steel": 36, "g_bearings": 36, "g_pins": 36, "g_cranks": 18, "diff_caps": 72, "input_cap": 72, "brace": 112, "ring_guard": 136}
parts, cam_pos, target, lens, explode = VIEWS[VIEW]

for name in parts:
    path = os.path.join(SRC, name + ".stl")
    if not os.path.exists(path):
        path = os.path.join(SRC, {"plate": "chassis_plate", "brace": "top_brace"}.get(name, name) + ".stl")
    if not os.path.exists(path):
        continue
    bpy.ops.wm.stl_import(filepath=path)
    ob = bpy.context.selected_objects[0]
    ob.name = name
    ob.scale = (S, S, S)
    if explode:
        ob.location.z = LIFT.get(name, 0) * S
    ob.data.materials.append(MATS[name])
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.shade_smooth()
    if hasattr(ob.data, "use_auto_smooth"):
        ob.data.use_auto_smooth = True
        ob.data.auto_smooth_angle = math.radians(40)

# ground
bpy.ops.mesh.primitive_plane_add(size=400 * 0.1, location=(0, 0, -0.0005))
g = bpy.context.object
gm = mat("ground", (0.86, 0.865, 0.87), rough=0.9)
g.data.materials.append(gm)

# world
w = bpy.data.worlds.new("w")
scn.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.9, 0.91, 0.93, 1)
bg.inputs["Strength"].default_value = 0.35


def light(name, loc, power, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = power, size, color
    lo = bpy.data.objects.new(name, ld)
    lo.location = Vector(loc) * S
    scn.collection.objects.link(lo)
    c = lo.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"


tgt = bpy.data.objects.new("tgt", None)
tgt.location = Vector(target) * S
scn.collection.objects.link(tgt)
light("key", (-350, 250, 520), 320, 3.5, (1.0, 0.97, 0.93))
light("fill", (420, 120, 220), 90, 4.0, (0.92, 0.95, 1.0))
light("rim", (60, -480, 300), 200, 3.0)

cd = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cd)
scn.collection.objects.link(cam)
cam.location = Vector(cam_pos) * S
cd.clip_start, cd.clip_end = 0.01, 100
if lens:
    cd.lens = lens
else:
    cd.type = "ORTHO"
    cd.ortho_scale = 2.65 if VIEW == "top" else 2.6
c = cam.constraints.new("TRACK_TO")
c.target = tgt
c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
if VIEW == "side":
    c.up_axis = "UP_Y"
scn.camera = cam

scn.render.engine = "CYCLES"
scn.cycles.device = "CPU"
scn.cycles.samples = SPP
scn.cycles.use_denoising = False
scn.cycles.use_adaptive_sampling = True
scn.cycles.adaptive_threshold = 0.02
scn.cycles.sample_clamp_indirect = 3.0
scn.cycles.blur_glossy = 1.0
scn.cycles.max_bounces = 6
scn.render.resolution_x, scn.render.resolution_y = W, H
scn.render.film_transparent = False
scn.view_settings.view_transform = "AgX"
try:
    scn.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scn.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("RENDERED", OUT)
