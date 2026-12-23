#!/usr/bin/env python3
"""Draws the picture of the profile README as SVG. Standard library only.

Text is drawn as outlines from fonts/glyphs.json, because GitHub shows the
picture as <img>, where web fonts do not load. The logos in icons.json come
from Simple Icons (CC0).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLYPHS = json.loads((ROOT / "scripts/fonts/glyphs.json").read_text("utf-8"))
ICONS = json.loads((ROOT / "scripts/icons.json").read_text("utf-8"))

W, H = 1000, 560
CLOUDS = [("googlecloud", "Google Cloud", 250, 92), ("microsoftazure", "Azure", 520, 64),
          ("cloudflare", "Cloudflare", 772, 104)]
# Bottom row first.
CARGO = [
    [("kubernetes", "Kubernetes", "blue"), ("docker", "Docker", "cream"),
     ("terraform", "Terraform", "red"), ("helm", "Helm", "yellow")],
    [("opentofu", "OpenTofu", "yellow"), ("argo", "Argo CD", "red"),
     ("gitlab", "GitLab CI/CD", "blue"), ("prometheus", "Prometheus", "cream")],
    [("go", "Go", "cream"), ("python", "Python", "blue"), ("gnubash", "Bash", "yellow")],
]
PAINT = {"blue": ("#2f6fb0", "#ffffff"), "cream": ("#f3e7cf", "#1d2540"),
         "red": ("#d1452f", "#ffffff"), "yellow": ("#f2b134", "#1d2540")}
THEMES = {
    "dark": dict(sky="#17203d", disc="#f6e7b8", disc_y=64, cloud="#33406b", on_cloud="#e8ecf8",
                 hull="#0c1226", edge="#4a5784", back="#24406f", mid="#1b3259", front="#132545",
                 house="#dfe3ee", glass="#f9d976", stars=True),
    "light": dict(sky="#cfe5f3", disc="#f8c14a", disc_y=64, cloud="#ffffff", on_cloud="#1d2540",
                  hull="#1d2540", edge="#1d2540", back="#6fa8cf", mid="#4a88b8", front="#2f6d9f",
                  house="#ffffff", glass="#7fb2d6", stars=False),
}


def width(s, size, font="narrow"):
    return sum(GLYPHS[font][c][0] for c in s) * size / 1000


def text(s, x, y, size, fill, font="narrow", gap=0):
    k, pen, out = size / 1000, 0, []
    for c in s:
        adv, d = GLYPHS[font][c]
        if d:
            out.append(f'<path transform="translate({pen})" d="{d}"/>')
        pen += adv + gap / k
    return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({k:.4f})">{"".join(out)}</g>'


def icon(name, x, y, size, fill):
    return f'<path fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({size / 24:.3f})" d="{ICONS[name]}"/>'


def label(name, word, cx, cy, size, fill):
    """Logo and name, centred on cx, cy."""
    logo = size * 1.4
    x = cx - (logo + 9 + width(word, size)) / 2
    return icon(name, x, cy - logo / 2, logo, fill) + text(word, x + logo + 9, cy + size * .35, size, fill)


def cloud(i, name, word, cx, cy, t):
    w = width(word, 23) + 100
    x = cx - w / 2
    return (f'<g class="cloud" style="animation-delay:-{i * 4}s"><g fill="{t["cloud"]}">'
            f'<rect x="{x:.1f}" y="{cy - 26}" width="{w:.1f}" height="54" rx="27"/>'
            f'<circle cx="{x + w * .36:.1f}" cy="{cy - 22}" r="28"/>'
            f'<circle cx="{x + w * .62:.1f}" cy="{cy - 18}" r="20"/></g>'
            + label(name, word, cx, cy + 1, 23, t["on_cloud"]) + "</g>")


def container(name, word, color, x, y, w, h):
    fill, ink = PAINT[color]
    ribs = "".join(f"M{x + k:.1f} {y + 7}v{h - 14}" for k in range(9, int(w) - 4, 10))
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}"/>'
            f'<path d="{ribs}" stroke="#000" stroke-opacity=".09" stroke-width="3"/>'
            f'<path d="M{x} {y + 2}h{w}M{x} {y + h - 2}h{w}" stroke="#000" stroke-opacity=".2" stroke-width="4"/>'
            + label(name, word, x + w / 2, y + h / 2, 21 if width(word, 21) < 106 else 19, ink))


def ship(t):
    out = [  # bridge
        '<path d="M150 196v-46M138 162h24" stroke="#8d97b5" stroke-width="4"/>',
        f'<rect x="104" y="238" width="96" height="124" fill="{t["house"]}"/>',
        f'<rect x="88" y="196" width="124" height="44" rx="4" fill="{t["house"]}"/>',
        f'<path d="M98 208h104v18H98z" fill="{t["glass"]}"/>',
        f'<path d="M124 206v22M150 206v22M176 206v22" stroke="{t["house"]}" stroke-width="5"/>',
        "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="{t["glass"]}"/>' for y in (268, 300, 332) for x in (128, 152, 176)),
    ]
    w, h, left, floor = 160, 56, 222, 360
    for row, line in enumerate(CARGO):
        for col, (name, word, color) in enumerate(line):
            out.append(container(name, word, color, left + col * (w + 3), floor - (row + 1) * (h + 2), w, h))
    out += [
        f'<path d="M62 340H88V360H872L892 322H972Q940 450 872 520H130Q74 440 62 340z" fill="{t["hull"]}" '
        f'stroke="{t["edge"]}" stroke-width="2"/>',
        '<path d="M86 440H925Q905 486 872 520H130Q102 482 86 440z" fill="#d1452f"/>',
        '<path d="M86 440H925" stroke="#f3e7cf" stroke-width="4"/>',
    ]
    size, gap = 66, 10
    x = 512 - (width("NEVANA", size, "stencil") + 5 * gap) / 2
    out.append(text("NEVANA", x, 423, size, "#f3e7cf", "stencil", gap))
    return f'<g class="ship">{"".join(out)}</g>'


def wave(y, length, high, fill, cls):
    half = length / 2
    d = f"M{-length} {y}" + f"q{half / 2} {-high} {half} 0t{half} 0" + f"t{half} 0" * (2 * (W // length + 2))
    return f'<path class="{cls}" d="{d}V{H + 20}H{-length}z" fill="{fill}"/>'


def scene(t):
    out = [f'<rect width="{W}" height="{H}" fill="{t["sky"]}"/>',
           f'<circle cx="924" cy="{t["disc_y"]}" r="34" fill="{t["disc"]}"/>']
    if t["stars"]:
        out.append('<g fill="#fff" opacity=".6">' + "".join(
            f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in [
                (48, 52, 2), (96, 128, 1.5), (182, 28, 1.5), (386, 34, 2), (404, 140, 1.5), (640, 30, 1.5),
                (662, 146, 2), (858, 40, 1.5), (950, 168, 2), (900, 214, 1.5), (36, 226, 1.5), (966, 262, 1.5)]) + "</g>")
    out += [cloud(i, *c, t) for i, c in enumerate(CLOUDS)]
    out += [wave(446, 200, 26, t["back"], "w1"), ship(t),
            wave(474, 250, 26, t["mid"], "w2"), wave(510, 200, 22, t["front"], "w3")]
    names = [c[1] for c in CLOUDS] + [c[1] for row in CARGO for c in row]
    title = "The container ship Nevana. On board and in the clouds: " + ", ".join(names)
    css = ("@keyframes l{to{transform:translateX(200px)}}@keyframes m{to{transform:translateX(250px)}}"
           "@keyframes b{50%{transform:translateY(5px) rotate(.35deg)}}@keyframes c{50%{transform:translateX(12px)}}"
           ".w1{animation:l 16s linear infinite}.w2{animation:m 12s linear infinite}.w3{animation:l 7s linear infinite}"
           ".ship{animation:b 7s ease-in-out infinite;transform-origin:500px 460px}"
           ".cloud{animation:c 14s ease-in-out infinite}"
           "@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">'
            f'<title>{title}</title><style>{css}</style><clipPath id="f"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
            f'<g clip-path="url(#f)">{"".join(out)}</g></svg>\n')


if __name__ == "__main__":
    for theme, colors in THEMES.items():
        (ROOT / f"assets/ship-{theme}.svg").write_text(scene(colors), "utf-8")
