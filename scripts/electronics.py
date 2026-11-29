"""The electronics of the car for the render view `electronics` (Blender only; nothing here is a CAD part).

Conrad's parts, built in detail from the manufacturers' data and photos:
  motor + ESC  Hobbywing combo HW38010607: EzRun 4278SD G2R 2250 kV (42 x 78 mm, 5 mm shaft) and EzRun MAX8 G2S
               (60 x 48 x 40.5 mm, fan 30 x 30 x 10, XT90 series harness for two packs, 6.5 mm bullets) - hobbywing.com
  servo        Savöx SB-2292SG (40.3 x 20.2 x 38.7 mm) with the SH-82 aluminium horn (the horn is the model of the build)
  batteries    2 x Absima GreenHorn V2 3S 5000 mAh hardcase (138 x 46 x 35 mm) in the battery trays, with their straps
  receiver     Konect RG209S (36 x 22.8 x 12.6 mm) - konect-rc.com
  gyro         SkyRC GC301 (21 x 21 x 11 mm) - skyrc.com
Sizes are the published ones; details, colours and lettering follow the product photos by eye. Places: the motor
behind the rear wall of the spool housing, its shaft forward (the spool turned end for end, SPOOL_FLIP); the
batteries in the trays at the front; the ESC on the right side of the chassis plate, behind the right battery;
receiver, gyro and the switch of the ESC on the top brace (Conrad) - the gyro in front of the spool housing near
the servo, receiver and switch behind it near the ESC. None of them has a mount in the design (double-sided
tape). The cables are drawn where they would run, not to their real lengths: the two packs in series (XT90 behind
each pack), the series cables and the motor wires cross the car on the chassis plate behind the spool housing.

Everything is built in car coordinates (mm, z = 0 = underside of the chassis plate) under one parent, which is
raked like the STLs of build_car.py and scaled to the scene.
"""
import math
import bpy, bmesh
from mathutils import Matrix, Vector, Euler
import params as P

ROOT = None
ZP = P.T_PLATE                                           # top face of the chassis plate

# ---- positions (car coordinates). Motor, servo and trays as build_car.py places them.
MOTOR_X, MOTOR_Z = -(P.SPUR_R + P.PINION_NOM * P.SPUR_MOD / 2), P.Z_AX
D = P.SF                                                 # the motor body points this way along y (-1: to the rear)
MOTOR_Y0 = D * (P.SPOOL_BRG + P.WALL_X)                  # face of the motor (shaft side) on the motor plate
MOTOR_L, MOTOR_R = P.MOTOR_L, P.MOTOR_D / 2
OUTLET = -50.0                                           # the motor is turned so that its wires leave here (deg from +x)
_SY = (P.FRONT_Y - 144.0, P.FRONT_Y - 105.3)             # the servo, from the front axle (steering.py)
SERVO = dict(x=(17.7, 58.0), y=_SY, z=(6.4, 26.6), ear_x=(10.9, 64.8), shaft_x=48.0)
BL, BW, BH, _r = P.BATT
_EX = BW / 2 - 0.5 + P.TRAY_STRAP[2] + P.TRAY_EAR
_OY = BL / 2 + P.BATT_CLEAR + P.TRAY_STOP[0]
TRAY_X = P.PLATE_MID_X - P.TRAY_OUT - _EX
TRAY_Y = P.FRONT_Y - P.PLATE_ARCH_F - P.TRAY_FRONT - _OY  # battery.place()
BATT_Z = ZP + P.TRAY_FLOOR
ESC = dict(sock=142.0, caps=82.0, y=(-100.0, -52.0))      # bullet sockets outboard, battery wires inboard
XT_Y = -33.0                                             # the XT90 pairs, across the car behind the packs
ZB = P.Z_TOP + P.T_BRACE                                 # top face of the top brace
GYRO = dict(x=(-10.5, 10.5), y=(36.0, 57.0))
RX = dict(x=(-18.0, 18.0), y=(-64.0, -41.2))
SWITCH = dict(x=(-8.0, 8.0), y=(-86.0, -74.0))


