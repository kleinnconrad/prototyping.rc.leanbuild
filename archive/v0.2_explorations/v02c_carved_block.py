"""1:7 speedrun – FRONT MODULE v0.2 (technical)

Same interfaces as v0.1 (bearing seats, hinge-pin axes, deck plane, steering posts,
splitter holes, lap joint). Technical, machinable language:
  * 2.5D profiles on the three main axes only (3-axis CNC: top, side and front setups)
  * inside corners R3 (Ø6 end mill), floor-to-wall fillets ~R1.5, edge breaks 0.6
  * triangulated pockets / windows, gussets at every wall-to-floor junction
  * open around the diff: big deck window, arch windows in the bearing walls, open ring guard
Axes: X left/right, Y forward (+Y front), Z up, z=0 floor underside, origin = diff axis (x,y).
ALL DONOR DIMENSIONS ARE PLACEHOLDERS – measure the Limitless V2 parts.

usage: python3 front_module_v02.py [step_mm] [outdir]
"""
import sys, os, time, json
import numpy as np
from shapely.geometry import Point, Polygon, LineString, MultiPoint, box as sbox
from shapely.ops import unary_union
from shapely.affinity import scale
from sdflib import *

STEP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.4
OUT = sys.argv[2] if len(sys.argv) > 2 else "out"
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------ interfaces (same as v0.1)
AX_Z = 35.0
W_IN, W_OUT = 30.0, 38.0
BRG_R, BRG_W, SH_R = 12.0, 5.0, 9.0
IN_BRG_R, IN_BRG_W, IN_CLR_R = 8.0, 5.0, 5.0
IN_BRG_Y = (-38.0, -58.0)
TW_Y = (-62.0, -34.0)
PIN_R = 2.0
PIL_Y = (20.0, 32.0)
LOW = (44.0, 10.0)
UP = (50.0, 52.0)
DECK_Z, DECK_T = 54.0, 3.0
STEER = (26.0, -50.0)
SPLIT = [(-24.0, 56.0), (0.0, 56.0), (24.0, 56.0)]
Y_REAR = -72.0
RING_X, RING_R, RING_W = 10.0, 28.0, 9.0
DIFF_R = 15.5

# ------------------------------------------------ machining style
R_IN = 3.0        # inside corner radius (end mill Ø6)
FIL = 1.6         # blend at wall/floor junctions
EB = 0.6          # edge break
FLOOR_T = 6.0     # floor stock, pocketed down to SKIN
SKIN = 2.0
RIB = 3.0

# deck screws (x>0, mirrored)
DECK_SCREWS = [(41, 26), (56, 26), (41, -26), (56, -26),       # pivot supports, both sides of the upper pin
               (34, 16), (34, -16),                             # bearing wall cheeks
               (12.5, -38), (12.5, -58),                        # input tower
               (18, 33),                                        # front crossbeam
               (28, -69)]                                       # rear wall
GUARD_SCREWS = [(RING_X - 6, 32.5), (RING_X + 6, 32.5), (RING_X - 6, -32.5), (RING_X + 6, -32.5)]


def mx2(g):
    return unary_union([g, scale(g, -1, 1, origin=(0, 0))])


def my2(g):
    return unary_union([g, scale(g, 1, -1, origin=(0, 0))])


def radius(g, r_out=R_IN, r_in=R_IN):
    """round convex corners with r_out and concave corners with r_in (machined look)"""
    g = g.buffer(-r_out, quad_segs=12, join_style="mitre").buffer(r_out, quad_segs=12)
    return g.buffer(r_in, quad_segs=12, join_style="mitre").buffer(-r_in, quad_segs=12)


def strokes(lines, w):
    return unary_union([LineString(l).buffer(w / 2, cap_style="flat", join_style="mitre") for l in lines])


def pockets(region, keep, r=R_IN, min_area=30):
    """machinable pockets: region minus keep, corners R r, tiny bits dropped"""
    p = region.difference(keep).buffer(-r, quad_segs=12).buffer(r, quad_segs=12)
    return unary_union([q for q in getattr(p, "geoms", [p]) if q.area > min_area])


