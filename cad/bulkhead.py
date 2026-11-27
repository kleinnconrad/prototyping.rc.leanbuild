"""Front bulkhead: rectangular diff housing + two bearing caps (MJF PA12), closed by a carbon top brace,
standing on the carbon chassis plate.

- The housing is a rectangular frame, open at the top and at the bottom. Chassis plate and top brace close it.
- Diff bearings sit in the side walls. The upper half of each seat is a rectangular cap that drops into a
  rectangular notch; the top brace clamps the caps. Brace off -> caps out -> diff lifts out.
- Four M4 through-bolts (beside the diff bearings) clamp chassis plate, housing, caps and top brace.
- The front and rear walls continue sideways as four rectangular ears. Each ear carries the lower and the upper
  hinge pin; a stabilising rectangle fills the corner at the foot of every ear.
- Shocks sit on the front face: the upper hinge pin and the cross pin of the lower wishbone are prolonged
  forward and carry the two shock eyes. No shock tower.
"""
from cqkit import *
import params as P

Z0 = P.T_PLATE
BX0, BX1 = P.DONOR_DIFF_BRG_X, P.DONOR_DIFF_BRG_X + P.DONOR_DIFF_BRG[2]
BR = P.DONOR_DIFF_BRG[1] / 2
PR, PW = P.DONOR_PIN_BRG[1] / 2, P.DONOR_PIN_BRG[2]
C = (0, P.Z_AX)


def mirror_xy(s):
    s = s.union(s.mirror("YZ"))
    return s.union(s.mirror("XZ"))


def bolt_holes(z0, z1):
    x, y = P.BOLTS[0]
    return mirror_xy(cyl("z", (x, y), P.BOLT_D / 2, z0, z1))


def bearing_bores():
    """diff bearing seats; cut from the housing (lower half) and from the caps (upper half)"""
    return mirror_x(union(cyl("x", C, BR, P.CAV_X - 1, BX1),                   # seat
                          cyl("x", C, BR - 2.5, BX1 - 0.1, P.OUT_X + 1)))      # lip: axial stop, outdrive passes


def housing():
    ox, oy, cx, cy = P.OUT_X, P.OUT_Y, P.CAV_X, P.CAV_Y
    nx, (ny0, ny1) = P.NOSE_X, P.NOSE_Y
    ear = rbox(ox - 1, P.EAR_X, cy, oy, Z0, P.Z_TOP, 1.5)                      # ear = front / rear wall continued
    foot = box(ox - 1, ox + P.STEP, cy - P.STEP, cy + 1, Z0, P.Z_TOP)          # stabilising rectangle
    s = union(
        rbox(-ox, ox, -oy, oy, Z0, P.Z_TOP, 1.5),                              # rectangular housing
        mirror_xy(ear.union(foot)),
        rbox(-nx, nx, ny0, ny1, P.NOSE_Z[0], P.NOSE_Z[1], 1.5, "|Y"),              # pinion block
    )
    y_in = P.DONOR_PIN_BRG_Y[0] - PW / 2          # shoulder for the inner pinion bearing
    y_out = P.DONOR_PIN_BRG_Y[1] + PW / 2         # shoulder for the outer pinion bearing
    cuts = union(
        rbox(-cx, cx, -cy, cy, Z0 - 1, P.Z_TOP + 1, 3),                        # cavity
        cyl("y", C, P.DONOR_PINION_R + 1.5, P.DONOR_PINION_Y[0] - 1.5, -cy + 1),   # pinion head
        mirror_x(box(cx - 1, ox + 1, -P.CAP_Y, P.CAP_Y, P.Z_AX, P.Z_TOP + 1)),  # notches for the bearing caps
        bearing_bores(),
        cyl("y", C, PR, y_in, -cy + 1),                                        # inner pinion bearing, from inside
        cyl("y", C, PR - 2.5, y_out - 1, y_in + 1),                            # pinion shaft
        cyl("y", C, PR, ny0 - 1, y_out),                                       # outer pinion bearing, from outside
        bolt_holes(0, P.Z_TOP + 1),
        mirror_x(cyl("y", (P.HINGE_X, P.Z_LO), P.PIN_D / 2, -oy - 1, oy + 1)),  # lower hinge pins
        mirror_x(cyl("y", (P.HINGE_X, P.Z_UP), P.PIN_D / 2, -oy - 1, oy + 1)),  # upper hinge pins
    )
    return s.cut(cuts)


def bearing_cap():
    """x > 0 side; the other side is the same part turned around"""
    s = box(P.CAV_X, P.OUT_X, -P.CAP_Y + 0.1, P.CAP_Y - 0.1, P.Z_AX, P.Z_TOP)
    return s.cut(bearing_bores()).cut(bolt_holes(0, P.Z_TOP + 1))


def brace_outline():
    """housing rectangle + four tabs over the ears: the wishbone bosses and the upper shock eyes stay open"""
    ox, ex, oy, ny = P.BRACE_X, P.EAR_X, P.OUT_Y, P.CAV_Y - P.STEP
    q = [(ex, oy), (ex, ny), (ox, ny), (ox, -ny), (ex, -ny), (ex, -oy)]
    return q + [(-x, y) for x, y in reversed(q)]


def top_brace(z0=None):
    z0 = P.Z_TOP if z0 is None else z0
    z1 = z0 + P.T_BRACE
    wx, wy = P.BRACE_WIN
    s = prism("xy", brace_outline(), z0, z1, 3)                                # R3 on every corner (carbon)
    s = s.cut(rbox(-wx, wx, -wy, wy, z0 - 1, z1 + 1, 3))                       # opening: the diff stays visible
    return s.cut(bolt_holes(z0 - 1, z1 + 1))


def chassis_plate():
    """front section of the chassis plate (placeholder outline)"""
    s = rbox(-P.PLATE_X, P.PLATE_X, P.PLATE_Y[0], P.PLATE_Y[1], 0, P.T_PLATE, 6)
    x, y = P.BOLTS[0]
    d = P.BOLT_D * 1.9
    csk = mirror_xy(wp(cq.Solid.makeCone(d / 2, P.BOLT_D / 2, (d - P.BOLT_D) / 2, Vector(x, y, 0), AX["z"])))
    return s.cut(bolt_holes(-1, P.T_PLATE + 1)).cut(csk)


def write_dxf(path):
    """2D cutting outline of the top brace"""
    cq.exporters.exportDXF(top_brace(0.0).faces("<Z"), path)
