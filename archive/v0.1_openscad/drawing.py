"""Dimensioned 2D sketch (plan + side elevation) of the front module.
Reads the numeric parameters straight from front_module.scad so the drawing
stays in sync with the CAD model."""
import re, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, Wedge

src = open(sys.argv[1] if len(sys.argv) > 1 else "front_module.scad").read()
P = {k: float(v) for k, v in re.findall(r"^\s*(\w+)\s*=\s*(-?[\d.]+)\s*;", src, re.M)}
arr = lambda n: [float(x) for x in re.search(rf"^\s*{n}\s*=\s*\[([^\]]*)\]", src, re.M).group(1).split(",")]
in_brg_y, splitter_x = arr("in_brg_y"), arr("splitter_x")

g = lambda k: P[k]
wall_x_in = g("diff_inner_span") / 2
wall_x_out = wall_x_in + g("wall_t")
pil_f0, pil_f1 = g("arm_gap") / 2, g("arm_gap") / 2 + g("pillar_len")
pil_r0, pil_r1 = -pil_f1, -pil_f0
deck_z, pin_d = g("deck_z"), g("pin_d")
upper_pin_z = deck_z - pin_d / 2
ax_z = g("diff_axis_z")

BODY, WALL, CUT, GHOST, DIM = "#c9ced4", "#8c949d", "white", "#1f8a83", "#b4451f"


def rect(ax, x0, x1, y0, y1, fc, ec="#33363a", lw=0.8, z=1, ls="-", alpha=1):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=lw, zorder=z, ls=ls, alpha=alpha))


def dim(ax, p0, p1, off, text, horiz=True, fs=8):
    (x0, y0), (x1, y1) = p0, p1
    if horiz:
        y = off
        for x, yy in ((x0, y0), (x1, y1)):
            ax.plot([x, x], [yy, y], color=DIM, lw=0.5, zorder=9)
        ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.7), zorder=9)
        ax.text((x0 + x1) / 2, y + 1.2, text, ha="center", va="bottom", fontsize=fs, color=DIM, zorder=9)
    else:
        x = off
        for xx, y in ((x0, y0), (x1, y1)):
            ax.plot([xx, x], [y, y], color=DIM, lw=0.5, zorder=9)
        ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.7), zorder=9)
        ax.text(x + 1.2, (y0 + y1) / 2, text, ha="left", va="center", fontsize=fs, color=DIM, zorder=9, rotation=0)


def label(ax, xy, xytext, text, ha="left"):
    ax.annotate(text, xy, xytext, fontsize=8, ha=ha, va="center", color="#222",
                arrowprops=dict(arrowstyle="-", color="#666", lw=0.6), zorder=10)


fig = plt.figure(figsize=(16, 9.4), dpi=150)
axP = fig.add_axes([0.02, 0.02, 0.47, 0.90])
axS = fig.add_axes([0.52, 0.50, 0.46, 0.44])
axN = fig.add_axes([0.52, 0.02, 0.46, 0.42]); axN.axis("off")
fig.suptitle("1:7 speedrun – front module (one piece) – concept sketch v0.1   ·   all donor dimensions are placeholders (measure the Limitless V2 parts)",
             fontsize=11, x=0.02, ha="left", y=0.985)

# =================== PLAN VIEW (front at top) ===================
ax = axP
hw = g("half_w")
rect(ax, -hw, hw, g("y_rear") - g("lap_len"), g("y_rear"), "#e3e6e9", ls="--")          # lap tongue
rect(ax, -hw, hw, g("y_rear"), g("y_front"), BODY)                                         # floor
rect(ax, -g("nose_half_w"), g("nose_half_w"), g("nose_y0"), g("nose_y1"), BODY)           # nose
ax.plot([-g("nose_half_w"), g("nose_half_w")], [g("nose_y1") - 6] * 2, color="#555", lw=0.6, ls=":")  # chamfer edge
for s in (1, -1):
    xs = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
    a, b = xs(wall_x_in, wall_x_out); rect(ax, a, b, pil_r0, pil_f1, WALL, z=2)              # bearing wall
    a, b = xs(g("pillar_x_in"), g("pillar_x_out"))
    rect(ax, a, b, pil_f0, pil_f1, WALL, z=2); rect(ax, a, b, pil_r0, pil_r1, WALL, z=2)     # pillars
    # diff bearing U-slot (seen from top) + shoulder
    a, b = xs(wall_x_in, wall_x_in + g("diff_brg_w")); rect(ax, a, b, -g("diff_brg_od") / 2, g("diff_brg_od") / 2, CUT, z=3)
    a, b = xs(wall_x_in + g("diff_brg_w"), wall_x_out); rect(ax, a, b, -g("diff_shoulder_d") / 2, g("diff_shoulder_d") / 2, CUT, z=3)
    # upper pin U-slot (open top) and lower pin (hidden)
    a, b = xs(g("upper_pin_x") - pin_d / 2, g("upper_pin_x") + pin_d / 2)
    rect(ax, a, b, pil_f0, pil_f1, CUT, z=3); rect(ax, a, b, pil_r0, pil_r1, CUT, z=3)
    ax.plot([s * g("lower_pin_x")] * 2, [pil_r0 + 3, pil_f1], color="#333", lw=0.7, ls="--", zorder=4)
    # steering boss
    ax.add_patch(Circle((s * g("steer_x"), g("steer_y")), g("steer_boss_d") / 2, fc=WALL, ec="#333", lw=0.8, zorder=2))
    ax.add_patch(Circle((s * g("steer_x"), g("steer_y")), g("steer_tap_d") / 2, fc=CUT, ec="#333", lw=0.6, zorder=3))
    # lap joint holes
    for x, d in ((30, 4), (50, 3.2)):
        ax.add_patch(Circle((s * x, g("y_rear") - g("lap_len") / 2), d / 2, fc=CUT, ec="#333", lw=0.6, zorder=3))
