"""Technical drawing of the whole car: three views and the main dimensions (one sheet A3, first angle, 1:3).

Conrad: a technical drawing like the assembly drawing of his speedrun car (prototyping.rc.speedrun,
scripts/cad/generate_assembly_drawing.py), shown in the root README.

The views are projected from the model of build_car.py (assembly.car_instances: every designed part and the donor and
bought parts drawn with them) with hidden line removal: side view from the left, top view below it, view from the
front right of it. The car is drawn in plate coordinates (flat chassis plate); the ground is the line under the tyres.
Every dimension is read from the model (bounding boxes, axle and kingpin axes) and compared with params.py.

usage: python3 scripts/build_drawing.py [outdir] [date]      -> outdir/drawing/car_drawing.pdf, .png, .json
"""
import sys, os, json, datetime, subprocess, textwrap
import numpy as np
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
import params as P
import assembly as A, context as CX
import techdraw as TD
from techdraw import text, linear, centre_line, centre_mark, view_label



def model_date():
    """date of the title block: today while scripts/ has uncommitted changes, otherwise the date of its last commit -
    a rebuild of an unchanged model writes the same files"""
    git = lambda *a: subprocess.run(("git", *a, "--", "scripts"), capture_output=True, text=True,      # noqa: E731
                                    cwd=os.path.dirname(os.path.abspath(__file__))).stdout.strip()
    try:
        return (not git("status", "--porcelain") and git("log", "-1", "--format=%cs")) or datetime.date.today().isoformat()
    except OSError:
        return datetime.date.today().isoformat()


OUT = sys.argv[1] if len(sys.argv) > 1 else "out_car"
DATE = sys.argv[2] if len(sys.argv) > 2 else model_date()
SCALE = 1 / 3
NUMBER = "RC-LB-AS, revision A"


# ---------------------------------------------------------------- model
def bbox(s):
    b = s.BoundingBox()
    return np.array([b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax])


def cylinder_axis(shape):
    """axis (point, unit direction) of the largest cylindrical face of a part (wheel axle)"""
    best = None
    for f in shape.Faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() == GeomAbs_Cylinder and (best is None or f.Area() > best[0]):
            ax = s.Cylinder().Axis()
            p, d = ax.Location(), ax.Direction()
            best = (f.Area(), np.array([p.X(), p.Y(), p.Z()]), np.array([d.X(), d.Y(), d.Z()]))
    return best[1], best[2]


def model_values(inst):
    """main dimensions and their reference points (car coordinates, z = 0 = underside of the chassis plate)"""
    d = {n: s for n, _g, s, _d in inst}
    box = {n: bbox(s) for n, s in d.items()}
    lo = np.min([b[:3] for b in box.values()], axis=0)
    hi = np.max([b[3:] for b in box.values()], axis=0)
    at = lambda k, v: sorted({n for n, b in box.items() if abs(b[k] - v) < 0.01})      # noqa: E731  parts at an extreme
    r = (box["front_tyre_L"][5] - box["front_tyre_L"][2]) / 2                         # tyre radius
    axle, out, wheel = {}, {}, {}        # left wheels: axle axis at the outer driveshaft joint, its direction, tyre centre
    for e, joint_x in (("front", P.KP_X), ("rear", P.RJ_X)):
        p, a = cylinder_axis(d[f"{e}_axle_L"])
        out[e] = a * np.sign(-a[0])                                                   # outward = -x
        tb = box[f"{e}_tyre_L"]
        c = (tb[:3] + tb[3:]) / 2                    # centre of the tyre: on the axle axis, in its centre plane
        wheel[e] = p + ((c - p) @ a) * a
        axle[e] = p + (-joint_x - p[0]) / a[0] * a   # the rear wheels are toed in about this joint
    kp, kd = CX.kingpin()                                                             # right side, front coordinates
    kp, kd = np.array(kp.toTuple()) + (0, P.FRONT_Y, 0), np.array(kd.toTuple())
    K = kp + (axle["front"][2] - kp[2]) / kd[2] * kd                                  # kingpin axis at the height of the axle
    posts = {e: box[f"{e}_body_posts"] for e in ("front", "rear")}
    v = dict(
        lo=lo, hi=hi, box=box, r=r, axle=axle, out=out, K=K, kd=kd, posts=posts,
        length=hi[1] - lo[1], width=hi[0] - lo[0], height=hi[2],
        wheelbase=axle["front"][1] - axle["rear"][1],
        overhang=dict(front=hi[1] - axle["front"][1], rear=axle["rear"][1] - lo[1]),
        axle_z={e: axle[e][2] for e in axle}, ride={e: r - wheel[e][2] for e in axle}, wheel=wheel,
        rake=np.degrees(np.arctan2(wheel["front"][2] - wheel["rear"][2], wheel["front"][1] - wheel["rear"][1])),
        track={e: -2 * wheel[e][0] for e in wheel},
        tyres_x={e: -2 * box[f"{e}_tyre_L"][0] for e in wheel},
        tyre_w=box["front_tyre_L"][3] - box["front_tyre_L"][0],
        plate_x=box["chassis_plate"][3] - box["chassis_plate"][0],
        splitter_x=box["front_splitter"][3] - box["front_splitter"][0],
        brace_z=box["top_brace"][5], housing_z=box["front_diff_housing"][5],
        caster=np.degrees(np.arctan2(-kd[1], kd[2])), kingpins=2 * K[0],
        toe={e: np.degrees(np.arctan2(out[e][1], -out[e][0])) for e in out},           # toe-in > 0
        camber={e: np.degrees(np.arctan2(out[e][2], -out[e][0])) for e in out},
        post_x={e: posts[e][3] - posts[e][0] - P.POST_PAD[1] for e in posts},         # between the post axes
        post_y=dict(front=(posts["front"][1] + posts["front"][4]) / 2 - axle["front"][1],
                    rear=axle["rear"][1] - (posts["rear"][1] + posts["rear"][4]) / 2),
        ext=dict(ymin=at(1, lo[1]), ymax=at(4, hi[1]), x=at(3, hi[0]), zmax=at(5, hi[2]), zmin=at(2, lo[2])))
    return v


