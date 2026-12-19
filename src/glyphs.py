"""Glyph skeletons for Basileous Gothic / Mono.

Each entry: name -> (codepoints, gothic body width at Regular, draw(g)).
Width 'sw' means a single-stem glyph. Mono ignores widths (fixed cell).
"""
from engine import R, CAP, XH, ASC, DSC

GL = {}


def glyph(name, cps, width, h=CAP):
    if isinstance(cps, int):
        cps = [cps]

    def deco(fn):
        def run(g):
            g.h = h
            fn(g)
        GL[name] = (cps, width, run)
        return fn
    return deco


def alias(name, cps, src):
    c0, w, fn = GL[src]
    GL[name] = (cps if isinstance(cps, list) else [cps], w, fn)


# ======================================================================
# Shared shapes (h = CAP or XH)
# ======================================================================
def sO(g, h, x0=None, x1=None, y0=None, y1=None):
    x0 = g.L if x0 is None else x0
    x1 = g.R if x1 is None else x1
    y0 = g.B if y0 is None else y0
    y1 = g.T(h) if y1 is None else y1
    g.P([R(x0, y0), R(x0, y1), R(x1, y1), R(x1, y0)], closed=True)


def sC(g, h):
    g.P([(g.R, g.T(h)), R(g.L, g.T(h)), R(g.L, g.B), (g.R, g.B)])


def sH(g, h):
    g.V(g.L, 0, h); g.V(g.R, 0, h); g.Hz(g.L, g.R, g.mid(h))


def sE(g, h):
    g.P([(g.R, g.T(h)), (g.L, g.T(h)), (g.L, g.B), (g.R, g.B)])
    g.Hz(g.L, g.x(0.85), g.mid(h))


def sK(g, h):
    g.V(g.L, 0, h)
    jx, jy = g.L + g.sw * 0.15, h * 0.36
    g.D(g.R + g.sw * 0.1, h, jx, jy, lo=0, hi=h)
    # leg starts on the upper diagonal
    t = 0.38
    sx = jx + (g.R - jx) * t
    sy = jy + (h - jy) * t
    g.D(sx, sy, g.R + g.sw * 0.1, 0, lo=0, hi=h)


def sM(g, h):
    g.P([(g.L, 0), (g.L, h), (g.C, h * 0.32), (g.R, h), (g.R, 0)], clip=(0, h))


def sN(g, h, mirror=False):
    if not mirror:
        g.P([(g.L, 0), (g.L, h), (g.R, 0), (g.R, h)], clip=(0, h))
    else:
        g.P([(g.L, h), (g.L, 0), (g.R, h), (g.R, 0)], clip=(0, h))


def sX(g, h):
    g.D(g.L, h, g.R, 0, lo=0, hi=h)
    g.D(g.L, 0, g.R, h, lo=0, hi=h)


def sT(g, h, top=None):
    y = g.T(h)
    g.Hz(g.L, g.R, y)
    g.V(g.C, 0, y)


def sP(g, h):
    g.V(g.L, 0, h)
    m = g.mid(h, 0.02)
    g.P([(g.L, g.T(h)), R(g.R, g.T(h)), R(g.R, m), (g.L, m)])


def sB(g, h):
    g.V(g.L, 0, h)
    m = g.mid(h, 0.02)
    rr = g.x(0.9)
    g.P([(g.L, g.T(h)), R(rr, g.T(h), 0.7), R(rr, m, 0.7), (g.L, m)])
    g.P([(g.L, m), R(g.R, m, 0.7), R(g.R, g.B, 0.7), (g.L, g.B)])


def sZ3(g, h):  # 3 / З
    g.P([(g.L, g.T(h)), R(g.R, g.T(h)), R(g.R, g.B), (g.L, g.B)])
    g.Hz(g.x(0.3), g.R, g.mid(h, 0.02))


def sS(g, h):
    m = g.mid(h, 0.02)
    g.P([(g.R, g.T(h)), R(g.L, g.T(h)), R(g.L, m), R(g.R, m), R(g.R, g.B), (g.L, g.B)])


def sU(g, h):
    g.P([(g.L, h), R(g.L, g.B), R(g.R, g.B), (g.R, h)])


def sV(g, h):
    g.P([(g.L, h), (g.C, 0), (g.R, h)], clip=(0, h))


def sW(g, h):
    g.P([(g.L, h), (g.x(0.22), 0), (g.C, h * 0.72), (g.x(0.78), 0), (g.R, h)], clip=(0, h))


def sY(g, h):
    j = h * 0.42
    g.P([(g.L, h), (g.C, j), (g.R, h)], clip=(j - g.sw, h))
    g.V(g.C, 0, j + 2)


def sLambda(g, h, lo=0):  # Л / Д body
    g.P([(g.L, lo), (g.x(0.28), g.T(h)), (g.R, g.T(h)), (g.R, lo)], clip=(lo, h))