# input tower + slots
tw = g("tower_half_w")
rect(ax, -tw, tw, g("tower_y1"), g("tower_y0"), WALL, z=2)
rect(ax, -g("in_clear_d") / 2, g("in_clear_d") / 2, g("tower_y1"), g("tower_y0"), CUT, z=3)
for yc in in_brg_y:
    rect(ax, -g("in_brg_od") / 2, g("in_brg_od") / 2, yc - g("in_brg_w") / 2, yc + g("in_brg_w") / 2, CUT, z=3)
# splitter holes
for x in splitter_x:
    ax.add_patch(Circle((x, g("splitter_y")), 3, fc=CUT, ec="#333", lw=0.6, zorder=3))
    ax.add_patch(Circle((x, g("splitter_y")), 1.6, fc="#ddd", ec="#333", lw=0.4, zorder=3))
# deck screw holes
holes = [(sx * xx, yy) for sx in (-1, 1) for yy in ((pil_f0 + pil_f1) / 2, (pil_r0 + pil_r1) / 2) for xx in (43, 56)]
holes += [(sx * (wall_x_in + g("wall_t") / 2), sy * 15.5) for sx in (-1, 1) for sy in (-1, 1)]
holes += [(sx * 11, yy) for sx in (-1, 1) for yy in (g("tower_y0") - 4, g("tower_y1") + 4)]
for x, y in holes:
    ax.add_patch(Circle((x, y), 1.25, fc=CUT, ec="#333", lw=0.5, zorder=4))
# ghost: diff case + ring gear + CVD axis
rect(ax, -wall_x_in, wall_x_in, -g("diff_case_d") / 2, g("diff_case_d") / 2, "none", ec=GHOST, ls="--", z=5, lw=1)
rect(ax, g("ring_x") - g("ring_w") / 2, g("ring_x") + g("ring_w") / 2, -g("ring_od") / 2, g("ring_od") / 2, "none", ec=GHOST, ls="--", z=5, lw=1)
ax.plot([-hw - 12, hw + 3], [0, 0], color=GHOST, lw=0.6, ls="-.", zorder=5)
ax.plot([0, 0], [g("y_rear") - g("lap_len") - 6, g("nose_y1") + 6], color="#777", lw=0.5, ls="-.", zorder=5)
ax.text(-hw + 1.5, 1.0, "CVD axis", fontsize=6.5, color=GHOST, va="bottom")
ax.text(-hw, g("y_rear") - g("lap_len") - 24, "teal dashed = donor parts (diff case, ring gear), not part of the module", fontsize=7, color=GHOST)

# dimensions (plan)
ylo = g("y_rear") - g("lap_len")
dim(ax, (-hw, ylo), (hw, ylo), ylo - 10, f"{2*hw:.0f}")
dim(ax, (-wall_x_in, -20), (wall_x_in, -20), -26, f"{2*wall_x_in:.0f} diff span", fs=7)
dim(ax, (0, pil_f1), (g("lower_pin_x"), pil_f1), pil_f1 + 9, f"{g('lower_pin_x'):.0f} lower pin", fs=7)
dim(ax, (0, pil_f1), (g("upper_pin_x"), pil_f1), pil_f1 + 17, f"{g('upper_pin_x'):.0f} upper pin", fs=7)
dim(ax, (-g("steer_x"), g("steer_y")), (g("steer_x"), g("steer_y")), g("y_rear") - 7.5, f"{2*g('steer_x'):.0f} steering posts", fs=7)
dim(ax, (-g("nose_half_w"), g("nose_y1")), (g("nose_half_w"), g("nose_y1")), g("nose_y1") + 6, f"{2*g('nose_half_w'):.0f} splitter nose", fs=7)
dim(ax, (hw, pil_r1), (hw, pil_f0), hw + 5, f"{g('arm_gap'):.0f} arm gap", horiz=False, fs=7)
dim(ax, (-hw, ylo), (-hw, g("nose_y1")), -hw - 22, f"{g('nose_y1')-ylo:.0f}", horiz=False)
dim(ax, (-hw, 0), (-hw, g("nose_y1")), -hw - 9, f"{g('nose_y1'):.0f}", horiz=False, fs=7)
dim(ax, (-hw, ylo), (-hw, 0), -hw - 9, f"{-ylo:.0f}", horiz=False, fs=7)