def check(v):
    """the values read from the model against params.py"""
    want = [("wheelbase", v["wheelbase"], P.WHEELBASE), ("length", v["length"], P.LIMITLESS_L),
            ("width over the front tyres", v["tyres_x"]["front"], P.CAR_WIDTH), ("chassis plate", v["plate_x"], P.CAR_WIDTH),
            ("tyre diameter", 2 * v["r"], P.TYRE[0]), ("front axle height", v["axle_z"]["front"], P.AXLE_Z),
            ("rear axle height", v["axle_z"]["rear"], P.AXLE_Z_R), ("ride height front", v["ride"]["front"], P.RIDE_H),
            ("ride height rear", v["ride"]["rear"], P.RIDE_H_R), ("rake", v["rake"], P.RAKE),
            ("top brace", v["brace_z"], P.Z_TOP + P.T_BRACE), ("caster", v["caster"], P.CASTER),
            ("kingpin axes", v["kingpins"], 2 * P.KP_X), ("toe front", v["toe"]["front"], 0.0),
            ("toe-in rear", v["toe"]["rear"], P.REAR_TOE), ("camber front", v["camber"]["front"], 0.0),
            ("camber rear", v["camber"]["rear"], 0.0), ("front body posts", v["post_x"]["front"], 2 * P.POST_F[0]),
            ("rear body posts", v["post_x"]["rear"], 2 * P.POST_R[0]), ("front posts to axle", v["post_y"]["front"], P.POST_F[1]),
            ("rear posts to axle", v["post_y"]["rear"], P.POST_R[1]),
            ("spool to front axle", v["axle"]["front"][1], P.FRONT_Y)]
    bad = [(n, round(float(a), 3), round(float(b), 3)) for n, a, b in want if abs(a - b) > 0.05]
    for b in bad:
        print("  DRAWING VALUE differs from params.py:", *b)
    return not bad


# ---------------------------------------------------------------- sheet
def f1(x):
    return f"{x:.1f}"


def deg(a):
    return "0°" if abs(a) < 0.05 else f"{a:.1f}°"


def title_rows(v, n_parts):
    return {"title": "1:7 RC speedrun car (leanbuild)",
            "subtitle": "Assembly drawing: views and main dimensions. Generated from the CAD model by scripts/build_drawing.py",
            "grid": [
                [("Drawn", TD.AUTHOR), ("Date", DATE), ("Drawing number", NUMBER)],
                [("Drawing type", "Assembly, main dimensions"), ("Parts", f"{n_parts} designed parts, donor and bought parts"),
                 ("Scale", "1:3 (A3)")],
                [("Materials", "see the root README"), ("Tolerances", "none (assembly drawing)"), ("Units", "mm")],
                [("Heights from", "underside of the chassis plate"), ("Tyres", f"Ø{2 * v['r']:.0f} × {v['tyre_w']:.0f}"),
                 ("Projection", "first angle")],
                [("Status", "work in progress, nothing built yet"), ("Donor parts", "ARRMA Limitless V2, not measured yet"),
                 ("Copyright", "© 2026 Conrad Kleinn, all rights reserved")],
            ]}