# ---------------------------------------------------------------- materials
def _mat(name, base, rough=0.5, metal=0.0, coat=0.0, emit=0.0):
    m = bpy.data.materials.new("el_" + name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if coat:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = 0.08
    if emit:
        p.inputs["Emission Color"].default_value = (*base, 1)
        p.inputs["Emission Strength"].default_value = emit
    return m


def _noise_bump(m, scale, strength, detail=4.0):
    """fine surface texture (moulded plastic, silicone, velcro)"""
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc, nz, bp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m


def _motor_can():
    """the can of the 4278SD G2R: black anodised, with machined cooling grooves in a helix that show the bare metal"""
    m = _mat("motor_can", (0.012, 0.012, 0.013), rough=0.32, metal=1.0)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]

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
    tc, sp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    x, y, z = sp.outputs
    ang = op("DIVIDE", op("ARCTAN2", y, x), 2 * math.pi)                    # -0.5 .. 0.5 round the can
    ph = op("FRACT", op("ADD", op("MULTIPLY", ang, 13.0), op("DIVIDE", z, 10.0)))      # 13 grooves, about 45 deg
    tri = op("ABSOLUTE", op("SUBTRACT", op("MULTIPLY", ph, 2.0), 1.0))      # 0 in the middle of a groove .. 1
    groove = op("LESS_THAN", tri, 0.46)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.012, 0.012, 0.013, 1)
    mix.inputs["B"].default_value = (0.86, 0.87, 0.88, 1)
    nt.links.new(groove, mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    nt.links.new(op("SUBTRACT", 0.34, op("MULTIPLY", groove, 0.12)), p.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.0
    bp.inputs["Distance"].default_value = 0.012
    nt.links.new(op("MINIMUM", op("MULTIPLY", tri, 2.2), 1.0), bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m


M = {}


def materials():
    M.update(
        plastic=_noise_bump(_mat("plastic", (0.012, 0.012, 0.013), rough=0.42), 900, 0.12),
        plastic_gloss=_mat("plastic_gloss", (0.008, 0.008, 0.009), rough=0.2, coat=0.3),
        anod=_mat("anodised", (0.014, 0.014, 0.016), rough=0.3, metal=1.0),
        alu=_mat("alu", (0.86, 0.87, 0.88), rough=0.25, metal=1.0),
        steel=_mat("steel", (0.6, 0.61, 0.63), rough=0.22, metal=1.0),
        gold=_mat("gold", (1.0, 0.72, 0.28), rough=0.2, metal=1.0),
        brass=_mat("brass", (0.85, 0.66, 0.3), rough=0.3, metal=1.0),
        xt90=_mat("xt90", (0.95, 0.62, 0.02), rough=0.38),
        red=_noise_bump(_mat("wire_red", (0.62, 0.012, 0.01), rough=0.48), 500, 0.05),
        black=_noise_bump(_mat("wire_black", (0.012, 0.012, 0.012), rough=0.5), 500, 0.05),
        white=_mat("wire_white", (0.82, 0.82, 0.8), rough=0.5),
        lead=_noise_bump(_mat("lead", (0.02, 0.02, 0.02), rough=0.6), 1500, 0.2),
        ink=_mat("ink_white", (0.92, 0.92, 0.9), rough=0.5),
        ink_red=_mat("ink_red", (0.85, 0.03, 0.03), rough=0.5),
        ink_dark=_mat("ink_dark", (0.01, 0.01, 0.01), rough=0.5),
        hw_blue=_mat("hw_blue", (0.0, 0.33, 0.85), rough=0.35, coat=0.4),
        green=_mat("absima_green", (0.10, 0.60, 0.03), rough=0.45),
        orange=_mat("konect_orange", (0.95, 0.3, 0.02), rough=0.4, coat=0.3),
        hardcase=_noise_bump(_mat("hardcase", (0.015, 0.015, 0.017), rough=0.33), 700, 0.1),
        label_black=_mat("label_black", (0.006, 0.006, 0.007), rough=0.45),
        velcro=_noise_bump(_mat("velcro", (0.01, 0.01, 0.011), rough=0.95), 2500, 0.9, 8.0),
        cap=_mat("capacitor", (0.02, 0.02, 0.03), rough=0.3, coat=0.5),
        led=_mat("led", (0.1, 1.0, 0.15), rough=0.3, emit=3.0),
        sticker=_mat("sticker", (0.75, 0.76, 0.78), rough=0.25, metal=0.6),
        motor_can=_motor_can(),
    )


# ---------------------------------------------------------------- builders
def _finish(ob, mat, bevel=0.0, seg=3, smooth=True):
    ob.data.materials.append(mat)
    ob.parent = ROOT
    if bevel:
        b = ob.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, seg, "ANGLE", math.radians(40)
    if smooth:
        bpy.context.view_layer.objects.active = ob
        for o in bpy.context.selected_objects:
            o.select_set(False)
        ob.select_set(True)
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
        except Exception:
            pass
    return ob


def _mesh_ob(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def box(name, x, y, z, mat, bevel=0.5, rot=None):
    """box between x = (x0, x1), y = (y0, y1), z = (z0, z1); rot = Euler angles (deg) about its centre"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x[1] - x[0], y[1] - y[0], z[1] - z[0]), verts=bm.verts)
    ob = _mesh_ob(name, bm)
    ob.location = ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2)
    if rot:
        ob.rotation_euler = Euler([math.radians(a) for a in rot])
    return _finish(ob, mat, bevel)


def cyl(name, c, r, a, b, axis, mat, bevel=0.3, n=64, r2=None):
    """cylinder along a main axis from a to b; c = the two other coordinates (x-y-z order)"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=abs(b - a))
    ob = _mesh_ob(name, bm)
    m = (a + b) / 2
    if axis == "z":
        ob.location = (c[0], c[1], m)
    elif axis == "y":
        ob.location, ob.rotation_euler = (c[0], m, c[1]), Euler((math.radians(-90), 0, 0))
    else:
        ob.location, ob.rotation_euler = (m, c[0], c[1]), Euler((0, math.radians(90), 0))
    return _finish(ob, mat, bevel)


def cable(name, pts, r, mat):
    """a round cable through the points (smooth curve)"""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps, cu.resolution_u = r, 6, True, 24
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    ob.parent = ROOT
    return ob


def text(body, size, loc, rot, mat, align="CENTER", bold=False):
    """lettering on a face: rot = Euler angles (deg); (0, 0, 0) lies on a top face and reads along +x"""
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = body, size, align, "CENTER"
    cu.extrude = 0.03
    if bold:
        cu.offset = size * 0.012
    ob = bpy.data.objects.new("txt_" + body[:12], cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = Euler([math.radians(a) for a in rot])
    ob.data.materials.append(mat)
    ob.parent = ROOT
    return ob


def cut(ob, cutter):
    b = ob.modifiers.new("cut", "BOOLEAN")
    b.operation, b.object = "DIFFERENCE", cutter
    ob.modifiers.move(len(ob.modifiers) - 1, 0)                                # before the bevel
    cutter.hide_render = True
    cutter.display_type = "WIRE"


def xt90(name, c, along, z):
    """a mated pair of XT90 connectors lying on the plate: c = (x, y) of its middle, along = 'x' or 'y'"""
    h, w = 11.0, 21.5
    for s in (-1, 1):
        a, b = sorted((s * 1.0, s * 23.0))
        rng = (c[0] + a, c[0] + b) if along == "x" else (c[1] + a, c[1] + b)
        across = (c[1] - w / 2, c[1] + w / 2) if along == "x" else (c[0] - w / 2, c[0] + w / 2)
        if along == "x":
            box(f"{name}_{s}", rng, across, (z, z + h), M["xt90"], 1.6)
        else:
            box(f"{name}_{s}", across, rng, (z, z + h), M["xt90"], 1.6)
    return h


# ---------------------------------------------------------------- the parts
def motor():
    x, z, y0 = MOTOR_X, MOTOR_Z, MOTOR_Y0
    y1 = y0 + D * MOTOR_L                                                   # the end bell
    cyl("motor_front", (x, z), MOTOR_R, y0, y0 + D * 7.0, "y", M["anod"], 1.0)
    can = cyl("motor_can", (x, z), MOTOR_R - 0.3, y0 + D * 7.0, y1 - D * 13.0, "y", M["motor_can"], 0.0, n=128)
    cyl("motor_ring", (x, z), MOTOR_R, y1 - D * 14.0, y1 - D * 12.0, "y", M["anod"], 0.5)
    cyl("motor_bell", (x, z), MOTOR_R, y1 - D * 12.0, y1, "y", M["anod"], 1.6)
    cyl("motor_bell_cap", (x, z), 13.0, y1, y1 + D * 1.2, "y", M["anod"], 0.5)
    for k in range(8):                                                      # screws and ribs of the end bell
        a = math.radians(22.5 + 45 * k)
        cyl(f"motor_bell_screw{k}", (x + 16.5 * math.cos(a), z + 16.5 * math.sin(a)), 1.5, y1 - D * 0.5, y1 + D * 0.5,
            "y", M["steel"], 0.2, n=16)
    cyl("motor_shaft", (x, z), 2.5, D * 7.8, y0, "y", M["steel"], 0.2)
    a = math.radians(OUTLET)                                                # wire outlet: down and toward the ESC
    ox, oz = x + (MOTOR_R + 0.5) * math.cos(a), z + (MOTOR_R + 0.5) * math.sin(a)
    box("motor_outlet", (ox - 5.0, ox + 5.0), sorted((y1 - D * 13.5, y1 - D * 0.8)), (oz - 10.0, oz + 10.0), M["anod"], 1.2,
        rot=(0, -OUTLET, 0))
    return can


def esc():
    xs, xc, (y0, y1) = ESC["sock"], ESC["caps"], ESC["y"]                   # socket end, capacitor end
    d = 1 if xc > xs else -1                                                # from the sockets toward the capacitors
    x0, x1 = sorted((xs, xc))
    ym = (y0 + y1) / 2
    z0 = ZP + 0.8                                                           # on a pad of double-sided tape
    box("esc_tape", (x0 + 4, x1 - 4), (y0 + 4, y1 - 4), (ZP, z0), M["lead"], 0.0)
    box("esc_case", (x0, x1), (y0, y1), (z0, z0 + 19.0), M["plastic"], 1.6)
    box("esc_label", (x0 + 9.0, x1 - 9.0), (y1 - 0.05, y1 + 0.15), (z0 + 3.5, z0 + 15.5), M["hw_blue"], 0.0)
    text("EZRUN MAX8 G2S", 4.4, ((x0 + x1) / 2, y1 + 0.2, z0 + 7.6), (90, 0, 180), M["ink"], bold=True)
    text("HOBBYWING", 2.3, ((x0 + x1) / 2, y1 + 0.2, z0 + 13.0), (90, 0, 180), M["ink"])
    # heat sink with fins along the ESC, the frameless fan on top
    hx0, hx1 = sorted((xs + d * 11.0, xc - d * 14.0))
    zb = z0 + 19.0
    box("esc_sink_base", (hx0, hx1), (y0 + 2.0, y1 - 2.0), (zb, zb + 3.0), M["anod"], 0.4)
    n = 15
    for k in range(n):
        yy = y0 + 2.6 + k * (y1 - y0 - 5.2 - 1.3) / (n - 1)
        box(f"esc_fin{k}", (hx0, hx1), (yy, yy + 1.3), (zb + 2.5, zb + 10.2), M["anod"], 0.25)
    fx, fz = (hx0 + hx1) / 2, zb + 10.2
    frame = box("esc_fan_frame", (fx - 15, fx + 15), (ym - 15, ym + 15), (fz, fz + 10.0), M["plastic_gloss"], 1.0)
    hole = cyl("esc_fan_hole", (fx, ym), 13.8, fz - 1, fz + 11, "z", M["plastic"], 0.0)
    cut(frame, hole)
    cyl("esc_fan_hub", (fx, ym), 6.2, fz + 1.0, fz + 9.3, "z", M["plastic_gloss"], 0.6)
    cyl("esc_fan_sticker", (fx, ym), 5.0, fz + 9.3, fz + 9.4, "z", M["sticker"], 0.0)
    for k in range(9):                                                      # blades
        a = 40.0 * k
        b = box(f"esc_fan_blade{k}", (-3.6, 3.6), (-0.35, 0.35), (-3.9, 3.9), M["plastic_gloss"], 0.15)
        b.rotation_euler = Euler((math.radians(52), 0, math.radians(a)))    # pitched about its radius, then placed
        b.location = (fx + 9.9 * math.cos(math.radians(a)), ym + 9.9 * math.sin(math.radians(a)), fz + 5.0)
    for k in range(4):                                                      # fan screws
        sx, sy = (1, 1, -1, -1)[k], (1, -1, 1, -1)[k]
        cyl(f"esc_fan_screw{k}", (fx + sx * 12.6, ym + sy * 12.6), 1.6, fz + 9.6, fz + 10.4, "z", M["steel"], 0.2, n=16)
    for k, yy in enumerate((ym - 13.0, ym, ym + 13.0)):                     # capacitors at the battery end
        cyl(f"esc_cap{k}", (xc - d * 7.0, yy), 5.6, zb, zb + 17.0, "z", M["cap"], 0.6)
        cyl(f"esc_cap_top{k}", (xc - d * 7.0, yy), 4.9, zb + 17.0, zb + 17.15, "z", M["alu"], 0.0)
    for k, yy in enumerate((ym - 14.0, ym, ym + 14.0)):                     # bullet sockets, open to the top
        cyl(f"esc_bullet{k}", (xs + d * 5.5, yy), 4.2, zb - 0.5, zb + 5.0, "z", M["gold"], 0.4)
    return z0


def servo():
    (x0, x1), (y0, y1), (z0, z1), (e0, e1) = SERVO["x"], SERVO["y"], SERVO["z"], SERVO["ear_x"]
    box("servo_bottom", (x0, x1), (y0, y0 + 9.0), (z0, z1), M["anod"], 0.8)
    box("servo_core", (x0 + 0.9, x1 - 0.9), (y0 + 9.0, y0 + 24.0), (z0 + 0.9, z1 - 0.9), M["anod"], 0.0)
    for k in range(6):                                                      # cooling fins of the middle case
        yy = y0 + 9.6 + k * 2.5
        box(f"servo_fin{k}", (x0, x1), (yy, yy + 1.3), (z0, z1), M["anod"], 0.3)
    box("servo_top", (x0, x1), (y0 + 24.0, y1), (z0, z1), M["anod"], 0.8)
    box("servo_ears", (e0, e1), (y1 - 13.7, y1 - 11.7), (z0, z1), M["anod"], 0.5)
    cyl("servo_boss", (SERVO["shaft_x"], (z0 + z1) / 2), 6.5, y1, y1 + 1.6, "y", M["anod"], 0.3)
    cyl("servo_spline", (SERVO["shaft_x"], (z0 + z1) / 2), 2.9, y1 + 1.6, y1 + 4.1, "y", M["brass"], 0.2, n=25)
    for k in range(4):                                                      # case screws on the top face of the case
        sx, sz = (1, 1, -1, -1)[k], (1, -1, 1, -1)[k]
        cyl(f"servo_screw{k}", ((x0 + x1) / 2 + sx * 17.6, (z0 + z1) / 2 + sz * 7.6), 1.3, y0 - 0.3, y0 + 0.2, "y",
            M["steel"], 0.15, n=16)
    xm = (x0 + x1) / 2
    text("SAVÖX", 5.2, (xm, y0 + 28.4, z1 + 0.05), (0, 0, 180), M["ink"], bold=True)
    text("SB-2292SG", 2.4, (xm, y0 + 34.0, z1 + 0.05), (0, 0, 180), M["ink"])
    text("BRUSHLESS  HIGH VOLTAGE", 1.5, (xm, y0 + 4.6, z1 + 0.05), (0, 0, 180), M["ink_red"])


def battery(side):
    s = 1 if side == "R" else -1
    cx, cy = s * TRAY_X, TRAY_Y
    z0, z1 = BATT_Z, BATT_Z + BH
    y0, y1 = cy - BL / 2, cy + BL / 2
    box(f"batt_{side}", (cx - BW / 2, cx + BW / 2), (y0, y1), (z0, z1), M["hardcase"], 2.0)
    box(f"batt_seam_{side}", (cx - BW / 2 - 0.15, cx + BW / 2 + 0.15), (y0 - 0.15, y1 + 0.15), (z0 + 16.8, z0 + 17.6),
        M["plastic_gloss"], 0.2)
    box(f"batt_label_{side}", (cx - 19.5, cx + 19.5), (y0 + 9.0, y1 - 9.0), (z1 - 0.02, z1 + 0.12), M["label_black"], 0.0)
    box(f"batt_label_bar_{side}", (cx - 19.5, cx - 15.5), (y0 + 9.0, y1 - 9.0), (z1 + 0.1, z1 + 0.16), M["green"], 0.0)
    box(f"batt_label_bar2_{side}", (cx + 16.5, cx + 19.5), (y0 + 9.0, y1 - 9.0), (z1 + 0.1, z1 + 0.16), M["green"], 0.0)
    text("GREENHORN", 8.0, (cx + 4.0, cy, z1 + 0.16), (0, 0, 90), M["green"], bold=True)
    text("ABSIMA", 4.2, (cx - 9.5, cy + 32.0, z1 + 0.16), (0, 0, 90), M["ink"], bold=True)
    text("LiPo 3S  11.1 V  5000 mAh  50C", 3.0, (cx - 9.5, cy - 16.0, z1 + 0.16), (0, 0, 90), M["ink"])
    for k, st in enumerate((cy - P.TRAY_STRAP[4] / 2, cy + P.TRAY_STRAP[4] / 2)):      # the two velcro straps
        a, b, xs, t = st - 10.0, st + 10.0, BW / 2 + 0.25, 1.5
        box(f"strap_top_{side}{k}", (cx - xs - t, cx + xs + t), (a, b), (z1 + 0.05, z1 + 0.05 + t), M["velcro"], 0.5)
        for q in (-1, 1):
            xa, xb = sorted((cx + q * xs, cx + q * (xs + t)))
            box(f"strap_side_{side}{k}{q}", (xa, xb), (a, b), (ZP + 0.5, z1 + 0.6), M["velcro"], 0.4)
        box(f"strap_end_{side}{k}", (cx - 14.0, cx + 16.0), (a + 0.4, b - 0.4), (z1 + t, z1 + 2 * t), M["velcro"], 0.5)
    # leads at the rear end (toward the ESC): the two main wires with their boots, and the balance lead
    zl, ye, e = z0 + 26.0, y0, -1
    for q, mat in ((-1, "red"), (1, "black")):
        cyl(f"batt_boot_{side}{q}", (cx + q * 9.0, zl), 3.6, ye - e * 0.5, ye + e * 5.0, "y", M["plastic"], 0.6)
    cable(f"batt_balance_{side}", [(cx, ye - e * 0.5, z0 + 31.0), (cx, ye + e * 9.0, z0 + 32.5),
                                   (cx + s * 4.0, ye + e * 13.0, z0 + 37.0), (cx + s * 6.0, ye + e * 3.0, z1 + 5.5),
                                   (cx + s * 6.0, ye - e * 12.0, z1 + 3.4)], 1.7, M["white"])
    box(f"batt_balance_plug_{side}", (cx + s * 6.0 - 6.2, cx + s * 6.0 + 6.2), sorted((ye - e * 22.0, ye - e * 12.0)),
        (z1 + 0.3, z1 + 6.0), M["white"], 0.6)
    return cx, ye, zl


def receiver():
    (x0, x1), (y0, y1) = RX["x"], RX["y"]                                   # on the top brace, sockets to the right
    z0 = ZB + 0.8
    box("rx_tape", (x0 + 2, x1 - 2), (y0 + 2, y1 - 2), (ZB, z0), M["lead"], 0.0)
    box("rx_case", (x0, x1), (y0, y1), (z0, z0 + 12.6), M["plastic"], 1.0)
    box("rx_ports", (x1 - 0.4, x1 + 0.1), (y0 + 2.0, y1 - 2.0), (z0 + 1.6, z0 + 10.6), M["plastic_gloss"], 0.0)
    zt = z0 + 12.65
    box("rx_stripe", (x1 - 11.0, x1 - 9.0), (y0 + 1.5, y1 - 1.5), (zt - 0.05, zt + 0.03), M["orange"], 0.0)
    xm = x1 - 23.5
    text("KONECT", 4.0, (xm, (y0 + y1) / 2 - 4.0, zt), (0, 0, 180), M["orange"], bold=True)
    text("RG209S", 3.0, (xm, (y0 + y1) / 2 + 1.6, zt), (0, 0, 180), M["ink"], bold=True)
    text("9CH  2.4GHz  RECEIVER", 1.4, (xm, (y0 + y1) / 2 + 6.4, zt), (0, 0, 180), M["ink"])
    cyl("rx_led", (x0 + 3.0, y1 - 3.0), 0.9, zt - 0.2, zt + 0.1, "z", M["led"], 0.0, n=16)
    return z0


def gyro():
    (x0, x1), (y0, y1) = GYRO["x"], GYRO["y"]                               # on the top brace, on the centre line
    z0 = ZB + 0.8
    box("gyro_tape", (x0 + 2, x1 - 2), (y0 + 2, y1 - 2), (ZB, z0), M["lead"], 0.0)
    box("gyro_case", (x0, x1), (y0, y1), (z0, z0 + 7.5), M["plastic_gloss"], 0.9)
    blk = box("gyro_socket", (x0 + 0.6, x0 + 11.5), (y0 + 0.6, y0 + 11.5), (z0 + 7.0, z0 + 10.2), M["plastic_gloss"], 0.5)
    zt = z0 + 7.55
    text("SKYRC", 2.1, (x1 - 5.0, y0 + 3.0, zt), (0, 0, 180), M["ink"], bold=True)
    text("GC301", 2.1, (x0 + 5.6, y1 - 2.4, zt), (0, 0, 180), M["ink_red"], bold=True)
    text("LIMIT/GAIN", 1.2, (x1 - 5.6, y1 - 2.2, zt), (0, 0, 180), M["ink"])
    box("gyro_led", (x1 - 4.4, x1 - 2.2), (y0 + 7.4, y0 + 9.6), (zt - 0.1, zt + 0.1), M["led"], 0.0)
    cyl("gyro_pot", (x1 - 6.6, y1 - 7.2), 1.5, zt - 0.2, zt + 0.25, "z", M["brass"], 0.1, n=24)
    return z0, blk


def switch():
    (x0, x1), (y0, y1) = SWITCH["x"], SWITCH["y"]                           # the on / off button of the ESC
    box("esc_switch_tape", (x0 + 1, x1 - 1), (y0 + 1, y1 - 1), (ZB, ZB + 0.8), M["lead"], 0.0)
    box("esc_switch", (x0, x1), (y0, y1), (ZB + 0.8, ZB + 8.8), M["plastic"], 1.0)
    cyl("esc_switch_button", ((x0 + x1) / 2, (y0 + y1) / 2), 2.8, ZB + 8.8, ZB + 9.7, "z", M["hw_blue"], 0.3, n=24)
    cyl("esc_switch_led", (x0 + 3.0, (y0 + y1) / 2), 0.8, ZB + 8.7, ZB + 8.95, "z", M["led"], 0.0, n=16)


def plug(name, c, z, mat=None, along="x"):
    """a servo plug (2.54 mm, three pins) standing in a socket: c = (x, y) of its middle"""
    w, t = (7.8, 2.6) if along == "x" else (2.6, 7.8)
    box(name, (c[0] - w / 2, c[0] + w / 2), (c[1] - t / 2, c[1] + t / 2), (z, z + 8.0), mat or M["plastic"], 0.3)


def cables(z_esc, batt, z_rx, z_gyro):
    r, rs = 2.75, 1.35                                                       # 10 AWG silicone wire, servo lead
    xs, xc, (ey0, ey1) = ESC["sock"], ESC["caps"], ESC["y"]
    d = 1 if xc > xs else -1
    eym, zc = (ey0 + ey1) / 2, ZP
    y1 = MOTOR_Y0 + D * MOTOR_L                                              # the end bell of the motor
    # motor -> ESC: the three phase wires leave the end bell downward, run behind the motor and the ESC on the
    # chassis plate (under the rear centre dogbone) and come down into the sockets from above
    a = math.radians(OUTLET)
    px, pz = MOTOR_X + (MOTOR_R + 5.0) * math.cos(a), MOTOR_Z + (MOTOR_R + 5.0) * math.sin(a)
    xb, zb = xs + d * 5.5, z_esc + 24.0                                      # the sockets, their top
    lanes = ((-106.0, zc + r), (-108.75, zc + r + 4.85), (-111.5, zc + r))   # two on the plate, one on top
    for k, ((ly, lz), yb) in enumerate(zip(lanes, (eym + 14.0, eym, eym - 14.0))):
        ys = y1 - D * (11.5 - 4.6 * k)
        cyl(f"bullet_plug{k}", (xb, yb), 3.7, zb - 1.0, zb + 11.0, "z", M["plastic"], 0.8)
        cable(f"phase{k}", [(px - 1.5, ys, pz + 2.0), (px + 5.0, ys + D * 1.0, pz - 5.5), (px + 14.0, ly, lz + 1.0),
                            (30.0, ly, lz), (100.0, ly, lz), (xb - 12.0, ly + 2.0, lz + 5.0),
                            (xb - 2.0 + 2.0 * k, (ly + yb) / 2 - 2.0, zb + 21.0 + 4.0 * k), (xb + 0.5, yb - 1.5, zb + 19.0),
                            (xb, yb, zb + 9.0)], r, M["black"])
    zs = zc + 2 * r + 4.85 + 1.6                                              # the sensor lead rides on the bundle
    cable("sensor", [(MOTOR_X + 8.0, y1 + D * 0.5, MOTOR_Z + 15.0), (MOTOR_X + 13.0, y1 + D * 6.0, MOTOR_Z + 8.0),
                     (MOTOR_X + 24.0, y1 + D * 3.0, zs + 6.0), (20.0, -108.75, zs + 0.5), (60.0, -108.75, zs),
                     (100.0, -108.75, zs), (xb - 8.0, ey0 - 6.0, z_esc + 15.0), (xb - 8.0, ey0 - 0.3, z_esc + 12.0)],
          1.5, M["lead"])
    box("sensor_plug", (MOTOR_X + 4.5, MOTOR_X + 11.5), sorted((y1 - D * 0.5, y1 + D * 3.5)), (MOTOR_Z + 12.5, MOTOR_Z + 17.5),
        M["plastic"], 0.5)
    # the series harness: an XT90 pair behind each pack, lying across the car (pack outboard, harness inboard)
    zw, zx = z_esc + 9.0, zc + 5.5
    xr, xl = 123.0, -123.0
    xt90("xt90_R", (xr, XT_Y), "x", zc)
    xt90("xt90_L", (xl, XT_Y), "x", zc)
    hi, ho = 23.0 - 1.0, 23.0 - 1.0                                          # the inboard / outboard end of a pair
    # ESC minus -> right pack
    cable("esc_minus", [(xc - d * 2.0, eym + 9.0, zw), (xc + d * 7.0, eym + 12.0, zw - 1.0), (xc + d * 6.0, ey1 + 6.0, zx + 4.0),
                        (xr - hi - 8.0, XT_Y - 4.2, zx + 1.0), (xr - hi, XT_Y - 4.2, zx)], r, M["black"])
    # jumper: right pack -> left pack; ESC plus -> left pack. Both cross the car on the chassis plate behind the
    # spool housing, under the motor
    yj, yp = -51.0, -56.6
    cable("jumper", [(xr - hi, XT_Y + 4.2, zx), (xr - hi - 8.0, XT_Y + 2.0, zx + 1.0), (xc + d * 4.0, yj + 1.5, zc + r + 0.4),
                     (60.0, yj, zc + r), (0.0, yj, zc + r), (-60.0, yj, zc + r), (xl + hi + 12.0, yj + 4.0, zc + r + 0.4),
                     (xl + hi + 6.0, XT_Y - 4.2, zx + 1.0), (xl + hi, XT_Y - 4.2, zx)], r, M["red"])
    cable("esc_plus", [(xc - d * 2.0, eym - 9.0, zw), (xc + d * 7.0, eym - 12.0, zw), (xc + d * 9.0, yp - 3.0, zc + r + 1.5),
                       (60.0, yp, zc + r), (0.0, yp, zc + r), (-60.0, yp, zc + r), (xl + hi + 16.0, yp + 3.0, zc + r + 0.4),
                       (xl + hi + 9.0, XT_Y + 6.0, zx + 2.0), (xl + hi, XT_Y + 4.2, zx)], r, M["red"])
    # battery leads: from the rear end of each pack back and outboard into its connector
    for side, (cx, ye, zl) in batt.items():
        s = 1 if side == "R" else -1
        xo = s * (abs(xr) + ho)
        for q, mat in ((-1, "red"), (1, "black")):
            cable(f"batt_lead_{side}{q}", [(cx + q * 9.0, ye - 4.0, zl), (cx + q * 9.0 + s * 5.0, ye - 10.0, zl - 4.0),
                                           (xo + s * 7.0, XT_Y + q * 4.2 + 5.0, zx + 5.0), (xo + s * 3.0, XT_Y + q * 4.2, zx + 0.5),
                                           (xo, XT_Y + q * 4.2, zx)], 2.6, M[mat])
    # on the top brace: gyro in front of the spool housing, receiver and switch behind it, with their leads
    (rx0, rx1), (ry0, ry1) = RX["x"], RX["y"]
    (gx0, gx1), (gy0, gy1) = GYRO["x"], GYRO["y"]
    zr, edge = z_rx + 6.0, P.BRACE_X
    for k, yy in enumerate((ry0 + 5.5, ry0 + 11.4)):
        box(f"rx_plug{k}", (rx1 - 0.5, rx1 + 6.0), (yy - 3.9, yy + 3.9), (zr - 1.3, zr + 1.3), M["plastic"], 0.3)
    cable("esc_lead", [(xc - d * 0.3, ey1 - 6.0, z_esc + 7.0), (xc + d * 4.0, ey1 - 3.0, z_esc + 14.0), (45.0, ry0 + 12.0, 55.0),
                       (edge + 2.0, ry0 + 11.4, ZB + 4.0), (rx1 + 9.0, ry0 + 11.4, zr), (rx1 + 5.0, ry0 + 11.4, zr)], rs, M["lead"])
    (wx0, wx1), (wy0, wy1) = SWITCH["x"], SWITCH["y"]
    cable("switch_lead", [(xc - d * 0.3, ey0 + 8.0, z_esc + 7.0), (xc + d * 4.0, ey0 + 6.0, z_esc + 14.0),
                          (46.0, (wy0 + wy1) / 2 + 2.0, 54.0), (edge + 2.0, (wy0 + wy1) / 2, ZB + 4.5),
                          (wx1 + 6.0, (wy0 + wy1) / 2, ZB + 4.5), (wx1 - 0.5, (wy0 + wy1) / 2, ZB + 4.5)], 1.1, M["lead"])
    sx, sy, sz = SERVO["x"][1] - 6.0, SERVO["y"][0], (SERVO["z"][0] + SERVO["z"][1]) / 2
    gpx, gpy, zg = gx0 + 6.0, gy0 + 3.4, z_gyro + 10.0
    plug("gyro_plug_servo", (gpx, gpy), zg - 2.0)
    plug("gyro_plug_rx", (gpx, gpy + 5.6), zg - 2.0)
    cable("servo_lead", [(sx, sy + 0.5, sz), (sx + 0.5, sy - 6.0, sz + 1.0), (sx - 4.0, sy - 9.0, sz + 16.0),
                         (edge + 6.0, gy1 + 6.0, ZB - 14.0), (edge + 0.5, gy1 + 2.0, ZB + 3.5), (gx1 + 6.0, gy0 + 2.0, ZB + 4.0),
                         (gpx + 6.0, gpy - 4.0, zg + 11.0), (gpx, gpy, zg + 5.5)], rs, M["lead"])
    cable("gyro_lead", [(gpx, gpy + 5.6, zg + 5.5), (gpx + 4.0, gpy + 2.0, zg + 11.0), (22.5, gy0 - 4.0, ZB + 2.5),
                        (22.5, 0.0, ZB + 2.5), (22.5, ry1 + 4.0, ZB + 2.5), (rx1 + 9.5, ry0 + 4.5, zr), (rx1 + 5.0, ry0 + 5.5, zr)],
          rs, M["lead"])
    cable("antenna", [(rx0 + 0.5, ry0 + 5.0, z_rx + 9.0), (rx0 - 5.0, ry0 + 5.0, z_rx + 9.5), (rx0 - 8.0, ry0 + 6.0, z_rx + 18.0),
                      (rx0 - 8.5, ry0 + 6.5, z_rx + 60.0), (rx0 - 8.5, ry0 + 6.5, z_rx + 96.0)], 0.6, M["white"])
    cyl("antenna_tip", (rx0 - 8.5, ry0 + 6.5), 0.9, z_rx + 70.0, z_rx + 97.0, "z", M["plastic"], 0.2, n=16)


def add(scale):
    """build all electronics into the scene (scene units = mm * scale), raked like the car STLs"""
    global ROOT
    ROOT = bpy.data.objects.new("electronics", None)
    bpy.context.scene.collection.objects.link(ROOT)
    pivot = Vector((0.0, P.FRONT_Y, -P.RIDE_H))
    ROOT.matrix_world = (Matrix.Scale(scale, 4) @ Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(-P.RAKE), 4, "X")
                         @ Matrix.Translation(-pivot))
    materials()
    motor()
    z_esc = esc()
    servo()
    batt = {side: battery(side) for side in "LR"}
    z_rx = receiver()
    z_gyro, _blk = gyro()
    switch()
    cables(z_esc, batt, z_rx, z_gyro)