label(ax, (wall_x_in + 3, 9), (-12, 40), "diff bearing cradle\n(U-slot, top-loaded)", ha="right")
label(ax, (g("upper_pin_x"), pil_f1 - 4), (hw + 4, 52), "upper pin U-slot\n(clamped by deck)")
label(ax, (g("lower_pin_x"), pil_r0 + 5), (hw + 4, -44), "lower pin bore\n(blind at rear)")
label(ax, (g("steer_x") + 5, g("steer_y")), (hw + 4, -62), "steering post boss (M5)")
label(ax, (-tw, -63), (-hw + 2, -63), "input shaft tower\n(2 bearings, top-loaded)", ha="left")
label(ax, (hw - 6, g("y_rear") - g("lap_len") / 2), (hw + 4, -80), "lap joint to centre module\n(2 dowels Ø4 + 2× M3)")
ax.text(0, g("nose_y1") + 16, "FRONT  ↑", ha="center", fontsize=9, weight="bold")
ax.set_title("Plan view (from top, deck removed)", fontsize=10, loc="left")
ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(-hw - 30, hw + 52); ax.set_ylim(ylo - 28, g("nose_y1") + 22)

# =================== SIDE ELEVATION (from +X, front to the right) ===================
ax = axS
rect(ax, g("y_rear") - g("lap_len"), g("y_rear"), 0, g("floor_t") / 2, "#e3e6e9", ls="--")
rect(ax, g("y_rear"), g("y_front"), 0, g("floor_t"), BODY)
nose = [(g("nose_y0"), 0), (g("nose_y1") - 6, 0), (g("nose_y1"), 7), (g("nose_y1"), g("nose_h")), (g("nose_y0"), g("nose_h"))]
ax.add_patch(Polygon(nose, closed=True, fc=BODY, ec="#33363a", lw=0.8, zorder=1))
rect(ax, g("tower_y1"), g("tower_y0"), 0, deck_z, BODY, z=1)                                    # tower (behind)
ax.add_patch(Rectangle((g("steer_y") - g("steer_boss_d") / 2, 0), g("steer_boss_d"), g("floor_t") + g("steer_boss_h"), fc=WALL, ec="#333", lw=0.8, zorder=1.5))
rect(ax, pil_r0, pil_f1, 0, deck_z, WALL, z=2)                                                  # wall face (x = 38)
# shoulder U-slot through the wall (outer part)
r = g("diff_shoulder_d") / 2
ax.add_patch(Wedge((0, ax_z), r, 180, 360, fc=CUT, ec="#333", lw=0.8, zorder=3))
rect(ax, -r, r, ax_z, deck_z, CUT, ec="none", z=3)
ax.plot([-r, -r], [ax_z, deck_z], color="#333", lw=0.8, zorder=3); ax.plot([r, r], [ax_z, deck_z], color="#333", lw=0.8, zorder=3)
ax.add_patch(Circle((0, ax_z), g("diff_brg_od") / 2, fc="none", ec=GHOST, ls="--", lw=1, zorder=4))
for y0, y1 in ((pil_f0, pil_f1), (pil_r0, pil_r1)):
    rect(ax, y0, y1, 0, deck_z, WALL, z=5)                                                       # pillars (front-most)
    ax.add_patch(Circle(((y0 + y1) / 2, g("lower_pin_z")), pin_d / 2, fc="none", ec="#333", lw=0.7, ls="--", zorder=6))
ax.plot([pil_r0 + 3, pil_f1], [g("lower_pin_z")] * 2, color="#333", lw=0.6, ls="--", zorder=6)
ax.add_patch(Rectangle((pil_r0 - 1, upper_pin_z - pin_d / 2), pil_f1 - pil_r0 + 2, pin_d, fc="#ddd", ec="#333", lw=0.6, zorder=6))
# input shaft axis + ghost bearings
ax.plot([g("tower_y1") - 15, g("tower_y0") + 6], [ax_z, ax_z], color=GHOST, lw=0.8, ls="-.", zorder=4)
for yc in in_brg_y:
    rect(ax, yc - g("in_brg_w") / 2, yc + g("in_brg_w") / 2, ax_z - g("in_brg_od") / 2, ax_z + g("in_brg_od") / 2, "none", ec=GHOST, ls="--", z=4)
