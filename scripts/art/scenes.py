"""Everything below the hero. Same palette, same light, same type."""
import datetime as dt
import math

from .kit import LOGOS, RADIUS, Art, Iso, contrast, dark, light, mix, n

EASE = "cubic-bezier(.2,.8,.2,1)"


def accent(t):
    """Orange that also passes as text on a light page."""
    return t["orange"] if t["name"] == "dark" else dark(t["orange"], .14)


def ink_on(c):
    return "#ffffff" if contrast(c, "#ffffff") > 1.9 else "#1b222b"


# ------------------------------------------------------------------ cluster

def cluster(t):
    W, H, T = 880, 306, 10
    a = Art(W, H, t, "Three Kubernetes nodes. The middle one dies, its pods are rescheduled on the other two, and it comes back. Twelve of twelve pods keep running.")
    I = Iso(a, 136, 42, 34)
    cols = [t["orange"], t["blue"], t["green"], t["yellow"]]
    slots = [(.4, .4), (1.55, .4), (.4, 1.55), (1.55, 1.55), (.4, 2.7), (1.55, 2.7)]
    size = .82
    shadow = f'fill-opacity="{.3 if t["name"] == "dark" else .14}"'

    def pod(x, y, c, cls="", delay=0):
        s = I.poly([(x + .1, y + size, 0), (x + size + .2, y + size, 0), (x + size + .2, y + size + .22, 0), (x + .1, y + size + .22, 0)], t["ink"], shadow)
        b = I.box(x, y, 0, size, size, size, c) + I.on_left(x + .19, y + size, size - .19, .44, f'<path fill="{ink_on(c)}" d="M12 1 22 6.500V17.500L12 23 2 17.500V6.500Z"/>')
        style = f' style="animation-delay:{delay:.2f}s"' if cls else ""
        return f'<g class="{cls}"{style}>{s}{b}</g>' if cls else s + b

    for i in range(3):
        x0 = i * 3.75
        base = t["land"]
        plate = I.box(x0, 0, -.55, 2.8, 3.95, .55, base, left=dark(base, .3), right=dark(base, .42))
        dead = I.box(x0, 0, -.55, 2.8, 3.95, .55, mix(base, t["red"], .3), left=mix(dark(base, .3), t["red"], .5), right=mix(dark(base, .42), t["red"], .4))
        a.add(plate)
        if i == 1:
            a.add(f'<g class="dead">{dead}</g>')
        lx, ly = I.p(x0 + .2, 3.95, -.38)
        k = I.u / 24
        label = a.text(f"node-{'abc'[i]}", 0, 0, 11, light(t["steel"], .3), "mono")
        a.add(f'<g transform="matrix({k:.3f} {k / 2:.3f} 0 {k * 1.1:.3f} {n(lx)} {n(ly)})">{label}</g>')
        for led in range(2):
            y = 3.55 - led * .4
            q = [(x0 + 2.8, y, -.36), (x0 + 2.8, y - .22, -.36), (x0 + 2.8, y - .22, -.2), (x0 + 2.8, y, -.2)]
            a.add(I.poly(q, t["green"]))
            if i == 1:
                a.add(I.poly(q, t["red"], 'class="dead"'))
        for j, (sx, sy) in enumerate(slots):
            if j < 4:
                a.add(pod(x0 + sx, sy, cols[(j + i) % 4], "evict" if i == 1 else "", j * .07))
            elif i != 1:
                m = (j - 4) + (0 if i == 0 else 2)
                a.add(pod(x0 + sx, sy, cols[(m + 1) % 4], "land", .12 * m))

    x = 566
    a.add(a.text("Kill a node.", x, 44, 30, t["fg"], "display", track=-.4))
    a.add(a.text("Nobody notices.", x, 80, 30, accent(t), "display", track=-.4))
    # k9s-style readout, driven by the same timeline
    a.add(f'<path d="M{x} 104.500H{W}" stroke="{t["line"]}"/>')
    for i, y in enumerate((130, 156, 182)):
        a.add(a.text(f"node-{'abc'[i]}", x, y, 14, t["fg"], "mono"))
        ok = a.text("Ready", x + 82, y, 14, t["green"], "mono")
        if i == 1:
            a.add(f'<g class="alive">{ok}</g><g class="dead">{a.text("NotReady", x + 82, y, 14, t["red"], "mono")}</g>')
        else:
            a.add(ok)
        for j in range(6):
            sq = f'<rect x="{x + 184 + j * 18}" y="{y - 11}" width="13" height="13" rx="2" fill="{t["line"]}"/>'
            on = f'<rect x="{x + 184 + j * 18}" y="{y - 11}" width="13" height="13" rx="2" fill="{t["green"]}"'
            a.add(sq)
            if i == 1 and j < 4:
                a.add(on + ' class="alive"/>')
            elif i != 1:
                a.add(on + (' class="late"/>' if j > 3 else "/>"))
    a.style(f"""
.dead{{opacity:0;animation:dead {T}s steps(1) infinite}}@keyframes dead{{0%,22%{{opacity:0}}23%{{opacity:1}}24.5%{{opacity:.2}}26%,70%{{opacity:1}}71%,100%{{opacity:0}}}}
.alive{{animation:alive {T}s steps(1) infinite}}@keyframes alive{{0%{{opacity:1}}23%{{opacity:0}}71%,100%{{opacity:1}}}}
.late{{opacity:0;animation:late {T}s steps(1) infinite}}@keyframes late{{0%{{opacity:0}}40%{{opacity:1}}76%,100%{{opacity:0}}}}
.evict{{animation:evict {T}s infinite}}@keyframes evict{{0%,24%{{opacity:1;transform:none;animation-timing-function:cubic-bezier(.5,0,.8,.4)}}31%{{opacity:0;transform:translateY(16px)}}72%{{opacity:0;transform:translateY(-64px);animation-timing-function:cubic-bezier(.4,0,.7,.5)}}73%{{opacity:1}}78%{{opacity:1;transform:none;animation-timing-function:ease-out}}80%{{transform:translateY(-5px);animation-timing-function:ease-in}}82%,100%{{opacity:1;transform:none}}}}
.land{{opacity:0;animation:land {T}s infinite}}@keyframes land{{0%,33%{{opacity:0;transform:translateY(-64px);animation-timing-function:cubic-bezier(.4,0,.7,.5)}}34%{{opacity:1}}39%{{opacity:1;transform:none;animation-timing-function:ease-out}}41%{{transform:translateY(-5px);animation-timing-function:ease-in}}43%,72%{{opacity:1;transform:none}}77%,100%{{opacity:0;transform:translateY(-40px)}}}}""")
    return a


