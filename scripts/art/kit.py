"""Drawing kit: theme tokens, outlined type, brand logos and a small isometric engine."""
from __future__ import annotations

import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
TYPE = json.loads((DATA / "type.json").read_text(encoding="utf-8"))
LOGOS = json.loads((DATA / "logos.json").read_text(encoding="utf-8"))

# Neutrals are GitHub's own canvas/border/text values so the art sits in the page.
# Hues are shipping-container paint: one lead (orange), four supporting.
THEMES = {
    "dark": dict(
        name="dark", bg="#0d1117", panel="#151b23", line="#3d444d", fg="#f0f6fc", muted="#9198a1",
        orange="#ff7a2f", yellow="#ffc43d", green="#3fb950", red="#f2544b", blue="#388bfd", white="#e9eef3",
        water="#17707d", water2="#2b8f9b", land="#39424d", land2="#4a5563", steel="#c3ccd6", ink="#1b222b",
        cream="#f3e6cd", roof="#d9583b",
    ),
    "light": dict(
        name="light", bg="#ffffff", panel="#f6f8fa", line="#d1d9e0", fg="#1f2328", muted="#59636e",
        orange="#f9691b", yellow="#fdb913", green="#2da44e", red="#e5443b", blue="#1f7ae8", white="#eef1f4",
        water="#74cfd2", water2="#a5e4e3", land="#cfd7df", land2="#b4bfca", steel="#e4e9ee", ink="#2a323c",
        cream="#fbf0db", roof="#dd6244",
    ),
}
RADIUS = 6      # GitHub's box radius
STROKE = 1.5    # every icon-weight line


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, k):
    return "#" + "".join(f"{round(x + (y - x) * k):02x}" for x, y in zip(rgb(a), rgb(b)))


def light(c, k=.22):
    return mix(c, "#ffffff", k)


def dark(c, k=.22):
    return mix(c, "#0a1018", k)


def lum(h):
    v = [(x / 255 / 12.92) if x / 255 <= .03928 else ((x / 255 + .055) / 1.055) ** 2.4 for x in rgb(h)]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + .05) / (b + .05)


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if "." in f"{v:.1f}" else f"{v:.1f}"


def pts(ps):
    return " ".join(f"{n(x)},{n(y)}" for x, y in ps)


class Art:
    """One SVG. Text is drawn as outlines, so it looks the same on every machine."""

    def __init__(self, w, h, t, title):
        self.w, self.h, self.t, self.title = w, h, t, title
        self.body, self.css, self.defs, self.glyphs = [], [], [], {}
        self._id = 0

    def add(self, *s):
        self.body.extend(s)

    def style(self, s):
        self.css.append(s)

    def uid(self):
        self._id += 1
        return f"i{self._id}"

    def clip(self, inner):
        i = self.uid()
        self.defs.append(f'<clipPath id="{i}">{inner}</clipPath>')
        return f"url(#{i})"

    # type -----------------------------------------------------------------
    @staticmethod
    def measure(s, size, face="text", track=0):
        f = TYPE[face]
        u = sum(f["glyphs"][c][0] for c in s) + sum(f["kern"].get(a + b, 0) for a, b in zip(s, s[1:]))
        return u * size / 1000 + track * max(0, len(s) - 1)

    def text(self, s, x, y, size, fill, face="text", anchor="start", track=0, attrs=""):
        f = TYPE[face]
        w = self.measure(s, size, face, track)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        k, pen, out = size / 1000, 0, []
        for i, c in enumerate(s):
            if i:
                pen += f["kern"].get(s[i - 1] + c, 0) + track / k
            adv, d = f["glyphs"][c]
            if d:
                gid = f"{face[0]}{ord(c):x}"
                self.glyphs[gid] = d
                out.append(f'<use href="#{gid}" x="{round(pen)}"/>')
            pen += adv
        return f'<g transform="translate({n(x)} {n(y)}) scale({k:.4f} {-k:.4f})" fill="{fill}" {attrs}>{"".join(out)}</g>'

    # logos ----------------------------------------------------------------
    def brand(self, name, on=None):
        """Brand colour, unless it would vanish on this surface."""
        c = LOGOS[name][0]
        return c if contrast(c, on or self.t["bg"]) >= 2.1 else self.t["fg"]

    def logo(self, name, x, y, size, fill=None):
        return f'<path transform="translate({n(x)} {n(y)}) scale({size / 24:.4f})" fill="{fill or self.brand(name)}" d="{LOGOS[name][1]}"/>'

    # output ---------------------------------------------------------------
    def svg(self, static=False):
        css = "" if static else "\n".join(self.css)
        g = "".join(f'<path id="{i}" d="{d}"/>' for i, d in sorted(self.glyphs.items()))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img">'
                f'<title>{self.title}</title><style>{css}\n@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
                f'<defs>{g}{"".join(self.defs)}</defs>{"".join(self.body)}</svg>\n')


