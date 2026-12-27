"""Hero: a working harbour. Commits land on the belt, get built and scanned,
become containers, and a crane loads them onto the ship. One 7 second loop."""
from .kit import LOGOS, Art, Iso, dark, light, mix, n, pts

LOOP = 7


def harbor(t):
    W, H = 880, 424
    a = Art(W, H, t, "Yusuf Samed Çelik. An isometric harbour in Istanbul: commits ride a conveyor through build and scan machines, become containers, and a crane loads them onto a ship.")
    I = Iso(a, 512, 72, 25.6)
    P, B, L, D = I.poly, I.box, I.line, I.d
    orange, yellow, green, red, blue, white = (t[k] for k in ("orange", "yellow", "green", "red", "blue", "white"))
    steel, ink, land, water = t["steel"], t["ink"], t["land"], t["water"]
    shadow = f'fill-opacity="{.28 if t["name"] == "dark" else .16}"'
    logo = lambda name, c: f'<path fill="{c}" d="{LOGOS[name][1]}"/>'
    WL = -.35

    # ground --------------------------------------------------------------
    a.add(B(0, 4.6, -1.15, 14, 5.4, .8, water, top=water, left=dark(water, .22), right=dark(water, .42)))
    a.add(P([(0, 4.6, WL), (14, 4.6, WL), (14, 5.0, WL), (0, 5.0, WL)], dark(water, .25)))
    for i, (x, y, w) in enumerate([(4, 8.3, 1.1), (6.2, 9.3, .8), (9.4, 8.2, 1.3), (12.2, 7.4, 1), (12.6, 5.6, .7), (.5, 5.6, .8), (3.6, 9.5, .7), (11.2, 9.4, 1.1), (.4, 6.7, .6)]):
        a.add(f'<g class="wave" style="animation-delay:{-i * .7:.1f}s">{L([(x, y, WL), (x + w, y, WL)], t["water2"], 2)}</g>')
    a.add(B(0, 0, -1.15, 14, 4.6, 1.15, land, top=land, left=dark(land, .3), right=dark(land, .42)))
    a.add(L([(.15, 4.38, 0), (13.85, 4.38, 0)], yellow, 2, 'stroke-dasharray="9 7"'))
    for x in (1.2, 4.2, 12.2):
        a.add(B(x, 4.45, -.6, .3, .18, .45, ink))
    for y in (1.05, 3.55):  # crane rails
        a.add(L([(7.2, y, 0), (10.9, y, 0)], t["land2"], 3))

    # container yard, far right --------------------------------------------
    for y, stack in ((.35, (blue, orange, white)), (1.3, (yellow, green)), (2.25, (red, blue)), (3.2, (orange,))):
        a.add(P([(11.45, y + .1, 0), (13.35, y + .1, 0), (13.35, y + .95, 0), (11.45, y + .95, 0)], ink, shadow))
        for z, c in enumerate(stack):
            a.add(I.container(11.5, y, z * .75, c, logo="harbor" if (y == 3.2) else None))

    # belt -------------------------------------------------------------------
    a.add(P([(-.0, 1.8, 0), (9.95, 1.8, 0), (9.95, 3.05, 0), (.0, 3.05, 0)], ink, shadow))
    a.add(B(.1, 1.7, 0, 9.75, 1, .42, dark(steel, .35), top=ink, left=dark(steel, .28)))
    for x in range(1, 20):
        a.add(L([(.1 + x * .5, 2.7, .06), (.1 + x * .5, 2.7, .36)], dark(steel, .5), 1))
    cp = a.clip(P([(.1, 1.75, .42), (9.85, 1.75, .42), (9.85, 2.65, .42), (.1, 2.65, .42)], "#fff"))
    slats = "".join(L([(-3.2 + i * .4, 1.75, .42), (-3.2 + i * .4, 2.65, .42)], mix(ink, steel, .28), 1.4) for i in range(34))
    a.add(f'<g clip-path="{cp}"><g class="shift">{slats}</g></g>')
    a.style(f"""
.wave{{animation:wave 5s ease-in-out infinite}}@keyframes wave{{0%,100%{{opacity:.15;transform:translate(-5px,-2.5px)}}50%{{opacity:.9;transform:translate(5px,2.5px)}}}}
.shift{{animation:shift {LOOP}s cubic-bezier(.6,0,.3,1) infinite}}@keyframes shift{{0%{{transform:none}}30%,100%{{transform:{D(2.8, 0)}}}}}
""")

    def machine(cx, c, brand, delay):
        """Tunnel housing. Returns svg; its right face has the exit opening."""
        x0, x1, y0, y1, h = cx - .75, cx + .75, 1.3, 3.1, 1.95
        s = P([(x0, y1, 0), (x1 + .15, y1, 0), (x1 + .15, y1 + .3, 0), (x0, y1 + .3, 0)], ink, shadow)
        s += B(x0, y0, 0, 1.5, 1.8, h, c)
        s += P([(x1, 1.75, .42), (x1, 2.65, .42), (x1, 2.65, 1.35), (x1, 1.75, 1.35)], "#0a0e13")
        s += P([(x0, y1, h), (x1, y1, h), (x1, y1, h - .16), (x0, y1, h - .16)], light(c, .35))
        s += I.on_left(cx - .5, y1, h - .42, 1, logo(brand, "#ffffff"))
        # vent and lamp
        s += B(cx - .45, 1.6, h, .5, .5, .22, dark(c, .12))
        s += B(cx + .25, 2.5, h, .22, .22, .3, mix(yellow, "#000000", .35))
        s += f'<g class="lamp" style="animation-delay:{delay}s">{B(cx + .25, 2.5, h, .22, .22, .3, yellow, top="#fff3c4")}</g>'
        return s

    a.style(f"""
.lamp{{animation:lamp {LOOP}s steps(1) infinite}}@keyframes lamp{{0%,30%{{opacity:0}}34%,42%,50%,58%,66%{{opacity:1}}38%,46%,54%,62%,70%,100%{{opacity:0}}}}
.hum{{animation:hum {LOOP}s linear infinite}}@keyframes hum{{0%,31%,71%,100%{{transform:none}}35%,43%,51%,59%,67%{{transform:translateY(-1.2px)}}39%,47%,55%,63%{{transform:translateY(.6px)}}}}
""")

    def emerge(x, inner):
        """Clip to what has already come out of a tunnel whose exit plane is x."""
        f = x + 6
        ring = [(x, 2.72, .3), (f, 2.72, .3), (f, 1.6, .3), (f, 1.6, 1.4), (x, 1.6, 1.4), (x, 2.72, 1.4)]
        return f'<g clip-path="{a.clip(P(ring, "#fff"))}">{inner}</g>'

    # a commit drops from the sky, then rides in
    commit = B(.2, 1.85, .42, .75, .75, .75, yellow) + I.on_left(.31, 2.6, 1.08, .53, logo("git", ink))
    a.add(f'<g class="feed"><g class="drop">{commit}</g></g>')
    a.style(f""".feed{{animation:feed {LOOP}s infinite}}@keyframes feed{{0%{{transform:none;animation-timing-function:cubic-bezier(.6,0,.3,1)}}30%{{transform:{D(2.8, 0)}}}30.1%,100%{{transform:none}}}}
.drop{{animation:drop {LOOP}s infinite}}
@keyframes drop{{0%,30%{{opacity:1;transform:none}}31%,55%{{opacity:0;transform:translateY(-70px);animation-timing-function:cubic-bezier(.5,0,.9,.6)}}58%{{opacity:1}}68%{{transform:none;animation-timing-function:ease-out}}72%{{transform:translateY(-6px);animation-timing-function:ease-in}}76%,100%{{opacity:1;transform:none}}}}""")
    a.add(f'<g class="hum">{machine(3.4, orange, "gitlab", 0)}</g>')
    plain = I.container(3.4 - .85, 1.85, .42, blue, "docker")
    a.add(emerge(4.15, f'<g class="shift">{plain}</g>'))
    a.add(f'<g class="hum">{machine(6.2, green, "sonarqube", .35)}</g>')

    # crane, far legs --------------------------------------------------------
    def leg(x, y):
        return B(x - .1, y - .1, 0, .2, .2, 4.5, yellow)
    a.add(leg(7.75, 1.05), leg(7.75, 3.55))
    a.add(L([(7.75, 1.05, 2.4), (7.75, 3.55, 4.4)], dark(yellow, .2), 2.5))
    signed = I.container(6.2 - .85, 1.85, .42, orange, "helm")
    a.add(f'<g class="ride">{emerge(6.95, f"""<g class="shift">{signed}</g>""")}</g>')
    a.style(f".ride{{animation:ride {LOOP}s steps(1) infinite}}@keyframes ride{{0%{{opacity:1}}30%,100%{{opacity:0}}}}")

    # ship --------------------------------------------------------------------
    deck, hullc = .7, mix(red, "#7a1420", .25)
    y0, y1 = 5.35, 7.65
    navy = dark(blue, .55) if t["name"] == "dark" else dark(blue, .5)
    top = [(1.9, y0), (10.6, y0), (12.3, 6.5), (10.6, y1), (1.9, y1)]
    low = [(2.1, y0 + .1), (10.4, y0 + .1), (11.8, 6.5), (10.4, y1 - .1), (2.1, y1 - .1)]
    z = lambda ps, h: [(x, y, h) for x, y in ps]
    s = P([(1.9, y1, WL), (10.6, y1, WL), (12.4, 6.6, WL), (11.4, 7.7, WL), (10.4, 8.25, WL), (2.2, 8.25, WL)], ink, shadow)
    side = lambda i, j, lo, hi, c: P([(*mid(i, lo), lo), (*mid(j, lo), lo), (*mid(j, hi), hi), (*mid(i, hi), hi)], c)

    def mid(i, h):
        k = (h - WL) / (deck - WL)
        return tuple(low[i][q] + (top[i][q] - low[i][q]) * k for q in (0, 1))
    s += side(4, 3, WL, -.12, hullc) + side(3, 2, WL, -.12, dark(hullc, .3))
    s += side(4, 3, -.12, deck, navy) + side(3, 2, -.12, deck, dark(navy, .35))
    s += P(z(top, deck), mix(steel, land, .35))
    s += L([(1.9, y1, deck), (10.6, y1, deck), (12.3, 6.5, deck)], white, 2)
    s += I.on_left(9.2, 7.63, .52, .64, logo("kubernetes", white))
    hx0, hx1, hy0, hy1 = 8, 10.05, 5.85, 7.15
    hole = P([(hx0, hy0, deck), (hx1, hy0, deck), (hx1, hy1, deck), (hx0, hy1, deck)], "#070a0e")
    hc = a.clip(P([(hx0, hy0, deck), (hx1, hy0, deck), (hx1, hy1, deck), (hx0, hy1, deck)], "#fff"))
    s += hole + f'<g clip-path="{hc}">' + P([(hx0, hy0, deck), (hx1, hy0, deck), (hx1, hy0, -1), (hx0, hy0, -1)], "#1a222c") + P([(hx0, hy0, deck), (hx0, hy1, deck), (hx0, hy1, -1), (hx0, hy0, -1)], "#10161d") + '</g>'
    s += L([(hx0, hy0, deck), (hx1, hy0, deck), (hx1, hy1, deck), (hx0, hy1, deck), (hx0, hy0, deck)], yellow, 1.6)
    # bridge
    s += B(2.15, 5.7, deck, 1.3, 1.6, 1.5, white, right=dark(t["steel"], .18), left=mix(white, t["steel"], .55))
    for zz in (.45, .95):
        s += P([(2.3, 7.3, deck + zz), (3.3, 7.3, deck + zz), (3.3, 7.3, deck + zz + .27), (2.3, 7.3, deck + zz + .27)], navy)
        s += P([(3.45, 7.15, deck + zz), (3.45, 5.85, deck + zz), (3.45, 5.85, deck + zz + .27), (3.45, 7.15, deck + zz + .27)], dark(navy, .3))
    s += B(2.05, 5.6, deck + 1.5, 1.5, 1.8, .14, steel)
    s += B(2.3, 6.15, deck + 1.64, .6, .7, .85, orange) + P([(2.3, 6.85, deck + 2.12), (2.9, 6.85, deck + 2.12), (2.9, 6.85, deck + 2.3), (2.3, 6.85, deck + 2.3)], white)
    for i in range(3):
        x, y = I.p(2.6, 6.5, deck + 2.6)
        s += f'<circle class="puff" cx="{n(x)}" cy="{n(y)}" r="5" fill="{mix(steel, t["bg"], .25)}" style="animation-delay:{-i * 1.2:.1f}s"/>'
    # cargo
    cargo = [(3.9, 5.75, (orange, blue, yellow)), (5.9, 5.75, (green, white)), (3.9, 6.6, (white, red)), (5.9, 6.6, (blue,))]
    names = {(3.9, 6.6, 1): "terraform", (3.9, 6.6, 0): None, (5.9, 6.6, 0): "argo"}
    for x, y, st in cargo:
        for k, c in enumerate(st):
            s += I.container(x, y, deck + k * .75, c, names.get((x, y, k)), w=1.85)
    a.add(f'<g class="bob">{s}</g>')
    a.style(""".bob{animation:bob 4.6s ease-in-out infinite}@keyframes bob{50%{transform:translateY(1.6px)}}
.puff{transform-box:fill-box;transform-origin:center;animation:puff 3.6s linear infinite}@keyframes puff{0%{opacity:0;transform:scale(.5)}15%{opacity:.8}100%{opacity:0;transform:translate(-22px,-34px) scale(2.1)}}""")

    # crane, moving parts ------------------------------------------------------
    lift = 2.55
    load = I.container(9 - .85, 1.85, .42, orange, "helm")
    sx, sy = I.p(9, 2.225, 1.17)
    top_y = I.p(9, 2.225, 4.45)[1]
    spreader = B(8.2, 1.9, 1.17, 1.6, .65, .12, ink)
    cables = "".join(f'<path d="M{n(I.p(cx, 2.225, 1.25)[0])} {n(I.p(cx, 2.225, 1.25)[1])} v-200" stroke="{t["muted"]}" stroke-width="1.3"/>' for cx in (8.4, 9.6))
    tc = a.clip(f'<rect x="{n(sx - 80)}" y="{n(top_y)}" width="160" height="400"/>')
    trolley = B(8.1, 1.85, 4.42, 1.8, .75, .2, dark(orange, .1))
    # everything except what sits below the front lip of the hold
    l, m, r = I.p(hx0, hy1, deck), I.p(hx1, hy1, deck), I.p(hx1, hy0, deck)
    hold = a.clip(f'<polygon points="0,-60 {W},-60 {W},{H} {n(r[0])},{H} {pts([r, m, l])} {n(l[0])},{H} 0,{H}"/>')
    a.add(f'<g clip-path="{hold}"><g class="trolley"><g clip-path="{tc}"><g class="hoist">{cables}<g class="load">{load}</g>{spreader}</g></g></g></g>')
    a.add(leg(10.25, 1.05), leg(10.25, 3.55))
    a.add(L([(10.25, 1.05, 2.4), (10.25, 3.55, 4.4)], dark(yellow, .35), 2.5))
    a.add(B(7.65, .6, 4.5, .2, 6.9, .22, yellow))
    a.add(f'<g class="trolley">{trolley}</g>')
    a.add(B(10.15, .6, 4.5, .2, 6.9, .22, yellow), B(7.65, .5, 4.5, 2.7, .2, .22, yellow), B(7.65, 7.4, 4.5, 2.7, .2, .22, yellow))
    a.add(B(10.35, 3.2, 3.75, .55, .75, .7, white, left=mix(white, steel, .5)), P([(10.4, 3.95, 3.95), (10.85, 3.95, 3.95), (10.85, 3.95, 4.3), (10.4, 3.95, 4.3)], navy))
    across, down = 4.27, -1.35
    a.style(f"""
.trolley{{animation:trolley {LOOP}s infinite}}@keyframes trolley{{0%,42%{{transform:none;animation-timing-function:cubic-bezier(.5,0,.3,1)}}58%,80%{{transform:{D(0, across)};animation-timing-function:cubic-bezier(.5,0,.3,1)}}96%,100%{{transform:none}}}}
.hoist{{animation:hoist {LOOP}s infinite}}@keyframes hoist{{0%,10%{{transform:{D(0, 0, lift)};animation-timing-function:cubic-bezier(.4,0,.3,1)}}28%,32%{{transform:none;animation-timing-function:cubic-bezier(.5,0,.3,1)}}42%,58%{{transform:{D(0, 0, lift)};animation-timing-function:cubic-bezier(.5,0,.4,1)}}74%{{transform:{D(0, 0, down)};animation-timing-function:cubic-bezier(.4,0,.3,1)}}82%,100%{{transform:{D(0, 0, lift)}}}}}
.load{{animation:load {LOOP}s steps(1) infinite}}@keyframes load{{0%{{opacity:0}}30%{{opacity:1}}74%,100%{{opacity:0}}}}""")

    # Maiden's Tower -------------------------------------------------------------
    cream, roof = t["cream"], t["roof"]
    k = B(.55, 7.35, WL, 2.35, 2.2, .3, mix(steel, "#7b6f5d", .5))
    k += B(.8, 7.6, -.05, 1.85, 1.7, .75, cream)
    for x in (1.0, 1.42, 1.84, 2.26):
        k += P([(x, 9.3, .2), (x + .2, 9.3, .2), (x + .2, 9.3, .5), (x, 9.3, .5)], dark(cream, .6))
    rz = .7
    c = (1.72, 8.45, rz + .55)
    k += P([(.7, 9.4, rz), (2.75, 9.4, rz), c], roof) + P([(2.75, 9.4, rz), (2.75, 7.5, rz), c], dark(roof, .28))
    k += B(1.35, 8.05, rz + .1, .75, .75, 1.75, cream)
    for zz in (1.35, 1.9):
        k += P([(1.63, 8.8, zz), (1.82, 8.8, zz), (1.82, 8.8, zz + .28), (1.63, 8.8, zz + .28)], dark(cream, .6))
    k += B(1.2, 7.9, 2.55, 1.05, 1.05, .13, light(cream, .3))
    k += B(1.47, 8.17, 2.68, .5, .5, .5, yellow, top=yellow, left="#ffe08a")
    c2 = (1.72, 8.42, 3.85)
    k += P([(1.36, 8.78, 3.18), (2.08, 8.78, 3.18), c2], t["muted"]) + P([(2.08, 8.78, 3.18), (2.08, 8.06, 3.18), c2], dark(t["muted"], .35))
    k += L([c2, (1.72, 8.42, 4.35)], t["muted"], 1.6)
    lx, ly = I.p(1.72, 8.42, 2.93)
    a.defs.append(f'<linearGradient id="ray" x1="0" x2="1"><stop stop-color="{yellow}"/><stop offset="1" stop-color="{yellow}" stop-opacity="0"/></linearGradient>')
    beam = f'<g class="beam" style="transform-origin:{n(lx)}px {n(ly)}px"><polygon points="{n(lx)},{n(ly - 2)} {n(lx + 170)},{n(ly - 24)} {n(lx + 170)},{n(ly + 24)} {n(lx)},{n(ly + 2)}" fill="url(#ray)"/></g>'
    # ferry
    f = P([(5.3, 9.55, WL), (7.4, 9.55, WL), (7.4, 9.75, WL), (5.3, 9.75, WL)], ink, shadow)
    f += B(5.3, 8.95, WL, 2.1, .6, .28, navy) + B(5.5, 9.0, WL + .28, 1.7, .5, .3, white, left=mix(white, steel, .35))
    for x in (5.62, 5.95, 6.28, 6.61, 6.94):
        f += P([(x, 9.5, .02), (x + .18, 9.5, .02), (x + .18, 9.5, .16), (x, 9.5, .16)], navy)
    f += B(6.2, 9.1, WL + .58, .28, .28, .42, yellow)
    a.add(f'<g class="ferry">{f}</g>', k, beam)
    a.style(f"""
.beam{{opacity:.32;animation:beam 6s linear infinite}}@keyframes beam{{0%{{transform:scaleX(1);opacity:.7}}12.5%{{transform:scaleX(.7);opacity:.3}}25%{{transform:scaleX(0);opacity:.5}}37.5%{{transform:scaleX(-.7);opacity:.3}}50%{{transform:scaleX(-1);opacity:.7}}62.5%{{transform:scaleX(-.7);opacity:.16}}75%{{transform:scaleX(0);opacity:.1}}87.5%{{transform:scaleX(.7);opacity:.16}}100%{{transform:scaleX(1);opacity:.7}}}}
.ferry{{animation:ferry 21s linear infinite}}@keyframes ferry{{0%{{transform:{D(6.3, 0)};opacity:0}}6%{{opacity:1}}88%{{opacity:1}}96%,100%{{transform:{D(-1.9, 0)};opacity:0}}}}""")

    # type ------------------------------------------------------------------------
    a.add(a.text("Yusuf Samed", 0, 54, 54, t["fg"], "display", track=-.8))
    a.add(a.text("Çelik", 0, 112, 54, t["fg"], "display", track=-.8))
    a.add(a.text("I build the port.", 0, 346, 24, t["fg"], "bold", track=-.2))
    a.add(a.text("Your team just ships.", 0, 376, 24, orange if t["name"] == "dark" else dark(orange, .12), "bold", track=-.2))
    a.add(a.text("DevOps Engineer at TeamSec, Istanbul", 0, 406, 15, t["muted"], "text"))
    return a
