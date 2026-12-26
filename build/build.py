"""Builds the Py Connects profile artwork. Text is drawn as outlines so it looks the same everywhere.

Needs fonttools and uharfbuzz, plus Poppins-SemiBold and Outfit from Google Fonts (both OFL):
    python build/build.py --fonts <folder with poppins-semibold.ttf and outfit.ttf>
"""
import argparse, math, re
from pathlib import Path
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
OUT = HERE.parent / "profile" / "assets"
BRAND = "#C54E1B"
# Colours from pyconnects.com; the dark set keeps the same warm hue
LIGHT = dict(paper="#FAFAFA", ink="#1F1A17", muted="#5C544E", line="#E6DFD9", tint="#FBEBE2", icon=BRAND, link="#F4D3C0", card="#FFFFFF")
DARK = dict(paper="#1F1A17", ink="#FAFAFA", muted="#C9BFB8", line="#3D342E", tint="#43281B", icon="#F39A6E", link="#5A3524", card="#2A2320")

# Product icons as drawn on pyconnects.com
ICONS = {
    "mail": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 8 8 6 8-6"/>',
    "chat": '<path d="M5 6h14a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-7l-5 3v-3H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2Z"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "drive": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>',
    "docs": '<path d="M6 3h8l4 4v14H6Z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    "sheets": '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M4 10h16M4 15h16M10 4v16"/>',
    "slides": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M12 16v4M8 20h8M10 8l4 2-4 2Z"/>',
}
MARK = ('<rect width="100" height="100" rx="22" fill="#C54E1B"/><circle cx="50" cy="50" r="21.9" fill="none" stroke="#FAFAFA" stroke-width="16.2"/>'
        '<line x1="65.7" y1="65.7" x2="77.15" y2="77.15" stroke="#FAFAFA" stroke-width="14.9" stroke-linecap="round"/><circle cx="50" cy="50" r="8.1" fill="#FAFAFA"/>')


