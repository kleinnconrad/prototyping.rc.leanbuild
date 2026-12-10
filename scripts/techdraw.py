"""Helpers for technical drawings: an A3 sheet in millimetres (paper coordinates) with projected views, dimensions and
a title block. The views are projected from the solids with hidden line removal (OCCT HLR) and drawn with matplotlib.

Taken from Conrad's speedrun car (prototyping.rc.speedrun, scripts/cad/technical_drawing.py): the same sheet, line
widths, dimension style and title block. Used by build_drawing.py.
"""
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.patches import Polygon, Circle  # noqa: E402
import cadquery as cq  # noqa: E402
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape  # noqa: E402
from OCP.HLRAlgo import HLRAlgo_Projector  # noqa: E402
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.TopAbs import TopAbs_EDGE  # noqa: E402
from OCP.BRepAdaptor import BRepAdaptor_Curve  # noqa: E402

A3 = (420.0, 297.0)                                   # sheet size (mm), landscape
FRAME = (20.0, 10.0, 410.0, 287.0)                    # drawing frame: 20 mm filing margin on the left, 10 mm elsewhere
THICK, THIN = 0.5 / 25.4 * 72, 0.25 / 25.4 * 72      # line widths 0.5 and 0.25 mm in points
DIM_FS, LABEL_FS = 8.5, 10.5                          # font sizes (pt)
AUTHOR = "@kleinnconrad"


# ---------------------------------------------------------------- projection
class View:
    """Orthographic view: d points from the part toward the viewer, xdir is the paper x axis; paper y = d x xdir.
    om: model point that is placed at the paper point op."""

    def __init__(self, d, xdir, op, om=(0, 0, 0), scale=1.0):
        self.d = np.asarray(d, float)
        self.xd = np.asarray(xdir, float)
        self.yd = np.cross(self.d, self.xd)
        self.op, self.om, self.s = np.asarray(op, float), np.asarray(om, float), scale

    def P(self, p):
        q = np.asarray(p, float) - self.om
        return self.op + self.s * np.array([q @ self.xd, q @ self.yd])

    def uv2paper(self, u, v):
        return self.op + self.s * (np.array([u, v]) - np.array([self.om @ self.xd, self.om @ self.yd]))


def placed(d, xdir, lo, hi, left, bottom, scale):
    """View in which the paper bounding box of the model box (lo, hi) starts at the paper point (left, bottom)."""
    x0, y0, _x1, _y1 = paper_box(View(d, xdir, (0, 0), scale=scale), lo, hi)
    return View(d, xdir, (left - x0, bottom - y0), scale=scale)


def paper_box(view, lo, hi):
    """Paper bounding box (x0, y0, x1, y1) of the model box (lo, hi) in a view."""
    q = np.array([view.P((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    return q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max()


def sample_edge(e, step=0.15):
    e = cq.Edge(e)
    ts = [0.0, 1.0] if e.geomType() == "LINE" else np.linspace(0, 1, int(min(200, max(8, e.Length() / step))))
    try:
        return [(p.x, p.y) for p in (e.positionAt(t) for t in ts)]
    except Exception:
        # the hidden line removal can return nearly degenerate edges on which the length parameterisation
        # fails (Standard_ConstructionError): sample them by the curve parameter instead
        c = BRepAdaptor_Curve(e.wrapped)
        u0, u1 = c.FirstParameter(), c.LastParameter()
        return [(p.X(), p.Y()) for p in (c.Value(u0 + (u1 - u0) * t) for t in ts)]


def edges_of(compound):
    out = []
    if compound is None or compound.IsNull():
        return out
    ex = TopExp_Explorer(compound, TopAbs_EDGE)
    while ex.More():
        out.append(sample_edge(ex.Current()))
        ex.Next()
    return out


def folded(line, tol=1e-3):
    """True for a silhouette that runs out and back on itself (closed, but encloses no area): the hidden line removal
    returns such spurious outlines on some blended surfaces."""
    q = np.asarray(line, float)
    if len(q) < 3 or np.linalg.norm(q[0] - q[-1]) > tol:
        return False
    length = np.linalg.norm(np.diff(q, axis=0), axis=1).sum()
    area = 0.5 * abs(np.dot(q[:-1, 0], q[1:, 1]) - np.dot(q[1:, 0], q[:-1, 1]))
    return length > 10 * tol and area < 1e-3 * length ** 2


def hlr(shape, view):
    """Visible edges (sharp edges and silhouettes) and smooth edges, as lists of polylines in the projector frame."""
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*view.d), gp_Dir(*view.xd))))
    algo.Update()
    algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    return edges_of(h.VCompound()) + [q for q in edges_of(h.OutLineVCompound()) if not folded(q)], \
        edges_of(h.Rg1LineVCompound())