def sZh(g, h):  # Ж
    g.V(g.C, 0, h)
    jy = h * 0.42
    for side in (-1, 1):
        edge = g.R + g.sw * 0.1 if side > 0 else g.L - g.sw * 0.1
        jx = g.C + side * g.sw * 0.2
        g.D(edge, h, jx, jy, lo=0, hi=h)
        t = 0.38
        sx = jx + (edge - jx) * t
        sy = jy + (h - jy) * t
        g.D(sx, sy, edge, 0, lo=0, hi=h)


def sCh(g, h):  # Ч
    m = g.mid(h, -0.02)
    g.P([(g.L, h), R(g.L, m), (g.R, m)])
    g.V(g.R, 0, h)


def sSh(g, h):  # Ш
    g.P([(g.L, h), (g.L, g.B), (g.R, g.B), (g.R, h)])
    g.V(g.C, g.B, h)


def sTse(g, h, sh=False):  # Ц / Щ
    rr = g.x(0.86)
    tail = DSC * 0.62 if h == CAP else DSC * 0.75
    g.P([(g.L, h), (g.L, g.B), (g.R, g.B), (g.R, tail)])
    g.V(rr, g.B, h)
    if sh:
        g.V((g.L + rr) / 2, g.B, h)


def sSoft(g, h, hard=False):  # Ь / Ъ
    m = g.mid(h, 0.03)
    x0 = g.x(0.3) if hard else g.L
    if hard:
        g.Hz(g.L - g.sw * 0.1, x0, g.T(h))
        g.P([(x0, g.T(h)), (x0, g.B), R(g.R, g.B), R(g.R, m), (x0, m)])
    else:
        g.P([(x0, h), (x0, g.B), R(g.R, g.B), R(g.R, m), (x0, m)])


def sYu(g, h):  # Ю
    g.V(g.L, 0, h)
    xs = g.x(0.34)
    g.Hz(g.L, xs, g.mid(h))
    sO(g, h, x0=xs)


def sYa(g, h):  # Я
    g.V(g.R, 0, h)
    m = g.mid(h, 0.02)
    g.P([(g.R, g.T(h)), R(g.L, g.T(h)), R(g.L, m), (g.R, m)])
    g.D(g.x(0.52), m, g.L - g.sw * 0.05, 0, lo=0, hi=m)


def sGe(g, h):  # Г
    g.P([(g.R, g.T(h)), (g.L, g.T(h)), (g.L, 0)])


def sPe(g, h, soft=False):  # П
    if soft:
        g.P([(g.L, 0), (g.L, g.T(h)), R(g.R, g.T(h)), (g.R, 0)])
    else:
        g.P([(g.L, 0), (g.L, g.T(h)), (g.R, g.T(h)), (g.R, 0)])


def sDe(g, h):  # Д
    lo = DSC * 0.62 if h == CAP else DSC * 0.75
    g.P([(g.x(0.1), g.B), (g.x(0.32), g.T(h)), (g.x(0.9), g.T(h)), (g.x(0.9), g.B)], clip=(g.B - 1, h))
    g.P([(g.L, lo), (g.L, g.B), (g.R, g.B), (g.R, lo)])


def sFe(g, h, lo=0, hi=None):  # Ф
    hi = h if hi is None else hi
    g.V(g.C, lo, hi)
    sO(g, h, y0=h * 0.16 + g.th / 2, y1=h * 0.86 - g.th / 2)


def breve(g, base):
    w = min(g.W * 0.36, 130)
    hgt = 80
    g.P([(g.C - w, base + hgt), R(g.C - w, base + g.th / 2, 0.6), R(g.C + w, base + g.th / 2, 0.6),
         (g.C + w, base + hgt)], c=60, noslice=True)


def sI_mono(g, h, top=True):
    y = g.T(h)
    g.V(g.C, 0, h)
    if g.mono:
        w = g.W * 0.32
        if top:
            g.Hz(g.C - w, g.C + w, y)
        g.Hz(g.C - w, g.C + w, g.B)


# ======================================================================
# Latin capitals
# ======================================================================
@glyph("A", 0x41, 560)
def _(g):
    h = CAP
    g.P([(g.L, 0), R(g.L, g.T(h), 1.1), R(g.R, g.T(h), 1.1), (g.R, 0)])
    g.Hz(g.L, g.R, g.mid(h, -0.04))


@glyph("B", 0x42, 540)
def _(g): sB(g, CAP)


@glyph("C", 0x43, 520)
def _(g): sC(g, CAP)


@glyph("D", 0x44, 560)
def _(g):
    h = CAP
    g.V(g.L, 0, h)
    g.P([(g.L, g.T(h)), R(g.R, g.T(h)), R(g.R, g.B), (g.L, g.B)])