def note_lines(v, n_parts):
    return [
        f"The views are projected from the CAD model (hidden line removal): the {n_parts} designed parts and the donor "
        "and bought parts drawn with them (ARRMA driveline, shocks and body posts, wheels, motor, servo, screws). "
        "Batteries, ESC, receiver and cables are not shown.",
        "Heights are measured from the underside of the chassis plate (z = 0), square to the plate. The plate is flat: "
        f"the car stands nose down by {v['rake']:.2f}°, the ground clearance under the plate is {v['ride']['front']:.0f} "
        f"at the front axle and {v['ride']['rear']:.0f} at the rear axle.",
        f"Tyres Ø{2 * v['r']:.0f} × {v['tyre_w']:.0f}. Track: between the centre planes of the tyres. Wheelbase and "
        "overhangs: from the wheel axles at the outer joints of the driveshafts.",
        f"Front: caster {deg(v['caster'])} (the kingpin is the outer joint of the CVD, its top leans toward the rear), "
        f"kingpin axes {f1(v['kingpins'])} apart at the height of the axle, toe {deg(v['toe']['front'])}, camber "
        f"{deg(v['camber']['front'])} (both adjustable). Rear: toe-in {deg(v['toe']['rear'])} on each side, built into "
        f"the hub carriers, camber {deg(v['camber']['rear'])}.",
        f"Overall length: over both splitters. Overall width: {f1(v['width'])} over the rear tyres (toe-in); chassis "
        f"plate, splitters and front tyres {f1(v['plate_x'])}. Overall height: top of the front body posts; top brace "
        f"{f1(v['brace_z'])}, housings {f1(v['housing_z'])}.",
        f"Body posts at the positions of the ARRMA Infraction 6S: front pair {f1(v['post_x']['front'])} apart, rear pair "
        f"{f1(v['post_x']['rear'])} apart.",
        "The spool centre is the origin of the car coordinates. The motor (Ø42 × 78) sits behind the spool on the left "
        "side, the servo in front of it on the right side.",
        "The sizes of the donor parts come from published data and photos: they have to be measured on the roller "
        "(root README, open points).",
        "Parts, dimensions and their sources: cad/README.md.",
    ]


def notes_block(ax, lines, x, y, width):
    text(ax, (x, y), "Notes", ha="left", va="top", fs=9, weight="bold")
    y -= 5.0
    for i, s in enumerate(lines, 1):
        for j, part in enumerate(textwrap.wrap(s, width)):
            text(ax, (x + (0 if j == 0 else 4), y), (f"{i}. " if j == 0 else "") + part, ha="left", va="top", fs=7.0)
            y -= 3.6
        y -= 0.6
    return y