def draw_view(ax, shape, view, weight=1.0):
    """Visible lines of a view; returns all points of the visible lines (paper)."""
    vis, smooth = hlr(shape, view)
    pts = []
    for line in vis:
        q = np.array([view.uv2paper(u, v) for u, v in line])
        ax.plot(q[:, 0], q[:, 1], color="k", lw=THICK * weight, solid_capstyle="round", zorder=3)
        pts.append(q)
    for line in smooth:
        q = np.array([view.uv2paper(u, v) for u, v in line])
        ax.plot(q[:, 0], q[:, 1], color="0.45", lw=THIN * 0.6, zorder=2)
    return np.concatenate(pts)


def extreme(pts, k, sense, other, tol=0.05):
    """Paper point of the visible lines at the extreme of coordinate k (sense +1: max, -1: min); among the points
    within tol of the extreme the one with the extreme of the other coordinate (other: +1 max, -1 min)."""
    e = pts[:, k].max() if sense > 0 else pts[:, k].min()
    cand = pts[np.abs(pts[:, k] - e) < tol]
    return cand[np.argmax(cand[:, 1 - k] * other)]


# ---------------------------------------------------------------- dimensions
def arrow(ax, tip, direction, size=2.6):
    d = np.asarray(direction, float)
    d = d / np.linalg.norm(d)
    nrm = np.array([-d[1], d[0]])
    base = np.asarray(tip) - d * size
    ax.add_patch(Polygon([tip, base + nrm * size * 0.17, base - nrm * size * 0.17], closed=True, color="k", lw=0, zorder=6))


def text(ax, p, s, rot=0, fs=DIM_FS, ha="center", va="bottom", **kw):
    ax.text(p[0], p[1], s, rotation=rot, fontsize=fs, ha=ha, va=va, zorder=7, **kw)


def linear(ax, P1, P2, axis, at, label, inside=True, shift=0.0, tside="l"):
    """Linear dimension between the paper points P1 and P2: axis "h" (horizontal distance, dimension line at y = at)
    or "v" (vertical distance, dimension line at x = at). inside=False: arrows outside (short dimensions). shift moves
    the text along the dimension line; tside: text left ("l") or right ("r") of a vertical dimension line."""
    P1, P2 = np.asarray(P1, float), np.asarray(P2, float)
    k = 0 if axis == "h" else 1
    j = 1 - k
    A, B = P1.copy(), P2.copy()
    A[j] = B[j] = at
    for P, Q in ((P1, A), (P2, B)):                    # extension lines: gap 1 mm, 2 mm beyond the dimension line
        s = np.sign(Q[j] - P[j]) or 1.0
        a, b = P.copy(), Q.copy()
        a[j] += s * 1.0
        b[j] += s * 2.0
        if abs(Q[j] - P[j]) > 1.0:
            ax.plot([a[0], b[0]], [a[1], b[1]], color="k", lw=THIN, zorder=5)
    lo, hi = (A, B) if A[k] < B[k] else (B, A)
    u = np.zeros(2)
    u[k] = 1.0
    if inside:
        ax.plot([lo[0], hi[0]], [lo[1], hi[1]], color="k", lw=THIN, zorder=5)
        arrow(ax, lo, -u)
        arrow(ax, hi, u)
    else:
        ax.plot([lo[0] - 6 * u[0], hi[0] + 6 * u[0]], [lo[1] - 6 * u[1], hi[1] + 6 * u[1]], color="k", lw=THIN, zorder=5)
        arrow(ax, lo, u)
        arrow(ax, hi, -u)
    m = (lo + hi) / 2 + u * shift
    if axis == "h":
        text(ax, (m[0], m[1] + 0.6), label)
    elif tside == "l":
        text(ax, (m[0] - 0.8, m[1]), label, rot=90, ha="right", va="center")
    else:
        text(ax, (m[0] + 0.8, m[1]), label, rot=90, ha="left", va="center")


def leader(ax, Pf, Pt, label, ha="left", fs=DIM_FS):
    Pf, Pt = np.asarray(Pf, float), np.asarray(Pt, float)
    ax.plot([Pf[0], Pt[0]], [Pf[1], Pt[1]], color="k", lw=THIN, zorder=5)
    arrow(ax, Pf, Pf - Pt)
    text(ax, (Pt[0] + (0.8 if ha == "left" else -0.8), Pt[1]), label, ha=ha, va="center", fs=fs)


def centre_line(ax, P1, P2):
    ax.plot([P1[0], P2[0]], [P1[1], P2[1]], color="k", lw=THIN, ls=(0, (12, 2, 1.5, 2)), zorder=4)


def centre_mark(ax, P, r_paper):
    e = r_paper + 1.5
    centre_line(ax, (P[0] - e, P[1]), (P[0] + e, P[1]))
    centre_line(ax, (P[0], P[1] - e), (P[0], P[1] + e))