# =====================================================================  THE BLOCK
WALL = 4.0          # perimeter wall
POCKET_Z = 2.5      # pocket floor (= floor skin)
E = radius(mx2(Polygon([(0, Y_REAR), (40, Y_REAR), (60, -44), (60, 36), (44, 52), (32, 66), (24, 70), (0, 70)])), 4, 4)
sil = radius(Polygon([(Y_REAR - 1, -5), (Y_REAR - 1, DECK_Z + 5), (36, DECK_Z + 5), (36, DECK_Z),
                      (58, 12), (66, 9), (71, 6), (71, -5)]), 4, 6)          # wedge nose
block = I(prof(E, "xy", 0, DECK_Z + 2, re=EB), prof(sil, "yz", -80, 80))

# =====================================================================  POCKETS FROM THE TOP
keep = unary_union([
    mx2(sbox(W_IN, -20, W_OUT, 20)),                       # bearing walls
    mx2(my2(sbox(W_IN, PIL_Y[0], 70, PIL_Y[1]))),          # pivot supports
    sbox(-70, 30, 70, 36),                                 # front crossbeam
    sbox(-17, Y_REAR - 2, 17, TW_Y[1]),                    # input tower, tied into the rear wall
    *[Point(s_ * x, y).buffer(4.0) for (x, y) in DECK_SCREWS[8:] for s_ in (1, -1)],   # screw bosses in thin walls
    *[Point(p).buffer(3.5) for p in GUARD_SCREWS[:2]],
])
islands = [(mx2(Point(STEER).buffer(6.5)), 13.0), (unary_union([Point(p).buffer(6.0) for p in SPLIT]), 8.0)]
pocket2d = E.buffer(-WALL, join_style="mitre").difference(keep)
pocket2d = unary_union([q for q in getattr(pocket2d, "geoms", [pocket2d]) if q.area > 40])
pocket2d = radius(pocket2d, R_IN, 1.0)
isl_all = unary_union([i for i, _ in islands])
top_pockets = [prof(pocket2d.difference(isl_all), "xy", POCKET_Z, 90, re=1.5)]
top_pockets += [prof(i.buffer(0.6).intersection(pocket2d.buffer(0.6)), "xy", h, 90, re=1.0) for i, h in islands]
# wishbone / CVD bays between the pivot supports (floor stays, 2 mm)
bays = prof(radius(mx2(sbox(W_OUT, -19.5, 90, 19.5)), R_IN, 1.0), "xy", 2.0, 90, re=1.5)

# =====================================================================  WINDOWS THROUGH THE WALLS
# bearing walls: arch windows under the bearing, split by a centre post -> diff visible from the side
arch = sbox(-15, 5, 15, 40).difference(Point(0, AX_Z).buffer(BRG_R + 5.5)).difference(sbox(-1.75, 0, 1.75, 60))
arch = pockets(arch.intersection(sbox(-15, 5, 15, 30)), Polygon(), r=2.5, min_area=10)
win_wall = prof(arch, "yz", W_IN - 1, W_OUT + 1)
# pivot supports: truss windows (outer strut 4.5, inner column 4.5, diagonal lower pin -> top)
COL, X_STRUT = W_IN + 4.5, 60 - 4.5
win = Polygon([(COL, POCKET_Z + 4), (X_STRUT, POCKET_Z + 4), (X_STRUT, 45.5), (COL, 45.5)])
win = (win.difference(Point(LOW).buffer(10.0, quad_segs=16)).difference(Point(UP).buffer(8.5, quad_segs=16))
       .difference(LineString([LOW, (COL, 47)]).buffer(2.0, cap_style="flat"))
       .difference(LineString([LOW, (X_STRUT, 47)]).buffer(2.0, cap_style="flat")))
win_piv = MY(prof(pockets(win, Polygon(), r=2.5, min_area=12), "xz", PIL_Y[0] - 1, PIL_Y[1] + 1))
# front crossbeam: big window -> diff visible from the front
win_front = prof(radius(sbox(-21, 9, 21, 43), 6, 6), "xz", 29, 37)
# input tower: between the bearings (through x) and under the shaft (through y)
win_tw_x = prof(radius(sbox(-54, 8, -42, 47), 3, 3), "yz", -17.5, 17.5)
win_tw_y = prof(radius(Polygon([(-11.5, 4.5), (11.5, 4.5), (0, 21.5)]), 2.5, 2.5), "xz", TW_Y[0], TW_Y[1] + 1)
# rear side walls: windows for the toe links
win_steer = prof(radius(sbox(-66, 14, -36, 46), 4, 4), "yz", 36, 80)
# rear wall: windows left/right of the tower (bellcranks visible), tower opened between rear plate and rear wall
win_rear = prof(mx2(radius(sbox(20, 8, 36, 46), 4, 4)), "xz", Y_REAR - 2, Y_REAR + WALL + 1)
win_tw_r = prof(radius(sbox(-68.5, 8, -62.5, 46), 2.5, 2.5), "yz", -17.5, 17.5)
# front side walls (in front of the pivots): lightening windows + lower-pin access bores
win_fside = prof(radius(sbox(38, 7, 48, 26), 3, 3), "yz", 36, 80)
pin_access = cyl("y", LOW, 2.4, 35, 80)