@glyph("E", 0x45, 480)
def _(g): sE(g, CAP)


@glyph("F", 0x46, 460)
def _(g):
    h = CAP
    g.P([(g.R, g.T(h)), (g.L, g.T(h)), (g.L, 0)])
    g.Hz(g.L, g.x(0.85), g.mid(h, -0.02))


@glyph("G", 0x47, 560)
def _(g):
    h = CAP
    m = g.mid(h, -0.03)
    g.P([(g.R, g.T(h)), R(g.L, g.T(h)), R(g.L, g.B), R(g.R, g.B), (g.R, m), (g.x(0.5), m)])


@glyph("H", 0x48, 560)
def _(g): sH(g, CAP)


@glyph("I", 0x49, "sw")
def _(g): sI_mono(g, CAP)


@glyph("J", 0x4A, 460)
def _(g):
    h = CAP
    g.P([(g.R, h), R(g.R, g.B), R(g.L, g.B), (g.L, h * 0.3)])


@glyph("K", 0x4B, 540)
def _(g): sK(g, CAP)


@glyph("L", 0x4C, 440)
def _(g):
    g.P([(g.L, CAP), (g.L, g.B), (g.R, g.B)])


@glyph("M", 0x4D, 680)
def _(g): sM(g, CAP)


@glyph("N", 0x4E, 580)
def _(g): sN(g, CAP)


@glyph("O", 0x4F, 580)
def _(g): sO(g, CAP)


@glyph("P", 0x50, 520)
def _(g): sP(g, CAP)


@glyph("Q", 0x51, 580)
def _(g):
    sO(g, CAP)
    g.D(g.x(0.55), CAP * 0.3, g.R + g.sw * 0.4, -90, lo=-90, hi=CAP * 0.3)


@glyph("R", 0x52, 540)
def _(g):
    sP(g, CAP)
    g.D(g.x(0.42), g.mid(CAP, 0.02), g.R + g.sw * 0.08, 0, lo=0, hi=g.mid(CAP, 0.02))


@glyph("S", 0x53, 520)
def _(g): sS(g, CAP)


@glyph("T", 0x54, 520)
def _(g): sT(g, CAP)


@glyph("U", 0x55, 560)
def _(g): sU(g, CAP)


@glyph("V", 0x56, 580)
def _(g): sV(g, CAP)


@glyph("W", 0x57, 820)
def _(g): sW(g, CAP)


@glyph("X", 0x58, 560)
def _(g): sX(g, CAP)


@glyph("Y", 0x59, 560)
def _(g): sY(g, CAP)


@glyph("Z", 0x5A, 500)
def _(g):
    h = CAP
    g.P([(g.L, g.T(h)), (g.R, g.T(h)), (g.L, g.B), (g.R, g.B)], clip=(0, h))


# ======================================================================
# Latin lowercase
# ======================================================================
def bowl_left(g, h=XH, open_=False):
    """Bowl attached to a stem on the right (a, d, g, q)."""
    g.P([(g.R, g.T(h)), R(g.L, g.T(h)), R(g.L, g.B), (g.R, g.B)])


def bowl_right(g, h=XH):
    g.P([(g.L, g.T(h)), R(g.R, g.T(h)), R(g.R, g.B), (g.L, g.B)])


@glyph("a", 0x61, 450, XH)
def _(g):
    # double-storey so it never reads as o
    m = g.mid(XH, 0.05)
    g.P([(g.L, g.T(XH)), R(g.R, g.T(XH), 0.8), (g.R, 0)])
    g.P([(g.R, m), R(g.L, m, 0.6), R(g.L, g.B, 0.6), (g.R, g.B)])


@glyph("b", 0x62, 460, XH)
def _(g):
    g.V(g.L, 0, ASC); bowl_right(g)


@glyph("c", 0x63, 420, XH)
def _(g): sC(g, XH)


@glyph("d", 0x64, 460, XH)
def _(g):
    g.V(g.R, 0, ASC); bowl_left(g)


@glyph("e", 0x65, 450, XH)
def _(g):
    m = g.mid(XH, 0.03)
    g.P([(g.L, m), (g.R, m), R(g.R, g.T(XH)), R(g.L, g.T(XH)), R(g.L, g.B), (g.R, g.B)])


@glyph("f", 0x66, 300, XH)
def _(g):
    fx = g.x(0.38) if not g.mono else g.x(0.4)
    g.P([(fx, 0), R(fx, g.Ac, 0.55), (g.right + (g.sw * 0.15 if not g.mono else 0), g.Ac)])
    g.Hz(g.left, g.right if not g.mono else g.x(0.85) + g.sw / 2, g.T(XH))
    if g.mono:
        g.Hz(g.x(0.12), g.x(0.72), g.B)


