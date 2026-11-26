"""1:7 speedrun – FRONT MODULE v0.2 (organic)

Same interfaces as v0.1 (bearing seats, hinge-pin axes, deck plane, steering posts,
splitter holes, lap joint) – but built as slender ribs, round bosses and smooth blends.
Axes: X left/right, Y forward (+Y front), Z up, z=0 floor underside, origin = diff axis (x,y).
ALL DONOR DIMENSIONS ARE PLACEHOLDERS – measure the Limitless V2 parts.

usage: python3 front_module_v02.py [step_mm] [outdir]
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

# ------------------------------------------------ interfaces (same as v0.1)
AX_Z = 35.0                      # diff + input axis height
W_IN, W_OUT = 30.0, 38.0         # diff bearing wall (inner span 60)
BRG_R, BRG_W, SH_R = 12.0, 5.0, 9.0
IN_BRG_R, IN_BRG_W, IN_CLR_R = 8.0, 5.0, 5.0
IN_BRG_Y = (-38.0, -58.0)
PIN_R = 2.0
PIL_Y = (20.0, 32.0)             # hinge-pin support length (arm gap 40)
LOW = (44.0, 10.0)               # lower pin (x, z)
UP = (50.0, 52.0)                # upper pin (x, z) -> top flush with deck
DECK_Z, DECK_T = 54.0, 3.0
STEER = (26.0, -50.0)
SPLIT = [(-24.0, 56.0), (0.0, 56.0), (24.0, 56.0)]
Y_REAR = -72.0
RING_X, RING_R, RING_W = 10.0, 28.0, 9.0
DIFF_R = 15.5

# ------------------------------------------------ style
SKIN = 2.0      # floor skin
RIB_H = 5.0     # rib / rim height
K = 3.0         # main blend radius

# deck screw positions (x>0 listed, mirrored in x)
SAD_Y = 36.0                     # upper-pin saddle screw, just beyond the pin end
DECK_SCREWS = [(UP[0], SAD_Y), (UP[0], -SAD_Y),               # pin saddles
               (39, 18), (39, -18),                           # deck-level arms
               (12, -38), (12, -58)]                          # input tower
GC_SCREWS = [(RING_X - 11, 24), (RING_X - 11, -24), (RING_X + 11, 24), (RING_X + 11, -24)]


def bez(p0, p1, p2, n=24):
    t = np.linspace(0, 1, n)[:, None]
    return [tuple(v) for v in ((1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2))]


def mirror_x2d(geom):
    return unary_union([geom, scale(geom, -1, 1, origin=(0, 0))])


def mirror_y2d(geom):
    return unary_union([geom, scale(geom, 1, -1, origin=(0, 0))])


def smooth2d(geom, close=6, open_=4):
    return geom.buffer(close, quad_segs=16).buffer(-close - open_, quad_segs=16).buffer(open_, quad_segs=16)


def strokes(lines, w):
    return unary_union([LineString(l).buffer(w / 2, quad_segs=12) for l in lines])


# =====================================================================  FLOOR
core = sbox(-40, Y_REAR, 40, 34)
lobes = mirror_x2d(mirror_y2d(Point(48, 26).buffer(11)))
nose = Polygon([(-37, 26), (37, 26), (32, 56), (22, 65), (0, 68), (-22, 65), (-32, 56)])
floor2d = smooth2d(unary_union([core, lobes, nose]), close=9, open_=5)
# keep the rear edge straight (interface to the centre module)
floor2d = floor2d.union(sbox(-36, Y_REAR, 36, Y_REAR + 8)).intersection(sbox(-100, Y_REAR, 100, 100))

rim2d = floor2d.difference(floor2d.buffer(-2.6))
front_lip2d = rim2d.intersection(sbox(-100, 50, 100, 100))

rib_lines = [
    bez((45, -27), (40, -46), STEER),           # rear leg foot -> steering boss
    bez(STEER, (18, -52), (13, -58)),           # steering -> tower rear foot
    bez(STEER, (32, -62), (37, -70)),           # steering -> rear corner
    bez((13, -58), (9, -66), (8, -71)),         # tower foot -> rear beam
    bez((35, -13), (22, -22), (14, -37)),       # diff boss foot -> tower front foot
    bez((45, 27), (38, 46), (24, 56)),          # front leg foot -> outer splitter boss
    bez((35, 13), (14, 34), (0, 55)),           # diff boss foot -> centre splitter boss
    [(0, 55), (0, 30)],                         # nose spine
]
ribs2d = mirror_x2d(strokes(rib_lines, 2.4)).intersection(floor2d)

floor = SU(1.5,
           prof(floor2d, "xy", 0, SKIN),
           prof(rim2d, "xy", 0, RIB_H - 0.5, re=1.0),
           prof(front_lip2d, "xy", 0, RIB_H + 1.5, re=1.2),
           prof(ribs2d, "xy", 0, RIB_H, re=1.0),
           box((-40, Y_REAR, 0), (40, Y_REAR + 6, 6), r=1.5))                   # rear cross beam
tongue = box((-36, Y_REAR - 12, 0), (36, Y_REAR + 1, 2.5), r=0.8)

# ======================================================  SIDE STRUCTURE (x>0, mirrored)
# diff bearing boss: U-shaped (open top), round below the axis, soft edges
boss2d = unary_union([Point(0, AX_Z).buffer(17), sbox(-17, AX_Z, 17, DECK_Z + 2)])
diff_boss = prof(boss2d, "yz", W_IN, W_OUT, re=2.5)
boss_feet = MY(rcone((34, 9, 23), (37, 21, 2.0), 3.2, 4.6))                 # splayed feet into the floor lobes
# pin supports: lower = closed bore, upper = open saddle (deck clamps the pin)
low_boss = MY(cyl("y", LOW, 5.5, PIL_Y[0], PIL_Y[1], re=1.5))
up_saddle = MY(cyl("y", UP, 5.2, PIL_Y[0], SAD_Y + 3.6, re=1.5))
# legs: tapered struts floor -> lower pin -> upper pin
leg_foot = MY(rcone((47, 26, 1.0), (LOW[0], 26, LOW[1]), 6.5, 5.0))
leg_strut = MY(rcone((LOW[0], 26, LOW[1]), (UP[0], 27, UP[1]), 4.6, 3.6))
# deck-level arm from each saddle sweeping into the diff boss cheek + diagonal brace
top_arm = MY(rcone((47, 30, 51.5), (34, 13, 50.5), 3.6, 4.4))
diag = MY(rcone((LOW[0], 27, 13), (35, 15, 40), 3.4, 3.0))
arm_screw = MY(cyl("z", DECK_SCREWS[2], 3.6, 46, DECK_Z + 2, re=1.0))

side = MX(SU(K, diff_boss, boss_feet, low_boss, up_saddle, leg_foot, leg_strut, top_arm, diag, arm_screw))

# ======================================================  INPUT TOWER (two ring frames)
ring2d = smooth2d(unary_union([Point(0, AX_Z).buffer(12.5),
                               Polygon([(-13, AX_Z), (13, AX_Z), (16, DECK_Z + 2), (-16, DECK_Z + 2)])]), 3, 1)
frames = U(*[prof(ring2d, "xz", yc - 4.5, yc + 4.5, re=1.2) for yc in IN_BRG_Y])
frame_feet = MX(U(*[rcone((8, yc, 26), (15, yc, 2), 3.0, 4.0) for yc in IN_BRG_Y]))
frame_ties = MX(capsule((9, IN_BRG_Y[0], 27), (9, IN_BRG_Y[1], 27), 2.4))
tower_screws = MX(U(*[cyl("z", p, 3.6, 45, DECK_Z + 2, re=1.0) for p in DECK_SCREWS[4:]]))
tower_arms = MX(rcone((14, -36, 51), (33, -14, 50.5), 3.2, 3.8))
tower = SU(K, frames, frame_feet, frame_ties, tower_screws, tower_arms)

# ======================================================  STEERING + SPLITTER BOSSES
steer_boss = MX(cyl("z", STEER, 6.5, 0, 13, re=1.5))
split_boss = U(*[cyl("z", p, 5.5, 0, 8, re=1.5) for p in SPLIT])

body = SU(K, floor, side, tower, steer_boss, split_boss)
body = U(body, tongue)

# front kick: underside of the nose curves up over the last ~10 mm
KICK_Y0, KICK_R = 57.0, 18.0
# region in front of y0, below the arc of a circle tangent to the floor at y0
kick_cut = lambda g: np.maximum(np.maximum(KICK_R - length(g.Y - KICK_Y0, g.Z - KICK_R), KICK_Y0 - g.Y), g.Z - KICK_R)

# trims: flat underside + flat deck plane
body = I(body, halfspace("z", 0, "above"), halfspace("z", DECK_Z, "below"))
body = D(body, kick_cut)

# ======================================================  FUNCTIONAL CUTS (exact)
cuts = [
    # diff bearing seat + shoulder, open to the top (U-slots)
    MX(cyl("x", (0, AX_Z), BRG_R, W_IN - 1, W_IN + BRG_W)),
    MX(box((W_IN - 1, -BRG_R, AX_Z), (W_IN + BRG_W, BRG_R, 70))),
    MX(cyl("x", (0, AX_Z), SH_R, W_IN + BRG_W - 0.01, 75)),
    MX(box((W_IN + BRG_W - 0.01, -SH_R, AX_Z), (75, SH_R, 70))),
    # clearances: diff case, ring gear, input shaft + pinion
    cyl("x", (0, AX_Z), DIFF_R + 1.0, -W_IN + 0.5, W_IN - 0.5),
    cyl("x", (0, AX_Z), RING_R + 1.5, RING_X - RING_W / 2 - 1.5, RING_X + RING_W / 2 + 1.5),
    cyl("y", (0, AX_Z), IN_CLR_R, -75, -22), box((-IN_CLR_R, -75, AX_Z), (IN_CLR_R, -22, 70)),
    cyl("y", (0, AX_Z), 9.0, -34, -18),
    *[cyl("y", (0, AX_Z), IN_BRG_R, yc - IN_BRG_W / 2, yc + IN_BRG_W / 2) for yc in IN_BRG_Y],
    *[box((-IN_BRG_R, yc - IN_BRG_W / 2, AX_Z), (IN_BRG_R, yc + IN_BRG_W / 2, 70)) for yc in IN_BRG_Y],
    # hinge pins: lower = bore (blind at rear) + keeper tap, upper = U-slot clamped by the deck
    MX(cyl("y", LOW, PIN_R, -PIL_Y[1] + 3, PIL_Y[1] + 1)),
    MX(cyl("y", (LOW[0], LOW[1] - 4.6), 1.25, PIL_Y[1] - 8, PIL_Y[1] + 1)),
    MX(cyl("y", UP, PIN_R, -PIL_Y[1] - 1, PIL_Y[1] + 1)), MX(box((UP[0] - PIN_R, -PIL_Y[1] - 1, UP[1]), (UP[0] + PIN_R, PIL_Y[1] + 1, 70))),
    # wishbone inner ends must swing freely between the pin supports
    MX(cyl("y", LOW, 6.8, -PIL_Y[0] + 0.4, PIL_Y[0] - 0.4)),
    MX(cyl("y", UP, 6.8, -PIL_Y[0] + 0.4, PIL_Y[0] - 0.4)),
    # deck screw taps (M3, 8 deep), steering post taps (M5)
    *[MX(cyl("z", p, 1.25, DECK_Z - 8, 70)) for p in DECK_SCREWS],
    MX(cyl("z", STEER, 2.1, 1.0, 20)),
    # splitter: M3 through + counterbore
    *[cyl("z", p, 1.6, -1, 20) for p in SPLIT], *[cyl("z", p, 3.1, 5.0, 20) for p in SPLIT],
    # lap joint: 2 dowels Ø4 + 2 M3
    MX(cyl("z", (20, Y_REAR - 6), 2.0, -1, 10)), MX(cyl("z", (30, Y_REAR - 6), 1.6, -1, 10)),
]
module = D(body, *cuts)

# ======================================================  CAPS (top-loaded, clamped by the deck)
CL = 0.1
diff_cap = MX(D(U(box((W_IN + CL, -BRG_R + CL, AX_Z), (W_IN + BRG_W, BRG_R - CL, DECK_Z + 0.1), r=0.5),
                  box((W_IN + BRG_W, -SH_R + CL, AX_Z), (W_OUT, SH_R - CL, DECK_Z + 0.1), r=0.5)),
                cyl("x", (0, AX_Z), BRG_R, W_IN - 1, W_IN + BRG_W), cyl("x", (0, AX_Z), SH_R, W_IN + BRG_W - 0.01, 50)))
in_cap_solid = SU(1.5,
                  *[box((-IN_BRG_R + CL, yc - IN_BRG_W / 2 + CL, AX_Z), (IN_BRG_R - CL, yc + IN_BRG_W / 2 - CL, DECK_Z + 0.1), r=0.5)
                    for yc in IN_BRG_Y],
                  *[box((-IN_CLR_R + CL, yc - 4.5, AX_Z), (IN_CLR_R - CL, yc + 4.5, DECK_Z + 0.1), r=0.5) for yc in IN_BRG_Y],
                  box((-IN_CLR_R + CL, IN_BRG_Y[1], 48), (IN_CLR_R - CL, IN_BRG_Y[0], DECK_Z + 0.1), r=1.0))
in_cap = D(I(in_cap_solid, halfspace("z", DECK_Z + 0.1, "below")),
           cyl("y", (0, AX_Z), IN_CLR_R + 0.2, -80, -20),
           *[cyl("y", (0, AX_Z), IN_BRG_R, yc - IN_BRG_W / 2, yc + IN_BRG_W / 2) for yc in IN_BRG_Y])

# ======================================================  CARBON DECK (2D)
deck_out = smooth2d(unary_union([sbox(-40, Y_REAR, 40, 34),
                                 mirror_x2d(mirror_y2d(Point(50, 29).buffer(12)))]), close=10, open_=5)
deck_out = deck_out.union(sbox(-36, Y_REAR, 36, Y_REAR + 8)).intersection(sbox(-100, Y_REAR, 100, 100))
notches = mirror_x2d(sbox(44.5, -19.5, 100, 19.5))
deck_out = deck_out.difference(notches).buffer(-2.5, quad_segs=16).buffer(2.5, quad_segs=16)
ring_win = sbox(RING_X - RING_W / 2 - 2, -RING_R - 2, RING_X + RING_W / 2 + 2, RING_R + 2).buffer(-3).buffer(3)
holes = [Point(x * s_, y).buffer(1.6, quad_segs=12) for (x, y) in DECK_SCREWS for s_ in (1, -1)]
holes += [Point(p).buffer(1.6, quad_segs=12) for p in GC_SCREWS]
holes += [Point(s_ * STEER[0], STEER[1]).buffer(2.6, quad_segs=12) for s_ in (1, -1)]


def top_footprint(z=53.6, step=0.25):
    """where the module (and caps) touch the deck: slice the SDF just under the deck plane"""
    from skimage.measure import find_contours
    xs, ys = np.arange(-66, 66, step), np.arange(-90, 72, step)
    g = Grid(xs, ys, np.array([z]))
    d = np.broadcast_to(U(module, diff_cap, in_cap)(g), (len(xs), len(ys), 1))[:, :, 0]
    polys = [Polygon(np.c_[xs[0] + c[:, 0] * step, ys[0] + c[:, 1] * step]).buffer(0)
             for c in find_contours(d, 0.0) if len(c) > 3]
    return unary_union(polys)


clamp = top_footprint()
free = deck_out.buffer(-5).difference(unary_union([h.buffer(4.5) for h in holes] +
                                                  [ring_win.buffer(5.5), clamp.buffer(2.5)]))
free = free.buffer(-3, quad_segs=16).buffer(3, quad_segs=16)
light = [p for p in getattr(free, "geoms", [free]) if p.area > 40]
deck2d = deck_out.difference(unary_union([ring_win, *holes, *light]))
deck = prof(deck2d, "xy", DECK_Z, DECK_Z + DECK_T, re=0.5)

# ======================================================  GEAR COVER (blister on the deck)
GZ = DECK_Z + DECK_T
gc_flange2d = sbox(RING_X - 16, -29, RING_X + 16, 29).buffer(-6).buffer(6)
gc = SU(3, ellipsoid((RING_X, 0, GZ), (14, 33, 11.5)), prof(gc_flange2d, "xy", GZ, GZ + 2.2, re=0.6))
gc = D(I(gc, halfspace("z", GZ, "above")),
       cyl("x", (0, AX_Z), RING_R + 2, RING_X - RING_W / 2 - 2.5, RING_X + RING_W / 2 + 2.5),
       ellipsoid((RING_X, 0, GZ), (11.5, 30.5, 9.0)),
       *[cyl("z", p, 1.6, GZ - 1, GZ + 20) for p in GC_SCREWS])

# ======================================================  GHOSTS (donor + future parts, render only)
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
arms = MX(U(SU(3, cyl("y", LOW, 4.6, -19.6, 19.6, re=1.0),
               rcone((LOW[0], 15, LOW[1]), LB, 4.0, 3.0), rcone((LOW[0], -15, LOW[1]), LB, 4.0, 3.0),
               capsule((74, 9, 10.5), (74, -9, 10.5), 2.2), sphere(LB, 6.5)),
            SU(3, cyl("y", UP, 4.2, -19.6, 19.6, re=1.0),
               rcone((UP[0], 15, UP[1]), UB, 3.6, 2.6), rcone((UP[0], -15, UP[1]), UB, 3.6, 2.6), sphere(UB, 6.0))))
hubs = MX(SU(4, rcone(LB, UB, 7.0, 6.5), cyl("x", (0, AX_Z), 12, 106, 116, re=2.0),
             rcone((108, 0, 30), (114, -26, 30), 5.0, 3.5)))
cranks = MX(I(rcone((STEER[0], STEER[1], 27), (44, -57, 27), 7.0, 3.8),
              lambda g: np.abs(g.Z - 27) - 3))
cranks = D(cranks, MX(cyl("z", STEER, 2.6, 0, 60)))

# ======================================================  BUILD
parts = {
    "module":     (module,    (-66, -88, -1), (66, 72, DECK_Z + 1)),
    "diff_caps":  (diff_cap,  (-40, -14, AX_Z - 1), (40, 14, DECK_Z + 1)),
    "input_cap":  (in_cap,    (-10, -64, AX_Z - 1), (10, -32, DECK_Z + 1)),
    "deck":       (deck,      (-66, -74, DECK_Z - 1), (66, 40, GZ + 1)),
    "gear_cover": (gc,        (-8, -36, GZ - 1), (28, 36, GZ + 15)),
    "g_steel":    (steel,     (-114, -115, 5), (114, 30, 65)),
    "g_bearings": (bearings,  (-40, -64, 20), (40, 14, 50)),
    "g_pins":     (pins,      (-56, -56, 6), (56, 36, GZ + 3)),
    "g_arms":     (arms,      (-115, -24, 3), (115, 24, 60)),
    "g_hubs":     (hubs,      (-122, -34, 2), (122, 10, 60)),
    "g_cranks":   (cranks,    (-52, -64, 22), (52, -40, 32)),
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
                       vol_cm3=round(m.volume / 1000, 1), faces=len(m.faces),
                       bounds=np.round(m.bounds, 1).tolist(), sec=round(time.time() - t, 1))
    print(name, stats[name], flush=True)

json.dump(stats, open(f"{OUT}/stats.json", "w"), indent=1)

# deck DXF for cutting
try:
    import ezdxf
    doc = ezdxf.new()
    msp = doc.modelspace()
    for poly in getattr(deck2d, "geoms", [deck2d]):
        msp.add_lwpolyline(list(poly.exterior.coords), close=True)
        for r in poly.interiors:
            msp.add_lwpolyline(list(r.coords), close=True)
    doc.saveas(f"{OUT}/top_deck.dxf")
    print("deck dxf: lightening cutouts", len(light), "holes", len(holes))
except Exception as e:
    print("dxf skipped", e)