body = D(block, *top_pockets, bays, MX(win_wall), MX(win_piv), win_front, win_tw_x, win_tw_y, MX(win_steer),
         win_rear, win_tw_r, MX(win_fside), MX(pin_access))
body = U(body, box((-40, Y_REAR - 12, 0), (40, Y_REAR + 1, 3.0), r=0.6))         # lap-joint tongue
kick = lambda g: (g.Z - 3.0 * (g.Y - 62.0) / 9.0)                                 # nose underside kick
body = I(body, halfspace("z", 0, "above"), halfspace("z", DECK_Z, "below"))
body = D(body, I(kick, halfspace("y", 62.0, "above")))

# =====================================================================  FUNCTIONAL CUTS (exact)
cuts = [
    MX(cyl("x", (0, AX_Z), BRG_R, W_IN - 1, W_IN + BRG_W)),
    MX(box((W_IN - 1, -BRG_R, AX_Z), (W_IN + BRG_W, BRG_R, 70))),
    MX(cyl("x", (0, AX_Z), SH_R, W_IN + BRG_W - 0.01, 75)),
    MX(box((W_IN + BRG_W - 0.01, -SH_R, AX_Z), (75, SH_R, 70))),
    cyl("x", (0, AX_Z), DIFF_R + 1.0, -W_IN + 0.5, W_IN - 0.5),
    cyl("x", (0, AX_Z), RING_R + 1.5, RING_X - RING_W / 2 - 1.5, RING_X + RING_W / 2 + 1.5),
    cyl("y", (0, AX_Z), IN_CLR_R, -75, -22), box((-IN_CLR_R, -75, AX_Z), (IN_CLR_R, -22, 70)),
    cyl("y", (0, AX_Z), 9.0, -34, -18),
    cyl("y", (0, AX_Z), 10.5, -95, -63.5), box((-10.5, -95, AX_Z), (10.5, -63.5, 70)),
    *[cyl("y", (0, AX_Z), IN_BRG_R, yc - IN_BRG_W / 2, yc + IN_BRG_W / 2) for yc in IN_BRG_Y],
    *[box((-IN_BRG_R, yc - IN_BRG_W / 2, AX_Z), (IN_BRG_R, yc + IN_BRG_W / 2, 70)) for yc in IN_BRG_Y],
    MX(cyl("y", LOW, PIN_R, -PIL_Y[1] + 3, 37)),                                  # lower pin, blind at rear, enters at crossbeam face
    MX(cyl("y", (LOW[0] + 4, LOW[1]), 1.25, 28, 37)),                             # keeper M3 on the crossbeam face
    MX(cyl("y", UP, PIN_R, -40, 40)), MX(box((UP[0] - PIN_R, -40, UP[1]), (UP[0] + PIN_R, 40, 70))),
    MX(cyl("y", LOW, 6.8, -PIL_Y[0] + 0.4, PIL_Y[0] - 0.4)),                       # wishbone swing
    MX(cyl("y", UP, 6.8, -PIL_Y[0] + 0.4, PIL_Y[0] - 0.4)),
    *[MX(cyl("z", p, 1.25, DECK_Z - 8, 70)) for p in DECK_SCREWS],
    MX(cyl("z", STEER, 2.1, 1.0, 20)),
    *[cyl("z", p, 1.6, -1, 20) for p in SPLIT], *[cyl("z", p, 3.1, 4.0, 20) for p in SPLIT],
    MX(cyl("z", (22, Y_REAR - 6), 2.0, -1, 10)), MX(cyl("z", (32, Y_REAR - 6), 1.6, -1, 10)),
]
module = D(body, *cuts)