class Iso:
    """2:1 isometric space. x runs down-right, y runs down-left, z runs up."""
    ZK = 1.1

    def __init__(self, art, ox, oy, u):
        self.a, self.ox, self.oy, self.u = art, ox, oy, u

    def p(self, x, y, z=0):
        return self.ox + (x - y) * self.u, self.oy + (x + y) * self.u / 2 - z * self.u * self.ZK

    def d(self, x, y, z=0):
        """A move in iso space, as a CSS translate."""
        return f"translate({n((x - y) * self.u)}px,{n((x + y) * self.u / 2 - z * self.u * self.ZK)}px)"

    def poly(self, ps, fill, extra=""):
        return f'<polygon points="{pts([self.p(*q) for q in ps])}" fill="{fill}" {extra}/>'

    def line(self, ps, stroke, w=1.5, extra=""):
        return f'<polyline points="{pts([self.p(*q) for q in ps])}" fill="none" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'

    def box(self, x, y, z, w, d, h, c, top=None, left=None, right=None):
        X, Y, Z = x + w, y + d, z + h
        return (self.poly([(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], left or c)
                + self.poly([(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)], right or dark(c, .3))
                + self.poly([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], top or light(c, .28)))

    def on_left(self, x, y, z, size, inner):
        """Place 24x24 artwork on a +y face; (x, z) is its top-left corner."""
        e, f = self.p(x, y, z)
        k = size * self.u / 24
        return f'<g transform="matrix({k:.4f} {k / 2:.4f} 0 {k * self.ZK:.4f} {n(e)} {n(f)})">{inner}</g>'

    def on_top(self, x, y, z, size, inner):
        """Place 24x24 artwork flat on a top face; (x, y) is its back corner."""
        e, f = self.p(x, y, z)
        k = size * self.u / 24
        return f'<g transform="matrix({k:.4f} {k / 2:.4f} {-k:.4f} {k / 2:.4f} {n(e)} {n(f)})">{inner}</g>'

    def on_right(self, x, y, z, size, inner):
        """Place 24x24 artwork on a +x face; (y, z) is its top-left corner."""
        e, f = self.p(x, y, z)
        k = size * self.u / 24
        return f'<g transform="matrix({k:.4f} {-k / 2:.4f} 0 {k * self.ZK:.4f} {n(e)} {n(f)})">{inner}</g>'

    def container(self, x, y, z, c, logo=None, w=1.7, d=.75, h=.75, mark=None):
        s = self.box(x, y, z, w, d, h, c)
        ribs = int(w / .17)
        for i in range(1, ribs):
            rx = x + w * i / ribs
            s += self.line([(rx, y + d, z + .1), (rx, y + d, z + h - .1)], dark(c, .16), 1)
        s += self.line([(x + w, y + d / 2, z + .08), (x + w, y + d / 2, z + h - .08)], dark(c, .48), 1)
        s += self.line([(x, y + d, z + h), (x + w, y + d, z + h), (x + w, y, z + h)], light(c, .5), .8)
        if logo:
            size = h * .74
            px = x + w / 2 - size / 2
            s += self.poly([(px - .1, y + d, z + .06), (px + size + .1, y + d, z + .06), (px + size + .1, y + d, z + h - .06), (px - .1, y + d, z + h - .06)], c)
            ink = "#ffffff" if contrast(c, "#ffffff") > 1.9 else "#1b222b"
            s += self.on_left(px, y + d, z + h - (h - size) / 2, size, mark or f'<path fill="{ink}" d="{LOGOS[logo][1]}"/>')
        return s
