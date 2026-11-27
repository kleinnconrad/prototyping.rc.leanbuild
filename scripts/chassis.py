"""The two carbon plates that join the three modules: one chassis plate below, one top brace above.

Car coordinates: origin = centre of the spool, y forward; front axle at FRONT_Y, rear axle at REAR_Y.

top brace (3 mm): one plate from the front diff housing to the rear one, screwed to each module with the screws
    that also clamp its bearing caps (4 per module), 2 more into the motor plate and 4 through the servo mount.
    Rectangular openings over the two diffs, the spur gear and the servo; between the modules a frame with
    triangular windows.
chassis plate (4 mm): narrow at the axles (the lower wishbones droop past it), wider between them, with 45 deg
    tapers. M3 countersunk screws from below into every module.
"""
from shapely.geometry import Polygon, LineString, box as sbox
from shapely.affinity import translate, rotate
from shapely.ops import unary_union
from cqkit import *
import params as P
import centre as M, steering as S

YF, YR = P.FRONT_Y, P.REAR_Y


# ---------------------------------------------------------------- top brace
def _truss(y0, y1):
    """triangular windows in the frame between two modules: panels of about 40 mm, each split by one diagonal"""
    x, rim = P.BRACE_X - P.BRACE_RIM, P.BRACE_RIM
    n = max(1, round((y1 - y0 + rim) / 44.0))
    ln = (y1 - y0 - (n - 1) * rim) / n
    out = []
    for i in range(n):
        a = y0 + i * (ln + rim)
        d = [(-x - 9, a - 9 * ln / (2 * x)), (x + 9, a + ln + 9 * ln / (2 * x))]
        if i % 2:
            d = [(-d[0][0], d[0][1]), (-d[1][0], d[1][1])]
        g = sbox(-x, a, x, a + ln).difference(LineString(d).buffer(rim / 2, cap_style="flat"))
        out.append(g.buffer(-2, join_style="mitre").buffer(2, join_style="bevel"))
    return unary_union(out)


def brace_2d():
    """outline of the top brace with its openings"""
    ox, ex, oy, ny = P.BRACE_X, P.EAR_X, P.OUT_Y, P.CAV_Y - P.STEP
    q = [(ex, oy), (ex, ny), (ox, ny), (ox, -ny), (ex, -ny), (ex, -oy)]
    diff = Polygon(q + [(-x, y) for x, y in reversed(q)])                      # diff housing with its four ears
    yo, yi = M.O0 + 3.5, M.C0 - 2.0
    centre = unary_union([sbox(M.XL, yi, M.XR, yo), sbox(M.XC - 4.0, -yo, M.XR, yo), sbox(-M.XC, -yo, M.XR, -yi)])
    outline = unary_union([translate(diff, 0, YF), translate(diff, 0, YR), centre, sbox(-ox, YR, ox, YF)])
    outline = bevel2d(outline, 2.0, TRI)
    wx, wy = P.BRACE_WIN
    win = bevel2d(sbox(-wx, -wy, wx, wy), TRI, 0)                              # opening over a diff
    spur = bevel2d(sbox(-(ox - P.BRACE_RIM), -yi, M.XC - 4.0, yi), TRI, 0)     # ... over spur gear and pinion
    servo = bevel2d(sbox(-S.OPEN_X, S.OPEN_Y[0], S.OPEN_X, S.OPEN_Y[1]), S.OPEN_TRI, 0)     # ... for the servo
    y_servo = YF + S.OPEN_Y[0] - P.SERVO_MOUNT_BAR                             # rear end of the servo mount
    cuts = [translate(win, 0, YF), translate(win, 0, YR), spur, translate(servo, 0, YF),
            _truss(yo + P.BRACE_RIM, y_servo - P.BRACE_RIM),                   # centre section -> servo
            _truss(YR + oy + P.BRACE_RIM, -yo - P.BRACE_RIM)]                  # rear diff housing -> centre section
    return outline.difference(unary_union(cuts))


def brace_holes():
    """every screw through the top brace (M3)"""
    x, y = P.CAP_SCREWS[0]
    h = [(sx * x, yc + sy * y) for yc in (YF, YR) for sx in (1, -1) for sy in (1, -1)]      # diff bearing caps
    h += M.cap_screws() + list(P.MID_BRACE_SCREWS)                                           # spool caps, motor plate
    return h + [(x, YF + y) for x, y in S.mount_holes()]                                     # servo mount


def top_brace():
    z0, z1 = P.Z_TOP, P.Z_TOP + P.T_BRACE
    s = extrude2d(brace_2d(), z0, z1, 0.4)
    return s.cut(union(*[chole("z", p, P.SCREW_D / 2, z0, z1) for p in brace_holes()]))


# ---------------------------------------------------------------- chassis plate
def plate_2d():
    a, b, e, m = P.PLATE_X, P.PLATE_MID_X, YF + P.PLATE_END, P.PLATE_MID_Y
    t = m + (b - a)                                                            # end of the 45 deg taper
    q = [(a, e), (a, t), (b, m), (b, -m), (a, -t), (a, -e)]
    return bevel2d(Polygon(q + [(-x, y) for x, y in reversed(q)]), 5.0)


def plate_holes():
    """every countersunk screw from below (M3)"""
    x, y = P.BASE_SCREWS[0]
    h = [(sx * x, yc + sy * y) for yc in (YF, YR) for sx in (1, -1) for sy in (1, -1)]
    return h + list(P.MID_BASE_SCREWS)


def chassis_plate():
    s = extrude2d(plate_2d(), 0, P.T_PLATE, 0.4)
    d = P.SCREW_D * 1.9                                                        # 90 deg countersink, underside
    holes = [chole("z", p, P.SCREW_D / 2, 0, P.T_PLATE, ca=0).union(
        wp(cq.Solid.makeCone(d / 2, P.SCREW_D / 2, (d - P.SCREW_D) / 2, Vector(p[0], p[1], 0), AX["z"]))) for p in plate_holes()]
    return s.cut(union(*holes))


def section(shape, module):
    """the part of a plate (a Shape in car coordinates) that belongs to one module, in the coordinates the
    module is built in. Only for the checks and the renders of a single module."""
    y0, y1 = {"front": (P.SPLIT_Y, 400), "centre": (-P.SPLIT_Y, P.SPLIT_Y), "rear": (-400, -P.SPLIT_Y)}[module]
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


def write_all_dxf(folder):
    d = P.SCREW_D
    write_dxf(f"{folder}/top_brace.dxf", brace_2d(), [(x, y, d) for x, y in brace_holes()])
    write_dxf(f"{folder}/chassis_plate.dxf", plate_2d(), [(x, y, d) for x, y in plate_holes()])   # + countersinks
    write_dxf(f"{folder}/steering_plate.dxf", S.plate_2d(), S.plate_holes())