# ------------------------------------------------------------------ pipeline

def pipeline(t):
    W, H, T = 880, 252, 9
    a = Art(W, H, t, "A CI/CD pipeline: git push, build in GitLab, tests and SonarQube, sign and store in Harbor, sync with Argo CD, then deploy to GKE, OpenShift and an air-gapped site.")
    BW, BH = 128, 46
    gap = (W - 1 - 6 * BW) / 5
    X = [.5 + i * (BW + gap) for i in range(6)]
    mid, up, dn = 154, 96, 212
    jobs = [  # col, y centre, logo, label, start %, end %
        (0, mid, "git", "git push", 2, 6), (1, mid, "gitlab", "Build", 10, 24),
        (2, up, "k6", "Test", 28, 42), (2, dn, "sonarqube", "Scan", 28, 46),
        (3, mid, "harbor", "Registry", 50, 57), (4, mid, "argo", "Sync", 61, 68),
        (5, up, "googlecloud", "GKE", 72, 80), (5, mid, "redhatopenshift", "OpenShift", 72, 82), (5, dn, None, "Air-gapped", 80, 88)]
    a.add(a.text("One push.", 0, 30, 30, t["fg"], "display", track=-.4))
    a.add(a.text("Three very different places to land.", a.measure("One push.", 30, "display", -.4) + 14, 30, 30, t["muted"], "bold", track=-.4))

    def link(c, y0, y1, s, e, cls="run", dash=""):
        x0, x1 = X[c] + BW, X[c + 1]
        m, r = (x0 + x1) / 2, 6
        if y0 == y1:
            d, ln = f"M{n(x0)} {y0}H{n(x1)}", x1 - x0
        else:
            q = 1 if y1 > y0 else -1
            d = f"M{n(x0)} {y0}H{n(m - r)}q{r} 0 {r} {q * r}V{y1 - q * r}q0 {q * r} {r} {q * r}H{n(x1)}"
            ln = x1 - x0 + abs(y1 - y0) - 4
        a.add(f'<path d="{d}" fill="none" stroke="{t["line"]}" stroke-width="2" {dash}/>')
        if cls:
            k = f"l{c}{int(y0)}{int(y1)}"
            a.add(f'<path class="{k}" d="{d}" fill="none" stroke="{t["green"]}" stroke-width="2" stroke-dasharray="{n(ln)}"/>')
            a.style(f".{k}{{animation:{k} {T}s infinite}}@keyframes {k}{{0%,{s}%{{stroke-dashoffset:{n(ln)}}}{e}%,97%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}")

    link(0, mid, mid, 6, 10)
    link(1, mid, up, 24, 28); link(1, mid, dn, 24, 28)
    link(2, up, mid, 42, 48); link(2, dn, mid, 46, 50)
    link(3, mid, mid, 57, 61)
    link(4, mid, up, 68, 72); link(4, mid, mid, 68, 72)
    # no wire to the air-gapped site: the artifact crosses by hand
    x0, x1 = X[4] + BW / 2, X[5]
    a.add(f'<path d="M{n(x0)} {mid + BH / 2 + 5}V{dn - 7}q0 7 7 7H{n(x1 - 8)}" fill="none" stroke="{t["line"]}" stroke-width="2" stroke-dasharray="2 6" stroke-linecap="round"/>')
    I = Iso(a, x0, mid + BH / 2 + 12, 11)
    crate = I.box(-.5, -.5, 0, 1, 1, .95, t["orange"])
    a.add(f'<g class="hop">{crate}</g>')
    ex, ey = x1 - x0 - 22, dn - (mid + BH / 2 + 12) + 4
    a.style(f".hop{{opacity:0;animation:hop {T}s infinite}}@keyframes hop{{0%,67%{{opacity:0;transform:none}}69%{{opacity:1;transform:none;animation-timing-function:ease-in}}73%{{transform:translate(0,{n(ey)}px);animation-timing-function:ease-out}}79%{{opacity:1;transform:translate({n(ex)}px,{n(ey)}px)}}81%,100%{{opacity:0;transform:translate({n(ex + 16)}px,{n(ey)}px)}}}}")

    for i, (c, y, lg, label, s, e) in enumerate(jobs):
        x, y0 = X[c], y - BH / 2
        a.add(f'<rect x="{n(x)}" y="{y0}" width="{BW}" height="{BH}" rx="{RADIUS}" fill="{t["panel"]}" stroke="{t["line"]}"/>')
        a.add(f'<rect class="d{i}" x="{n(x)}" y="{y0}" width="{BW}" height="{BH}" rx="{RADIUS}" fill="none" stroke="{t["green"]}" stroke-width="1.5"/>')
        if lg:
            a.add(a.logo(lg, x + 12, y - 9, 18, a.brand(lg, t["panel"])))
        else:
            a.add(f'<g transform="translate({n(x + 12)} {y - 9})" fill="none" stroke="{t["orange"]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="8" width="14" height="9" rx="1.5"/><path d="M5 8V5.500a4 4 0 0 1 8 0V8M9 11.500v2"/></g>')
        a.add(a.text(label, x + 38, y + 5, 14, t["fg"], "bold"))
        cp = a.clip(f'<rect x="{n(x)}" y="{y0}" width="{BW}" height="{BH}" rx="{RADIUS}"/>')
        a.add(f'<g clip-path="{cp}"><rect class="b{i}" x="{n(x)}" y="{y0 + BH - 3}" width="{BW}" height="3" fill="{t["yellow"]}"/></g>')
        a.style(f".b{i}{{transform-origin:{n(x)}px 0;transform:scaleX(0);animation:b{i} {T}s infinite}}@keyframes b{i}{{0%,{s}%{{transform:scaleX(0);opacity:1}}{e - .5}%{{transform:scaleX(1);opacity:1}}{e}%,100%{{transform:scaleX(1);opacity:0}}}}"
                f".d{i}{{animation:d{i} {T}s infinite}}@keyframes d{i}{{0%,{e - .5}%{{opacity:0}}{e + 1}%,97%{{opacity:1}}100%{{opacity:0}}}}")
    return a