class Type:
    def __init__(self, font, tmp):
        font.save(tmp)
        self.glyphs, self.order, self.upm = font.getGlyphSet(), font.getGlyphOrder(), font["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(Path(tmp).read_bytes()))

    def draw(self, text, x, y, size, fill, anchor="start"):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(self.hb, buf)
        s = size / self.upm
        width = sum(p.x_advance for p in buf.glyph_positions) * s
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            self.glyphs[self.order[info.codepoint]].draw(TransformPen(pen, (s, 0, 0, -s, x + pos.x_offset * s, y)))
            x += pos.x_advance * s
        self.width = width
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def icon(name, x, y, size, colour):
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" fill="none" stroke="{colour}" stroke-width="1.75" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


def hero(c, head, body):
    logo = re.search(r"<svg[^>]*>(.*)</svg>", (HERE / "logo.svg").read_text(), re.S).group(1).replace("#1F1A17", c["ink"])
    out = [f'<rect x="1" y="1" width="1278" height="498" rx="28" fill="{c["paper"]}" stroke="{c["line"]}" stroke-width="2"/>',
           '<clipPath id="r"><rect x="1" y="1" width="1278" height="498" rx="28"/></clipPath>',
           f'<rect y="488" width="1280" height="12" fill="{BRAND}" clip-path="url(#r)"/>',
           f'<g transform="translate(64 62) scale(.52) translate(-6.2 71)">{logo}</g>',
           head.draw("One platform for", 64, 208, 60, c["ink"]), head.draw("your whole company.", 64, 280, 60, c["ink"]),
           body.draw("Email, chat, calendar, files, documents, spreadsheets", 64, 336, 25, c["muted"]),
           body.draw("and presentations, together in one account.", 64, 370, 25, c["muted"])]
    x = 64
    for text in ("Made in India", "Hosted in India", "Two-step sign-in"):
        out.append(f'<circle cx="{x + 11}" cy="427" r="11" fill="{c["tint"]}"/><path d="m{x + 6} 427 3.6 3.8 6.6-7.4" fill="none" stroke="{c["icon"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
        out.append(body.draw(text, x + 31, 434, 21, c["ink"])); x += 31 + body.width + 30
    # Every product connects to one account: the mark sits in the middle
    cx, cy, r = 985, 236, 166
    lines, pulses, tiles, css = [], [], [], []
    for i, name in enumerate(ICONS):
        a = math.radians(-90 + i * 360 / 7)
        px, py = cx + r * 1.12 * math.cos(a), cy + r * math.sin(a)
        lines.append(f'<path d="M{px:.1f} {py:.1f}L{cx} {cy}" stroke="{c["link"]}" stroke-width="3"/>')
        pulses.append(f'<circle class="p p{i}" cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{BRAND}"/>')
        css.append(f"@keyframes m{i}{{0%{{transform:none;opacity:0}}6%{{opacity:1}}20%{{opacity:1}}26%,100%{{transform:translate({cx - px:.1f}px,{cy - py:.1f}px);opacity:0}}}}.p{i}{{animation:m{i} 7s ease-in-out {i}s infinite}}")
        tiles.append(f'<rect x="{px - 36:.1f}" y="{py - 36:.1f}" width="72" height="72" rx="20" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>'
                     f'<rect x="{px - 27:.1f}" y="{py - 27:.1f}" width="54" height="54" rx="14" fill="{c["tint"]}"/>' + icon(name, px - 15, py - 15, 30, c["icon"])
                     # Clears the connecting line behind the label
                     + f'<rect x="{px - 24:.1f}" y="{py + 38:.1f}" width="48" height="26" fill="{c["paper"]}"/>'
                     + body.draw(name.capitalize(), px, py + 57, 18, c["muted"], "middle"))
    out += lines + pulses + tiles
    out.append(f'<circle class="h" cx="{cx}" cy="{cy}" r="66" fill="none" stroke="{BRAND}" stroke-width="2" opacity=".25"/>')
    out.append(f'<g transform="translate({cx - 46} {cy - 46}) scale(.92)">{MARK}</g>')
    style = (".p{opacity:0}@media (prefers-reduced-motion:no-preference){" + "".join(css) +
             f".h{{transform-origin:{cx}px {cy}px;animation:h 3.5s ease-out infinite}}@keyframes h{{0%{{transform:scale(.8);opacity:.5}}100%{{transform:scale(1.25);opacity:0}}}}}}")
    return svg(1280, 500, "Py Connects: one platform for your whole company", "".join(out), style)


def button(c, head, text, main):
    label = head.draw(text, 26, 33, 17, "#FFFFFF" if main else c["ink"]); w = round(26 + head.width + 14 + 38 + 7)
    fill, edge = (BRAND, BRAND) if main else (c["card"], c["line"])
    dot, arrow = ("#FFFFFF", BRAND) if main else (c["tint"], c["icon"])
    return svg(w, 54, text, f'<rect x="1" y="1" width="{w - 2}" height="52" rx="26" fill="{fill}" stroke="{edge}" stroke-width="2"/>{label}'
               f'<circle cx="{w - 27}" cy="27" r="19" fill="{dot}"/><path transform="translate({w - 37} 17) scale(.8333)" d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="{arrow}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')


def svg(w, h, title, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title>'
            + (f"<style>{style}</style>" if style else "") + body + "</svg>\n")


if __name__ == "__main__":
    args = argparse.ArgumentParser(); args.add_argument("--fonts", type=Path, required=True); fonts = args.parse_args().fonts
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        head = Type(TTFont(fonts / "poppins-semibold.ttf"), f"{tmp}/h.ttf")
        body = Type(instantiateVariableFont(TTFont(fonts / "outfit.ttf"), {"wght": 400}), f"{tmp}/b.ttf")
    OUT.mkdir(parents=True, exist_ok=True)
    for theme, c in (("light", LIGHT), ("dark", DARK)):
        (OUT / f"hero-{theme}.svg").write_text(hero(c, head, body))
        (OUT / f"get-started-{theme}.svg").write_text(button(c, head, "Get started", True))
        (OUT / f"explore-products-{theme}.svg").write_text(button(c, head, "Explore products", False))
        for name in ICONS:
            (OUT / f"{name}-{theme}.svg").write_text(svg(44, 44, f"Py {name.capitalize()}", f'<rect width="44" height="44" rx="12" fill="{c["tint"]}"/>' + icon(name, 11, 11, 22, c["icon"])))
