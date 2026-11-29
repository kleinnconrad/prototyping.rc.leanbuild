"""The two carbon plates that join the three modules: one chassis plate below, one top brace above.

Car coordinates: origin = centre of the spool, y forward; front axle at FRONT_Y, rear axle at REAR_Y.

top brace (3 mm): one strip from the front diff housing to the rear one, as wide as the housings (it does not
    cover their ears), screwed to each module with the screws that also clamp its bearing caps (4 per module)
    and 2 more into the motor plate. It has openings only over the modules: over the two diffs and over the
    spur gear. Between the modules it is closed.
chassis plate (4 mm): as wide as the car over the tyres between the wheels; narrow at the axles, where wheels
    and lower wishbones move through its plane. A stabilising triangle in the inside corner of each wheel arch.
    M3 countersunk screws from below into every module, the steering posts, the servo mounts and the two battery
    trays (battery.py) on its outer ends. Each end meets
    a splitter (splitter.py), held by the aluminium mount on top of both.
"""
from shapely.geometry import Polygon, box as sbox
from shapely.affinity import translate, rotate, scale
from shapely.ops import unary_union
from cqkit import *
import params as P
import centre as M, steering as S, battery as BT

YF, YR = P.FRONT_Y, P.REAR_Y


# ---------------------------------------------------------------- top brace
def brace_2d():
    """outline of the top brace with its openings"""
    ox, oy = P.BRACE_X, P.OUT_Y
    yo, yi = M.O0 + 3.5, M.C0 - 2.0
    centre = unary_union([sbox(M.XL, yi, M.XR, yo), sbox(M.XC - 4.0, -yo, M.XR, yo), sbox(-M.XC, -yo, M.XR, -yi)])
    centre = scale(centre, 1, P.SF, origin=(0, 0))                             # spool coordinates -> car
    # one strip from the front face of the front diff housing to the rear face of the rear one. It covers the
    # housings, not their ears (Conrad): every screw of the brace sits inside the strip.
    outline = unary_union([centre, sbox(-ox, YR - oy, ox, YF + oy)])
    outline = bevel2d(outline, 2.0, TRI)
    wx, wy = P.BRACE_WIN
    win = bevel2d(sbox(-wx, -wy, wx, wy), TRI, 0)                              # opening over a diff
    spur = bevel2d(sbox(-(ox - P.BRACE_RIM), -yi, M.XC - 4.0, yi), TRI, 0)     # ... over spur gear and pinion
    cuts = [translate(win, 0, YF), translate(win, 0, YR), spur]
    return outline.difference(unary_union(cuts))


def brace_holes():
    """every screw through the top brace (M3)"""
    x, y = P.CAP_SCREWS[0]
    h = [(sx * x, yc + sy * y) for yc in (YF, YR) for sx in (1, -1) for sy in (1, -1)]      # diff bearing caps
    return h + M.cap_screws() + P.car_xy(P.MID_BRACE_SCREWS)                                 # spool caps, motor plate


def top_brace():
    z0, z1 = P.Z_TOP, P.Z_TOP + P.T_BRACE
    s = extrude2d(brace_2d(), z0, z1, 0.4)
    return s.cut(union(*[chole("z", p, P.SCREW_D / 2, z0, z1) for p in brace_holes()]))


# ---------------------------------------------------------------- chassis plate
def plate_2d():
    """narrow at the axles, full width between the wheels; a triangle in the inside corner of each wheel arch"""
    a, b, t = P.PLATE_X, P.PLATE_MID_X, P.PLATE_TRI
    ef, er = YF + P.PLATE_END, YR - P.PLATE_END                                # the ends: where the splitters begin
    yf, yr = YF - P.PLATE_ARCH_F, YR + P.PLATE_ARCH_R
    q = [(a, ef), (a, yf + t), (a + t, yf), (b, yf), (b, yr), (a + t, yr), (a, yr - t), (a, er)]
    return bevel2d(Polygon(q + [(-x, y) for x, y in reversed(q)]), 5.0)


def plate_holes():
    """every countersunk screw from below (M3)"""
    x, y = P.BASE_SCREWS[0]
    h = [(sx * x, yc + sy * y) for yc in (YF, YR) for sx in (1, -1) for sy in (1, -1)]      # diff housings
    h += P.car_xy(P.MID_BASE_SCREWS)                                                         # spool housing
    x, y = P.MOUNT_SCREWS[0]
    h += [(sx * x, yc) for yc in (YF + y, YR - y) for sx in (1, -1)]                         # splitter mounts
    h += [(x, YF + y) for x, y in S.chassis_holes()]                                         # steering posts, servo mounts
    return h + BT.car_holes()                                                                # battery trays


def chassis_plate():
    s = extrude2d(plate_2d(), 0, P.T_PLATE, 0.4)
    return s.cut(union(*[sunk_hole(p, P.T_PLATE, P.SCREW_D) for p in plate_holes()]))


def section(shape, module):
    """the part of a plate (a Shape in car coordinates) that belongs to one module, in the coordinates the
    module is built in. Only for the checks and the renders of a single module."""
    y0, y1 = {"front": (P.FRONT_SPLIT_Y, 400), "centre": (-P.MODULE_SPLIT_Y, P.MODULE_SPLIT_Y),
              "rear": (-400, -P.MODULE_SPLIT_Y)}[module]
    piece = shape.intersect(solid(box(-200, 200, y0, y1, -1, 100)))
    if module == "front":
        return piece.moved(T(0, -YF, 0))
    if module == "rear":                              # the rear section is built in front coordinates and turned
        return piece.moved(R("z", 180) * T(0, -YR, 0))
    return piece


# ---------------------------------------------------------------- DXF
def write_dxf(path, outline, holes):
    """2D cutting outline: outline (shapely polygon with openings) + round holes [(x, y, diameter)]"""
    import ezdxf
    doc = ezdxf.new()
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    for poly in getattr(outline, "geoms", [outline]):
        msp.add_lwpolyline(list(poly.exterior.coords)[:-1], close=True)
        for r in poly.interiors:
            msp.add_lwpolyline(list(r.coords)[:-1], close=True)
    for x, y, d in holes:
        msp.add_circle((x, y), d / 2)
    doc.saveas(path)