@glyph("g", 0x67, 460, XH)
def _(g):
    bowl_left(g)
    g.P([(g.R, XH), R(g.R, g.Dc), (g.L, g.Dc)])


@glyph("h", 0x68, 450, XH)
def _(g):
    g.V(g.L, 0, ASC)
    g.P([(g.L, g.T(XH)), R(g.R, g.T(XH)), (g.R, 0)])


@glyph("i", 0x69, "sw", XH)
def _(g):
    if g.mono:
        g.P([(g.x(0.15), g.T(XH)), (g.C, g.T(XH)), (g.C, 0)])
        g.Hz(g.x(0.15), g.x(0.85), g.B)
    else:
        g.V(g.C, 0, XH)
    g.dot(g.C, XH + g.sw * 1.35)


@glyph("j", 0x6A, 220, XH)
def _(g):
    x = g.R if not g.mono else g.x(0.65)
    if g.mono:
        g.P([(g.x(0.25), g.T(XH)), (x, g.T(XH)), R(x, g.Dc), (g.L, g.Dc)])
    else:
        g.P([(x, XH), R(x, g.Dc), (g.L, g.Dc)])
    g.dot(x, XH + g.sw * 1.35)


@glyph("k", 0x6B, 430, XH)
def _(g):
    g.V(g.L, 0, ASC)
    jx, jy = g.L + g.sw * 0.15, XH * 0.36
    g.D(g.R + g.sw * 0.1, XH, jx, jy, lo=0, hi=XH)
    t = 0.4
    g.D(jx + (g.R - jx) * t, jy + (XH - jy) * t, g.R + g.sw * 0.1, 0, lo=0, hi=XH)


@glyph("l", 0x6C, "sw", XH)
def _(g):
    if g.mono:
        g.P([(g.x(0.15), g.Ac), (g.C, g.Ac), (g.C, g.B), (g.x(0.85), g.B)])
    else:
        g.V(g.C, 0, ASC)


@glyph("m", 0x6D, 680, XH)
def _(g):
    g.V(g.L, 0, XH)
    g.P([(g.L, g.T(XH)), R(g.C, g.T(XH), 0.7), (g.C, 0)])
    g.P([(g.C, g.T(XH)), R(g.R, g.T(XH), 0.7), (g.R, 0)])


@glyph("n", 0x6E, 450, XH)
def _(g):
    g.V(g.L, 0, XH)
    g.P([(g.L, g.T(XH)), R(g.R, g.T(XH)), (g.R, 0)])


@glyph("o", 0x6F, 460, XH)
def _(g): sO(g, XH)


@glyph("p", 0x70, 460, XH)
def _(g):
    g.V(g.L, DSC, XH); bowl_right(g)


@glyph("q", 0x71, 460, XH)
def _(g):
    g.V(g.R, DSC, XH); bowl_left(g)


@glyph("r", 0x72, 330, XH)
def _(g):
    x0 = g.L if not g.mono else g.x(0.2)
    g.V(x0, 0, XH)
    g.P([(x0, g.T(XH)), R(g.R, g.T(XH), 0.8), (g.R, XH - 120)])


@glyph("s", 0x73, 420, XH)
def _(g): sS(g, XH)


@glyph("t", 0x74, 330, XH)
def _(g):
    tx = g.x(0.32) if not g.mono else g.x(0.38)
    g.P([(tx, XH + 150), R(tx, g.B), (g.R, g.B)])
    g.Hz(g.left, g.right - g.sw * 0.3, g.T(XH))


@glyph("u", 0x75, 450, XH)
def _(g):
    g.P([(g.L, XH), R(g.L, g.B), (g.R, g.B)])
    g.V(g.R, 0, XH)


@glyph("v", 0x76, 460, XH)
def _(g): sV(g, XH)


@glyph("w", 0x77, 680, XH)
def _(g): sW(g, XH)


@glyph("x", 0x78, 450, XH)
def _(g): sX(g, XH)


@glyph("y", 0x79, 460, XH)
def _(g):
    g.P([(g.L, XH), R(g.L, g.B), (g.R, g.B)])
    g.P([(g.R, XH), R(g.R, g.Dc), (g.L, g.Dc)])


@glyph("z", 0x7A, 420, XH)
def _(g):
    g.P([(g.L, g.T(XH)), (g.R, g.T(XH)), (g.L, g.B), (g.R, g.B)], clip=(0, XH))


# ======================================================================
# Figures (tabular)
# ======================================================================
FW = 480


@glyph("zero", 0x30, FW)
def _(g):
    sO(g, CAP)
    if g.mono:
        d = g.sw * 0.9
        g.rect(g.C - d / 2, CAP / 2 - d / 2, g.C + d / 2, CAP / 2 + d / 2)


