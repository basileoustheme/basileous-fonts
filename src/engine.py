"""Basileous font engine: skeleton strokes -> angular outlines.

Glyphs are drawn as centre-line skeletons. Points flagged as "curve corners"
are cut differently per style:
  chamfer - every flagged corner gets an even 45-degree cut (octagonal bowls)
  textura - top-left / bottom-right corners get a deep cut, the others stay
            sharp (broad-nib, broken-bowl look); free vertical stroke ends
            are sliced at a nib angle; dots become diamonds.
Stroke contrast comes from buffering in a y-stretched space.
"""
import math
from shapely.geometry import LineString, LinearRing, Polygon, MultiPolygon, Point, box
from shapely.ops import unary_union
from shapely import affinity

UPM = 1000
CAP = 700
XH = 530
ASC = 740
DSC = -210
HHEA_ASC = 880
HHEA_DSC = -240


class Style:
    def __init__(self, name, contrast, mode, big=1.0, small=1.0, slice_ends=False, diamond=False,
                 weight=1.0, width=1.0, slice_k=0.55):
        self.name, self.s, self.mode = name, contrast, mode
        self.weight, self.width, self.slice_k = weight, width, slice_k
        self.big, self.small = big, small
        self.slice_ends, self.diamond = slice_ends, diamond


CHAMFER = Style("Chamfer", 1.12, "chamfer")
TEXTURA = Style("Textura", 1.9, "textura", big=1.8, small=0.0, slice_ends=True, diamond=True,
                weight=1.28, width=0.84, slice_k=0.85)


def R(x, y, k=1.0):
    """Curve corner marker."""
    return (x, y, k)


