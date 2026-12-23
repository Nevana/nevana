#!/usr/bin/env python3
"""Draws every picture of the profile README as SVG. Standard library only.

  render.py            the static pictures: hero, cloudipam, kantinen
  render.py year       the contribution year, from the GitHub API (needs GITHUB_TOKEN)

Text is drawn as outlines from fonts/glyphs.json, because GitHub shows the
pictures as <img>, where web fonts do not load.
"""
import datetime as dt
import json
import math
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLYPHS = json.loads((ROOT / "scripts/fonts/glyphs.json").read_text("utf-8"))
LOGIN = os.environ.get("PROFILE_LOGIN", "Nevana")

THEMES = {
    "dark": dict(
        text="#f5f2eb", muted="#a39b8d", card="#1c1a17", line="#3a352d",
        plate=("#3a352d", "#544d41", "#2a2621"), on_side="#f5f2eb",
        slot="#26231f", dash="#6b6355",
        deep=("#2d6a4f", "#23533e", "#1a3d2e"), mid=("#40916c", "#327254", "#24533d"),
        name=("#b7f0d0", "#52b788", "#1f4a38"),
        new=("#a5ecc4", "#80b898", "#608972"), rim="#74c69d", tip="#f5f2eb", on_tip="#18181b",
        code="#26231f", key="#74c69d", string="#e9c46a"),
    "light": dict(
        text="#18181b", muted="#6a6459", card="#faf9f6", line="#ddd6c9",
        plate=("#f2efe9", "#ddd6c9", "#c4bbab"), on_side="#18181b",
        slot="#e4ded3", dash="#aaa08e",
        deep=("#2d6a4f", "#23533e", "#1a3d2e"), mid=("#40916c", "#327254", "#24533d"),
        name=("#74c69d", "#2d6a4f", "#163528"),
        new=("#8fdcb1", "#6fb28e", "#528a6c"), rim="#8fdcb1", tip="#18181b", on_tip="#f5f2eb",
        code="#efebe3", key="#1b6b48", string="#8a5a00"),
}


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


# --- text ---------------------------------------------------------------

def width(s, size, font="sans"):
    return sum(GLYPHS[font][c][0] for c in s) * size / 1000


def text(s, x, y, size, fill, font="sans", anchor="start", matrix=None):
    """One line of text with its baseline at x, y. matrix lays it on a face."""
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, size, font)
    k, pen, out = size / 1000, 0, []
    for c in s:
        adv, d = GLYPHS[font][c]
        if d:
            out.append(f'<path transform="translate({pen})" d="{d}"/>')
        pen += adv
    pre = f"matrix({' '.join(n(v) for v in matrix)}) " if matrix else ""
    return (f'<g fill="{fill}" transform="{pre}translate({n(x)} {n(y)}) '
            f'scale({k:.4f})">{"".join(out)}</g>')


# --- isometric drawing --------------------------------------------------

class Iso:
    """x runs down-right, y runs down-left, z up. u is the size of one cell."""

    def __init__(self, u, ox, oy):
        self.u, self.ox, self.oy = u, ox, oy
        self.c, self.s = u * math.sqrt(3) / 2, u / 2

    def p(self, x, y, z=0):
        return self.ox + (x - y) * self.c, self.oy + (x + y) * self.s - z * self.u

    def poly(self, pts, fill, extra=""):
        d = " ".join(f"{n(a)},{n(b)}" for a, b in (self.p(*q) for q in pts))
        return f'<polygon points="{d}" fill="{fill}" {extra}/>'

    def box(self, x, y, w, d, h, colors, z=0, rim=None):
        top, left, right = colors
        x2, y2, t = x + w, y + d, z + h

        def seam(c):  # closes the hairline gaps between neighbouring faces
            return f'stroke="{c}" stroke-width=".6" stroke-linejoin="round"'
        out = [
            self.poly([(x, y2, t), (x2, y2, t), (x2, y2, z), (x, y2, z)], left, seam(left)),
            self.poly([(x2, y, t), (x2, y2, t), (x2, y2, z), (x2, y, z)], right, seam(right)),
            self.poly([(x, y, t), (x2, y, t), (x2, y2, t), (x, y2, t)], top, seam(top)),
        ]
        if rim:
            i = .09
            out.append(self.poly(
                [(x + i, y + i, t), (x2 - i, y + i, t), (x2 - i, y2 - i, t), (x + i, y2 - i, t)],
                "none", f'stroke="{rim}" stroke-opacity=".55" stroke-width="1"'))
        return "".join(out)

    def slot(self, x, y, w, d, t, i=.12):
        return self.poly(
            [(x + i, y + i), (x + w - i, y + i), (x + w - i, y + d - i), (x + i, y + d - i)],
            t["slot"], f'stroke="{t["dash"]}" stroke-width="1.2" stroke-dasharray="5 4"')

    def on_top(self, x, y, z=0):
        a, b = self.p(x, y, z)
        r = math.sqrt(3) / 2
        return r, .5, -r, .5, a, b

    def on_left(self, x, y, z=0):
        a, b = self.p(x, y, z)
        return math.sqrt(3) / 2, .5, 0, 1, a, b

    def on_right(self, x, y, z=0):
        a, b = self.p(x, y, z)
        return math.sqrt(3) / 2, -.5, 0, 1, a, b


