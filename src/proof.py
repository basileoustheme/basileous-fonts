import sys, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "..", "out")
LINES = [
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "abcdefghijklmnopqrstuvwxyz",
    "0123456789 !?.,:;'\"#$%&@*+-=/\\|_^~`()[]{}<>",
    "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЬЮЯ",
    "абвгдежзийклмнопрстуфхцчшщъьюя",
    "Hamburgefonstiv „Здравей, свят“ № 42 — €19 «ok» … →↑←↓",
]


def proof(fonts, out, size=54, extra=None):
    rows = []
    for f in fonts:
        rows.append(("label", os.path.basename(f)))
        for ln in LINES + (extra or []):
            rows.append((f, ln))
    lh = int(size * 1.35)
    W, H = 2300, 30 + len(rows) * lh
    im = Image.new("RGB", (W, H), (21, 12, 13))
    d = ImageDraw.Draw(im)
    lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22) if os.path.exists(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") else ImageFont.load_default()
    y = 15
    cache = {}
    for f, ln in rows:
        if f == "label":
            d.text((20, y + lh * 0.4), ln, font=lab, fill=(255, 77, 109))
        else:
            ft = cache.setdefault(f, ImageFont.truetype(f, size))
            d.text((20, y), ln, font=ft, fill=(238, 230, 232))
        y += lh
    im.save(out)


if __name__ == "__main__":
    pat = sys.argv[1]
    fonts = sorted(os.path.join(OUT, "ttf", x) for x in os.listdir(os.path.join(OUT, "ttf")) if pat in x)
    proof(fonts, sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 54)
