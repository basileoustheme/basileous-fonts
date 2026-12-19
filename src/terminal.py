"""Mono-only cell glyphs: box drawing, blocks, shades, braille, Powerline."""
from engine import HHEA_ASC, HHEA_DSC

TERM = {}  # name -> (cp, draw(g, cell))

Y0, Y1 = HHEA_DSC, HHEA_ASC          # cell vertical extent
CY = (Y0 + Y1) / 2


def term(name, cp):
    def deco(fn):
        TERM[name] = (cp, fn)
        return fn
    return deco


# ---------------------------------------------------------------- box drawing
# arms: (left, right, up, down) each 0 none, 1 light, 2 heavy, 3 double
BOX = {
    0x2500: (1, 1, 0, 0), 0x2501: (2, 2, 0, 0), 0x2502: (0, 0, 1, 1), 0x2503: (0, 0, 2, 2),
    0x250C: (0, 1, 0, 1), 0x250F: (0, 2, 0, 2), 0x2510: (1, 0, 0, 1), 0x2513: (2, 0, 0, 2),
    0x2514: (0, 1, 1, 0), 0x2517: (0, 2, 2, 0), 0x2518: (1, 0, 1, 0), 0x251B: (2, 0, 2, 0),
    0x251C: (0, 1, 1, 1), 0x2523: (0, 2, 2, 2), 0x2524: (1, 0, 1, 1), 0x252B: (2, 0, 2, 2),
    0x252C: (1, 1, 0, 1), 0x2533: (2, 2, 0, 2), 0x2534: (1, 1, 1, 0), 0x253B: (2, 2, 2, 0),
    0x253C: (1, 1, 1, 1), 0x254B: (2, 2, 2, 2),
    0x2550: (3, 3, 0, 0), 0x2551: (0, 0, 3, 3), 0x2554: (0, 3, 0, 3), 0x2557: (3, 0, 0, 3),
    0x255A: (0, 3, 3, 0), 0x255D: (3, 0, 3, 0), 0x2560: (0, 3, 3, 3), 0x2563: (3, 0, 3, 3),
    0x2566: (3, 3, 0, 3), 0x2569: (3, 3, 3, 0), 0x256C: (3, 3, 3, 3),
    0x2574: (1, 0, 0, 0), 0x2575: (0, 0, 1, 0), 0x2576: (0, 1, 0, 0), 0x2577: (0, 0, 0, 1),
    0x2578: (2, 0, 0, 0), 0x2579: (0, 0, 2, 0), 0x257A: (0, 2, 0, 0), 0x257B: (0, 0, 0, 2),
}


def _box(g, arms, adv):
    lt = round(g.sw * 0.85)
    hv = round(g.sw * 1.7)
    gap = round(g.sw * 0.9)
    cx = adv / 2
    wid = {1: lt, 2: hv, 3: lt}
    l, r, u, d = arms
    # extent of centre so joins are solid
    hw = max(wid.get(u, 0), wid.get(d, 0)) / 2
    vw = max(wid.get(l, 0), wid.get(r, 0)) / 2
    if 3 in arms:
        hw = max(hw, gap / 2 + lt) if (u == 3 or d == 3) else hw
        vw = max(vw, gap / 2 + lt) if (l == 3 or r == 3) else vw

    def hbar(x0, x1, kind):
        if kind == 3:
            for s in (-1, 1):
                yc = CY + s * (gap / 2 + lt / 2)
                g.rect(x0, yc - lt / 2, x1, yc + lt / 2)
        else:
            w = wid[kind]
            g.rect(x0, CY - w / 2, x1, CY + w / 2)

    def vbar(y0, y1, kind):
        if kind == 3:
            for s in (-1, 1):
                xc = cx + s * (gap / 2 + lt / 2)
                g.rect(xc - lt / 2, y0, xc + lt / 2, y1)
        else:
            w = wid[kind]
            g.rect(cx - w / 2, y0, cx + w / 2, y1)

    if 3 in arms:
        _double(g, arms, adv, lt, gap)
        return
    if l:
        hbar(0, cx + (hw if (u or d) else 0), l)
    if r:
        hbar(cx - (hw if (u or d) else 0), adv, r)
    if u:
        vbar(CY - (vw if (l or r) else 0), Y1, u)
    if d:
        vbar(Y0, CY + (vw if (l or r) else 0), d)