def svg(w, h, title, css, body):
    # Without motion every picture shows its finished state.
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(w)} {n(h)}" role="img" '
            f'aria-label="{title}"><title>{title}</title><style>{css}'
            f'@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}'
            f'</style>{body}</svg>\n')


DROP = ("@keyframes drop{0%{transform:translateY(-90px);opacity:0}55%{opacity:1}"
        "80%{transform:translateY(3px)}100%{transform:none}}"
        ".d{animation:drop .6s cubic-bezier(.3,.7,.4,1) backwards}")


def tooltip(x, y, head, sub, t, stem):
    """A label whose stem ends at x, y."""
    w = max(width(head, 26, "bold"), width(sub, 20, "mono")) + 36
    top = y - stem - 74
    return (f'<rect x="{n(x - w / 2)}" y="{n(top)}" width="{n(w)}" height="74" rx="8" fill="{t["tip"]}"/>'
            f'<path d="M{n(x)} {n(top + 70)}V{n(y)}" stroke="{t["tip"]}" stroke-width="3"/>'
            f'<circle cx="{n(x)}" cy="{n(y)}" r="5" fill="{t["tip"]}"/>'
            + text(head, x, top + 31, 26, t["on_tip"], "bold", "middle")
            + text(sub, x, top + 59, 20, t["on_tip"], "mono", "middle"))


# --- hero ---------------------------------------------------------------

FONT5 = {
    "T": "##### ..#.. ..#.. ..#.. ..#..", "I": "### .#. .#. .#. ###",
    "M": "#...# ##.## #.#.# #...# #...#", "H": "#...# #...# ##### #...# #...#",
    "A": ".###. #...# ##### #...# #...#", "R": "####. #...# ####. #...# #...#",
    "P": "####. #...# ####. #.... #....", "E": "##### #.... ####. #.... #####",
}


def hero(t):
    w, d, thick = 32.6, 10.5, 1.5
    iso = Iso(25.2, 0, 0)
    iso.ox, iso.oy = d * iso.c + 8, 100
    out = [iso.box(0, 0, w, d, thick, t["plate"], z=-thick)]
    out.append(text("Nevana", 26, 28, 26, t["on_side"], "bold", matrix=iso.on_left(0, d)))
    out.append(text("10.0.0.0/20", -20, 27, 22, t["on_side"], "mono", "end", iso.on_right(w, 0)))
    # Free ranges fill the space next to the first name.
    you = (22, .8)
    out += [iso.slot(19 + 3 * i, .8 + 2.6 * j, 3, 2.6, t) for j in range(3) for i in range(4)]

    def word(letters, y, start):
        x, cells = 1, []
        for ch in letters:
            rows = FONT5[ch].split()
            for r, row in enumerate(rows):
                cells += [(4 - r, x + c) for c, v in enumerate(row) if v == "#"]
            x += len(rows[0]) + 1.4
        return "".join(
            f'<g class="d" style="animation-delay:{start + x * .04 + z * .09:.2f}s">'
            + iso.box(x, y, 1, .65, 1, t["name"], z=z) + "</g>" for z, x in sorted(cells))

    out.append(word("TIM", 2.2, 0))
    x, y = you
    px, py = iso.p(x + 1.5, y + 1.3, .8)
    out.append('<g class="d" style="animation-delay:2.5s"><g class="you">'
               + iso.box(x + .12, y + .12, 2.76, 2.36, .8, t["new"], rim="#ffffff")
               + tooltip(px, py, "you are here", "10.0.10.0/24", t, 44) + "</g></g>")
    out.append(word("HARPE", 8.8, .5))
    css = DROP + ("@keyframes hover{50%{transform:translateY(-7px)}}"
                  ".you{animation:hover 3.6s ease-in-out 3.4s infinite}")
    return svg((w + d) * iso.c + 16, iso.p(w, d, -thick)[1] + 8,
               "Tim Harpe, built from blocks on an address map. One free range is yours.",
               css, "".join(out))