@glyph("one", 0x31, FW)
def _(g):
    x = g.x(0.55)
    g.P([(g.x(0.15), CAP * 0.78), (x, g.T(CAP)), (x, 0)], clip=(0, CAP))
    g.Hz(g.x(0.15), g.x(0.9), g.B)


@glyph("two", 0x32, FW)
def _(g):
    m = g.mid(CAP, 0.02)
    g.P([(g.L, g.T(CAP)), R(g.R, g.T(CAP)), R(g.R, m), R(g.L, m), (g.L, g.B), (g.R, g.B)])


@glyph("three", 0x33, FW)
def _(g): sZ3(g, CAP)


@glyph("four", 0x34, FW)
def _(g):
    y = CAP * 0.3
    g.P([(g.L, CAP), (g.L, y), (g.R, y)])
    g.V(g.x(0.72), 0, CAP * 0.62)


@glyph("five", 0x35, FW)
def _(g):
    m = g.mid(CAP, 0.04)
    g.P([(g.R, g.T(CAP)), (g.L, g.T(CAP)), (g.L, m), R(g.R, m), R(g.R, g.B), (g.L, g.B)])


@glyph("six", 0x36, FW)
def _(g):
    m = g.mid(CAP, 0.02)
    g.P([(g.R, g.T(CAP)), R(g.L, g.T(CAP)), R(g.L, g.B), R(g.R, g.B), R(g.R, m), (g.L, m)])


@glyph("seven", 0x37, FW)
def _(g):
    g.P([(g.L, g.T(CAP)), (g.R, g.T(CAP)), (g.x(0.32), 0)], clip=(0, CAP))


@glyph("eight", 0x38, FW)
def _(g):
    m = g.mid(CAP, 0.04)
    sO(g, CAP, x0=g.x(0.06), x1=g.x(0.94), y0=m)
    sO(g, CAP, y1=m)


@glyph("nine", 0x39, FW)
def _(g):
    m = g.mid(CAP, -0.02)
    g.P([(g.L, g.B), R(g.R, g.B), R(g.R, g.T(CAP)), R(g.L, g.T(CAP)), R(g.L, m), (g.R, m)])


# ======================================================================
# Punctuation & symbols
# ======================================================================
MATH = 330  # math axis


@glyph("space", 0x20, 200)
def _(g): pass


alias("nbspace", 0xA0, "space")


@glyph("exclam", 0x21, "sw")
def _(g):
    g.V(g.C, CAP * 0.3, CAP)
    g.dot(g.C, g.sw * 0.56)


@glyph("quotedbl", 0x22, 220)
def _(g):
    g.V(g.L, CAP * 0.66, CAP); g.V(g.R, CAP * 0.66, CAP)


@glyph("quotesingle", 0x27, "sw")
def _(g): g.V(g.C, CAP * 0.66, CAP)


@glyph("numbersign", 0x23, 520)
def _(g):
    g.D(g.x(0.36), CAP, g.x(0.22), 0, lo=0, hi=CAP)
    g.D(g.x(0.82), CAP, g.x(0.68), 0, lo=0, hi=CAP)
    g.Hz(g.L, g.R, CAP * 0.66); g.Hz(g.L, g.R, CAP * 0.32)


@glyph("dollar", 0x24, 520)
def _(g):
    sS(g, CAP)
    g.V(g.C, -90, CAP + 90)


@glyph("percent", 0x25, 640)
def _(g):
    s = g.W * 0.32
    sO(g, CAP, x0=g.L, x1=g.L + s, y0=CAP * 0.56, y1=g.T(CAP))
    sO(g, CAP, x0=g.R - s, x1=g.R, y0=g.B, y1=CAP * 0.44)
    g.D(g.x(0.15), 0, g.x(0.85), CAP, lo=0, hi=CAP)


@glyph("ampersand", 0x26, 580)
def _(g):
    m = g.mid(CAP, 0.04)
    sO(g, CAP, x0=g.x(0.06), x1=g.x(0.62), y0=m, y1=g.T(CAP))
    g.P([(g.x(0.06), m), R(g.x(0.06), g.B), R(g.x(0.8), g.B, 0.6), (g.R, CAP * 0.36)])
    g.D(g.x(0.3), m, g.R + g.sw * 0.1, 0, lo=0, hi=m)



def _narrow(g, half):
    """Horizontal extent for bracket-like glyphs: full body in Gothic, centred slot in Mono."""
    if g.mono:
        return g.C - half, g.C + half
    return g.L, g.R

@glyph("parenleft", 0x28, 230)
def _(g):
    L, R_ = _narrow(g, 80)
    t, b = CAP + 60, -120
    g.P([(R_, t), (L, t - 170), (L, b + 170), (R_, b)], clip=(b, t))


@glyph("parenright", 0x29, 230)
def _(g):
    L, R_ = _narrow(g, 80)
    t, b = CAP + 60, -120
    g.P([(L, t), (R_, t - 170), (R_, b + 170), (L, b)], clip=(b, t))


