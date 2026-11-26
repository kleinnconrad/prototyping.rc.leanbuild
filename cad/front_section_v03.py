"""1:7 speedrun – FRONT SECTION v0.3 (sandwich)

  carbon chassis plate (bottom)
  + diff housing: one machined/printed frame carrying the diff bearings, the input-shaft bearings
    and BOTH hinge-pin pairs, screwed to the plate from below (countersunk M3)
  + steering posts and brace posts (alu) between plate and top brace
  + carbon top brace: clamps the bearing caps and the upper hinge pins, ties housing tops and posts
  + open ring guard on the brace (diff stays visible through the brace window)

Axes: X left/right, Y forward (+Y front), Z up, z=0 underside of the chassis plate,
origin = diff axis (x, y). ALL DONOR DIMENSIONS ARE PLACEHOLDERS – measure the Limitless V2 parts.

usage: python3 cad/front_section_v03.py [step_mm] [outdir]   (0.35 = final quality, 0.8 = quick)
"""
import sys, os, time, json
import numpy as np
from shapely.geometry import Point, Polygon, LineString, box as sbox
from shapely.ops import unary_union
from shapely.affinity import scale
from sdflib import *

STEP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.4
OUT = sys.argv[2] if len(sys.argv) > 2 else "out"
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------ interfaces (unchanged from v0.1/v0.2)
AX_Z = 35.0
W_IN, W_OUT = 30.0, 38.0
BRG_R, BRG_W, SH_R = 12.0, 5.0, 9.0
IN_BRG_R, IN_BRG_W, IN_CLR_R = 8.0, 5.0, 5.0
IN_BRG_Y = (-38.0, -58.0)
TW_Y = (-62.0, -35.0)
PIN_R = 2.0
PIL_Y = (20.0, 32.0)
LOW = (44.0, 10.0)
UP = (50.0, 52.0)
TOP_Z, BRACE_T = 54.0, 3.0        # top brace underside / thickness
PLATE_T = 4.0                     # carbon chassis plate
STEER = (26.0, -50.0)
POSTS = [(32.0, -86.0)]           # brace posts (x>0, mirrored)
SPLIT = [(-24.0, 56.0), (0.0, 56.0), (24.0, 56.0)]
RING_X, RING_R, RING_W = 10.0, 28.0, 9.0
DIFF_R = 15.5
Y_PLATE_END = -100.0              # plate continues to the centre section

R_IN, EB = 3.0, 0.6

# screws (x>0 listed; mirrored in x unless noted)
BRACE_SCREWS = [(41, 26), (56, 26), (41, -26), (56, -26),   # pin supports, both sides of the upper pin
                (34, 16), (34, -16),                         # bearing wall cheeks
                (26, 32), (26, -32),                         # front / rear crossbeam
                (12.5, -38), (12.5, -58)]                    # input bearing carrier
PLATE_SCREWS = [(36, 26), (54, 26), (36, -26), (54, -26),   # pin supports
                (34, 0),                                     # bearing wall centre post
                (12, 32), (19, -32),                         # crossbeams
                (13, -42), (13, -56)]                        # input bearing carrier
GUARD_SCREWS = [(8, 32.5), (16, 32.5), (8, -32.5), (16, -32.5)]   # not mirrored (ring gear sits at x = +10)


def mx2(g):
    return unary_union([g, scale(g, -1, 1, origin=(0, 0))])


def my2(g):
    return unary_union([g, scale(g, 1, -1, origin=(0, 0))])


def radius(g, r_out=R_IN, r_in=R_IN):
    g = g.buffer(-r_out, quad_segs=12, join_style="mitre").buffer(r_out, quad_segs=12)
    return g.buffer(r_in, quad_segs=12, join_style="mitre").buffer(-r_in, quad_segs=12)


def pockets(region, keep, r=R_IN, min_area=12):
    p = region.difference(keep).buffer(-r, quad_segs=12).buffer(r, quad_segs=12)
    return unary_union([q for q in getattr(p, "geoms", [p]) if q.area > min_area])


def pts(lst, mirror=True):
    return [(s * x, y) for (x, y) in lst for s in ((1, -1) if mirror else (1,))]


Z0 = PLATE_T     # housing sits on the plate

