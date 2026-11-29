"""Battery trays (MJF PA12): Conrad's speedrun battery tray (prototyping.rc.speedrun, RC-SR-BT), built here by the
principles of this car. Two of them, one on each side, on the outer ends of the wide chassis plate, pushed forward
to the front wheel arches; the same part left and right (it is symmetric).

- a floor on the chassis plate, with an end stop at each end of the battery and a low side wall along each side,
- two velcro straps: over the battery, down through a slot beside it on each side and through a channel under the
  floor (the straps are laid into the channels before the tray is screwed on),
- windows in the floor between straps and end stops, and between the straps,
- four M3 countersunk screws from below, through the chassis plate into blind holes in the end stops,
- chamfered edges, a small stabilising triangle in every inside corner of the pocket.
Tray coordinates: origin = middle of the tray on the top face of the chassis plate, y along the car, z up.
"""
from shapely.geometry import Polygon
from cqkit import *
import params as P

BL, BW, BH, BR = P.BATT
C = P.BATT_CLEAR
PY, PX = BL / 2 + C, BW / 2 + C                     # pocket: half length, half width          69.5 / 23.5
F = P.TRAY_FLOOR
WT, WH = P.TRAY_WALL
SL, SH, SM = P.TRAY_STOP
SW, SLOT_L, SLOT_W, CH_D, S_DIST, S_T = P.TRAY_STRAP
OX = PX + WT                                        # outer side of the walls                  25.5
OY = PY + SL                                        # ends of the tray                        77
EX = BW / 2 - 0.5 + SLOT_W + P.TRAY_EAR             # outer edge of the ears                    28.5
STRAPS = (-S_DIST / 2, S_DIST / 2)
EAR = SLOT_L / 2 + P.TRAY_EAR                       # half length of an ear (and of the gap in the walls)


def holes():
    """(x, y) of the four blind holes = the countersunk screws through the chassis plate"""
    hy = OY - SM
    return [(sx * P.TRAY_HOLE[2], sy * hy) for sx in (1, -1) for sy in (1, -1)]


def _window(x0, x1, y0, y1, c):
    return Polygon([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)])


def _wire(g, z):
    return cq.Wire.makePolygon([Vector(x, y, z) for x, y in list(g.exterior.coords)[:-1]], close=True)


def _flared(g, z0, z1, c0=0.4, c1=0.4):
    """cutter for an opening through z0..z1 with the outline g: its mouths flare by c0 / c1 (45 deg), so the edges
    of the opening come out chamfered"""
    s = extrude2d(g, z0 - 1, z1 + 1)
    for z, c, d in ((z0, c0, 1), (z1, c1, -1)):
        if c:
            big = g.buffer(c, join_style="mitre")
            s = s.union(wp(cq.Solid.makeLoft([_wire(big, z - d * 0.01), _wire(g, z + d * c)], True)))
    return s


