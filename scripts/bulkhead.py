"""Front bulkhead: rectangular diff housing + two bearing caps (MJF PA12), closed by the carbon top brace,
standing on the carbon chassis plate (both plates: chassis.py). The rear section uses the same parts.

- The housing is a rectangular frame, open at the top and at the bottom. Chassis plate and top brace close it.
- Diff bearings sit in the side walls. The upper half of each seat is a rectangular cap that drops into a
  rectangular notch; the top brace clamps the caps. Brace off -> caps out -> diff lifts out.
- Four M3 countersunk screws from below fix the housing to the chassis plate (heat-set inserts in the corners).
- Four M3 screws from the top go through the top brace and the bearing caps into inserts in the side walls.
- The front and rear walls continue sideways as four rectangular ears. Each ear carries the lower and the upper
  hinge pin; a stabilising rectangle fills the corner at the foot of every ear.
- Shocks sit on the front face, on ball heads: the upper one is screwed onto the threaded end of the prolonged
  upper hinge pin, the lower one is a ball head screw in the lug of the lower wishbone. No shock tower.
"""
from shapely.geometry import box as sbox
from cqkit import *
import params as P

Z0 = P.T_PLATE
BR = P.DIFF_BRG[1] / 2
PR, PW = P.PIN_BRG[1] / 2, P.PIN_BRG[2]
C = (0, P.Z_AX)


def mirror_xy(s):
    s = s.union(s.mirror("YZ"))
    return s.union(s.mirror("XZ"))


def at_corners(pts, f):
    """f(x, y) at the points mirrored in x and y"""
    x, y = pts[0]
    return mirror_xy(f(x, y))


def cap_screw_holes(z0, z1, d=P.SCREW_D):
    return at_corners(P.CAP_SCREWS, lambda x, y: cyl("z", (x, y), d / 2, z0, z1))


def bearing_bore():
    """bearing seat on the +x side; cut from the housing (lower half) and from the cap (upper half).
    As on the T410R the bearing is held only by a lip on the outside; the seat opens into the cavity."""
    return union(cyl("x", C, BR, P.CAV_X - 1, P.DIFF_LIP_X),                             # seat
                 cyl("x", C, P.DIFF_LIP_D / 2, P.DIFF_LIP_X - 0.1, P.OUT_X + 1))            # lip, outdrive passes


def bearing_bores():
    return mirror_x(bearing_bore())


CAP_TRI = 1.4       # triangles floor <-> sides of the cap pockets; the caps have a matching chamfer
CAP_TRI2 = 0.5      # triangles against the outer strip; they fit under the normal edge break of the caps
CAP_CUT = P.MILL_R - 0.5   # chamfer on the two outer vertical edges of the caps: clears the rounded corners of the
                           # milled pockets of the spool housing (R3, 0.1 mm play on each side); the bottom edge on
                           # the outer face gets the chamfer of the long bottom edges (clears the R1 floor)


def cap_pocket(rs=0.0, rf=0.0):
    """cutter for the pocket of one bearing cap in the wall on the +x side (open to the cavity and to the top)
    and the U-slot for the outdrive through the outer strip of the wall; every rim broken.
    Shared with the centre section (there turned by 90 deg: the spool axis runs along y). For the milled spool
    housing the inside corners are rounded: rs = vertical corners at the outer strip, rf = all round the floor."""
    cx, ox, zt = P.CAV_X, P.OUT_X, P.Z_TOP
    cy1, c2, xp, ru, za = P.CAP_Y, 0.4, cx + P.CAP_X, P.DIFF_LIP_D / 2, P.Z_AX
    pocket = box(cx - 4, xp, -cy1, cy1, za, zt + 1)
    if rs or rf:                                                   # milled: rounded corners, the rims follow them
        pocket = pocket.edges("|Z").edges(">X").fillet(rs).faces("<Z").edges().fillet(rf)
        rims = [rim_chamfer("z", zt, 1, cx - 4, xp, -cy1, cy1, ((1, -1), (1, 1)), rs, CH),        # lead-in at the top
                rim_chamfer("x", cx, -1, -cy1, cy1, za, zt + 1, ((-1, -1), (1, -1)), rf, c2)]     # cavity side
    else:
        rims = [edge_cut("x", (cy1, zt), (1, -1), CH, cx - 4, xp),                  # lead-in at the top
                edge_cut("x", (-cy1, zt), (-1, -1), CH, cx - 4, xp),
                edge_cut("y", (xp, zt), (1, -1), CH, -cy1, cy1),
                edge_cut("z", (cx, cy1), (1, 1), c2, za, zt + 1),                   # rims on the cavity side
                edge_cut("z", (cx, -cy1), (1, -1), c2, za, zt + 1),
                edge_cut("y", (cx, za), (1, -1), c2, -cy1, cy1)]
    return union(pocket, *rims,
                 box(xp - 0.01, ox + 1, -ru, ru, za, zt + 1),                        # U-slot
                 edge_cut("z", (ox, ru), (-1, 1), c2, za, zt + 1), edge_cut("z", (ox, -ru), (-1, -1), c2, za, zt + 1),
                 edge_cut("z", (xp, ru), (1, 1), c2, za, zt + 1), edge_cut("z", (xp, -ru), (1, -1), c2, za, zt + 1),
                 edge_cut("x", (ru, zt), (1, -1), c2, xp, ox + 1), edge_cut("x", (-ru, zt), (-1, -1), c2, xp, ox + 1))