# =====================================================================  DIFF HOUSING
# plan: one frame machined from a block – bearing walls, pin supports, front + rear crossbeam, input carrier
plan = unary_union([
    mx2(sbox(W_IN, -35, W_OUT, 35)),                    # bearing walls
    mx2(my2(sbox(W_IN, PIL_Y[0], 60, PIL_Y[1]))),       # pin supports (upper + lower pin)
    sbox(-W_OUT, 29, W_OUT, 35),                        # front crossbeam
    sbox(-W_OUT, -35, W_OUT, -29),                      # rear crossbeam
    sbox(-16.5, TW_Y[0], 16.5, TW_Y[1] + 1),            # input bearing carrier
])
plan = radius(plan, 1.5, R_IN)
housing = prof(plan, "xy", Z0, TOP_Z, re=EB)

# windows (all straight through on a main axis, corners R2.5–R6)
arch = sbox(-15, Z0 + 5, 15, 40).difference(Point(0, AX_Z).buffer(BRG_R + 5.5)).difference(sbox(-1.75, 0, 1.75, 60))
arch = pockets(arch.intersection(sbox(-15, Z0 + 5, 15, 30)), Polygon(), r=2.5, min_area=10)
COL, X_STRUT, PIV_Z0 = W_IN + 4.5, 60 - 4.5, Z0 + 8.0
Z_LO, Z_HI = LOW[1] + 10.5, UP[1] - 8.0                     # clear of the pin bosses


def tri(a, b, c, rib=4.0, r=2.5):
    return Polygon([a, b, c]).buffer(-rib / 2, join_style="mitre").buffer(-r, join_style="mitre").buffer(r, quad_segs=12)


# N-truss: one diagonal from bottom-inner to top-outer -> two clean triangles
win = unary_union([tri((COL, Z_LO), (X_STRUT, Z_LO), (X_STRUT, Z_HI)), tri((COL, Z_LO), (X_STRUT, Z_HI), (COL, Z_HI))])
win_piv = pockets(win, Polygon(), r=2.5, min_area=12)
housing = D(housing,
            MX(prof(arch, "yz", W_IN - 1, W_OUT + 1)),                                         # see the diff from the side
            MX(MY(prof(win_piv, "xz", PIL_Y[0] - 1, PIL_Y[1] + 1))),                           # truss windows
            prof(radius(sbox(-21, Z0 + 8, 21, 43), 6, 6), "xz", 28, 36),                       # see the diff from the front
            prof(mx2(radius(sbox(12, Z0 + 8, 25, 44), 4, 4)), "xz", -36, -28),                 # rear crossbeam
            prof(radius(sbox(-54, Z0 + 8, -42, 47), 3, 3), "yz", -17.5, 17.5),                 # carrier, between bearings
            prof(radius(Polygon([(-10.5, Z0 + 4.5), (10.5, Z0 + 4.5), (0, 25.5)]), 2.5, 2.5), "xz", TW_Y[0] - 1, TW_Y[1] + 2))