def tray():
    t = P.TRAY_TRI
    parts = [chbox(-OX, OX, -OY, OY, 0, F)]                                     # floor
    for sy in (1, -1):
        parts.append(chbox(-OX, OX, *sorted((sy * PY, sy * OY)), 0, F + SH))     # end stops
        parts.append(tri_prism("x", (sy * PY, F), (-sy, 1), t, -PX, PX))         # triangle: stop <-> floor
    for sx in (1, -1):
        x0, x1 = sorted((sx * PX, sx * OX))
        ys = [-PY] + [y for s in STRAPS for y in (s - EAR, s + EAR)] + [PY]   # the walls stop at the straps
        for ya, yb in zip(ys[0::2], ys[1::2]):
            parts.append(chbox(x0, x1, ya - (ya == -PY), yb + (yb == PY), 0, F + WH))   # side wall (into the stops)
            parts.append(tri_prism("y", (sx * PX, F), (-sx, 1), t, ya, yb, ends=""))   # triangle: wall <-> floor
        for s in STRAPS:
            for sy in (1, -1):                                                 # triangle: wall end <-> floor
                parts.append(tri_prism("x", (s + sy * EAR, F), (-sy, 1), t, *sorted((sx * PX, sx * OX)), ends=""))
        for sy in (1, -1):
            parts.append(tri_prism("z", (sx * PX, sy * PY), (-sx, -sy), t, F, F + WH))   # triangle: wall <-> stop
        for s in STRAPS:
            e0, e1 = sorted((sx * OX, sx * EX))
            e0, e1 = sorted((sx * (OX - 1), sx * EX))
            parts.append(chbox(e0, e1, s - EAR, s + EAR, 0, F))               # ear beside the slot (into the floor)
            for sy in (1, -1):
                parts.append(tri_prism("z", (sx * OX, s + sy * EAR), (sx, sy), t, 0, F, ends="b"))   # ear <-> side
    s = union(*parts)
    wx, wd, wc = P.TRAY_WIN
    cuts = []
    for st in STRAPS:
        y0, y1, m = st - SLOT_L / 2, st + SLOT_L / 2, 0.4                        # strap channel under the floor:
        cuts.append(prism("yz", [(y0 - m - 1, -1), (y1 + m + 1, -1), (y1, m), (y1, CH_D - t), (y1 - t, CH_D),
                                 (y0 + t, CH_D), (y0, CH_D - t), (y0, m)], -EX - 1, EX + 1))   # mouth broken, roof triangles
        for sx in (1, -1):                                                       # its ends in the outer faces broken
            cuts.append(frustum("x", (st, CH_D / 2 - 0.5), (SLOT_L / 2, CH_D / 2 + 0.5), (SLOT_L / 2 + m + 0.01,
                                CH_D / 2 + 0.5 + m + 0.01), *((EX - m, EX + 0.01) if sx > 0 else (-EX + m, -EX - 0.01))))
        for sx in (1, -1):
            a, b = sorted((sx * (BW / 2 - 0.5), sx * (BW / 2 - 0.5 + SLOT_W)))
            g = Polygon([(a, st - SLOT_L / 2), (b, st - SLOT_L / 2), (b, st + SLOT_L / 2), (a, st + SLOT_L / 2)])
            cuts.append(_flared(g, CH_D, F, 0.0, 0.8))                         # slot through the floor, 0.8 at its top
            cuts.append(frustum("z", ((a + b) / 2, st), ((b - a) / 2 + m + 0.01, SLOT_L / 2), ((b - a) / 2, SLOT_L / 2),
                                CH_D - 0.01, CH_D + m))                          # its long edges broken at the channel roof
    xw = PX - wx
    y_in = STRAPS[1] - SLOT_L / 2 - wd                                           # middle window: between the straps
    y_out = STRAPS[1] + SLOT_L / 2 + wd                                          # end windows: strap -> end stop
    for y0, y1 in ((-y_in, y_in), (y_out, PY - wd), (-(PY - wd), -y_out)):
        cuts.append(_flared(_window(-xw, xw, y0, y1, wc), 0, F))              # window, edges broken at both faces
    cuts += [chole("z", p, P.TRAY_HOLE[0] / 2, 0, P.TRAY_HOLE[1], cb=0) for p in holes()]
    return s.cut(union(*cuts))


def battery():
    """the LiPo on the floor of the tray (only for the interference check: not part of the car)"""
    return wp(cq.Workplane("XY").box(BW, BL, BH).edges("|Z").fillet(BR).val()).translate((0, 0, F + BH / 2))


def straps():
    """the two velcro straps around battery and floor (only for the interference check)"""
    out = []
    xs = BW / 2 + 0.2                                                           # beside the battery, in the slots
    for st in STRAPS:
        y0, y1 = st - SW / 2, st + SW / 2
        out += [box(-xs - S_T, xs + S_T, y0, y1, F + BH, F + BH + S_T),          # over the battery
                box(-xs - S_T, xs + S_T, y0, y1, 0.5, 0.5 + S_T)]               # in the channel under the floor
        out += [box(sx * xs, sx * (xs + S_T), y0, y1, 0.5, F + BH + S_T) if sx > 0 else
                box(-xs - S_T, -xs, y0, y1, 0.5, F + BH + S_T) for sx in (1, -1)]   # down through the slots
    return union(*out)


def place():
    """(x, y) of the right tray in car coordinates: its ears 1 mm inside the outer edge of the chassis plate, its
    front end 2 mm behind the front wheel arch (Conrad: toward the front)"""
    return P.PLATE_MID_X - P.TRAY_OUT - EX, P.FRONT_Y - P.PLATE_ARCH_F - P.TRAY_FRONT - OY


def car_holes():
    """the eight countersunk holes in the chassis plate (both trays)"""
    cx, cy = place()
    return [(sx * (cx + x), cy + y) for x, y in holes() for sx in (1, -1)]
