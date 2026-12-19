import os, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

import engine
from engine import Ctx, CHAMFER, TEXTURA, render, to_contours, CAP, XH, HHEA_ASC, HHEA_DSC
from glyphs import GL
from terminal import TERM

OUT = os.path.join(os.path.dirname(__file__), "..", "out")
VERSION = "0.1"
COPYRIGHT = "Copyright 2026 Vasil Vasilev"

SW = {("Gothic", "Regular"): 92, ("Gothic", "Bold"): 146, ("Mono", "Regular"): 82, ("Mono", "Bold"): 128}
MONO_ADV = 600
MONO_WIDE = {"M", "W", "m", "w", "percent", "at", "numero", "ellipsis", "emdash",
             "uni0416", "uni0436", "uni0428", "uni0448", "uni0429", "uni0449", "uni042E", "uni044E",
             "uni0426", "uni0446", "uni0414", "uni0434", "ampersand", "uni0424", "uni0444", "copyright"}


def draw_pen(contours):
    pen = TTGlyphPen(None)
    for c in contours:
        pen.moveTo(c[0])
        for p in c[1:]:
            pen.lineTo(p)
        pen.closePath()
    return pen.glyph()


def build(family, style, weight):
    mono = family == "Mono"
    wf = style.weight if not mono else 1 + (style.weight - 1) * 0.6
    if weight == "Bold":
        wf = 1 + (wf - 1) * 0.3
    sw = round(SW[(family, weight)] * wf)
    reg_sw = round(SW[(family, "Regular")] * wf)
    glyphs, metrics, cmap = {}, {}, {}
    order = [".notdef"]

    # .notdef
    adv0 = MONO_ADV if mono else 500
    pen = TTGlyphPen(None)
    for (x0, y0, x1, y1, cw) in ((60, 0, adv0 - 60, CAP, True), (110, 50, adv0 - 110, CAP - 50, False)):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        if not cw:
            pts = pts[::-1]
        pen.moveTo(pts[0]); [pen.lineTo(p) for p in pts[1:]]; pen.closePath()
    glyphs[".notdef"] = pen.glyph()
    metrics[".notdef"] = (adv0, 60)

    for name, (cps, width, fn) in GL.items():
        if mono:
            sb = 20 if name in MONO_WIDE else 56
            body = MONO_ADV - 2 * sb
            if name in ("emdash", "underscore"):
                sb, body = 0, MONO_ADV
            g = Ctx(style, sw, body, sb, True, adv=MONO_ADV)
        else:
            sb = round(reg_sw * (0.62 if style.mode == 'chamfer' else 0.5) + (sw - reg_sw) * 0.22)
            if width == "sw":
                body = sw
            else:
                body = width * (style.width if weight == "Regular" else (1 + style.width) / 2 * 1.05) + (sw - reg_sw) * 0.9
            if name in ("emdash",):
                sb, body = 0, 1000
            if name in ("endash", "underscore"):
                sb = 0
            g = Ctx(style, sw, body, sb, False)
            if name == "space":
                g.adv = 240 if weight == "Regular" else 260
        fn(g)
        geom = render(g)
        glyphs[name] = draw_pen(to_contours(geom))
        metrics[name] = (round(g.adv), 0)
        order.append(name)
        for cp in cps:
            cmap[cp] = name

    if mono:
        for name, (cp, fn) in TERM.items():
            g = Ctx(style, sw, MONO_ADV, 0, True, adv=MONO_ADV)
            fn(g, MONO_ADV)
            geom = render(g)
            glyphs[name] = draw_pen(to_contours(geom))
            metrics[name] = (MONO_ADV, 0)
            order.append(name)
            cmap[cp] = name

    fam = f"Basileous {family} {style.name}"
    ps = fam.replace(" ", "") + "-" + weight
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    glyf = fb.font["glyf"]
    hm = {}
    for n in order:
        gl = glyf[n]
        gl.recalcBounds(glyf)
        lsb = gl.xMin if gl.numberOfContours else 0
        hm[n] = (metrics[n][0], lsb)
    fb.setupHorizontalMetrics(hm)
    fb.setupHorizontalHeader(ascent=HHEA_ASC, descent=HHEA_DSC, lineGap=0)
    fb.setupNameTable({
        "copyright": COPYRIGHT,
        "familyName": fam,
        "styleName": weight,
        "uniqueFontIdentifier": f"{VERSION};BSLS;{ps}",
        "fullName": f"{fam} {weight}",
        "psName": ps,
        "version": f"Version {VERSION}",
        "manufacturer": "Basileous",
        "designer": "Vasil Vasilev",
        "vendorURL": "https://basileous.com",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://openfontlicense.org",
    })
    bold = weight == "Bold"
    fb.setupOS2(
        version=4, usWeightClass=700 if bold else 400, usWidthClass=5, fsType=0,
        achVendID="BSLS", fsSelection=(0x20 if bold else 0x40) | 0x80,
        sTypoAscender=HHEA_ASC, sTypoDescender=HHEA_DSC, sTypoLineGap=0,
        usWinAscent=HHEA_ASC, usWinDescent=-HHEA_DSC, sxHeight=XH, sCapHeight=CAP,
        ulUnicodeRange1=(1 << 0) | (1 << 1) | (1 << 9), ulCodePageRange1=(1 << 0) | (1 << 2),
        panose={"bFamilyType": 2, "bSerifStyle": 11, "bWeight": 8 if bold else 5,
                "bProportion": 9 if mono else 3, "bContrast": 2, "bStrokeVariation": 2,
                "bArmStyle": 2, "bLetterForm": 2, "bMidline": 2, "bXHeight": 4},
    )
    fb.setupPost(isFixedPitch=1 if mono else 0, underlinePosition=-150, underlineThickness=sw // 2)
    fb.font["head"].macStyle = 1 if bold else 0
    fb.font["OS/2"].xAvgCharWidth = round(sum(v[0] for v in hm.values()) / len(hm)) if not mono else MONO_ADV
    os.makedirs(os.path.join(OUT, "ttf"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "woff2"), exist_ok=True)
    path = os.path.join(OUT, "ttf", ps + ".ttf")
    fb.save(path)
    f = TTFont(path)
    f.flavor = "woff2"
    f.save(os.path.join(OUT, "woff2", ps + ".woff2"))
    return path, len(order)


if __name__ == "__main__":
    which = sys.argv[1:] or ["all"]
    for family in ("Gothic", "Mono"):
        for style in (CHAMFER, TEXTURA):
            for weight in ("Regular", "Bold"):
                if "all" not in which and family not in which:
                    continue
                p, n = build(family, style, weight)
                print(os.path.basename(p), n, "glyphs")