def cap_pocket_triangles():
    """small triangles in the inside corners of the pocket on the +x side (the caps have matching chamfers)"""
    cx, ox, zt = P.CAV_X, P.OUT_X, P.Z_TOP
    cy1, c2, xp, ru, za = P.CAP_Y, 0.4, cx + P.CAP_X, P.DIFF_LIP_D / 2, P.Z_AX
    return union(
        tri_prism("x", (cy1, za), (-1, 1), CAP_TRI, cx, xp + 1, c=c2, ends="a"),       # floor <-> sides
        tri_prism("x", (-cy1, za), (1, 1), CAP_TRI, cx, xp + 1, c=c2, ends="a"),
        tri_prism("z", (xp, cy1), (-1, -1), CAP_TRI2, za - 1, zt, c=0.3, ends="b"),    # sides <-> outer strip
        tri_prism("z", (xp, -cy1), (-1, 1), CAP_TRI2, za - 1, zt, c=0.3, ends="b"),
        tri_prism("y", (xp, za), (-1, 1), CAP_TRI2, -cy1 - 1, cy1 + 1, c=0, ends=""),  # floor <-> outer strip
    ).cut(box(xp - 1, ox + 1, -ru, ru, za, zt + 1))


def cap_insert_hole_pair():
    """M3 inserts under the bearing cap on the +x side"""
    x, y = P.CAP_SCREWS[0]
    return union(*[chole("z", (x, sy * y), P.INSERT_D / 2, P.Z_AX - P.INSERT_L - 2, P.Z_AX, ca=0) for sy in (1, -1)])


def cap_insert_holes():
    """M3 inserts under the bearing caps, +x and -x side"""
    return mirror_x(cap_insert_hole_pair())


def housing():
    """built from chamfered blocks; every inside corner gets a stabilising triangle (see cqkit)"""
    ox, oy, cx, cy = P.OUT_X, P.OUT_Y, P.CAV_X, P.CAV_Y
    nx, (ny0, ny1) = P.NOSE_X, P.NOSE_Y
    zt, st = P.Z_TOP, P.STEP
    e = 2.0                                                                    # blocks reach 2 mm into each other
    s = union(
        chbox(-ox, ox, -oy, oy, Z0, zt),                                       # rectangular housing
        mirror_xy(chbox(ox - e, P.EAR_X, cy, oy, Z0, zt)),                     # ears = front / rear wall continued
        mirror_xy(chbox(ox - e, ox + st, cy - st, cy + e, Z0, zt)),            # stabilising rectangles
        mirror_xy(tri_prism("z", (ox + st, cy), (1, -1), TRI, Z0, zt)),        # triangle: rectangle <-> ear
        mirror_xy(tri_prism("z", (ox, cy - st), (1, -1), TRI, Z0, zt)),        # triangle: rectangle <-> side wall
        chbox(-nx, nx, ny0, ny1, P.NOSE_Z[0], P.NOSE_Z[1]),                    # pinion block
        frustum("y", (0, P.Z_AX), (nx + TRI + e, nx + TRI + e), (nx, nx), -oy + e, -oy - TRI),   # triangles around it
    )
    # cavity with a chamfered rim, then triangles in its four corners
    s = s.cut(union(box(-cx, cx, -cy, cy, Z0 - 1, zt + 1),
                    frustum("z", (0, 0), (cx, cy), (cx + CH + 1, cy + CH + 1), zt - CH, zt + 1),
                    frustum("z", (0, 0), (cx + CH + 1, cy + CH + 1), (cx, cy), Z0 - 1, Z0 + CH)))
    s = s.union(mirror_xy(tri_prism("z", (cx, cy), (-1, -1), TRI - 0.5, Z0, zt)))
    s = s.cut(mirror_x(cap_pocket())).union(mirror_x(cap_pocket_triangles()))
    y1 = P.PIN_SEAT_Y - PW                        # end of the inner pinion bearing
    y2 = y1 - P.PIN_RIB[0]                        # start of the outer pinion bearing
    hx = P.HINGE_X
    cuts = [
        cyl("y", C, P.PINION_POCKET_R, P.PIN_SEAT_Y, -cy + 1),                 # pinion gear
        bearing_bores(),
        mirror_x(chole("x", C, P.DIFF_LIP_D / 2, P.DIFF_LIP_X, ox, ca=0)),     # lead-in at the outer face
        cyl("y", C, PR, y1, -cy + 1),                                          # inner pinion bearing, from inside
        cyl("y", C, P.PIN_RIB[1] / 2, y2 - 0.1, y1 + 0.1),                     # rib = the only axial stop
        chole("y", C, PR, ny0, y2, cb=0),                                      # outer pinion bearing, from outside
        at_corners(P.BASE_SCREWS, lambda x, y: chole("z", (x, y), P.INSERT_D / 2, Z0, Z0 + P.INSERT_L, cb=0)),
        cap_insert_holes(),
        pin_plate_inserts(),
    ]
    for z in (P.Z_LO, P.Z_UP):                                                 # hinge pins: lead-in on every ear face
        for ya, yb in ((cy, oy), (-oy, -cy)):
            cuts.append(mirror_x(chole("y", (hx, z), P.PIN_D / 2, ya, yb)))
    return s.cut(union(*cuts))


