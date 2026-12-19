# Basileous Fonts

![Basileous Gothic and Basileous Mono, Chamfer and Textura](docs/specimen.png)

Two typefaces for the Basileous theme line, each in two styles and two weights:

| Family | Styles | Weights | Use |
|---|---|---|---|
| **Basileous Gothic** | Chamfer, Textura | Regular, Bold | headings, UI, site, wallpapers |
| **Basileous Mono** | Chamfer, Textura | Regular, Bold | terminals, editors, btop, Waybar |

- **Chamfer**: octagonal, even 45° cuts wherever a curve would be. Art Deco meets Byzantine mosaic.
- **Textura**: broad-nib logic. Top-left and bottom-right corners are cut deep, the others stay sharp, stems end in nib slices and dots are diamonds. Condensed, with more contrast.

No rounded corners anywhere, not even in the box-drawing "rounded" corners (╭╮╰╯ are chamfered).

## Coverage

- Basic Latin, plus en/em dash, curly quotes, „ « » • … ° © € №, ← ↑ → ↓
- Bulgarian Cyrillic А–Я / а–я (with Й/й). This uses the common Russian-style lowercase forms; Bulgarian-specific forms (`locl`) are planned
- **Mono only:** box drawing (light, heavy, double, chamfered corners, half lines), block elements and eighths (▁▂▃▄▅▆▇█), shades ░▒▓, full braille U+2800–28FF (btop graphs), Powerline separators (U+E0B0–E0B3, slanted E0B8/BA/BC/BE) plus branch and lock icons

## Download

Get the latest zip from [Releases](https://github.com/basileoustheme/basileous-fonts/releases), or grab the files from `ttf/` (desktop) and `woff2/` (web) in this repo.

## Install (Kubuntu / KDE)

```bash
mkdir -p ~/.local/share/fonts/basileous
cp ttf/*.ttf ~/.local/share/fonts/basileous/
fc-cache -f
fc-list | grep -i basileous
```

Konsole: *Settings → Edit Current Profile → Appearance → Font → Select…*, pick **Basileous Mono Chamfer** (or Textura).

Other terminals:

```ini
# ghostty
font-family = Basileous Mono Chamfer
# kitty.conf
font_family Basileous Mono Chamfer
# alacritty.toml
[font.normal]
family = "Basileous Mono Chamfer"
```

Web:

```css
@font-face {
  font-family: "Basileous Gothic";
  src: url("woff2/BasileousGothicChamfer-Regular.woff2") format("woff2");
  font-weight: 400;
}
```

## Building

Glyphs are generated from code. Each letter is a centre-line skeleton; the style decides how corners, contrast and stroke ends are cut.

```bash
pip install fonttools shapely brotli pillow
python3 src/build.py          # writes out/ttf and out/woff2
python3 src/proof.py Mono /tmp/proof.png 48
```

- `src/engine.py` handles strokes, outlines, the corner rules for each style and export to contours
- `src/glyphs.py` has the letters, figures, punctuation and Cyrillic
- `src/terminal.py` has the Mono cell glyphs (box drawing, blocks, braille, Powerline)
- `src/build.py` sets metrics and naming and writes TTF/WOFF2

## Version

0.1, the first cut. There is no kerning or hinting yet. Glyphs are flat polygons, so they render crisply on most screens.

## License

SIL Open Font License 1.1. See `OFL.txt`.
