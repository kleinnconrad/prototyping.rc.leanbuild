"""Cycles renders of the front bulkhead (uses Blender as a Python module: pip install bpy).

usage: python3 cad/render.py <stl_dir> <out.png> <view> [WxH] [samples]
views: hero, rear, top, front, bulkhead, exploded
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


def carbon():
    m = mat("carbon", (0.02, 0.02, 0.022), rough=0.35, coat=0.8)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc, mp, ck = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexChecker")
    mp.inputs["Scale"].default_value = (55, 55, 55)
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(45))
    ck.inputs["Color1"].default_value = (0.012, 0.012, 0.014, 1)
    ck.inputs["Color2"].default_value = (0.05, 0.05, 0.055, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], p.inputs["Base Color"])
    return m


MATS = {
    "carbon": carbon(),
    "pa12": mat("pa12", (0.33, 0.34, 0.36), rough=0.7),
    "cap": mat("pa12cap", (0.50, 0.51, 0.53), rough=0.7),
    "steel": mat("steel", (0.55, 0.56, 0.58), rough=0.3, metal=1.0),
    "bearing": mat("bearing", (0.75, 0.76, 0.78), rough=0.2, metal=1.0),
    "pin": mat("pin", (0.80, 0.80, 0.82), rough=0.2, metal=1.0),
    "hardware": mat("hardware", (0.10, 0.10, 0.11), rough=0.35, metal=1.0),
    "shock": mat("shock", (0.10, 0.10, 0.11), rough=0.3, metal=1.0),
    "spring": mat("spring", (0.9, 0.28, 0.04), rough=0.4, metal=0.6),
    "placeholder": mat("placeholder", (0.72, 0.60, 0.42), rough=0.8),
}
DESIGNED = ("carbon", "pa12", "cap")
INNER = ("steel", "bearing", "hardware")
# view: (filter, camera, target, lens)
VIEWS = {
    "hero":     (None, (250, 330, 250), (0, -5, 40), 50),
    "rear":     (None, (-270, -330, 230), (0, -5, 40), 50),
    "top":      (None, (0, -5, 600), (0, -5, 0), 0),
    "front":    (None, (0, 600, 45), (0, 0, 45), 0),
    "bulkhead": (lambda g, n: g in DESIGNED or n in ("diff", "bearings", "bolts"), (230, 310, 260), (0, -5, 40), 50),
    "exploded": (lambda g, n: g in DESIGNED or n in ("diff", "bearings", "bolts", "pins"), (430, 570, 470), (0, -5, 135), 50),
}


def lift(group, name):
    """z offset in the exploded view"""
    return {"chassis_plate": 0, "diff_housing": 35, "pins": 35, "diff": 95, "bearings": 95,
            "bearing_cap_R": 150, "bearing_cap_L": 150, "top_brace": 200, "bolts": 235}.get(name, 0)


flt, cam_pos, target, lens = VIEWS[VIEW]
for path in sorted(glob.glob(os.path.join(SRC, "*.stl"))):
    group, name = os.path.basename(path)[:-4].split("__")
    if flt and not flt(group, name):
        continue
    bpy.ops.wm.stl_import(filepath=path)
    ob = bpy.context.selected_objects[0]
    ob.name = name
    ob.scale = (S, S, S)
    if VIEW == "exploded":
        ob.location.z = lift(group, name) * S
    ob.data.materials.append(MATS[group])
    bpy.context.view_layer.objects.active = ob
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
    except Exception:
        bpy.ops.object.shade_flat()

ground_z = 0.0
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
light("key", (sgn * 250, 200, 450), 260, 3.0, (1.0, 0.97, 0.93))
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
    cd.ortho_scale = 2.9 if VIEW == "top" else 2.6
c = cam.constraints.new("TRACK_TO")
c.target = tgt
c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
if VIEW == "top":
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