def bearing_cap():
    """x > 0 side; the other side is the same part turned around"""
    y, zt = P.CAP_Y - 0.1, P.Z_TOP
    x0, x1 = P.CAV_X, P.CAV_X + P.CAP_X - 0.1
    s = chbox(x0, x1, -y, y, P.Z_AX, zt)
    s = s.cut(union(edge_cut("x", (y, P.Z_AX), (-1, 1), CAP_TRI + 0.2, x0 - 1, x1 + 1),
                    edge_cut("x", (-y, P.Z_AX), (1, 1), CAP_TRI + 0.2, x0 - 1, x1 + 1),
                    edge_cut("y", (x1, P.Z_AX), (-1, 1), CAP_TRI + 0.2, -y - 1, y + 1),     # bottom, outer face
                    edge_cut("z", (x1, y), (-1, -1), CAP_CUT, P.Z_AX - 1, zt + 1),          # outer vertical edges
                    edge_cut("z", (x1, -y), (-1, 1), CAP_CUT, P.Z_AX - 1, zt + 1)))
    x, ys = P.CAP_SCREWS[0]
    holes = union(*[chole("z", (x, sy * ys), P.SCREW_D / 2, P.Z_AX, zt) for sy in (1, -1)])
    return s.cut(bearing_bores()).cut(holes)


# ---------------------------------------------------------------- pin plates (carbon)
PIN_SCREW_Z = (P.Z_LO + P.Z_UP) / 2      # screw of a pin plate: in the ear, between the two pins


def pin_plate_2d(px=P.HINGE_X):
    """outline of a pin plate in the plane of the ear face: u = x, v = z"""
    hw, _t, e = P.PIN_PLATE
    return bevel2d(sbox(px - hw, P.Z_LO - e, px + hw, P.Z_UP + e), 1.5)


def pin_plate_holes(px=P.HINGE_X):
    """(u, v, d): the M3 countersunk screw, and the hole for the M3 end of the upper pin (it holds the 4 mm
    shoulder of that pin; on the other face it is not needed but does no harm: the same part everywhere)"""
    return [(px, PIN_SCREW_Z, P.SCREW_D), (px, P.Z_UP, P.PIN_THREAD + 0.2)]


def flat_plate(outline, holes, t, y0, sink=(0,)):
    """a carbon plate of thickness t in the plane y = y0 .. y0 + t, built flat and turned into place. holes =
    [(u, v, d)] with u = x, v = z; the holes listed in `sink` get a countersink on the outer face (y0 + t)"""
    s = extrude2d(outline, 0, t, 0.4)
    d = P.SCREW_D * 1.9
    cuts = []
    for i, (u, v, dh) in enumerate(holes):
        cuts.append(chole("z", (u, v), dh / 2, 0, t, ca=0.3, cb=0.3))
        if i in sink:
            cuts.append(wp(cq.Solid.makeCone(dh / 2, d / 2, (d - dh) / 2, Vector(u, v, t - (d - dh) / 2), AX["z"])))
    s = s.cut(union(*cuts))
    return s.rotate((0, 0, 0), (1, 0, 0), 90).mirror("XZ").translate((0, y0, 0))      # (u, v, w) -> (u, w, v)


def pin_plate(px=P.HINGE_X, oy=P.OUT_Y):
    """pin plate, in place on the front face (y = oy) of the +x ear (px = x of its pins): covers both pin ends"""
    return flat_plate(pin_plate_2d(px), pin_plate_holes(px), P.PIN_PLATE[1], oy)


def pin_plate_inserts():
    """M3 inserts for the pin plates: in the four ears, from their outer faces"""
    hx, oy = P.HINGE_X, P.OUT_Y
    return mirror_xy(chole("y", (hx, PIN_SCREW_Z), P.INSERT_D / 2, oy - P.INSERT_L, oy, cb=0))