@glyph("asterisk", 0x2A, 420)
def _(g):
    cy, r = CAP * 0.72, min(g.W * 0.5, 160)
    g.V(g.C, cy - r, cy + r)
    import math
    for a in (30, 150):
        dx, dy = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        g.P([(g.C - dx, cy - dy), (g.C + dx, cy + dy)])


@glyph("plus", 0x2B, 480)
def _(g):
    r = min(g.W / 2, 200)
    g.Hz(g.C - r, g.C + r, MATH); g.V(g.C, MATH - r, MATH + r)


@glyph("comma", 0x2C, "sw")
def _(g):
    g.dot(g.C, g.sw * 0.56)
    g.D(g.C + g.sw * 0.25, g.sw * 0.3, g.C - g.sw * 0.4, -150, lo=-150, hi=g.sw * 0.3)


@glyph("hyphen", 0x2D, 320)
def _(g): g.Hz(g.L, g.R, MATH - 20)


@glyph("period", 0x2E, "sw")
def _(g): g.dot(g.C, g.sw * 0.56)


@glyph("slash", 0x2F, 380)
def _(g): g.D(g.L, -100, g.R, CAP + 60)


@glyph("colon", 0x3A, "sw")
def _(g):
    g.dot(g.C, g.sw * 0.56); g.dot(g.C, XH - g.sw * 0.56)


@glyph("semicolon", 0x3B, "sw")
def _(g):
    g.dot(g.C, XH - g.sw * 0.56)
    g.dot(g.C, g.sw * 0.56)
    g.D(g.C + g.sw * 0.25, g.sw * 0.3, g.C - g.sw * 0.4, -150, lo=-150, hi=g.sw * 0.3)


@glyph("less", 0x3C, 460)
def _(g):
    r = min(g.W / 2, 200)
    g.P([(g.C + r, MATH + r), (g.C - r, MATH), (g.C + r, MATH - r)])


@glyph("greater", 0x3E, 460)
def _(g):
    r = min(g.W / 2, 200)
    g.P([(g.C - r, MATH + r), (g.C + r, MATH), (g.C - r, MATH - r)])


@glyph("equal", 0x3D, 480)
def _(g):
    r = min(g.W / 2, 200)
    g.Hz(g.C - r, g.C + r, MATH + 90); g.Hz(g.C - r, g.C + r, MATH - 90)


@glyph("question", 0x3F, 460)
def _(g):
    m = CAP * 0.5
    g.P([(g.L, g.T(CAP)), R(g.R, g.T(CAP)), R(g.R, m), (g.C, m), (g.C, CAP * 0.28)])
    g.dot(g.C, g.sw * 0.56)


@glyph("at", 0x40, 720)
def _(g):
    y0, y1 = CAP * 0.24, CAP * 0.66
    xi0, xi1 = g.x(0.34), g.x(0.68)
    sO(g, CAP, x0=xi0, x1=xi1, y0=y0, y1=y1)
    g.P([(xi1, y1), (xi1, y0), (g.R, y0), R(g.R, g.T(CAP)), R(g.L, g.T(CAP)), R(g.L, -60 + g.th / 2),
         (g.R, -60 + g.th / 2)])


@glyph("bracketleft", 0x5B, 230)
def _(g):
    L, R_ = _narrow(g, 80)
    t, b = CAP + 60, -120
    g.P([(R_, t - g.th / 2), (L, t - g.th / 2), (L, b + g.th / 2), (R_, b + g.th / 2)])


@glyph("backslash", 0x5C, 380)
def _(g): g.D(g.L, CAP + 60, g.R, -100)


@glyph("bracketright", 0x5D, 230)
def _(g):
    L, R_ = _narrow(g, 80)
    t, b = CAP + 60, -120
    g.P([(L, t - g.th / 2), (R_, t - g.th / 2), (R_, b + g.th / 2), (L, b + g.th / 2)])


@glyph("asciicircum", 0x5E, 460)
def _(g):
    g.P([(g.L, CAP * 0.45), (g.C, CAP), (g.R, CAP * 0.45)], clip=(CAP * 0.45, CAP))


@glyph("underscore", 0x5F, 500)
def _(g): g.Hz(g.left, g.right, -120)


@glyph("grave", 0x60, 200)
def _(g): g.D(g.L, CAP + 120, g.R, CAP - 10)


@glyph("braceleft", 0x7B, 280)
def _(g):
    L, R_ = _narrow(g, 95)
    t, b, m = CAP + 60, -120, (CAP - 60) / 2
    x = (L + R_) / 2
    g.P([(R_, t - g.th / 2), (x, t - g.th / 2), (x, m + 60), (L, m), (x, m - 60), (x, b + g.th / 2),
         (R_, b + g.th / 2)])