# deck + gear cover (ghost)
rect(ax, g("y_rear"), g("y_front"), deck_z, deck_z + g("deck_t"), "#3b3b3b", z=6, alpha=0.85)
ring_top = ax_z + g("ring_od") / 2
rect(ax, -g("ring_od") / 2 - 6, g("ring_od") / 2 + 6, deck_z + g("deck_t"), ring_top + 4, "#5a5a5a", z=6, alpha=0.6)
ax.add_patch(Circle((0, ax_z), g("ring_od") / 2, fc="none", ec=GHOST, ls=":", lw=0.9, zorder=6))
# height ladder (datum line + ticks + labels)
xd = g("nose_y1") + 10
ax.plot([xd, xd], [0, deck_z], color=DIM, lw=0.7, zorder=9)
for zz, t, va in ((0, "0 floor underside", "center"), (g("floor_t"), f"{g('floor_t'):.0f} floor top", "center"),
                  (g("lower_pin_z"), f"{g('lower_pin_z'):.0f} lower hinge pin", "bottom"), (ax_z, f"{ax_z:.0f} diff + input axis", "center"),
                  (upper_pin_z, f"{upper_pin_z:.0f} upper hinge pin", "top"), (deck_z, f"{deck_z:.0f} deck underside", "bottom")):
    ax.plot([xd - 2, xd + 2], [zz, zz], color=DIM, lw=0.7, zorder=9)
    ax.plot([pil_f1 + 1, xd - 2], [zz, zz], color=DIM, lw=0.3, ls=":", zorder=8) if zz not in (0, g("floor_t")) else None
    dz = {"bottom": 0.4, "top": -0.4, "center": 0}[va]
    ax.text(xd + 3, zz + dz + (1.3 if zz == g("lower_pin_z") else 0), t, fontsize=7, color=DIM, va=va, zorder=9)
dim(ax, (g("y_rear") - g("lap_len"), 0), (g("nose_y1"), 0), -9, f"{g('nose_y1') - g('y_rear') + g('lap_len'):.0f}")
label(ax, (g("y_rear") + 20, deck_z + 1.5), (g("y_rear") + 6, deck_z + 16), "carbon top deck (3 mm)")
label(ax, (12, ring_top + 2), (40, ring_top + 10), "gear cover over deck window")
label(ax, (g("steer_y"), g("floor_t") + g("steer_boss_h")), (g("steer_y") + 4, 22), "steering boss")
ax.text(g("nose_y1") - 2, -4, "FRONT →", ha="right", fontsize=8, weight="bold")
ax.set_title("Side elevation (from the left, front to the right)", fontsize=10, loc="left")
ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(g("y_rear") - g("lap_len") - 6, g("nose_y1") + 48); ax.set_ylim(-16, ring_top + 18)

# =================== NOTES ===================
notes = [
    "Concept",
    "• One printed/milled part: floor, splitter nose, both diff bearing walls, four pivot pillars, input tower, steering bosses.",
    "• Wall + pillars per side form one side bulkhead; the CVD leaves through the wall U-slot between the pillars.",
    "• Diff and input bearings drop into open-top U-slots; caps (gold in the 3D views) fill the slots and the deck bolts clamp them.",
    "• Upper hinge pins lie in open-top U-slots, pin top flush with the deck underside -> the deck clamps them directly.",
    "• Lower hinge pins: blind bore at the rear pillar, M3 screw + washer at the front face covers the pin end.",
    "• Steering bellcranks turn on M5 shoulder screws between boss and deck. Splitter bolts from the top through the nose.",
    "• Ring gear is taller than the deck plane -> deck window + small gear cover.",
    "",
    "Easy to make",
    "• Only prisms, cylinders and U-slots on the three main axes. Everything is machined from the top except the lower pin",
    "  bores (from the front) and the U-slot ends -> 2–3 setups on a 3-axis mill; prints upright with no supports.",
    "• Still missing for CNC: internal corner radii (≥ 3 mm), pockets to save weight (226 cm³ now: about 230 g in PA12, about 610 g in aluminium).",
    "",
    "Measure on the donor before v0.2",
    "• Diff: bearing OD/width, axis height vs. ring gear, inner span incl. shims, bevel mounting distance.",
    "• Input: bearing sizes and spacing, pinion position, Safe-D cup length.  • Arms: hinge-pin Ø and length, inner pivot widths.",
]
for i, t in enumerate(notes):
    axN.text(0, 1 - i * 0.058, t, fontsize=8.6 if t and not t.startswith(("•", " ")) else 8,
             weight="bold" if t and not t.startswith(("•", " ")) else "normal", va="top", transform=axN.transAxes)

fig.savefig(sys.argv[2] if len(sys.argv) > 2 else "out/front_module_sketch.png", dpi=150)
print("ok")