# ------------------------------------------------------------------ four things

def work(t):
    W, H, G = 880, 416, 12
    a = Art(W, H, t, "Four things I run: LLM inference on in-house GPUs, observability, secrets in Vault, and an infrastructure bill cut by 78 percent.")
    lw, ch = 392, (H - G) / 2
    rw = W - G - lw
    cells = [(0, 0, lw), (lw + G, 0, rw), (0, ch + G, rw), (rw + G, ch + G, lw)]
    copy = [("LLMs that never", "leave the building"), ("Graphs first,", "pagers last"), ("Same platform,", "78% off the bill"), ("Secrets stay", "in the vault")]
    clips = []
    for (x, y, w), (l1, l2) in zip(cells, copy):
        a.add(f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{ch - 1}" rx="{RADIUS}" fill="{t["panel"]}" stroke="{t["line"]}"/>')
        clips.append(a.clip(f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{ch - 2}" rx="{RADIUS - 1}"/>'))
    shadow = f'fill-opacity="{.35 if t["name"] == "dark" else .14}"'

    # 1. GPU, tokens streaming out
    x, y, w = cells[0]
    I = Iso(a, x + 218, y + 74, 26)
    pcb = dark(t["green"], .3)
    s = I.poly([(0, 2.6, -.5), (5, 2.6, -.5), (5, 3.0, -.5), (0, 3.0, -.5)], t["ink"], shadow)
    s += I.box(0, 0, -.5, 5, 2.6, .18, pcb) + I.box(.15, .1, -.32, 4.7, 2.4, .62, t["ink"], top=mix(t["ink"], t["steel"], .2), left=mix(t["ink"], t["steel"], .1), right="#0b0f14")
    for i in range(9):
        s += I.poly([(.5 + i * .25, 2.6, -.5), (.66 + i * .25, 2.6, -.5), (.66 + i * .25, 2.6, -.34), (.5 + i * .25, 2.6, -.34)], t["yellow"])
    blade = "".join(f'<path transform="rotate({k * 45})" d="M0 -2C3 -4 5 -8 3 -10.500 1 -11 -1 -10.500 -1 -10.500 0 -7 -1 -4 0 -2Z" fill="{t["steel"]}"/>' for k in range(8))
    for fx in (.3, 2.6):
        s += I.on_top(fx, .25, .3, 2.1, f'<g transform="translate(12 12)"><circle r="12" fill="#0b0f14"/><circle r="11.500" fill="none" stroke="{t["green"]}" stroke-width=".8"/><g class="fan">{blade}</g><circle r="3" fill="{t["green"]}"/></g>')
    s += I.on_left(3.9, 2.5, .22, .46, f'<path fill="{t["green"]}" d="{LOGOS["nvidia"][1]}"/>')
    toks = "".join(f'<g class="tok" style="animation-delay:{-i * .5:.1f}s">{I.box(4.95, 1.05, -.2, .36, .36, .36, c)}</g>' for i, c in enumerate((t["orange"], t["yellow"], t["blue"], t["orange"], t["white"])))
    a.add(f'<g clip-path="{clips[0]}">{s}{toks}</g>')
    a.style(f".fan{{animation:fan .9s linear infinite}}@keyframes fan{{to{{transform:rotate(360deg)}}}}.tok{{animation:tok 2.5s linear infinite}}@keyframes tok{{0%{{opacity:0;transform:none}}8%{{opacity:1}}100%{{opacity:1;transform:{I.d(3.6, 0)}}}}}")

    # 2. live graph with one bad minute
    x, y, w = cells[1]
    period, gy, amp = 480, y + 164, 15
    def f(px):
        q = (px % period) / period
        v = .5 * math.sin(q * 6 * math.pi) + .35 * math.sin(q * 14 * math.pi + 1) + .3 * math.sin(q * 26 * math.pi)
        return gy - amp * v - 72 * math.exp(-((q - .55) / .035) ** 2)
    line = "M" + "L".join(f"{n(x + px)} {n(f(px))}" for px in range(0, period + w + 8, 5))
    area = f"{line}V{y + ch}H{x}Z"
    lim = y + 122
    g = "".join(f'<path d="M{x} {n(y + k)}H{x + w}" stroke="{t["line"]}" stroke-opacity=".5"/>' for k in (92, 152, 182))
    g += f'<path d="M{x} {lim}H{x + w}" stroke="{t["red"]}" stroke-width="1.5" stroke-dasharray="6 5"/>'
    above = a.clip(f'<rect x="{x}" y="{y}" width="{w}" height="{lim - y}"/>')
    g += f'<g class="scroll"><path d="{area}" fill="{t["green"]}" fill-opacity=".16"/><path d="{line}" fill="none" stroke="{t["green"]}" stroke-width="2.500" stroke-linejoin="round"/></g>'
    g += f'<g clip-path="{above}"><g class="scroll"><path d="{line}" fill="none" stroke="{t["red"]}" stroke-width="3" stroke-linejoin="round"/></g></g>'
    a.add(f'<g clip-path="{clips[1]}">{g}</g>')
    for i, lg in enumerate(("prometheus", "grafana", "opentelemetry")):
        a.add(a.logo(lg, x + w - 42 - i * 32, y + 20, 22, a.brand(lg, t["panel"])))
    a.style(f".scroll{{animation:scroll 12s linear infinite}}@keyframes scroll{{to{{transform:translateX(-{period}px)}}}}")

    # 3. nine servers, two needed
    x, y, w = cells[2]
    I = Iso(a, x + 336, y + 66, 21)
    a.add(f'<g clip-path="{clips[2]}">')
    a.add(I.poly([(-.3, -.3, 0), (5.3, -.3, 0), (5.3, 5.3, 0), (-.3, 5.3, 0)], mix(t["panel"], t["line"], .45)))
    k = 0
    for ix in range(3):
        for iy in range(3):
            keep = (ix, iy) in ((1, 2), (2, 1))
            px, py = ix * 1.75, iy * 1.75
            c = t["orange"] if keep else t["steel"]
            b = I.poly([(px, py + 1.4, 0), (px + 1.5, py + 1.4, 0), (px + 1.5, py + 1.7, 0), (px, py + 1.7, 0)], t["ink"], shadow)
            b += I.box(px, py, 0, 1.4, 1.4, 1.25, c)
            for zz in (.25, .55, .85):
                b += I.poly([(px + .15, py + 1.4, zz), (px + 1.0, py + 1.4, zz), (px + 1.0, py + 1.4, zz + .14), (px + .15, py + 1.4, zz + .14)], dark(c, .45))
                b += I.poly([(px + 1.12, py + 1.4, zz), (px + 1.26, py + 1.4, zz), (px + 1.26, py + 1.4, zz + .14), (px + 1.12, py + 1.4, zz + .14)], t["green"] if not keep else t["yellow"])
            if keep:
                a.add(b)
            else:
                a.add(f'<g class="gone" style="animation-delay:{k * .16:.2f}s">{b}</g>')
                k += 1
    a.add("</g>")
    a.style(f".gone{{animation:gone 8s infinite}}@keyframes gone{{0%,18%{{opacity:1;transform:none;animation-timing-function:cubic-bezier(.6,0,.9,.4)}}28%,76%{{opacity:0;transform:translateY(-90px)}}77%{{opacity:0;transform:none}}86%,100%{{opacity:1;transform:none}}}}")

    # 4. safe with a working dial
    x, y, w = cells[3]
    I = Iso(a, x + 296, y + 96, 23)
    c = t["yellow"]
    s = I.poly([(0, 3, .15), (3, 3, .15), (3, 3.45, .15), (0, 3.45, .15)], t["ink"], shadow)
    s += I.box(0, 0, .15, 3, 3, 2.9, t["land2"], left=t["land2"], right=dark(t["land2"], .35), top=light(t["land2"], .2))
    s += I.poly([(.22, 3, .37), (2.78, 3, .37), (2.78, 3, 2.83), (.22, 3, 2.83)], light(t["land2"], .12))
    s += I.line([(.22, 3, .37), (2.78, 3, .37), (2.78, 3, 2.83), (.22, 3, 2.83), (.22, 3, .37)], dark(t["land2"], .4), 1.5)
    for zz in (.7, 2.2):
        s += I.poly([(.1, 3, zz), (.3, 3, zz), (.3, 3, zz + .4), (.1, 3, zz + .4)], dark(t["land2"], .5))
    ticks = "".join(f'<path transform="rotate({q * 30})" d="M0 -11.300V-9.300" stroke="#1b222b" stroke-width="1"/>' for q in range(12))
    s += I.on_left(.68, 3, 2.42, 1.64, f'<g transform="translate(12 12)"><circle r="12" fill="{c}"/><circle r="11.900" fill="none" stroke="{dark(c, .35)}" stroke-width=".8"/><g class="dial">{ticks}<g transform="translate(-6.300 -6) scale(.525)"><path fill="#1b222b" d="{LOGOS["vault"][1]}"/></g></g></g>')
    s += I.poly([(2.5, 3, 2.5), (2.68, 3, 2.5), (2.68, 3, 2.68), (2.5, 3, 2.68)], t["green"], 'class="led"')
    a.add(f'<g clip-path="{clips[3]}">{s}</g>')
    a.style(f".dial{{animation:dial 7s cubic-bezier(.6,0,.2,1) infinite}}@keyframes dial{{0%,8%{{transform:none}}28%{{transform:rotate(210deg)}}48%{{transform:rotate(-60deg)}}64%,90%{{transform:rotate(90deg)}}100%{{transform:none}}}}.led{{animation:led 7s steps(1) infinite}}@keyframes led{{0%{{opacity:.2}}64%,90%{{opacity:1}}92%,100%{{opacity:.2}}}}")

    for (x, y, w), (l1, l2) in zip(cells, copy):
        a.add(a.text(l1, x + 20, y + 36, 21, t["fg"], "bold", track=-.2), a.text(l2, x + 20, y + 62, 21, t["fg"], "bold", track=-.2))
    return a


# ------------------------------------------------------------------ freight

def freight(t):
    W, H = 880, 158
    rows = [
        [("kubernetes", "Kubernetes"), ("terraform", "Terraform"), ("gitlab", "GitLab CI"), ("argo", "Argo CD"), ("docker", "Docker"), ("googlecloud", "GCP"), ("vault", "Vault"), ("redhatopenshift", "OpenShift"), ("harbor", "Harbor"), ("grafana", "Grafana")],
        [("amazonaws", "AWS"), ("prometheus", "Prometheus"), ("helm", "Helm"), ("istio", "Istio"), ("ansible", "Ansible"), ("postgresql", "PostgreSQL"), ("jenkins", "Jenkins"), ("microsoftazure", "Azure"), ("opensearch", "OpenSearch"), ("linux", "Linux")]]
    names = ", ".join(x for r in rows for _, x in r)
    a = Art(W, H, t, f"Two freight trains carrying the tools I use: {names}.")
    a.defs.append(f'<linearGradient id="fade" x1="0" x2="1"><stop stop-color="#000"/><stop offset=".05" stop-color="#fff"/><stop offset=".95" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="ends"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>')
    a.add('<g mask="url(#ends)">')
    CH, GAP = 46, 10
    paint = {"amazonaws": "#ff9900", "terraform": "#844fba"}
    for r, items in enumerate(rows):
        y = 4 + r * 80
        rail = y + CH + 16
        a.add(f'<path d="M0 {rail}H{W}" stroke="{t["line"]}" stroke-width="2"/>')
        x, train = 0, ""
        for lg, name in items:
            c = paint.get(lg, LOGOS[lg][0])
            ink = ink_on(c)
            w = round(18 + 24 + 10 + a.measure(name, 16, "bold") + 20)
            s = f'<rect x="{x}" y="{y}" width="{w}" height="{CH}" rx="2" fill="{c}"/><rect x="{x}" y="{y}" width="{w}" height="3" fill="{light(c, .35)}"/><rect x="{x}" y="{y + CH - 4}" width="{w}" height="4" fill="{dark(c, .3)}"/>'
            s += "".join(f'<path d="M{q} {y + 7}V{y + CH - 8}" stroke="{dark(c, .28)}" stroke-width="1.500"/>' for q in (x + 5, x + 9, x + w - 5, x + w - 9))
            s += a.logo(lg, x + 18, y + 11, 24, ink) + a.text(name, x + 52, y + 29, 16, ink, "bold")
            s += f'<path d="M{x - 2} {y + CH + 3}H{x + w + 2}" stroke="{t["muted"]}" stroke-width="4"/><path d="M{x + w} {y + CH + 3}h{GAP}" stroke="{t["line"]}" stroke-width="2"/>'
            for wx in (x + 16, x + 30, x + w - 30, x + w - 16):
                s += f'<circle cx="{wx}" cy="{rail - 6}" r="5" fill="{t["bg"]}" stroke="{t["muted"]}" stroke-width="2.500"/>'
            train += s
            x += w + GAP
        a.defs.append(f'<g id="train{r}">{train}</g>')
        a.add(f'<g class="t{r}"><use href="#train{r}"/><use href="#train{r}" x="{x}"/></g>')
        frm, to = (f"translateX(-{x}px)", "none") if r else ("none", f"translateX(-{x}px)")
        a.style(f".t{r}{{animation:t{r} {x / 34:.0f}s linear infinite}}@keyframes t{r}{{from{{transform:{frm}}}to{{transform:{to}}}}}")
    a.add("</g>")
    return a


# ------------------------------------------------------------------ projects

def _browser(a, I, t):
    s = I.box(.2, 1.5, 0, 4.2, .35, 2.9, t["ink"], left=t["ink"], right=dark(t["steel"], .5), top=dark(t["steel"], .3))
    y = 1.85
    s += I.poly([(.2, y, 2.5), (4.4, y, 2.5), (4.4, y, 2.9), (.2, y, 2.9)], t["orange"])
    for i, w in enumerate((1.1, .8, 1.2)):
        z = 2.05 - i * .5
        s += I.poly([(.5, y, z), (.72, y, z), (.72, y, z + .2), (.5, y, z + .2)], t["green"], f'class="tick" style="animation-delay:{i * .9}s"')
        s += I.poly([(.85, y, z + .03), (.85 + w, y, z + .03), (.85 + w, y, z + .17), (.85, y, z + .17)], t["steel"])
    s += I.poly([(2.4, y, .35), (4.15, y, .35), (4.15, y, 2.25), (2.4, y, 2.25)], "#2b3440")
    s += I.on_left(2.75, y, 1.85, 1.05, f'<path fill="#6ea2ff" d="{LOGOS["kubernetes"][1]}"/>')
    a.style(".tick{animation:tick 5s steps(1) infinite}@keyframes tick{0%{opacity:.15}20%,96%{opacity:1}100%{opacity:.15}}")
    return s


def _pools(a, I, t):
    s = ""
    for i, (c, lg) in enumerate(((t["blue"], "postgresql"), (t["green"], "istio"))):
        x = i * 2.35
        s += I.box(x, .4, 0, 2.05, 2.6, .3, t["land2"])
        for k, (px, py) in enumerate(((.15, .55), (1.1, .55), (.15, 1.75), (1.1, 1.75))):
            b = I.box(x + px, .2 + py, .3, .8, .8, .8, c)
            s += f'<g class="hpa" style="animation-delay:{k * .15:.2f}s">{b}</g>' if i and k > 1 else b
    a.style(".hpa{animation:hpa 5s infinite}@keyframes hpa{0%,20%{opacity:0;transform:translateY(-26px)}32%,84%{opacity:1;transform:none}96%,100%{opacity:0;transform:translateY(-26px)}}")
    return s


def _tiles(a, I, t):
    s = I.box(0, 0, 0, 4, 4, .25, t["land2"])
    for x, y, v, c in ((.2, .2, "2", t["cream"]), (2.1, .2, "0", t["yellow"]), (.2, 2.1, "4", t["orange"]), (2.1, 2.1, "8", t["red"])):
        cube = I.box(x, y, .25, 1.7, 1.7, .7, c)
        cube += I.on_top(x, y, .95, 1.7, a.text(v, 12, 18, 17, ink_on(c) if c != t["cream"] else "#1b222b", "display", "middle"))
        s += f'<g class="pop" style="animation-delay:{(x + y) * .12:.2f}s">{cube}</g>'
    a.style(".pop{animation:pop 4s ease-in-out infinite}@keyframes pop{0%,24%,100%{transform:none}12%{transform:translateY(-9px)}}")
    return s


def _swarm(a, I, t):
    s = I.box(0, .3, 0, 4.4, 3.2, .3, t["land2"])
    for i, (lg, c) in enumerate((("postgresql", t["blue"]), ("redis", t["red"]))):
        s += I.container(.25, .5 + i * 1.0, .3, c, None, w=2.2, d=.85, h=.8)
        s += I.container(.25, .5 + i * 1.0, 1.1, (t["yellow"], t["blue"])[i], "docker" if i else None, w=2.2, d=.85, h=.8)
    s += I.box(3.05, .8, .3, .95, 1.7, 1.9, t["green"]) + I.on_left(3.2, 2.5, 1.75, .66, f'<path fill="#fff" d="{LOGOS["githubactions"][1]}"/>')
    s += I.poly([(3.2, 2.5, .5), (3.85, 2.5, .5), (3.85, 2.5, .66), (3.2, 2.5, .66)], "#ffffff", 'class="led2"')
    a.style(".led2{animation:led2 1.6s steps(1) infinite}@keyframes led2{50%{opacity:.25}}")
    return s


PROJECTS = [
    ("ckad-simulator", "CKAD Simulator", ["The Kubernetes exam on a real", "cluster, in your browser."], _browser, 62),
    ("wingie-devops-case-study", "GKE Case Study", ["Terraform node pools, Istio", "mTLS, HPA and KEDA scaling."], _pools, 44),
    ("2048-on-kind", "2048 on kind", ["A game, an ingress and a", "cluster that fits on a laptop."], _tiles, 40),
    ("devops-engineer-project", "Swarm API", ["Node, Postgres and Redis on", "Docker Swarm, shipped to EC2."], _swarm, 56),
]


def project(t, p, i):
    _, name, desc, draw, top = p
    W, H, GUT = 440, 148, 6
    a = Art(W, H + 12, t, f"{name}: {' '.join(desc)}")
    x = 0 if i % 2 == 0 else GUT       # gutters are baked in so pairs line up with full-width art
    w = W - GUT
    a.add(f'<rect x="{x + .5}" y=".5" width="{w - 1}" height="{H - 1}" rx="{RADIUS}" fill="{t["panel"]}" stroke="{t["line"]}"/>')
    I = Iso(a, x + w - 112, top, 21)
    a.add(draw(a, I, t))
    a.add(a.text(name, x + 20, 40, 20, t["fg"], "bold", track=-.2))
    for k, l in enumerate(desc):
        a.add(a.text(l, x + 20, 68 + k * 21, 14.5, t["muted"]))
    return a


# ------------------------------------------------------------------ buttons

LINKS = [("site", "yusuf.celix.dev", None), ("linkedin", "LinkedIn", "linkedin"), ("gitlab", "GitLab", "gitlab"),
         ("email", "Email", "gmail"), ("ckad", "ckad.celix.dev", "kubernetes")]


def button(t, label, lg):
    probe = Art.measure(label, 15, "bold")
    W, H = round(16 + 18 + 9 + probe + 16), 40
    a = Art(W, H, t, label)
    a.add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="{RADIUS}" fill="{t["panel"]}" stroke="{t["line"]}"/>')
    fill = {"linkedin": "#4a9be8"}.get(lg) if t["name"] == "dark" else None
    if lg:
        mark = a.logo(lg, 16, 11, 18, fill or a.brand(lg, t["panel"]))
    else:  # the site's own mark: one container
        I = Iso(a, 25, 11.4, 8.4)
        mark = I.box(0, 0, -1, 1, 1, 1, t["orange"])
    a.add(mark, a.text(label, 43, 25.5, 15, t["fg"], "bold"))
    return a


# ------------------------------------------------------------------ skyline

def skyline(t, total, days):
    W, H = 880, 196
    a = Art(W, H, t, f"{total} GitHub contributions in the last year, drawn as a skyline.")
    a.add(a.text(f"{total:,} contributions", 0, 24, 21, t["fg"], "bold", track=-.2))
    a.add(a.text("The day job lives in a private GitLab.", a.measure(f"{total:,} contributions", 21, "bold", -.2) + 10, 24, 21, t["muted"], "bold", track=-.2))
    first = dt.date.fromisoformat(days[0][0])
    off = (first.weekday() + 1) % 7
    weeks = (len(days) + off + 6) // 7
    sx, sy = 5.6, 6.6                       # one day back in depth
    pitch = (W - 7 * sx) / weeks
    cw, base = pitch - 3, H - 8
    peak = max(v for _, v in days) or 1
    ramp = [t["yellow"], mix(t["yellow"], t["orange"], .55), t["orange"], t["red"]]
    tile = mix(t["panel"], t["line"], .55)
    cells = {}
    for i, (_, v) in enumerate(days):
        cells[((i + off) // 7, (i + off) % 7)] = v
    dx, dy = sx * .74, sy * .74
    for d in range(7):                      # back row first
        for w in range(weeks):
            v = cells.get((w, d))
            if v is None:
                continue
            x, y = w * pitch + (6 - d) * sx, base - (6 - d) * sy
            if not v:
                a.add(f'<path d="M{n(x)} {n(y)}l{n(dx)} {n(-dy)}h{n(cw)}l{n(-dx)} {n(dy)}z" fill="{tile}"/>')
                continue
            k = math.sqrt(v / peak)
            h, c = 8 + k * 78, ramp[min(3, int(k * 4))]
            s = f'<path d="M{n(x)} {n(y)}v{n(-h)}h{n(cw)}v{n(h)}z" fill="{c}"/>'
            s += f'<path d="M{n(x + cw)} {n(y)}l{n(dx)} {n(-dy)}v{n(-h)}l{n(-dx)} {n(dy)}z" fill="{dark(c, .32)}"/>'
            s += f'<path d="M{n(x)} {n(y - h)}l{n(dx)} {n(-dy)}h{n(cw)}l{n(-dx)} {n(dy)}z" fill="{light(c, .35)}"/>'
            a.add(f'<g class="up" style="animation-delay:{w * .018 + d * .02:.2f}s">{s}</g>')
    a.style(f".up{{animation:up .7s {EASE} both}}@keyframes up{{from{{opacity:0;transform:translateY(-46px)}}}}")
    return a