@glyph("bar", 0x7C, "sw")
def _(g): g.V(g.C, -150, CAP + 100)


@glyph("braceright", 0x7D, 280)
def _(g):
    L, R_ = _narrow(g, 95)
    t, b, m = CAP + 60, -120, (CAP - 60) / 2
    x = (L + R_) / 2
    g.P([(L, t - g.th / 2), (x, t - g.th / 2), (x, m + 60), (R_, m), (x, m - 60), (x, b + g.th / 2),
         (L, b + g.th / 2)])


@glyph("asciitilde", 0x7E, 480)
def _(g):
    a, b = MATH - 50, MATH + 50
    g.P([(g.L, a), (g.x(0.33), b), (g.x(0.67), a), (g.R, b)], clip=(a - g.th * 0.6, b + g.th * 0.6))


# extras ---------------------------------------------------------------
@glyph("endash", 0x2013, 500)
def _(g): g.Hz(g.left, g.right, MATH - 20)


@glyph("emdash", 0x2014, 1000)
def _(g): g.Hz(g.left, g.right, MATH - 20)


def _qmark(g, x, y, up):
    g.dot(x, y)
    if up:
        g.D(x + g.sw * 0.25, y - g.sw * 0.25, x - g.sw * 0.35, y - 150, lo=y - 150, hi=y)
    else:
        g.D(x - g.sw * 0.25, y + g.sw * 0.25, x + g.sw * 0.35, y + 150, lo=y, hi=y + 150)


@glyph("quoteleft", 0x2018, "sw")
def _(g): _qmark(g, g.C, CAP - 160, False)


@glyph("quoteright", 0x2019, "sw")
def _(g): _qmark(g, g.C, CAP - 20, True)


@glyph("quotedblleft", 0x201C, 260)
def _(g):
    _qmark(g, g.L, CAP - 160, False); _qmark(g, g.R, CAP - 160, False)


@glyph("quotedblright", 0x201D, 260)
def _(g):
    _qmark(g, g.L, CAP - 20, True); _qmark(g, g.R, CAP - 20, True)


@glyph("quotedblbase", 0x201E, 260)
def _(g):
    _qmark(g, g.L, g.sw * 0.56, True); _qmark(g, g.R, g.sw * 0.56, True)


def _guil(g, x0, x1, right):
    r = (x1 - x0)
    a, b = (x0, x1) if right else (x1, x0)
    g.P([(a, MATH + r * 0.9), (b, MATH), (a, MATH - r * 0.9)])


@glyph("guillemotleft", 0xAB, 440)
def _(g):
    _guil(g, g.L, g.x(0.45), False); _guil(g, g.x(0.55), g.R, False)


@glyph("guillemotright", 0xBB, 440)
def _(g):
    _guil(g, g.L, g.x(0.45), True); _guil(g, g.x(0.55), g.R, True)


@glyph("bullet", 0x2022, 300)
def _(g): g.dot(g.C, MATH, 1.6)


@glyph("ellipsis", 0x2026, 720)
def _(g):
    for f in (0.0, 0.5, 1.0):
        g.dot(g.x(f), g.sw * 0.56)


@glyph("degree", 0xB0, 300)
def _(g):
    r = min(g.W / 2, 110)
    sO(g, CAP, x0=g.C - r, x1=g.C + r, y0=CAP - 2 * r, y1=g.T(CAP))


@glyph("numero", 0x2116, 860)
def _(g):
    xs = g.x(0.62)
    g.P([(g.L, 0), (g.L, CAP), (xs, 0), (xs, CAP)], clip=(0, CAP))
    sO(g, XH, x0=g.x(0.74), x1=g.R, y0=CAP * 0.42, y1=g.T(CAP))
    g.Hz(g.x(0.74) - g.sw * 0.5, g.R + g.sw * 0.5, CAP * 0.26)


@glyph("Euro", 0x20AC, 560)
def _(g):
    x0 = g.x(0.12)
    g.P([(g.R, g.T(CAP)), R(x0, g.T(CAP)), R(x0, g.B), (g.R, g.B)])
    g.Hz(g.L - g.sw * 0.3, g.x(0.7), CAP * 0.6)
    g.Hz(g.L - g.sw * 0.3, g.x(0.62), CAP * 0.4)


@glyph("copyright", 0xA9, 760)
def _(g):
    sO(g, CAP)
    g.h = XH
    i0, i1 = g.x(0.3), g.x(0.72)
    g.P([(i1, CAP * 0.72), R(i0, CAP * 0.72), R(i0, CAP * 0.28), (i1, CAP * 0.28)], c=60)


# arrows
@glyph("arrowleft", 0x2190, 640)
def _(g):
    r = min(g.W * 0.38, 170)
    g.Hz(g.L, g.R, MATH)
    g.P([(g.L + r, MATH + r), (g.L, MATH), (g.L + r, MATH - r)])