# =====================================================================  CAPS (top-loaded, clamped by the deck)
CL = 0.1
diff_cap = MX(D(U(box((W_IN + CL, -BRG_R + CL, AX_Z), (W_IN + BRG_W, BRG_R - CL, DECK_Z + 0.1), r=0.5),
                  box((W_IN + BRG_W, -SH_R + CL, AX_Z), (W_OUT, SH_R - CL, DECK_Z + 0.1), r=0.5)),
                cyl("x", (0, AX_Z), BRG_R, W_IN - 1, W_IN + BRG_W), cyl("x", (0, AX_Z), SH_R, W_IN + BRG_W - 0.01, 50)))
in_cap = D(U(box((-IN_CLR_R + CL, TW_Y[0], AX_Z), (IN_CLR_R - CL, TW_Y[1], DECK_Z + 0.1), r=0.5),
             *[box((-IN_BRG_R + CL, yc - IN_BRG_W / 2 + CL, AX_Z), (IN_BRG_R - CL, yc + IN_BRG_W / 2 - CL, DECK_Z + 0.1), r=0.5)
               for yc in IN_BRG_Y]),
           cyl("y", (0, AX_Z), IN_CLR_R + 0.2, -80, -20),
           *[cyl("y", (0, AX_Z), IN_BRG_R, yc - IN_BRG_W / 2, yc + IN_BRG_W / 2) for yc in IN_BRG_Y])

# =====================================================================  CARBON DECK (2D)
deck_out = radius(E.intersection(sbox(-99, Y_REAR, 99, 36)).difference(mx2(sbox(44.5, -19.5, 99, 19.5))), 4, R_IN)
diff_win = radius(sbox(-24, -22, 24, 24), 6, 6)
holes = [Point(x * s_, y).buffer(1.6, quad_segs=12) for (x, y) in DECK_SCREWS for s_ in (1, -1)]
holes += [Point(p).buffer(1.6, quad_segs=12) for p in GUARD_SCREWS]
holes += [Point(s_ * STEER[0], STEER[1]).buffer(2.6, quad_segs=12) for s_ in (1, -1)]


def top_footprint(z=53.6, step=0.25):
    """where module and caps touch the deck: slice the SDF just under the deck plane"""
    from skimage.measure import find_contours
    xs, ys = np.arange(-66, 66, step), np.arange(-90, 72, step)
    g = Grid(xs, ys, np.array([z]))
    d = np.broadcast_to(U(module, diff_cap, in_cap)(g), (len(xs), len(ys), 1))[:, :, 0]
    polys = [Polygon(np.c_[xs[0] + c[:, 0] * step, ys[0] + c[:, 1] * step]).buffer(0)
             for c in find_contours(d, 0.0) if len(c) > 3]
    return unary_union(polys)


clamp = top_footprint()
free = deck_out.buffer(-5, join_style="mitre").difference(
    unary_union([h.buffer(4.5) for h in holes] + [diff_win.buffer(6), clamp.buffer(2.5)]))
free = unary_union([q.simplify(1.5) for q in getattr(free, "geoms", [free])])
light = pockets(free, Polygon(), r=R_IN, min_area=40)
deck2d = deck_out.difference(unary_union([diff_win, light, *holes]))
deck = prof(deck2d, "xy", DECK_Z, DECK_Z + DECK_T, re=0.5)

# =====================================================================  RING GUARD (open hoop over the ring gear)
GZ = DECK_Z + DECK_T
hoop2d = Point(0, AX_Z).buffer(33.5).difference(Point(0, AX_Z).buffer(30.5)).intersection(sbox(-99, GZ, 99, 99))
pads2d = my2(radius(sbox(RING_X - 12, 24, RING_X + 12, 36), 3, 3))
guard = SU(1.5, prof(hoop2d, "yz", RING_X - 7, RING_X + 7, re=0.6), prof(pads2d, "xy", GZ, GZ + 3, re=0.6))
guard = D(I(guard, halfspace("z", GZ, "above")),
          prof(my2(radius(sbox(RING_X - 3.5, 4, RING_X + 3.5, 14), 2.5, 2.5)), "xy", GZ + 4, GZ + 20),  # viewing slots
          *[cyl("z", p, 1.6, GZ - 1, GZ + 10) for p in GUARD_SCREWS])

# =====================================================================  GHOSTS (donor + future parts, render only)
ring_gear = I(lambda g: length(g.Y, g.Z - AX_Z) - (RING_R - (g.X - (RING_X - RING_W / 2)) * 0.55),
              lambda g: np.abs(g.X - RING_X) - RING_W / 2)