cuts = [
    MX(cyl("x", (0, AX_Z), BRG_R, W_IN - 1, W_IN + BRG_W)),
    MX(box((W_IN - 1, -BRG_R, AX_Z), (W_IN + BRG_W, BRG_R, 70))),
    MX(cyl("x", (0, AX_Z), SH_R, W_IN + BRG_W - 0.01, 75)),
    MX(box((W_IN + BRG_W - 0.01, -SH_R, AX_Z), (75, SH_R, 70))),
    cyl("x", (0, AX_Z), DIFF_R + 1.0, -W_IN + 0.5, W_IN - 0.5),
    cyl("x", (0, AX_Z), RING_R + 1.5, RING_X - RING_W / 2 - 1.5, RING_X + RING_W / 2 + 1.5),
    cyl("y", (0, AX_Z), IN_CLR_R, -75, -22), box((-IN_CLR_R, -75, AX_Z), (IN_CLR_R, -22, 70)),
    cyl("y", (0, AX_Z), 9.0, -36, -18),                                                    # pinion
    *[cyl("y", (0, AX_Z), IN_BRG_R, yc - IN_BRG_W / 2, yc + IN_BRG_W / 2) for yc in IN_BRG_Y],
    *[box((-IN_BRG_R, yc - IN_BRG_W / 2, AX_Z), (IN_BRG_R, yc + IN_BRG_W / 2, 70)) for yc in IN_BRG_Y],
    MX(cyl("y", LOW, PIN_R, -PIL_Y[1] + 3, PIL_Y[1] + 1)),                                  # lower pin, blind at rear
    MX(cyl("y", (LOW[0] + 4, LOW[1]), 1.25, PIL_Y[1] - 8, PIL_Y[1] + 1)),                    # keeper M3
    MX(cyl("y", UP, PIN_R, -PIL_Y[1] - 1, PIL_Y[1] + 1)),
    MX(box((UP[0] - PIN_R, -PIL_Y[1] - 1, UP[1]), (UP[0] + PIN_R, PIL_Y[1] + 1, 70))),       # upper pin U-slot
    MX(cyl("y", LOW, 6.8, -PIL_Y[0] + 0.4, PIL_Y[0] - 0.4)),                                 # wishbone swing
    MX(cyl("y", UP, 6.8, -PIL_Y[0] + 0.4, PIL_Y[0] - 0.4)),
    *[cyl("z", p, 1.25, TOP_Z - 8, 70) for p in pts(BRACE_SCREWS)],                         # M3 from the brace
    *[cyl("z", p, 1.25, Z0 - 1, Z0 + 6) for p in pts(PLATE_SCREWS)],                        # M3 from the plate
    *[cyl("z", p, 1.25, TOP_Z - 8, 70) for p in GUARD_SCREWS],
]
housing = I(D(housing, *cuts), halfspace("z", Z0, "above"), halfspace("z", TOP_Z, "below"))

# =====================================================================  CAPS (top-loaded, clamped by the brace)
CL = 0.1
diff_cap = MX(D(U(box((W_IN + CL, -BRG_R + CL, AX_Z), (W_IN + BRG_W, BRG_R - CL, TOP_Z + 0.1), r=0.5),
                  box((W_IN + BRG_W, -SH_R + CL, AX_Z), (W_OUT, SH_R - CL, TOP_Z + 0.1), r=0.5)),
                cyl("x", (0, AX_Z), BRG_R, W_IN - 1, W_IN + BRG_W), cyl("x", (0, AX_Z), SH_R, W_IN + BRG_W - 0.01, 50)))
in_cap = D(U(box((-IN_CLR_R + CL, TW_Y[0], AX_Z), (IN_CLR_R - CL, -29, TOP_Z + 0.1), r=0.5),
             *[box((-IN_BRG_R + CL, yc - IN_BRG_W / 2 + CL, AX_Z), (IN_BRG_R - CL, yc + IN_BRG_W / 2 - CL, TOP_Z + 0.1), r=0.5)
               for yc in IN_BRG_Y]),
           cyl("y", (0, AX_Z), IN_CLR_R + 0.2, -80, -20), cyl("y", (0, AX_Z), 9.0, -36, -18),
           *[cyl("y", (0, AX_Z), IN_BRG_R, yc - IN_BRG_W / 2, yc + IN_BRG_W / 2) for yc in IN_BRG_Y])

# =====================================================================  POSTS (alu, M3 both ends)
post_pts = pts([STEER] + POSTS)
posts = D(U(*[cyl("z", p, 4.5, Z0, TOP_Z, re=0.5) for p in post_pts]),
          *[cyl("z", p, 1.25, Z0 - 1, Z0 + 7) for p in post_pts], *[cyl("z", p, 1.25, TOP_Z - 7, TOP_Z + 1) for p in post_pts])

# =====================================================================  CARBON CHASSIS PLATE
plate2d = mx2(Polygon([(0, Y_PLATE_END), (45, Y_PLATE_END), (45, -70), (60, -44), (60, 36),
                       (44, 52), (32, 66), (24, 70), (0, 70)]))
plate2d = radius(plate2d.difference(mx2(sbox(46, -19, 99, 19))), 4, R_IN)          # relief under the wishbones
plate_holes = [Point(p).buffer(1.6, quad_segs=12) for p in pts(PLATE_SCREWS) + post_pts + SPLIT]
plate_holes += [Point(p).buffer(1.6, quad_segs=12) for p in pts([(30, -96)])]      # joint to the centre section
plate = D(prof(plate2d.difference(unary_union(plate_holes)), "xy", 0, PLATE_T, re=0.4),
          *[lambda g, p=p: np.maximum(np.maximum(length(g.X - p[0], g.Y - p[1]) - (3.3 - g.Z), g.Z - 1.7), -g.Z - 1)
            for p in pts(PLATE_SCREWS) + post_pts + SPLIT])                         # 90° countersinks (underside)