def angle_dim(ax, E, u, ref, r, label="", fs=7.8):
    """Angular dimension at the vertex E (paper) between the unit directions ref and u: arc of radius r with arrows,
    a thin reference line along ref and the text at the middle of the arc."""
    E, u, ref = (np.asarray(v, float) for v in (E, u, ref))
    a0, a1 = np.arctan2(ref[1], ref[0]), np.arctan2(u[1], u[0])
    da = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi                    # shorter way from ref to u
    ts = a0 + np.linspace(0, da, 40)
    ax.plot(E[0] + r * np.cos(ts), E[1] + r * np.sin(ts), color="k", lw=THIN, zorder=5)
    ax.plot([E[0], E[0] + (r + 3) * ref[0]], [E[1], E[1] + (r + 3) * ref[1]], color="k", lw=THIN, zorder=5)
    s = np.sign(da) or 1.0
    for t, sg in ((a0, -s), (a0 + da, s)):                           # arrows tangent to the arc, pointing outward
        tip = E + r * np.array([np.cos(t), np.sin(t)])
        arrow(ax, tip, sg * np.array([-np.sin(t), np.cos(t)]), size=2.2)
    if label:
        tm = a0 + da / 2
        P = E + (r + 2.2) * np.array([np.cos(tm), np.sin(tm)])
        text(ax, P, label, ha="left" if np.cos(tm) > 0.2 else ("right" if np.cos(tm) < -0.2 else "center"),
             va="bottom" if np.sin(tm) > 0.2 else ("top" if np.sin(tm) < -0.2 else "center"), fs=fs)


def view_label(ax, P, label, ha="left"):
    text(ax, P, label, fs=LABEL_FS, va="bottom", ha=ha, weight="bold")


# ---------------------------------------------------------------- sheet
def sheet(title_rows, sheet_no=1, n_sheets=1):
    fig = plt.figure(figsize=(A3[0] / 25.4, A3[1] / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A3[0])
    ax.set_ylim(0, A3[1])
    ax.set_aspect("equal")
    ax.axis("off")
    x0, y0, x1, y1 = FRAME
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, lw=THICK * 1.4, zorder=8))
    title_block(ax, title_rows, sheet_no, n_sheets)
    return fig, ax


def first_angle_symbol(ax, x, y):
    """Projection symbol, first angle (ISO 5456-2)."""
    ax.add_patch(Polygon([(x, y + 1.5), (x + 9, y), (x + 9, y + 7), (x, y + 5.5)], closed=True, fill=False, lw=THIN, zorder=8))
    centre_line(ax, (x - 2, y + 3.5), (x + 25, y + 3.5))
    ax.add_patch(Circle((x + 17, y + 3.5), 3.5, fill=False, lw=THIN, zorder=8))
    ax.add_patch(Circle((x + 17, y + 3.5), 1.75, fill=False, lw=THIN, zorder=8))


TITLE_X, TITLE_ROW, TITLE_HEAD = 230.0, 9.0, 12.0     # left edge of the title block, height of a row and of the title


def title_block(ax, rows, sheet_no, n_sheets):
    """rows: {"title", "subtitle", "grid"}; grid = rows of 3 cells (label, value), bottom row first. The first angle
    symbol sits in the right cell of the third row: keep its value short."""
    x0, x1, y = TITLE_X, FRAME[2], FRAME[1]
    for cells in rows["grid"]:
        for a, (lab, val) in zip((0, 60, 120), cells):
            ax.add_patch(plt.Rectangle((x0 + a, y), 60, TITLE_ROW, fill=False, lw=THIN, zorder=8))
            text(ax, (x0 + a + 1, y + TITLE_ROW - 1.0), lab, ha="left", va="top", fs=5.5, color="0.35")
            text(ax, (x0 + a + 1, y + 1.3), val, ha="left", va="bottom", fs=max(5.0, min(7.6, 7.6 * 38 / max(len(val), 1))))
        y += TITLE_ROW
    ax.add_patch(plt.Rectangle((x0, y), x1 - x0, TITLE_HEAD, fill=False, lw=THICK, zorder=8))
    text(ax, (x0 + 2, y + 6.5), rows["title"], ha="left", va="center", fs=12.5, weight="bold")
    text(ax, (x0 + 2, y + 2.0), rows["subtitle"], ha="left", va="center", fs=7.2)
    ax.add_patch(plt.Rectangle((x0, FRAME[1]), x1 - x0, y + TITLE_HEAD - FRAME[1], fill=False, lw=THICK, zorder=8))
    text(ax, (x1 - 2, y + 6.5), f"Sheet {sheet_no} of {n_sheets}", ha="right", va="center", fs=8)
    first_angle_symbol(ax, x0 + 152, FRAME[1] + 2 * TITLE_ROW + 1.2)


def save(fig, pdf_path, png_path, colors=64):
    """The sheet as PDF (vector) and as PNG (150 dpi, palette of 64 colours without dithering: a small file)."""
    from PIL import Image
    with PdfPages(pdf_path, metadata={"CreationDate": None}) as pdf:
        pdf.savefig(fig)
    fig.savefig(png_path, dpi=150)
    plt.close(fig)
    Image.open(png_path).convert("RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                                                 dither=Image.Dither.NONE).save(png_path, optimize=True)