steel = U(cyl("x", (0, AX_Z), DIFF_R, -W_IN + 0.2, W_IN - 0.2, re=1.5),
          MX(cyl("x", (0, AX_Z), 7.0, W_IN, 46, re=1.0)),
          ring_gear,
          cyl("y", (0, AX_Z), 4.0, -68, -22), cyl("y", (0, AX_Z), 7.0, -29, -21, re=1.0),
          cyl("y", (0, AX_Z), 9.0, -80, -67, re=1.5), cyl("y", (0, AX_Z), 3.5, -112, -79),
          MX(U(cyl("x", (0, AX_Z), 4.0, 44, 100), cyl("x", (0, AX_Z), 9.5, 100, 110, re=3))))
bearings = U(MX(D(cyl("x", (0, AX_Z), BRG_R - 0.1, W_IN, W_IN + BRG_W), cyl("x", (0, AX_Z), 8.5, 0, 50))),
             *[D(cyl("y", (0, AX_Z), IN_BRG_R - 0.1, yc - IN_BRG_W / 2, yc + IN_BRG_W / 2), cyl("y", (0, AX_Z), 4.2, -90, 0))
               for yc in IN_BRG_Y])
pins = MX(U(cyl("y", LOW, PIN_R - 0.05, -PIL_Y[1] + 3, PIL_Y[1], re=0.3),
            cyl("y", UP, PIN_R - 0.05, -PIL_Y[1], PIL_Y[1], re=0.3),
            cyl("z", STEER, 2.5, 13, GZ + 1.5, re=0.4)))
LB, UB = (106, 0, 11), (98, 0, 51)
arms = MX(U(SU(2, cyl("y", LOW, 4.6, -19.6, 19.6, re=1.0),
               rcone((LOW[0], 15, LOW[1]), LB, 3.8, 3.0), rcone((LOW[0], -15, LOW[1]), LB, 3.8, 3.0),
               capsule((74, 8, 10.5), (74, -8, 10.5), 2.2), sphere(LB, 6.5)),
            SU(2, cyl("y", UP, 4.2, -19.6, 19.6, re=1.0),
               rcone((UP[0], 15, UP[1]), UB, 3.4, 2.6), rcone((UP[0], -15, UP[1]), UB, 3.4, 2.6), sphere(UB, 6.0))))
hubs = MX(SU(3, rcone(LB, UB, 7.0, 6.5), cyl("x", (0, AX_Z), 12, 106, 116, re=2.0),
             rcone((108, 0, 30), (114, -26, 30), 5.0, 3.5)))
cranks = MX(D(I(rcone((STEER[0], STEER[1], 27), (44, -57, 27), 7.0, 3.8), lambda g: np.abs(g.Z - 27) - 3),
              cyl("z", STEER, 2.6, 0, 60)))

# =====================================================================  BUILD
parts = {
    "module":     (module,   (-66, -88, -1), (66, 72, DECK_Z + 1)),
    "diff_caps":  (diff_cap, (-40, -14, AX_Z - 1), (40, 14, DECK_Z + 1)),
    "input_cap":  (in_cap,   (-10, -68, AX_Z - 1), (10, -28, DECK_Z + 1)),
    "deck":       (deck,     (-66, -74, DECK_Z - 1), (66, 40, GZ + 1)),
    "ring_guard": (guard,    (-6, -40, GZ - 1), (26, 40, GZ + 14)),
    "g_steel":    (steel,    (-114, -115, 5), (114, 30, 65)),
    "g_bearings": (bearings, (-40, -64, 20), (40, 14, 50)),
    "g_pins":     (pins,     (-56, -56, 6), (56, 36, GZ + 3)),
    "g_arms":     (arms,     (-115, -24, 3), (115, 24, 60)),
    "g_hubs":     (hubs,     (-122, -34, 2), (122, 16, 60)),
    "g_cranks":   (cranks,   (-52, -64, 22), (52, -40, 32)),
}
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
doc = ezdxf.new()
msp = doc.modelspace()
for poly in getattr(deck2d, "geoms", [deck2d]):
    msp.add_lwpolyline(list(poly.exterior.coords), close=True)
    for r in poly.interiors:
        msp.add_lwpolyline(list(r.coords), close=True)
doc.saveas(f"{OUT}/top_deck.dxf")
print("deck dxf: lightening windows", len(getattr(light, "geoms", [light])), "holes", len(holes))