class Ctx:
    def __init__(self, style, sw, body, sb, mono, adv=None):
        self.style, self.sw, self.mono = style, sw, mono
        self.th = sw / style.s
        self.sb = sb
        self.left = sb
        self.right = sb + body
        self.L = sb + sw / 2
        self.R = sb + body - sw / 2
        self.C = (self.L + self.R) / 2
        self.W = self.R - self.L
        self.adv = adv if adv is not None else body + 2 * sb
        self.B = self.th / 2
        self.paths = []   # stroked
        self.raw = []     # raw polygons (no styling)
        self.h = CAP

    # vertical helpers -------------------------------------------------
    def T(self, h):
        return h - self.th / 2

    def mid(self, h, bias=0.0):
        return (self.B + self.T(h)) / 2 + bias * h

    @property
    def Ac(self):
        return ASC - self.th / 2

    @property
    def Dc(self):
        return DSC + self.th / 2

    def x(self, f):
        """x at fraction f of the skeleton width."""
        return self.L + self.W * f

    # drawing ----------------------------------------------------------
    def P(self, pts, closed=False, clip=None, c=None, noslice=False):
        self.paths.append(dict(pts=[p if len(p) == 3 else (p[0], p[1], 0) for p in pts],
                               closed=closed, clip=clip, c=c if c is not None else 0.2 * self.h,
                               noslice=noslice))

    def V(self, x, y0, y1):
        self.P([(x, y0), (x, y1)])

    def Hz(self, x0, x1, y):
        self.P([(x0, y), (x1, y)])

    def D(self, x0, y0, x1, y1, lo=None, hi=None):
        lo = min(y0, y1) if lo is None else lo
        hi = max(y0, y1) if hi is None else hi
        self.P([(x0, y0), (x1, y1)], clip=(lo, hi))

    def dot(self, x, y, scale=1.0):
        d = self.sw * 1.12 * scale
        if self.style.diamond:
            r = d * 0.68
            self.raw.append(Polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)]))
        else:
            self.raw.append(box(x - d / 2, y - d / 2, x + d / 2, y + d / 2))

    def rect(self, x0, y0, x1, y1):
        self.raw.append(box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def poly(self, pts):
        self.raw.append(Polygon(pts))


# ----------------------------------------------------------------------
def _cut_corners(pts, closed, style, c):
    out = []
    n = len(pts)
    for i, (x, y, f) in enumerate(pts):
        if not f or (not closed and (i == 0 or i == n - 1)):
            out.append((x, y))
            continue
        px, py, _ = pts[i - 1]
        nx, ny, _ = pts[(i + 1) % n]
        ax, ay = px - x, py - y
        bx, by = nx - x, ny - y
        la, lb = math.hypot(ax, ay), math.hypot(bx, by)
        if la < 1e-6 or lb < 1e-6:
            out.append((x, y))
            continue
        ox, oy = -(ax / la + bx / lb), -(ay / la + by / lb)
        if style.mode == "chamfer":
            k = 1.0
        else:
            tl_br = (ox < -1e-6 and oy > 1e-6) or (ox > 1e-6 and oy < -1e-6)
            k = style.big if tl_br else style.small
        cc = c * k * f
        if cc <= 0.5:
            out.append((x, y))
            continue
        da, db = min(cc, la * 0.45), min(cc, lb * 0.45)
        out.append((x + ax / la * da, y + ay / la * da))
        out.append((x + bx / lb * db, y + by / lb * db))
    return out


def _outline(g, path):
    s = g.style.s
    pts = _cut_corners(path["pts"], path["closed"], g.style, path["c"])
    sc = [(x, y * s) for x, y in pts]
    if path["closed"]:
        geom = LinearRing(sc)
    else:
        if path["clip"]:
            sc = list(sc)
            for a, b in ((0, 1), (-1, -2)):
                (x0, y0), (x1, y1) = sc[a], sc[b]
                dx, dy = x0 - x1, y0 - y1
                ln = math.hypot(dx, dy)
                lo, hi = path["clip"]
                at_edge = abs(y0 / s - lo) < 2 or abs(y0 / s - hi) < 2
                if ln > 0 and abs(dy) > 1e-6 and at_edge:
                    sc[a] = (x0 + dx / ln * g.sw * 1.5, y0 + dy / ln * g.sw * 1.5)
        geom = LineString(sc)
    poly = geom.buffer(g.sw / 2, cap_style="flat", join_style="mitre", mitre_limit=4.0)
    poly = affinity.scale(poly, 1, 1 / s, origin=(0, 0))
    if path["clip"]:
        lo, hi = path["clip"]
        poly = poly.intersection(box(-5000, lo, 5000, hi))
    return poly, pts


def render(g):
    """Return a shapely (Multi)Polygon for the glyph."""
    polys, ptss = [], []
    for p in g.paths:
        poly, pts = _outline(g, p)
        polys.append(poly)
        ptss.append(pts)
    if g.style.slice_ends:
        k = g.sw * g.style.slice_k
        for i, p in enumerate(g.paths):
            if p["closed"] or p["clip"] or p.get("noslice"):
                continue
            pts = ptss[i]
            others = [polys[j] for j in range(len(polys)) if j != i] + g.raw
            other = unary_union(others).buffer(-2) if others else None
            for a, b in ((0, 1), (-1, -2)):
                (x0, y0), (x1, y1) = pts[a], pts[b]
                if abs(x0 - x1) > 0.3 * abs(y0 - y1) or abs(y0 - y1) < 1:
                    continue
                # skip if a joining stroke already covers the side that would be cut
                probe = Point(x0 - g.sw * 0.35, y0 - 2) if y0 > y1 else Point(x0 + g.sw * 0.35, y0 + 2)
                if other is not None and not other.is_empty and (other.contains(Point(x0, y0)) or other.contains(probe)):
                    continue
                xl, xr = x0 - g.sw / 2 - 2, x0 + g.sw / 2 + 2
                if y0 > y1:   # top end: remove top-left
                    yl, yr = y0 - k - 2 * k / g.sw, y0 + 2 * k / g.sw
                    cut = Polygon([(xl, yl), (xr, yr), (xr, y0 + 50), (xl, y0 + 50)])
                else:         # bottom end: remove bottom-right
                    yl, yr = y0 - 2 * k / g.sw, y0 + k + 2 * k / g.sw
                    cut = Polygon([(xl, yl), (xr, yr), (xr, y0 - 50), (xl, y0 - 50)])
                polys[i] = polys[i].difference(cut)
    geom = unary_union(polys + g.raw)
    return geom.buffer(0)


def to_contours(geom):
    """Shapely geometry -> list of int point lists, TrueType winding (outer CW)."""
    from shapely.geometry.polygon import orient
    if geom.is_empty:
        return []
    polys = [geom] if isinstance(geom, Polygon) else [p for p in getattr(geom, "geoms", []) if isinstance(p, Polygon)]
    contours = []
    for p in polys:
        if p.area < 4:
            continue
        p = orient(p.simplify(0.6, preserve_topology=True), sign=-1.0)
        for ring in [p.exterior] + list(p.interiors):
            pts = [(int(round(x)), int(round(y))) for x, y in ring.coords[:-1]]
            clean = []
            for q in pts:
                if not clean or clean[-1] != q:
                    clean.append(q)
            if len(clean) > 1 and clean[0] == clean[-1]:
                clean.pop()
            # drop collinear points
            changed = True
            while changed and len(clean) > 3:
                changed = False
                for j in range(len(clean)):
                    a, b, c = clean[j - 1], clean[j], clean[(j + 1) % len(clean)]
                    if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) == 0:
                        clean.pop(j)
                        changed = True
                        break
            if len(clean) >= 3:
                contours.append(clean)
    return contours