def draw_sheet(inst, v, n_parts):
    lo, hi = v["lo"], v["hi"]
    comp = cq.Compound.makeCompound([s for _n, _g, s, _d in inst])
    fig, ax = TD.sheet(title_rows(v, n_parts))
    # side view (principal view) from the left side of the car: front left; top view below; view from the front right
    S = TD.placed((-1, 0, 0), (0, -1, 0), lo, hi, 32.0, 221.0, SCALE)
    T = TD.placed((0, 0, 1), (0, -1, 0), lo, hi, 32.0, 100.0, SCALE)
    E = TD.placed((0, 1, 0), (-1, 0, 0), lo, hi, 299.0, 221.0, SCALE)
    ps = TD.draw_view(ax, comp, S, 0.6)
    TD.draw_view(ax, comp, T, 0.6)
    TD.draw_view(ax, comp, E, 0.6)
    bs, bt, be = (TD.paper_box(V, lo, hi) for V in (S, T, E))
    ax_f, ax_r, K, kd = v["axle"]["front"], v["axle"]["rear"], v["K"], v["kd"]
    wh_f, wh_r = v["wheel"]["front"], v["wheel"]["rear"]
    left = lambda p: np.array([-abs(p[0]), p[1], p[2]])                                # noqa: E731

    view_label(ax, (bs[0], bs[3] + 15), "Side view (from the left side of the car)")
    view_label(ax, (bt[0], bt[3] + 3.5), "Top view")
    view_label(ax, (be[0], be[3] + 15), "View from the front")

    # ---- side view: ground under the tyres, overall length, heights, caster
    ground = lambda y: -v["ride"]["rear"] + (y - wh_r[1]) * np.tan(np.radians(v["rake"]))     # noqa: E731
    G0, G1 = S.P((0, hi[1] + 12, ground(hi[1] + 12))), S.P((0, lo[1] - 12, ground(lo[1] - 12)))
    ax.plot([G0[0], G1[0]], [G0[1], G1[1]], color="k", lw=TD.THIN, zorder=4)
    text(ax, ((G0[0] + G1[0]) / 2, (G0[1] + G1[1]) / 2 - 1.0), f"Ground (the car stands nose down by {v['rake']:.2f}°)",
         va="top", fs=7.0)
    for lab, ha, x in (("Front", "left", bs[0]), ("Rear", "right", bs[2])):
        text(ax, (x, min(G0[1], G1[1]) - 1.5), lab, ha=ha, va="top", fs=7.5)
    linear(ax, TD.extreme(ps, 0, -1, +1), TD.extreme(ps, 0, +1, +1), "h", bs[3] + 8, f1(v["length"]))
    # heights at the wheels: one column beyond each end; overall height and top brace: above the splitters
    for e, w, at, side in (("front", wh_f, bs[0] - 7, "l"), ("rear", wh_r, bs[2] + 7, "r")):
        zero = S.P((0, hi[1] if e == "front" else lo[1], 0))
        ride = v["ride"][e]
        linear(ax, S.P((0, w[1], -ride)), (S.P(w)[0], zero[1]), "v", at, f1(ride), inside=False, tside=side,
               shift=-(ride * SCALE / 2 + 6.5))
        linear(ax, zero, S.P(w), "v", at, f1(v["axle_z"][e]), tside=side)
        centre_mark(ax, S.P(w), 3.0)
    linear(ax, S.P((0, hi[1], 0)), TD.extreme(ps, 1, +1, -1), "v", bs[0] + 7, f1(v["height"]), tside="l")
    br = v["box"]["top_brace"]
    linear(ax, S.P((0, lo[1], 0)), S.P((0, br[1], br[5])), "v", bs[2] + 15, f1(v["brace_z"]), tside="r")
    J = left(K)
    u = (S.P(J + kd) - S.P(J)) / np.linalg.norm(S.P(J + kd) - S.P(J))
    centre_line(ax, S.P(J - 48 * kd), S.P(J + 96 * kd))
    TD.angle_dim(ax, S.P(J), u, (0.0, 1.0), 30.0)
    tip = S.P(J) + 30.0 * u
    text(ax, (tip[0] + 2.0, tip[1] + 1.0), f"{deg(v['caster'])} caster", ha="left", va="center", fs=7.8)

    # ---- top view: overhangs and wheelbase, body posts and spool, widths, rear toe-in
    yf, yr = ax_f[1], ax_r[1]
    row1, row2 = bt[1] - 8, bt[1] - 16
    xw = lo[0]                                                                # extension lines from the left tyres
    for a, b, lab, shift in ((hi[1], yf, v["overhang"]["front"], 0), (yf, yr, v["wheelbase"], -15),     # clear of the spool
                             (yr, lo[1], v["overhang"]["rear"], 0)):
        linear(ax, T.P((xw, a, 0)), T.P((xw, b, 0)), "h", row1, f1(lab), shift=shift)
    pf, pr = yf + v["post_y"]["front"], yr - v["post_y"]["rear"]
    for a, b in ((pf, yf), (yf, 0.0), (0.0, yr), (yr, pr)):
        linear(ax, T.P((xw, a, 0)), T.P((xw, b, 0)), "h", row2, f1(abs(a - b)))
    text(ax, (T.P((0, pf, 0))[0] - 2.0, row2), "body posts", ha="right", va="center", fs=7.0)
    text(ax, (T.P((0, pr, 0))[0] + 2.0, row2), "body posts", ha="left", va="center", fs=7.0)
    text(ax, (T.P((0, 0, 0))[0], row2 - 1.2), "spool", ha="center", va="top", fs=7.0)
    centre_line(ax, T.P((0, hi[1] + 15, 0)), T.P((0, lo[1] - 15, 0)))
    centre_line(ax, T.P((-30, 0, 0)), T.P((30, 0, 0)))
    for e in ("front", "rear"):
        for mir in ((1, 1, 1), (-1, 1, 1)):                                   # left wheel and its mirror image
            o, p = v["out"][e] * mir, v["wheel"][e] * mir
            centre_line(ax, T.P(p - 42 * o), T.P(p + 30 * o))
    pl = v["box"]["chassis_plate"]
    linear(ax, T.P((pl[3], 0, 0)), T.P((pl[0], 0, 0)), "v", bt[2] + 7, f"{f1(v['plate_x'])} (chassis plate)", tside="r")
    rp = v["posts"]["rear"]
    ym, half = (rp[1] + rp[4]) / 2, v["post_x"]["rear"] / 2
    linear(ax, T.P((half, ym, 0)), T.P((-half, ym, 0)), "v", bt[2] + 15, f"{f1(2 * half)} (rear body posts)", tside="r")
    fp = v["posts"]["front"]
    ym, half = (fp[1] + fp[4]) / 2, v["post_x"]["front"] / 2
    linear(ax, T.P((half, ym, 0)), T.P((-half, ym, 0)), "v", bt[0] - 7, f"{f1(2 * half)} (front body posts)", tside="l")
    Pf = T.P(wh_r + 28 * v["out"]["rear"])
    TD.leader(ax, Pf, (Pf[0] - 14, bt[1] - 4.5), f"Toe-in {deg(v['toe']['rear'])}", ha="right", fs=7.8)

    # ---- view from the front: kingpin axes, track and width over the tyres, splitter
    for sgn in (1, -1):
        centre_line(ax, E.P((sgn * K[0], 0, -14.0)), E.P((sgn * K[0], 0, 96.0)))
        centre_mark(ax, E.P(wh_f * (sgn, 1, 1)), 3.0)
    centre_line(ax, E.P((0, 0, lo[2] - 6)), E.P((0, 0, hi[2] + 6)))
    linear(ax, E.P((K[0], 0, -14.0)), E.P((-K[0], 0, -14.0)), "h", be[1] - 8, f"{f1(v['kingpins'])} (kingpin axes)")
    linear(ax, E.P(wh_f * (-1, 1, 1) - (0, 0, v["r"])), E.P(wh_f - (0, 0, v["r"])), "h", be[1] - 16, f"{f1(v['track']['front'])} (track)")
    tb = v["box"]["front_tyre_L"]
    linear(ax, E.P((-tb[0], 0, wh_f[2])), E.P((tb[0], 0, wh_f[2])), "h", be[1] - 24, f"{f1(v['tyres_x']['front'])} (over the tyres, splitter)")

    notes_block(ax, note_lines(v, n_parts), 299.0, be[1] - 34.0, width=82)
    return fig