@glyph("arrowright", 0x2192, 640)
def _(g):
    r = min(g.W * 0.38, 170)
    g.Hz(g.L, g.R, MATH)
    g.P([(g.R - r, MATH + r), (g.R, MATH), (g.R - r, MATH - r)])


@glyph("arrowup", 0x2191, 520)
def _(g):
    r = min(g.W * 0.45, 190)
    g.V(g.C, 0, CAP)
    g.P([(g.C - r, CAP - r), (g.C, CAP - g.sw * 0.4), (g.C + r, CAP - r)])


@glyph("arrowdown", 0x2193, 520)
def _(g):
    r = min(g.W * 0.45, 190)
    g.V(g.C, 0, CAP)
    g.P([(g.C - r, r), (g.C, g.sw * 0.4), (g.C + r, r)])


# ======================================================================
# Cyrillic (Bulgarian set, Russian-style default forms)
# ======================================================================
CYR_SAME_UC = {0x410: "A", 0x412: "B", 0x415: "E", 0x41A: "K", 0x41C: "M", 0x41D: "H", 0x41E: "O",
               0x420: "P", 0x421: "C", 0x422: "T", 0x425: "X"}
CYR_SAME_LC = {0x430: "a", 0x435: "e", 0x43E: "o", 0x440: "p", 0x441: "c", 0x443: "y", 0x445: "x"}
for cp, src in list(CYR_SAME_UC.items()) + list(CYR_SAME_LC.items()):
    alias("uni%04X" % cp, cp, src)


def cyr(cpU, cpL, wU, wL, fn):
    @glyph("uni%04X" % cpU, cpU, wU, CAP)
    def _u(g): fn(g, CAP)

    @glyph("uni%04X" % cpL, cpL, wL, XH)
    def _l(g): fn(g, XH)


def sBe(g, h):
    m = g.mid(h, 0.03)
    g.P([(g.R, g.T(h)), (g.L, g.T(h)), (g.L, g.B), R(g.R, g.B), R(g.R, m), (g.L, m)])


def sVe_low(g, h):
    sB(g, h)


def sI(g, h):
    sN(g, h, mirror=True)


def sIk(g, h):
    sN(g, h, mirror=True)
    breve(g, h + (60 if h == CAP else 70))


def sUcyr(g, h):
    if h == CAP:
        m = g.mid(h, -0.02)
        g.P([(g.L, h), R(g.L, m), (g.R, m)])
        g.P([(g.R, h), R(g.R, g.B), (g.L, g.B)])


cyr(0x411, 0x431, 520, 450, lambda g, h: sBe(g, h) if h == CAP else None)


@glyph("uni0431", 0x431, 460, XH)
def _(g):  # б: o with a flag rising to ascender
    sO(g, XH)
    g.P([(g.L, g.T(XH) - 10), (g.L, g.Ac), R(g.R, g.Ac, 0.5), (g.R, g.Ac - 60)], c=40)


cyr(0x413, 0x433, 440, 370, sGe)
cyr(0x414, 0x434, 600, 500, sDe)
cyr(0x416, 0x436, 760, 640, sZh)
cyr(0x417, 0x437, 500, 420, sZ3)
cyr(0x418, 0x438, 580, 460, sI)
cyr(0x419, 0x439, 580, 460, sIk)
cyr(0x41B, 0x43B, 560, 460, sLambda)
cyr(0x41F, 0x43F, 560, 450, lambda g, h: sPe(g, h, soft=(h == XH)))
cyr(0x424, 0x444, 660, 600, lambda g, h: sFe(g, h) if h == CAP else sFe(g, h, lo=DSC, hi=ASC))
cyr(0x426, 0x446, 600, 480, sTse)
cyr(0x427, 0x447, 520, 440, sCh)
cyr(0x428, 0x448, 760, 640, sSh)
cyr(0x429, 0x449, 800, 680, lambda g, h: sTse(g, h, sh=True))
cyr(0x42A, 0x44A, 600, 500, lambda g, h: sSoft(g, h, hard=True))
cyr(0x42C, 0x44C, 520, 430, sSoft)
cyr(0x42E, 0x44E, 780, 660, sYu)
cyr(0x42F, 0x44F, 540, 440, sYa)
cyr(0x412, 0x432, 540, 440, sB)        # в as small B (overrides alias for В → same shape)
cyr(0x41A, 0x43A, 540, 430, sK)
cyr(0x41C, 0x43C, 680, 560, sM)
cyr(0x41D, 0x43D, 560, 450, sH)
cyr(0x422, 0x442, 520, 440, sT)


@glyph("uni0423", 0x423, 560, CAP)
def _(g): sUcyr(g, CAP)


@glyph("uni0411", 0x411, 520, CAP)
def _(g): sBe(g, CAP)