# =====================================================================  CARBON TOP BRACE
top_fp = plan.buffer(1.5, quad_segs=12)
arms = mx2(LineString([(36, -30), STEER, POSTS[0]]).buffer(8, cap_style="round", join_style="round"))
brace_out = radius(unary_union([top_fp, arms]), 4, 8).difference(mx2(sbox(44.5, -19.5, 99, 19.5)))
brace_out = radius(brace_out, 2.5, 2.5)
brace_win = radius(sbox(-24, -23, 24, 23), 6, 6)
b_holes = [Point(p).buffer(1.6, quad_segs=12) for p in pts(BRACE_SCREWS) + post_pts + GUARD_SCREWS]
keep_solid = unary_union([h.buffer(4.5) for h in b_holes] + [brace_win.buffer(5),
                          mx2(sbox(W_IN - 1, -BRG_R - 1, W_OUT + 1, BRG_R + 1)),             # diff caps
                          sbox(-IN_BRG_R - 1, TW_Y[0] - 1, IN_BRG_R + 1, -28),               # input cap
                          mx2(my2(sbox(45, 19.5, 56, 33)))])                                  # upper pin clamp
free = brace_out.buffer(-5).difference(keep_solid)
light = pockets(unary_union([q.simplify(1.5) for q in getattr(free, "geoms", [free])]), Polygon(), r=3, min_area=40)
brace2d = brace_out.difference(unary_union([brace_win, light, *b_holes]))
brace = prof(brace2d, "xy", TOP_Z, TOP_Z + BRACE_T, re=0.5)

# =====================================================================  RING GUARD
GZ = TOP_Z + BRACE_T
hoop2d = Point(0, AX_Z).buffer(33.5).difference(Point(0, AX_Z).buffer(30.5)).intersection(sbox(-99, GZ, 99, 99))
pads2d = my2(radius(sbox(RING_X - 12, 24, RING_X + 12, 36), 3, 3))
guard = SU(1.5, prof(hoop2d, "yz", RING_X - 7, RING_X + 7, re=0.6), prof(pads2d, "xy", GZ, GZ + 3, re=0.6))
guard = D(I(guard, halfspace("z", GZ, "above")),
          prof(my2(radius(sbox(RING_X - 3.5, 4, RING_X + 3.5, 14), 2.5, 2.5)), "xy", GZ + 4, GZ + 20),
          *[cyl("z", p, 1.6, GZ - 1, GZ + 10) for p in GUARD_SCREWS])

# =====================================================================  GHOSTS (render only)
ring_gear = I(lambda g: length(g.Y, g.Z - AX_Z) - (RING_R - (g.X - (RING_X - RING_W / 2)) * 0.55),
              lambda g: np.abs(g.X - RING_X) - RING_W / 2)
steel = U(cyl("x", (0, AX_Z), DIFF_R, -W_IN + 0.2, W_IN - 0.2, re=1.5),
          MX(cyl("x", (0, AX_Z), 7.0, W_IN, 46, re=1.0)), ring_gear,
          cyl("y", (0, AX_Z), 4.0, -68, -22), cyl("y", (0, AX_Z), 7.0, -29, -21, re=1.0),
          cyl("y", (0, AX_Z), 9.0, -80, -64, re=1.5), cyl("y", (0, AX_Z), 3.5, -118, -79),
          MX(U(cyl("x", (0, AX_Z), 4.0, 44, 100), cyl("x", (0, AX_Z), 9.5, 100, 110, re=3))))
bearings = U(MX(D(cyl("x", (0, AX_Z), BRG_R - 0.1, W_IN, W_IN + BRG_W), cyl("x", (0, AX_Z), 8.5, 0, 50))),
             *[D(cyl("y", (0, AX_Z), IN_BRG_R - 0.1, yc - IN_BRG_W / 2, yc + IN_BRG_W / 2), cyl("y", (0, AX_Z), 4.2, -90, 0))
               for yc in IN_BRG_Y])