# --- cloudipam ----------------------------------------------------------

STEPS = [
    ("Command line", "checkout", "10.20.10.0/24", [
        "ipamctl allocate subnetwork \\", "  --stage $DEV \\", "  --prefix 24 \\",
        "  --name checkout \\", "  --type internal"]),
    ("OpenTofu", "orders", "10.20.11.0/24", [
        'resource "cloudipam_subnetwork" "o" {', "  stage_id      = var.dev",
        '  name          = "orders"', '  subnet_type   = "internal"',
        "  prefix_length = 24", "}"]),
    ("Crossplane", "search", "10.20.12.0/24", [
        "kind: Subnetwork", "spec:", "  forProvider:", "    name: search",
        "    subnetType: internal", "    prefixLength: 24"]),
]


def code(line, x, y, size, t):
    """Colours strings and the word that carries the size."""
    out = []
    for part in re.split(r'("[^"]*"|--prefix 24|prefix_length = 24|prefixLength: 24)', line):
        if part:
            fill = t["string"] if part[0] == '"' else t["key"] if "24" in part else t["text"]
            out.append(text(part, x, y, size, fill, "mono"))
            x += width(part, size, "mono")
    return "".join(out)


def cloudipam(t):
    w, h, total = 960, 400, 15
    out = [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{t["card"]}" '
           f'stroke="{t["line"]}" stroke-width="1.5"/>',
           f'<rect x="28" y="84" width="478" height="222" rx="8" fill="{t["code"]}"/>']
    css = []
    x = 28
    for i, (tab, name, cidr, lines) in enumerate(STEPS):
        a, b = i * 100 / 3, (i + 1) * 100 / 3
        first, last = i == 0, i == 2
        # Each step owns a third of the loop.
        css.append(f"@keyframes s{i}{{" + ("" if first else f"0%,{a:.2f}%{{opacity:0}}")
                   + f"{a + (0 if first else 1.5):.2f}%,{b - 1.5:.2f}%{{opacity:1}}"
                   + ("100%{opacity:1}" if last else f"{b:.2f}%,100%{{opacity:0}}") + "}"
                   f".s{i}{{animation:s{i} {total}s linear infinite;opacity:{int(first)}}}"
                   f"@keyframes b{i}{{0%,{a + 9:.2f}%{{transform:translateY(-80px);opacity:0}}"
                   f"{a + 13:.2f}%,97%{{transform:none;opacity:1}}100%{{transform:none;opacity:0}}}}"
                   f".b{i}{{animation:b{i} {total}s cubic-bezier(.3,.7,.4,1) infinite}}")
        tw = width(tab, 24)
        out.append(text(tab, x, 54, 24, t["muted"]))
        out.append(f'<g class="s{i}">' + text(tab, x, 54, 24, t["text"])
                   + f'<rect x="{n(x)}" y="65" width="{n(tw)}" height="3" rx="1.5" fill="{t["mid"][0]}"/>'
                   + "".join(code(s, 48, 121 + k * 32, 19.5, t) for k, s in enumerate(lines))
                   + text(name, 28, 354, 27, t["text"], "bold")
                   + text(cidr, 28 + width(name, 27, "bold") + 14, 354, 24, t["key"], "mono") + "</g>")
        x += tw + 30

    iso = Iso(40.5, 0, 0)
    iso.ox, iso.oy = 526 + 4.6 * iso.c, 92
    out.append(iso.box(0, 0, 7.2, 4.6, .55, t["plate"], z=-.55))
    out.append(text("dev", 14, 17, 17, t["on_side"], "bold", matrix=iso.on_left(0, 4.6)))
    out.append(text("10.20.8.0/21", -10, 17, 14.5, t["on_side"], "mono", "end", iso.on_right(7.2, 0)))
    pos = [(.2 + 1.7 * (k % 4), .5 + 1.8 * (k // 4)) for k in range(8)]
    out += [iso.slot(px, py, 1.7, 1.8, t, .1) for px, py in pos]

    def block(k, span, high, colors, label, ink):
        px, py = pos[k]
        return (iso.box(px + .1, py + .1, 1.7 * span - .2, 1.6, high, colors, rim=t["rim"])
                + text(label, 8, 20, 14.5, ink, "bold", matrix=iso.on_top(px + .1, py + .1, high)))
    out.append(block(0, 2, .65, t["deep"], "sandbox", "#f5f2eb"))
    for i, k in enumerate((2, 3, 4)):
        out.append(f'<g class="b{i}">' + block(k, 1, .45, t["new"], STEPS[i][1], "#18181b") + "</g>")
    return svg(w, h, "Ask cloudipam for a /24 with the command line, OpenTofu or Crossplane "
               "and the next free range of the stage is yours.", "".join(css), "".join(out))


# --- kantinen-swipe -----------------------------------------------------

def dish_pasta():
    strands = "".join(f'<ellipse cx="{150 + dx}" cy="{118 + dy}" rx="{rx}" ry="{ry}" transform="rotate({a} 150 118)"/>'
                      for dx, dy, rx, ry, a in [(0, 0, 50, 40, 15), (3, -2, 44, 36, 70), (-4, 3, 47, 30, 120),
                                                (2, 4, 40, 34, 160), (0, -3, 52, 33, 40), (-2, 0, 36, 26, 95)])
    return ('<ellipse cx="150" cy="118" rx="51" ry="45" fill="#e3b04b"/>'
            f'<g fill="none" stroke="#c98f2c" stroke-width="7">{strands}</g>'
            f'<g fill="none" stroke="#f7d880" stroke-width="4.5">{strands}</g>'
            '<path d="M124 112q4-24 28-22 30 0 28 26-2 24-30 24-28-2-26-28z" fill="#b83a26"/>'
            '<g fill="#7f2417"><circle cx="140" cy="108" r="6"/><circle cx="160" cy="104" r="5"/>'
            '<circle cx="152" cy="126" r="6"/><circle cx="168" cy="120" r="5"/></g>'
            '<path d="M146 98q12-20 28-8-8 16-28 8z" fill="#3f8f4f"/>')


def dish_sprouts():
    pts = [(118, 100), (150, 88), (182, 102), (124, 134), (158, 122), (186, 136), (150, 152)]
    return "".join(f'<circle cx="{x}" cy="{y}" r="19" fill="#6f9f45"/>'
                   f'<path d="M{x - 13} {y + 5}q13-24 26 0M{x} {y - 13}v26" fill="none" stroke="#b9d68b" '
                   'stroke-width="3" stroke-linecap="round"/>' for x, y in pts)


def dish_currywurst():
    fries = "".join(f'<rect x="{x}" y="{y}" width="10" height="52" rx="3" transform="rotate({r} {x + 5} {y + 26})"/>'
                    for x, y, r in [(166, 70, 20), (180, 76, -14), (194, 84, 32), (172, 96, 62),
                                    (186, 104, -40), (176, 118, 12), (196, 108, 8)])
    wurst = "".join(f'<ellipse cx="{x}" cy="{y}" rx="17" ry="15" fill="#a4512c" stroke="#7c3517" stroke-width="3"/>'
                    for x, y in [(112, 92), (136, 82), (104, 118), (130, 110), (118, 144), (144, 136)])
    return (f'<g fill="#f2c14e" stroke="#d39a25" stroke-width="2">{fries}</g>{wurst}'
            '<path d="M100 98q14-22 40-12 10 14-8 22 20 8 12 28-20 12-32-2 6-14-6-18-12-6-6-18z" '
            'fill="#cf3a22" opacity=".92"/>'
            '<g fill="#f2b93b"><circle cx="118" cy="98" r="2.5"/><circle cx="130" cy="92" r="2.5"/>'
            '<circle cx="126" cy="120" r="2.5"/><circle cx="136" cy="130" r="2.5"/></g>')


DISHES = [("Spaghetti Bolognese", "ca. 640 kcal", dish_pasta, "#2f5d50", True),
          ("Rosenkohl", "ca. 210 kcal", dish_sprouts, "#5b4a73", False),
          ("Currywurst, Pommes", "ca. 980 kcal", dish_currywurst, "#8a3b2a", True)]


def kantinen(t):
    dark = t is THEMES["dark"]
    face, ink, edge = ("#24262d", "#f4f5f8", "#3b3e48") if dark else ("#ffffff", "#1b1c22", "#d9dbe3")
    w, h, total = 400, 440, 9
    out, css = [], []

    def card(k):
        name, kcal, dish, bg, like = DISHES[k % 3]
        word, color = ("LIKE", "#1fae5b") if like else ("NOPE", "#e5484d")
        sw = width(word, 38, "bold") + 28
        sx = 18 if like else 282 - sw
        turn = -10 if like else 10
        return (f'<rect width="300" height="340" rx="22" fill="{face}" stroke="{edge}" stroke-width="1.5"/>'
                f'<path d="M1 226V22A21 21 0 0 1 22 1H278A21 21 0 0 1 299 22V226z" fill="{bg}"/>'
                '<circle cx="150" cy="118" r="94" fill="#fff"/>'
                '<circle cx="150" cy="118" r="74" fill="#f1efea" stroke="#dcd8cf" stroke-width="2"/>'
                f'<g transform="translate(-34 -26) scale(1.23)">{dish()}</g>'
                + text(name, 20, 268, 28, ink, "bold")
                + '<rect x="20" y="286" width="122" height="34" rx="17" fill="#fdecd0"/>'
                + text(kcal, 81, 310, 20, "#8a4b00", "sans", "middle")
                + f'<g class="t{k}"><g transform="translate({n(sx)} 24) rotate({turn} {n(sw / 2)} 26)">'
                f'<rect width="{n(sw)}" height="52" rx="9" fill="{face}" stroke="{color}" stroke-width="5"/>'
                + text(word, sw / 2, 40, 38, color, "bold", "middle") + "</g></g>")

    # Five cards: when three are gone, the last two look like the first two again.
    depth = ["transform:none;opacity:1", "transform:translateY(15px) scale(.94);opacity:1",
             "transform:translateY(28px) scale(.88);opacity:0"]
    for k in reversed(range(5)):
        frames, step = [], 100 / 3
        for i in range(3):
            here, after = min(max(k - i, 0), 2), min(max(k - i - 1, 0), 2)
            if k < i:
                continue
            frames.append(f"{i * step:.1f}%,{i * step + 20:.1f}%{{{depth[here]}}}")
            if k == i:
                far = "translateX(420px) rotate(24deg)" if DISHES[k][4] else "translateX(-420px) rotate(-24deg)"
                nudge = "translateX(26px) rotate(3deg)" if DISHES[k][4] else "translateX(-26px) rotate(-3deg)"
                frames.append(f"{i * step + 25:.1f}%{{transform:{nudge};opacity:1}}")
                frames.append(f"{i * step + 31:.1f}%,100%{{transform:{far};opacity:0}}")
            else:
                frames.append(f"{i * step + 32:.1f}%{{{depth[after]}}}")
        if k > 2:
            frames.append(f"100%{{{depth[k - 3]}}}")
        css.append(f"@keyframes c{k}{{{''.join(frames)}}}"
                   f".c{k}{{animation:c{k} {total}s ease-in-out infinite;transform-origin:150px 320px;"
                   f"{depth[min(k, 2)]}}}")
        if k < 3:
            css.append(f"@keyframes t{k}{{0%,{k * step + 19:.1f}%{{opacity:0}}"
                       f"{k * step + 23:.1f}%,100%{{opacity:1}}}}"
                       f".t{k}{{animation:t{k} {total}s linear infinite;opacity:{int(k == 0)}}}")
        else:
            css.append(f".t{k}{{opacity:0}}")
        out.append(f'<g transform="translate(50 30)"><g class="c{k}">{card(k)}</g></g>')
    return svg(w, h, "A stack of canteen dishes. Spaghetti and currywurst get a like, "
               "the sprouts get a nope.", "".join(css), "".join(out))


# --- the year -----------------------------------------------------------

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date weekday contributionCount}}}}}}"""


def fetch_calendar():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    if data.get("errors") or not (data.get("data") or {}).get("user"):
        sys.exit(f"GitHub API: {data.get('errors') or 'user not found'}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def longest_streak(days):
    best = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        best = max(best, run)
    return best


def year(t, cal):
    weeks = cal["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    peak = max(days, key=lambda day: day["contributionCount"])
    most = max(peak["contributionCount"], 1)
    cols, thick, tall = len(weeks), 1.5, 5.5
    w, d = cols + 1, 8
    iso = Iso(17.4, 0, 0)
    iso.ox, iso.oy = d * iso.c + 8, tall * iso.u + 12
    out = [iso.box(0, 0, w, d, thick, t["plate"], z=-thick)]
    last = None
    for i, week in enumerate(weeks):
        first = dt.date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != last and first.day <= 7 and i < cols - 2:
            out.append(text(first.strftime("%b"), 0, 19, 17, t["on_side"], matrix=iso.on_left(i + .5, d)))
        last = first.month
    bars = []
    for i, week in enumerate(weeks):
        for day in week["contributionDays"]:
            x, y, count = i + .5, day["weekday"] + .5, day["contributionCount"]
            if not count:
                a = .12
                out.append(iso.poly([(x + a, y + a), (x + 1 - a, y + a), (x + 1 - a, y + 1 - a),
                                     (x + a, y + 1 - a)], t["slot"]))
                continue
            share = math.log1p(count) / math.log1p(most)  # one huge day must not flatten the rest
            colors = t["new"] if day is peak else t["mid"] if share > .5 else t["deep"]
            bars.append((x + y, x, f'<g class="d" style="animation-delay:{i * .03:.2f}s">'
                         + iso.box(x + .08, y + .08, .84, .84, .3 + share * (tall - .3), colors) + "</g>"))
    out += [b[2] for b in sorted(bars, key=lambda b: b[:2])]
    width_ = (w + d) * iso.c + 16
    height = iso.p(w, d, -thick)[1] + 8
    # The two empty corners hold the numbers.
    right = width_ - 12
    out.append(text(f"{cal['totalContributions']:,}", right, 66, 76, t["text"], "bold", "end"))
    out.append(text("contributions in the last year", right, 98, 25, t["muted"], "sans", "end"))
    streak, on = longest_streak(days), dt.date.fromisoformat(peak["date"])
    rows = [(f"{streak} day{'s' * (streak != 1)}", "longest streak")]
    if peak["contributionCount"]:
        rows.append((f"{peak['contributionCount']:,} on {on:%b} {on.day}", "busiest day"))
    y = height - 96
    for value, label in rows:
        out.append(text(value, 12, y, 34, t["text"], "bold"))
        out.append(text(label, 12 + width(value, 34, "bold") + 12, y, 25, t["muted"]))
        y += 46
    return svg(width_, height, f"{cal['totalContributions']:,} contributions in the last year, "
               "one block per day.", DROP, "".join(out))


def write(name, draw):
    for theme, t in THEMES.items():
        path = ROOT / "assets" / f"{name}-{theme}.svg"
        path.write_text(draw(t), "utf-8")
        print(path.relative_to(ROOT), f"{path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    if sys.argv[1:] == ["year"]:
        calendar = fetch_calendar()
        write("year", lambda t: year(t, calendar))
    elif not sys.argv[1:]:
        write("hero", hero)
        write("cloudipam", cloudipam)
        write("kantinen", kantinen)
    else:
        sys.exit(__doc__)