def _double(g, arms, adv, lt, gap):
    from shapely.geometry import LineString
    l, r, u, d = arms
    cx = adv / 2
    o = gap / 2 + lt / 2
    for qx, qy in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        hx = l if qx < 0 else r
        vy = u if qy > 0 else d
        ex = 0 if qx < 0 else adv
        ey = Y1 if qy > 0 else Y0
        if hx and vy:
            pts = [(ex, CY + qy * o), (cx + qx * o, CY + qy * o), (cx + qx * o, ey)]
        elif hx:
            pts = [(ex, CY + qy * o), (cx - qx * o - qx * lt / 2, CY + qy * o)]
        elif vy:
            pts = [(cx + qx * o, ey), (cx + qx * o, CY - qy * o - qy * lt / 2)]
        else:
            continue
        g.raw.append(LineString(pts).buffer(lt / 2, cap_style="flat", join_style="mitre", mitre_limit=3))


for cp, arms in BOX.items():
    def mk(arms):
        return lambda g, adv: _box(g, arms, adv)
    TERM["uni%04X" % cp] = (cp, mk(arms))


# chamfered "rounded" corners (Basileous has no round corners)
def _arc(g, adv, dx, dy):
    lt = round(g.sw * 0.85)
    cx = adv / 2
    c = min(adv * 0.32, 150)
    # path: from arm end along x to near centre, chamfer, then along y
    from shapely.geometry import LineString
    pts = [(cx + dx * adv / 2 + dx * 2, CY), (cx + dx * c, CY), (cx, CY + dy * c), (cx, (Y1 if dy > 0 else Y0) + dy * 2)]
    g.raw.append(LineString(pts).buffer(lt / 2, cap_style="flat", join_style="mitre", mitre_limit=3))


for cp, (dx, dy) in {0x256D: (1, -1), 0x256E: (-1, -1), 0x256F: (-1, 1), 0x2570: (1, 1)}.items():
    def mk(dx, dy):
        return lambda g, adv: _arc(g, adv, dx, dy)
    TERM["uni%04X" % cp] = (cp, mk(dx, dy))


# ---------------------------------------------------------------- blocks
H = Y1 - Y0
blocks = {
    0x2580: lambda g, a: g.rect(0, CY, a, Y1),
    0x2584: lambda g, a: g.rect(0, Y0, a, CY),
    0x2588: lambda g, a: g.rect(0, Y0, a, Y1),
    0x258C: lambda g, a: g.rect(0, Y0, a / 2, Y1),
    0x2590: lambda g, a: g.rect(a / 2, Y0, a, Y1),
    0x2594: lambda g, a: g.rect(0, Y1 - H / 8, a, Y1),
    0x2595: lambda g, a: g.rect(a * 7 / 8, Y0, a, Y1),
}
for i in range(1, 8):   # lower eighths ▁..▇ (2581-2587), left eighths ▉..▏ (2589-258F)
    blocks[0x2580 + i] = (lambda i: lambda g, a: g.rect(0, Y0, a, Y0 + H * i / 8))(i)
    blocks[0x2588 + i] = (lambda i: lambda g, a: g.rect(0, Y0, a * (8 - i) / 8, Y1))(i)
for cp, fn in blocks.items():
    TERM["uni%04X" % cp] = (cp, fn)


def _shade(g, a, density):
    # pixel grid: 4 cols x 8 rows
    cols, rows = 4, 10
    cw, ch = a / cols, H / rows
    for r in range(rows):
        for c in range(cols):
            on = {1: (r % 2 == 0 and c % 2 == 0), 2: ((r + c) % 2 == 0), 3: not (r % 2 == 0 and c % 2 == 0)}[density]
            if on:
                g.rect(c * cw, Y0 + r * ch, (c + 1) * cw, Y0 + (r + 1) * ch)