def main():
    os.makedirs(f"{OUT}/drawing", exist_ok=True)
    inst = A.car_instances()
    n_parts = sum(qty for parts in (A.front_parts(), A.centre_parts(), A.rear_parts(), A.car_parts())
                  for _s, _m, qty, _p in parts.values())
    v = model_values(inst)
    ok = check(v)
    print(f"drawing: {len(inst)} instances, {n_parts} designed parts; length {v['length']:.1f}, width {v['width']:.1f}, "
          f"height {v['height']:.1f}; wheelbase {v['wheelbase']:.1f}, overhang front {v['overhang']['front']:.1f} / rear "
          f"{v['overhang']['rear']:.1f}; track front {v['track']['front']:.1f} / rear {v['track']['rear']:.1f}; ride height "
          f"{v['ride']['front']:.1f} / {v['ride']['rear']:.1f}; caster {v['caster']:.2f}, rear toe-in {v['toe']['rear']:.2f}")
    print("  extremes:", v["ext"])
    fig = draw_sheet(inst, v, n_parts)
    TD.save(fig, f"{OUT}/drawing/car_drawing.pdf", f"{OUT}/drawing/car_drawing.png")
    keys = ("length", "width", "height", "wheelbase", "plate_x", "brace_z", "housing_z", "caster", "kingpins", "rake")
    data = {k: round(float(v[k]), 2) for k in keys}
    data.update({k: {e: round(float(x), 2) + 0.0 for e, x in v[k].items()}                    # + 0.0: no "-0.0"
                 for k in ("overhang", "axle_z", "ride", "track", "tyres_x", "toe", "camber", "post_x", "post_y")})
    json.dump(dict(scale="1:3", sheet="A3", designed_parts=n_parts, main_dimensions_mm_deg=data, extremes=v["ext"]),
              open(f"{OUT}/drawing/car_drawing.json", "w"), indent=1)
    print(f"wrote {OUT}/drawing/car_drawing.pdf, .png, .json")
    print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")


if __name__ == "__main__":
    main()