pins = MX(U(cyl("y", LOW, PIN_R - 0.05, -PIL_Y[1] + 3, PIL_Y[1], re=0.3),
            cyl("y", UP, PIN_R - 0.05, -PIL_Y[1], PIL_Y[1], re=0.3)))
LB, UB = (106, 0, 11), (98, 0, 51)
arms_g = MX(U(SU(2, cyl("y", LOW, 4.6, -19.6, 19.6, re=1.0),
                 rcone((LOW[0], 15, LOW[1]), LB, 3.8, 3.0), rcone((LOW[0], -15, LOW[1]), LB, 3.8, 3.0),
                 capsule((74, 8, 10.5), (74, -8, 10.5), 2.2), sphere(LB, 6.5)),
              SU(2, cyl("y", UP, 4.2, -19.6, 19.6, re=1.0),
                 rcone((UP[0], 15, UP[1]), UB, 3.4, 2.6), rcone((UP[0], -15, UP[1]), UB, 3.4, 2.6), sphere(UB, 6.0))))
hubs = MX(SU(3, rcone(LB, UB, 7.0, 6.5), cyl("x", (0, AX_Z), 12, 106, 116, re=2.0),
             rcone((108, 0, 30), (114, -26, 30), 5.0, 3.5)))
cranks = MX(D(I(rcone((STEER[0], STEER[1], 27), (44, -57, 27), 8.0, 3.8), lambda g: np.abs(g.Z - 27) - 3),
              cyl("z", STEER, 4.6, 0, 60)))

# =====================================================================  BUILD
parts = {
    "plate":      (plate,    (-64, Y_PLATE_END - 2, -1), (64, 72, PLATE_T + 1)),
    "housing":    (housing,  (-62, -64, Z0 - 1), (62, 37, TOP_Z + 1)),
    "diff_caps":  (diff_cap, (-40, -14, AX_Z - 1), (40, 14, TOP_Z + 1)),
    "input_cap":  (in_cap,   (-10, -64, AX_Z - 1), (10, -27, TOP_Z + 1)),
    "posts":      (posts,    (-38, -92, Z0 - 1), (38, -42, TOP_Z + 1)),
    "brace":      (brace,    (-64, -98, TOP_Z - 1), (64, 40, GZ + 1)),
    "ring_guard": (guard,    (-6, -40, GZ - 1), (26, 40, GZ + 14)),
    "g_steel":    (steel,    (-114, -120, 5), (114, 30, 65)),
    "g_bearings": (bearings, (-40, -64, 20), (40, 14, 50)),
    "g_pins":     (pins,     (-56, -36, 6), (56, 36, 56)),
    "g_arms":     (arms_g,   (-115, -24, 3), (115, 24, 60)),
    "g_hubs":     (hubs,     (-122, -34, 2), (122, 16, 60)),
    "g_cranks":   (cranks,   (-52, -64, 22), (52, -40, 32)),
}
if __name__ == "__main__":
    only = os.environ.get("ONLY")
    stats = {}
    for name, (f, lo, hi) in parts.items():
        if only and name not in only.split(","):
            continue
        t = time.time()
        step = STEP if not name.startswith("g_") else max(STEP, 0.5)
        m = mesh(f, lo, hi, step)
        m.export(f"{OUT}/{name}.stl")
        stats[name] = dict(watertight=bool(m.is_watertight), bodies=len(m.split(only_watertight=False)),
                           vol_cm3=round(float(m.volume) / 1000, 1), faces=len(m.faces),
                           bounds=np.round(m.bounds, 1).tolist(), sec=round(time.time() - t, 1))
        print(name, stats[name], flush=True)
    json.dump(stats, open(f"{OUT}/stats.json", "w"), indent=1)
    import ezdxf
    for nm, g2 in (("chassis_plate", plate2d.difference(unary_union(plate_holes))), ("top_brace", brace2d)):
        doc = ezdxf.new()
        msp = doc.modelspace()
        for poly in getattr(g2, "geoms", [g2]):
            msp.add_lwpolyline(list(poly.exterior.coords), close=True)
            for r in poly.interiors:
                msp.add_lwpolyline(list(r.coords), close=True)
        doc.saveas(f"{OUT}/{nm}.dxf")
    print("dxf written; brace lightening windows:", len(getattr(light, "geoms", [light])))