for cp, d in ((0x2591, 1), (0x2592, 2), (0x2593, 3)):
    TERM["uni%04X" % cp] = (cp, (lambda d: lambda g, a: _shade(g, a, d))(d))


# ---------------------------------------------------------------- braille (btop graphs)
def _braille(g, a, bits):
    # dot order: 1,2,3,7 left column top->bottom; 4,5,6,8 right
    pos = {0: (0, 0), 1: (0, 1), 2: (0, 2), 6: (0, 3), 3: (1, 0), 4: (1, 1), 5: (1, 2), 7: (1, 3)}
    d = a * 0.2
    xs = (a * 0.3, a * 0.7)
    top, bot = Y1 - H * 0.16, Y0 + H * 0.16
    ys = [top - (top - bot) * k / 3 for k in range(4)]
    for b in range(8):
        if bits & (1 << b):
            cx, cy = xs[pos[b][0]], ys[pos[b][1]]
            g.rect(cx - d / 2, cy - d / 2, cx + d / 2, cy + d / 2)


for n in range(256):
    TERM["uni%04X" % (0x2800 + n)] = (0x2800 + n, (lambda n: lambda g, a: _braille(g, a, n))(n))


# ---------------------------------------------------------------- Powerline
def _tri(pts):
    return lambda g, a: g.poly([(x * a, y) for x, y in pts])


def _chev(right):
    def f(g, a):
        from shapely.geometry import LineString
        lt = round(g.sw * 0.75)
        if right:
            pts = [(0, Y1 + 40), (a, CY), (0, Y0 - 40)]
        else:
            pts = [(a, Y1 + 40), (0, CY), (a, Y0 - 40)]
        from shapely.geometry import box as B
        geom = LineString(pts).buffer(lt / 2, cap_style="flat", join_style="mitre", mitre_limit=6)
        g.raw.append(geom.intersection(B(0, Y0, a, Y1)))
    return f


TERM["uniE0B0"] = (0xE0B0, _tri([(0, Y0), (1, CY), (0, Y1)]))
TERM["uniE0B1"] = (0xE0B1, _chev(True))
TERM["uniE0B2"] = (0xE0B2, _tri([(1, Y0), (1, Y1), (0, CY)]))
TERM["uniE0B3"] = (0xE0B3, _chev(False))
TERM["uniE0B8"] = (0xE0B8, _tri([(0, Y0), (1, Y0), (0, Y1)]))
TERM["uniE0BA"] = (0xE0BA, _tri([(1, Y0), (1, Y1), (0, Y0)]))
TERM["uniE0BC"] = (0xE0BC, _tri([(0, Y1), (1, Y1), (0, Y0)]))
TERM["uniE0BE"] = (0xE0BE, _tri([(0, Y1), (1, Y1), (1, Y0)]))


def _branch(g, a):
    from shapely.geometry import LineString
    lt = g.sw * 0.8
    x0, x1 = a * 0.32, a * 0.7
    g.raw.append(LineString([(x0, -20), (x0, 720)]).buffer(lt / 2, cap_style="flat"))
    g.raw.append(LineString([(x0, 160), (x1, 380), (x1, 560)]).buffer(lt / 2, cap_style="flat", join_style="mitre"))
    for (x, y) in ((x0, 720), (x1, 600)):
        r = lt * 1.1
        g.poly([(x, y - r), (x + r, y), (x, y + r), (x - r, y)])


def _lock(g, a):
    from shapely.geometry import LineString
    lt = g.sw * 0.75
    g.rect(a * 0.18, 0, a * 0.82, 380)
    g.raw.append(LineString([(a * 0.3, 380), (a * 0.3, 560), (a * 0.7, 560), (a * 0.7, 380)])
                 .buffer(lt / 2, cap_style="flat", join_style="mitre"))


TERM["uniE0A0"] = (0xE0A0, _branch)
TERM["uniE0A2"] = (0xE0A2, _lock)
