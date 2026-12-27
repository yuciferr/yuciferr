#!/usr/bin/env python3
"""Render every image the profile README uses, in dark and light.

No third-party services: the README only points at files in this repo.
Live numbers come from the GitHub GraphQL API (GITHUB_TOKEN); everything
else is static content defined below. Standard library only.

    GITHUB_TOKEN=$(gh auth token) python3 scripts/build.py
    python3 scripts/build.py --static     # no animation, for previews
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import sys
import urllib.request
from pathlib import Path

USER = "yuciferr"
OUT = Path(__file__).resolve().parent.parent / "assets"
STATIC = "--static" in sys.argv
TODAY = dt.datetime.now(dt.timezone.utc)

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
MONO_W = 0.6  # average advance of a monospace glyph, in em

THEMES = {
    "dark": dict(
        bg="#0b0f17", panel="#0f1520", raise_="#151c2a", border="#1e2838",
        text="#e6edf3", muted="#7d8590", faint="#30363d",
        a1="#22d3ee", a2="#a78bfa", a3="#f472b6",
        green="#3fb950", amber="#d29922", blue="#58a6ff", red="#f85149",
        glow=0.30, dots=0.55,
    ),
    "light": dict(
        bg="#ffffff", panel="#f6f8fa", raise_="#eef1f5", border="#d0d7de",
        text="#1f2328", muted="#59636e", faint="#d8dee4",
        a1="#0891b2", a2="#7c3aed", a3="#db2777",
        green="#1a7f37", amber="#9a6700", blue="#0969da", red="#cf222e",
        glow=0.14, dots=0.9,
    ),
}


# --------------------------------------------------------------------------- content

def months_since(y: int, m: int) -> int:
    return (TODAY.year - y) * 12 + TODAY.month - m + 1  # inclusive, like LinkedIn


def age(y: int, m: int) -> str:
    n = months_since(y, m)
    if n < 12:
        return f"{max(n, 1)}mo"
    return f"{n // 12}y{n % 12}mo" if n % 12 else f"{n // 12}y"


WORKLOADS = [
    # name, ready, status, age, node
    ("internal-dev-platform", "1/1", "Running", age(2026, 8), "teamsec"),
    ("private-llm-inference", "1/1", "Running", age(2026, 8), "teamsec"),
    ("air-gapped-delivery", "1/1", "Running", age(2026, 8), "teamsec"),
    ("multi-cloud-k8s", "1/1", "Completed", age(2025, 3), "wingie"),
    ("ckad-certification", "0/1", "ContainerCreating", "-", "self"),
]

LOGS = [
    "keep it simple. automate by default.",
    "build systems that behave the same wherever they run.",
]

PIPELINE = [
    ("init", [("METU", "biology · 2018", "ok")]),
    ("build", [("Akdeniz Uni", "cs · 2021–25", "ok"),
               ("Rota Otonom", "cv · dl · 2021", "ok"),
               ("GDSC Akdeniz", "organizer · 2022", "ok")]),
    ("test", [("Mavi Arge", "mobile · 2023", "ok"),
              ("Noxart", "devops · 2024", "ok")]),
    ("deploy", [("Wingie Enuygun", "devops · 2025–26", "ok")]),
    ("operate", [("TeamSec", "platform · now", "run"),
                 ("CKAD", "cert · queued", "manual")]),
]

LAYERS = [
    ("ai", "in-house llmops", ["private inference", "gpu capacity", "local llms", "mcp", "agentic workflows"]),
    ("delivery", "paved paths", ["gitlab ci", "jenkins", "github actions", "argo cd", "helm", "harbor"]),
    ("security", "boundaries", ["vault", "keycloak", "sonarqube", "iam · rbac", "supply chain"]),
    ("observe", "signals", ["prometheus", "grafana", "opensearch", "opentelemetry", "k6"]),
    ("runtime", "workloads", ["kubernetes", "openshift", "docker", "istio", "kafka", "postgresql"]),
    ("infra", "foundation", ["gcp", "azure", "aws", "hetzner", "terraform", "ansible", "air-gapped"]),
]

PROJECTS = [
    ("ckad-simulator", "TypeScript", "#3178c6",
     ["Practice the CKAD exam on a real Kubernetes", "cluster, in the browser. Graded from live state."],
     ["kind", "kubernetes", "open source"]),
    ("wingie-devops-case-study", "HCL · Helm", "#844fba",
     ["GKE with Terraform node pools, Istio mTLS,", "HPA + KEDA and Prometheus alerting."],
     ["gke", "istio", "keda"]),
    ("2048-on-kind", "JavaScript", "#f1e05a",
     ["2048, containerized and served through", "NGINX Ingress on a local kind cluster."],
     ["kind", "ingress", "docker"]),
    ("devops-engineer-project", "TypeScript", "#3178c6",
     ["Node, PostgreSQL and Redis on Docker Swarm;", "GitHub Actions to EC2 behind Nginx TLS."],
     ["swarm", "actions", "aws"]),
]

LINKS = [
    ("linkedin", "in/yucifer"),
    ("email", "ysfsmdc@gmail.com"),
    ("medium", "@ysfsmdc"),
    ("site", "ckad.celix.dev"),
]


# --------------------------------------------------------------------------- data

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, first: 100, isFork: false) {
      totalCount
      nodes { name stargazerCount }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch() -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        if os.environ.get("CI"):
            sys.exit("GITHUB_TOKEN is required in CI")
        print("no GITHUB_TOKEN: rendering with sample data", file=sys.stderr)
        return sample()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme-build"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        sys.exit(f"GraphQL errors: {body['errors']}")
    u = body["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    return dict(
        created=u["createdAt"][:4],
        followers=u["followers"]["totalCount"],
        repos=u["repositories"]["totalCount"],
        stars=sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
        repo_stars={n["name"]: n["stargazerCount"] for n in u["repositories"]["nodes"]},
        total=cal["totalContributions"],
        days=days,
    )


def sample() -> dict:
    start = TODAY.date() - dt.timedelta(days=364)
    days = []
    for i in range(365):
        d = start + dt.timedelta(days=i)
        v = int(max(0, 3 * math.sin(i / 9) + 2 * math.sin(i / 23) + (i % 7 < 5) * 1.5))
        days.append((d.isoformat(), v))
    return dict(created="2021", followers=41, repos=22, stars=67,
                repo_stars={}, total=sum(v for _, v in days), days=days)


# --------------------------------------------------------------------------- svg helpers

def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def mono_w(s: str, size: float) -> float:
    return len(s) * size * MONO_W


def doc(w: int, h: int, t: dict, body: str, css: str = "", title: str = "") -> str:
    anim = "" if STATIC else css
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs>
  <linearGradient id="acc" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t['a1']}"/><stop offset=".5" stop-color="{t['a2']}"/><stop offset="1" stop-color="{t['a3']}"/>
  </linearGradient>
  <linearGradient id="accv" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{t['a2']}"/><stop offset="1" stop-color="{t['a1']}"/>
  </linearGradient>
</defs>
<style>
  .sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
  {anim}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="{t['bg']}" stroke="{t['border']}"/>
{body}
</svg>
"""


def write(name: str, svg: str) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(svg, encoding="utf-8")


# --------------------------------------------------------------------------- hero

def hero(t: dict) -> str:
    W, H = 880, 300
    cx, cy = 690, 150
    labels = ["ci", "vault", "gpu", "harbor", "argo", "otel"]
    ring = [(cx + 92 * math.cos(math.radians(30 + 60 * k)), cy + 92 * math.sin(math.radians(30 + 60 * k)))
            for k in range(6)]
    outer = [(cx + 140 * math.cos(math.radians(a)), cy + 132 * math.sin(math.radians(a)))
             for a in (0, 95, 185, 270)]
    edges = [((cx, cy), p) for p in ring]
    edges += [(ring[k], ring[(k + 1) % 6]) for k in range(6)]
    edges += [(outer[0], ring[0]), (outer[0], ring[5]), (outer[1], ring[1]),
              (outer[2], ring[2]), (outer[2], ring[3]), (outer[3], ring[4])]

    lines = "".join(
        f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{t["faint"]}" stroke-width="1"/>'
        for a, b in edges)

    packets = ""
    if not STATIC:
        routes = [(0, 3.2, 0), (1, 2.6, .8), (2, 3.6, 1.6), (3, 2.9, .4), (4, 3.3, 2.1), (5, 2.7, 1.2),
                  (6, 4.0, .2), (9, 4.4, 1.9), (13, 3.0, 1.0), (16, 3.4, 2.6)]
        for i, dur, begin in routes:
            (x1, y1), (x2, y2) = edges[i]
            if i < 6 and i % 2:
                x1, y1, x2, y2 = x2, y2, x1, y1
            col = (t["a1"], t["a2"], t["a3"])[i % 3]
            packets += (
                f'<circle r="2.6" fill="{col}" opacity="0">'
                f'<animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}"/>'
                f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.15;.85;1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
                f'</circle>')

    nodes = ""
    for k, (x, y) in enumerate(ring):
        nodes += (f'<g class="node" style="animation-delay:{k * .45:.2f}s">'
                  f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{t["panel"]}" stroke="url(#acc)" stroke-width="1.6"/>'
                  f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{(t["a1"], t["a2"], t["a3"])[k % 3]}"/></g>'
                  f'<text x="{x:.1f}" y="{y + 21:.1f}" text-anchor="middle" class="mono" font-size="9.5" fill="{t["muted"]}">{labels[k]}</text>')
    for x, y in outer:
        nodes += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{t["faint"]}"/>'

    css = f"""
  .halo{{transform-box:fill-box;transform-origin:center;animation:halo 3.6s ease-out infinite}}
  .halo.b{{animation-delay:1.8s}}
  @keyframes halo{{0%{{transform:scale(.6);opacity:.7}}100%{{transform:scale(4.2);opacity:0}}}}
  .node{{transform-box:fill-box;transform-origin:center;animation:pulse 2.7s ease-in-out infinite}}
  @keyframes pulse{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.18)}}}}
  .orbit{{transform-origin:{cx}px {cy}px;animation:spin 40s linear infinite}}
  .orbit.r{{animation-duration:64s;animation-direction:reverse}}
  @keyframes spin{{to{{transform:rotate(360deg)}}}}
  .live{{animation:blink 2s ease-in-out infinite}}
  @keyframes blink{{50%{{opacity:.25}}}}
  .rise{{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}}
  @keyframes rise{{from{{opacity:0;transform:translateY(8px)}}}}
"""
    body = f"""
<defs>
  <radialGradient id="glow" cx="{cx / W:.3f}" cy="{cy / H:.3f}" r=".55">
    <stop offset="0" stop-color="{t['a2']}" stop-opacity="{t['glow']}"/>
    <stop offset=".55" stop-color="{t['a1']}" stop-opacity="{t['glow'] / 3:.3f}"/>
    <stop offset="1" stop-color="{t['bg']}" stop-opacity="0"/>
  </radialGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="1" cy="1" r="1" fill="{t['faint']}" opacity="{t['dots']}"/>
  </pattern>
  <clipPath id="frame"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#dots)"/>
  <rect width="{W}" height="{H}" fill="url(#glow)"/>
  <g class="orbit"><circle cx="{cx}" cy="{cy}" r="118" fill="none" stroke="{t['faint']}" stroke-dasharray="2 7"/></g>
  <g class="orbit r"><circle cx="{cx}" cy="{cy}" r="162" fill="none" stroke="{t['faint']}" stroke-dasharray="1 11"/></g>
  {lines}
  {packets}
  <circle class="halo" cx="{cx}" cy="{cy}" r="14" fill="none" stroke="{t['a2']}" stroke-width="1.2"/>
  <circle class="halo b" cx="{cx}" cy="{cy}" r="14" fill="none" stroke="{t['a1']}" stroke-width="1.2"/>
  {nodes}
  <circle cx="{cx}" cy="{cy}" r="15" fill="{t['panel']}" stroke="url(#acc)" stroke-width="2"/>
  <circle cx="{cx}" cy="{cy}" r="5.5" fill="url(#acc)"/>
</g>
<g class="rise">
  <circle class="live" cx="52" cy="62" r="4" fill="{t['green']}"/>
  <text x="64" y="66" class="mono" font-size="12" fill="{t['muted']}">online · istanbul · utc+3</text>
</g>
<text x="46" y="128" class="sans rise" font-size="46" font-weight="700" letter-spacing="-1.2" fill="url(#acc)" style="animation-delay:.08s">Yusuf Samed Çelik</text>
<text x="48" y="164" class="sans rise" font-size="18" font-weight="500" fill="{t['text']}" style="animation-delay:.16s">DevOps &amp; Platform Engineer</text>
<g class="sans rise" font-size="15" fill="{t['muted']}" style="animation-delay:.24s">
  <text x="48" y="204">I build the paved roads that developers,</text>
  <text x="48" y="226">and AI agents, ship on.</text>
</g>
<text x="48" y="268" class="mono rise" font-size="11.5" fill="{t['muted']}" style="animation-delay:.32s">self-hosted  ·  air-gapped  ·  multi-cloud  ·  llmops</text>
"""
    return doc(W, H, t, body, css, "Yusuf Samed Çelik, DevOps and Platform Engineer")


# --------------------------------------------------------------------------- terminal

def terminal(t: dict) -> str:
    W, FS, LH = 880, 13.5, 22
    cw = FS * MONO_W
    x0, y0 = 28, 78
    status_col = {"Running": t["green"], "Completed": t["blue"], "ContainerCreating": t["amber"]}
    cols = [24, 7, 20, 8, 8]

    def row(cells, colors):
        out, x = "", x0
        for c, width, col in zip(cells, cols, colors):
            out += f'<tspan x="{x:.1f}" fill="{col}">{esc(c)}</tspan>'
            x += width * cw
        return out

    rows = []  # (kind, svg-inner, delay)
    cmd1 = "kubectl get workloads -n yusuf -o wide"
    cmd2 = "kubectl logs yusuf --tail=2"
    prompt = "yusuf@platform:~$ "
    T1, TYPE = 0.5, 0.045
    t_out1 = T1 + len(cmd1) * TYPE + 0.35
    lines = [("cmd", cmd1, T1)]
    hdr = row(["NAME", "READY", "STATUS", "AGE", "NODE"], [t["muted"]] * 5)
    lines.append(("raw", hdr, t_out1))
    for i, (n, r, s, a, node) in enumerate(WORKLOADS):
        lines.append(("raw", row([n, r, s, a, node],
                                 [t["text"], t["muted"], status_col[s], t["muted"], t["muted"]]),
                      t_out1 + .12 * (i + 1)))
    T2 = t_out1 + .12 * (len(WORKLOADS) + 1) + 0.6
    lines.append(("gap", "", 0))
    lines.append(("cmd", cmd2, T2))
    t_out2 = T2 + len(cmd2) * TYPE + 0.35
    for i, l in enumerate(LOGS):
        lines.append(("raw", f'<tspan fill="{t["muted"]}">[info] </tspan><tspan fill="{t["text"]}">{esc(l)}</tspan>',
                      t_out2 + .25 * i))
    t_end = t_out2 + .25 * len(LOGS) + .2
    lines.append(("end", "", t_end))

    H = y0 + LH * len(lines) - 4
    body, css_lines = "", []
    for i, (kind, content, delay) in enumerate(lines):
        y = y0 + i * LH
        if kind == "gap":
            continue
        if kind in ("cmd", "end"):
            pw = mono_w(prompt, FS)
            body += (f'<g class="ln" style="animation-delay:{delay - .3 if kind == "cmd" else delay:.2f}s">'
                     f'<text x="{x0}" y="{y}" class="mono" font-size="{FS}"><tspan fill="{t["green"]}">yusuf@platform</tspan>'
                     f'<tspan fill="{t["muted"]}">:</tspan><tspan fill="{t["blue"]}">~</tspan><tspan fill="{t["muted"]}">$ </tspan></text></g>')
            if kind == "cmd":
                n = len(content)
                cx = x0 + pw + 2
                body += f'<text x="{cx:.1f}" y="{y}" class="mono" font-size="{FS}" fill="{t["text"]}">{esc(content)}</text>'
                if not STATIC:
                    dur = n * TYPE
                    body += (f'<rect class="cover" x="{cx - 1:.1f}" y="{y - FS - 2}" width="{mono_w(content, FS) + 14:.1f}" height="{LH}" '
                             f'fill="{t["panel"]}" style="animation:type{i} {dur:.2f}s steps({n}) {delay:.2f}s both"/>')
                    body += (f'<rect x="{cx:.1f}" y="{y - FS + 1}" width="{cw:.1f}" height="{FS + 3}" fill="{t["a1"]}" opacity="0" '
                             f'style="animation:type{i} {dur:.2f}s steps({n}) {delay:.2f}s both, cur{i} {dur + .35:.2f}s {delay - .3:.2f}s forwards"/>')
                    css_lines.append(f"@keyframes type{i}{{from{{transform:translateX(0)}}to{{transform:translateX({n * cw:.1f}px)}}}}")
                    css_lines.append(f"@keyframes cur{i}{{0%,99%{{opacity:.85}}100%{{opacity:0}}}}")
            else:
                body += (f'<rect class="caret" x="{x0 + pw:.1f}" y="{y - FS + 1}" width="{cw:.1f}" height="{FS + 3}" fill="{t["a1"]}" '
                         f'style="animation-delay:{delay:.2f}s, {delay:.2f}s"/>')
        else:
            body += f'<g class="ln" style="animation-delay:{delay:.2f}s"><text x="{x0}" y="{y}" class="mono" font-size="{FS}" xml:space="preserve">{content}</text></g>'

    css = """
  .ln{animation:show .01s both}
  @keyframes show{from{opacity:0}to{opacity:1}}
  .caret{animation:show .01s both, caret 1.1s steps(1) infinite}
  @keyframes caret{50%{opacity:0}}
  """ + "\n  ".join(css_lines)

    chrome = f"""
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="{t['panel']}"/>
<path d="M1 44 H{W - 1}" stroke="{t['border']}"/>
<circle cx="26" cy="23" r="6" fill="{t['red']}" opacity=".85"/>
<circle cx="46" cy="23" r="6" fill="{t['amber']}" opacity=".85"/>
<circle cx="66" cy="23" r="6" fill="{t['green']}" opacity=".85"/>
<text x="{W / 2}" y="27" text-anchor="middle" class="mono" font-size="12" fill="{t['muted']}">yusuf@platform: ~ — zsh</text>
"""
    return doc(W, H, t, chrome + body, css, "Terminal: kubectl get workloads -n yusuf")


# --------------------------------------------------------------------------- pipeline

def icon(kind: str, x: float, y: float, t: dict) -> str:
    if kind == "ok":
        return (f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{t["green"]}" stroke-width="1.8"/>'
                f'<path d="M{x - 4} {y} l2.8 2.8 l5.2 -5.4" fill="none" stroke="{t["green"]}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == "run":
        return (f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{t["blue"]}" stroke-opacity=".25" stroke-width="1.8"/>'
                f'<g class="spin" style="transform-origin:{x}px {y}px"><path d="M{x} {y - 9} A9 9 0 0 1 {x + 9} {y}" fill="none" stroke="{t["blue"]}" stroke-width="1.9" stroke-linecap="round"/></g>'
                f'<circle cx="{x}" cy="{y}" r="3" fill="{t["blue"]}"/>')
    return (f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{t["muted"]}" stroke-width="1.6"/>'
            f'<path d="M{x - 2.5} {y - 4} v8 l6 -4 z" fill="{t["muted"]}"/>')


def pipeline(t: dict) -> str:
    W, H = 880, 276
    PW, PH, GAP_Y = 148, 44, 14
    X0, COL, Y0 = 24, 171, 92
    body = ""
    centers = []  # per stage: list of (x_left, x_right, y)
    for s, (stage, jobs) in enumerate(PIPELINE):
        x = X0 + s * COL
        body += f'<text x="{x + 4}" y="{Y0 - 18}" class="mono" font-size="11" letter-spacing="1.2" fill="{t["muted"]}">{stage.upper()}</text>'
        cs = []
        for j, (name, sub, st) in enumerate(jobs):
            y = Y0 + j * (PH + GAP_Y)
            stroke = t["blue"] if st == "run" else t["border"]
            body += (f'<g class="job" style="animation-delay:{.15 * s + .06 * j:.2f}s">'
                     f'<rect x="{x}" y="{y}" width="{PW}" height="{PH}" rx="22" fill="{t["panel"]}" stroke="{stroke}"/>'
                     + icon(st, x + 22, y + PH / 2, t) +
                     f'<text x="{x + 40}" y="{y + 19}" class="sans" font-size="12.5" font-weight="600" fill="{t["text"]}">{esc(name)}</text>'
                     f'<text x="{x + 40}" y="{y + 34}" class="mono" font-size="10" fill="{t["muted"]}">{esc(sub)}</text></g>')
            cs.append((x, x + PW, y + PH / 2))
        centers.append(cs)

    links = ""
    for s in range(len(centers) - 1):
        _, xr, ya = centers[s][0]
        xm = xr + (COL - PW) / 2
        for xl, _, yb in centers[s + 1]:
            links += f'<path d="M{xr} {ya} H{xm - 8} Q{xm} {ya} {xm} {ya + (8 if yb > ya else 0)} V{yb - (8 if yb > ya else 0)} Q{xm} {yb} {xm + 8} {yb} H{xl}" fill="none" stroke="{t["faint"]}" stroke-width="1.6"/>'
        for _, xr2, yb in centers[s][1:]:
            links += f'<path d="M{xr2} {yb} H{xm - 8} Q{xm} {yb} {xm} {yb - 8} V{ya}" fill="none" stroke="{t["faint"]}" stroke-width="1.6"/>'
    flow = ""
    for s in range(len(centers) - 1):
        _, xr, ya = centers[s][0]
        xl = centers[s + 1][0][0]
        flow += f'<path class="flow" d="M{xr} {ya} H{xl}" stroke="url(#acc)" stroke-width="2" style="animation-delay:{-.4 * s:.1f}s"/>'

    passed = sum(1 for _, js in PIPELINE for *_, st in js if st == "ok")
    head = f"""
<g class="mono" font-size="12">
  <rect x="24" y="22" width="88" height="22" rx="11" fill="none" stroke="{t['blue']}"/>
  <circle cx="38" cy="33" r="3.5" fill="{t['blue']}" class="beat"/>
  <text x="48" y="37" fill="{t['blue']}">running</text>
  <text x="124" y="37" fill="{t['text']}">career</text>
  <text x="180" y="37" fill="{t['muted']}">#2018 · main · {passed} passed · 1 running · 1 manual</text>
</g>
<text x="{W - 24}" y="37" text-anchor="end" class="mono" font-size="11" fill="{t['muted']}">.gitlab-ci.yml</text>
<path d="M24 56 H{W - 24}" stroke="{t['border']}"/>
"""
    css = """
  .job{animation:pop .5s cubic-bezier(.2,.7,.2,1) both}
  @keyframes pop{from{opacity:0;transform:translateY(6px)}}
  .spin{animation:spin 1.1s linear infinite}
  @keyframes spin{to{transform:rotate(360deg)}}
  .flow{fill:none;stroke-dasharray:6 18;animation:flow 1.2s linear infinite}
  @keyframes flow{to{stroke-dashoffset:-24}}
  .beat{animation:beat 1.4s ease-in-out infinite}
  @keyframes beat{50%{opacity:.2}}
"""
    if STATIC:
        flow = ""
    return doc(W, H, t, head + links + flow + body, css, "Career, drawn as a CI pipeline")


# --------------------------------------------------------------------------- stack

def stack(t: dict) -> str:
    W, RH, GAP, Y0, LX, PX = 880, 44, 10, 28, 24, 196
    FS = 12
    H = Y0 + len(LAYERS) * (RH + GAP) - GAP + 26
    body = ""
    n = len(LAYERS)
    for i, (name, cap, tools) in enumerate(LAYERS):
        y = Y0 + i * (RH + GAP)
        col = (t["a2"], t["a3"], t["a1"])[min(2, i * 3 // n)]
        body += (f'<g class="layer" style="animation-delay:{.08 * i:.2f}s">'
                 f'<rect x="{LX}" y="{y}" width="{W - 2 * LX}" height="{RH}" rx="10" fill="{t["panel"]}" stroke="{t["border"]}"/>'
                 f'<rect x="{LX}" y="{y + 10}" width="3" height="{RH - 20}" rx="1.5" fill="{col}"/>'
                 f'<text x="{LX + 18}" y="{y + 19}" class="mono" font-size="11" font-weight="700" letter-spacing="1.2" fill="{t["text"]}">{name.upper()}</text>'
                 f'<text x="{LX + 18}" y="{y + 34}" class="sans" font-size="11" fill="{t["muted"]}">{esc(cap)}</text>')
        x = PX
        for tool in tools:
            w = mono_w(tool, FS) + 22
            body += (f'<rect x="{x:.1f}" y="{y + 10}" width="{w:.1f}" height="24" rx="12" fill="{t["raise_"]}" stroke="{t["border"]}"/>'
                     f'<text x="{x + w / 2:.1f}" y="{y + 26}" text-anchor="middle" class="mono" font-size="{FS}" fill="{t["text"]}">{esc(tool)}</text>')
            x += w + 8
        if x - 8 > W - LX - 10:
            sys.exit(f"stack layer {name!r} overflows ({x:.0f}px)")
        body += "</g>"
    # the request path: a packet descending through every layer
    top, bot = Y0 + RH / 2, Y0 + (n - 1) * (RH + GAP) + RH / 2
    spine = f'<path d="M{PX - 18} {top} V{bot}" stroke="{t["faint"]}" stroke-width="1.5"/>'
    for i in range(n):
        y = Y0 + i * (RH + GAP) + RH / 2
        spine += f'<circle cx="{PX - 18}" cy="{y}" r="3" fill="{t["bg"]}" stroke="{t["muted"]}" stroke-width="1.2"/>'
    if not STATIC:
        spine += (f'<circle r="3.5" fill="url(#accv)"><animateMotion dur="3.4s" repeatCount="indefinite" '
                  f'path="M{PX - 18},{top} V{bot}" keyPoints="0;1" keyTimes="0;1" calcMode="spline" keySplines=".45 0 .55 1"/></circle>'
                  f'<circle r="9" fill="{t["a2"]}" opacity=".18"><animateMotion dur="3.4s" repeatCount="indefinite" '
                  f'path="M{PX - 18},{top} V{bot}" keyPoints="0;1" keyTimes="0;1" calcMode="spline" keySplines=".45 0 .55 1"/></circle>')
    foot = (f'<text x="{W - LX}" y="{H - 10}" text-anchor="end" class="mono" font-size="10.5" fill="{t["muted"]}">'
            f'one foundation · same standards from the gpu to the pipeline</text>')
    css = """
  .layer{animation:slide .6s cubic-bezier(.2,.7,.2,1) both}
  @keyframes slide{from{opacity:0;transform:translateX(-10px)}}
"""
    return doc(W, H, t, body + spine + foot, css, "Platform layers and the tools in each")


# --------------------------------------------------------------------------- telemetry

def telemetry(t: dict, d: dict) -> str:
    W, H = 880, 250
    active = sum(1 for _, v in d["days"] if v)
    tiles = [
        (f"{d['total']:,}", "contributions · 1y"),
        (str(active), "active days · 1y"),
        (str(d["repos"]), "public repos"),
        (str(d["stars"]), "stars earned"),
        (d["created"], "shipping since"),
    ]
    synced = f"synced {TODAY:%Y-%m-%d %H:%M} utc"
    body = f"""
<text x="24" y="36" class="mono" font-size="12" fill="{t['text']}">telemetry</text>
<text x="100" y="36" class="mono" font-size="12" fill="{t['muted']}">· github.com/{USER}</text>
<circle class="beat" cx="{W - 24 - mono_w(synced, 11) - 14:.1f}" cy="32" r="3.5" fill="{t['green']}"/>
<text x="{W - 24}" y="36" text-anchor="end" class="mono" font-size="11" fill="{t['muted']}">{synced}</text>
<path d="M24 52 H{W - 24}" stroke="{t['border']}"/>
"""
    tw = (W - 48 - 4 * 12) / 5
    for i, (v, lab) in enumerate(tiles):
        x = 24 + i * (tw + 12)
        body += (f'<g class="tile" style="animation-delay:{.07 * i:.2f}s">'
                 f'<rect x="{x:.1f}" y="66" width="{tw:.1f}" height="62" rx="10" fill="{t["panel"]}" stroke="{t["border"]}"/>'
                 f'<text x="{x + 14:.1f}" y="98" class="sans" font-size="22" font-weight="700" fill="{t["text"]}">{v}</text>'
                 f'<text x="{x + 14:.1f}" y="116" class="mono" font-size="10" fill="{t["muted"]}">{lab}</text></g>')

    weeks: list[int] = []
    for i in range(0, len(d["days"]), 7):
        weeks.append(sum(v for _, v in d["days"][i:i + 7]))
    weeks = weeks[-53:]
    peak = max(weeks) or 1
    cx0, cy0, cw_, ch = 24, 150, W - 48, 66
    bw = cw_ / len(weeks)
    bars = ""
    for i, v in enumerate(weeks):
        h = max(4, math.sqrt(v / peak) * ch) if v else 2
        op = .9 if v else .35
        fill = "url(#bar)" if v else t["faint"]
        bars += (f'<rect class="bar" x="{cx0 + i * bw + 1.5:.1f}" y="{cy0 + ch - h:.1f}" width="{bw - 3:.1f}" height="{h:.1f}" rx="2" '
                 f'fill="{fill}" opacity="{op}" style="animation-delay:{.3 + i * .012:.3f}s"/>')
    first = dt.date.fromisoformat(d["days"][0][0])
    months = ""
    for i in range(len(weeks)):
        day = first + dt.timedelta(days=7 * i)
        if day.day <= 7 and i < len(weeks) - 2:
            months += f'<text x="{cx0 + i * bw + 1.5:.1f}" y="{cy0 + ch + 18}" class="mono" font-size="9.5" fill="{t["muted"]}">{day:%b}</text>'
    body += f"""
<defs>
  <linearGradient id="bar" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0" stop-color="{t['a1']}"/><stop offset="1" stop-color="{t['a2']}"/>
  </linearGradient>
</defs>
<path d="M{cx0} {cy0 + ch + .5} H{cx0 + cw_}" stroke="{t['border']}"/>
<text x="{cx0 + cw_}" y="{cy0 + 4}" text-anchor="end" class="mono" font-size="10" fill="{t['muted']}">weekly · most of the work ships to a self-hosted gitlab</text>
{bars}
{months}
"""
    css = """
  .tile{animation:pop .5s cubic-bezier(.2,.7,.2,1) both}
  @keyframes pop{from{opacity:0;transform:translateY(6px)}}
  .bar{transform-box:fill-box;transform-origin:bottom;animation:grow .7s cubic-bezier(.2,.7,.2,1) both}
  @keyframes grow{from{transform:scaleY(0)}}
  .beat{animation:beat 1.6s ease-in-out infinite}
  @keyframes beat{50%{opacity:.2}}
"""
    return doc(W, H, t, body, css, f"GitHub activity: {d['total']} contributions in the last year")


# --------------------------------------------------------------------------- project cards

def card(t: dict, p: tuple, stars: int | None) -> str:
    name, lang, lcol, desc, tags = p
    W, H = 432, 150
    body = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="{t["panel"]}"/>'
            f'<rect x="20" y="25" width="5" height="5" rx="1.2" fill="{t["a1"]}"/><rect x="27" y="25" width="5" height="5" rx="1.2" fill="{t["a2"]}"/>'
            f'<rect x="20" y="32" width="5" height="5" rx="1.2" fill="{t["a2"]}"/><rect x="27" y="32" width="5" height="5" rx="1.2" fill="{t["a3"]}"/>'
            f'<path d="M{W - 30} 36 l9 -9 m-6.5 0 h6.5 v6.5" fill="none" stroke="url(#acc)" stroke-width="1.6" stroke-linecap="round"/>'
            f'<text x="40" y="36" class="mono" font-size="14" font-weight="700" fill="{t["blue"]}">{esc(name)}</text>')
    for i, line in enumerate(desc):
        body += f'<text x="20" y="{66 + i * 19}" class="sans" font-size="13" fill="{t["muted"]}">{esc(line)}</text>'
    x = 20
    for tag in tags:
        w = mono_w(tag, 10.5) + 16
        body += (f'<rect x="{x:.1f}" y="108" width="{w:.1f}" height="22" rx="11" fill="none" stroke="{t["border"]}"/>'
                 f'<text x="{x + w / 2:.1f}" y="123" text-anchor="middle" class="mono" font-size="10.5" fill="{t["text"]}">{esc(tag)}</text>')
        x += w + 6
    meta = f'<circle cx="0" cy="-4" r="5" fill="{lcol}"/><text x="10" y="0" class="sans" font-size="12" fill="{t["muted"]}">{esc(lang)}</text>'
    star = ""
    if stars:
        star = f'<text x="{W - 40}" y="36" text-anchor="end" class="sans" font-size="12" fill="{t["muted"]}">★ {stars}</text>'
    body += f'<g transform="translate({W - 20 - 10 - len(lang) * 6.6:.0f} 124)">{meta}</g>' + star
    css = ""
    return doc(W, H, t, body, css, f"{name}: {' '.join(desc)}")


def link(t: dict, kind: str, label: str) -> str:
    FS = 12
    w = int(mono_w(kind + "  " + label, FS) + 58)
    H = 34
    body = (f'<text x="16" y="21.5" class="mono" font-size="{FS}" fill="{t["muted"]}">{kind}</text>'
            f'<text x="{16 + mono_w(kind + "  ", FS):.1f}" y="21.5" class="mono" font-size="{FS}" fill="{t["text"]}">{esc(label)}</text>'
            f'<path d="M{w - 24} 21 l7 -7 m-5 0 h5 v5" fill="none" stroke="url(#acc)" stroke-width="1.6" stroke-linecap="round"/>')
    svg = doc(w, H, t, body, "", f"{kind}: {label}")
    return svg.replace('rx="16"', 'rx="17"', 1)


def footer(t: dict) -> str:
    W, H = 880, 56
    body = (f'<text x="{W / 2}" y="34" text-anchor="middle" class="mono" font-size="11.5" fill="{t["muted"]}">'
            f'rendered by scripts/build.py  ·  rebuilt every night by a github action</text>')
    return doc(W, H, t, body, "", "Footer").replace(
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}"/>',
        "")


# --------------------------------------------------------------------------- main

def main() -> None:
    data = fetch()
    for mode, t in THEMES.items():
        write(f"hero-{mode}.svg", hero(t))
        write(f"terminal-{mode}.svg", terminal(t))
        write(f"pipeline-{mode}.svg", pipeline(t))
        write(f"stack-{mode}.svg", stack(t))
        write(f"telemetry-{mode}.svg", telemetry(t, data))
        for p in PROJECTS:
            write(f"card-{p[0]}-{mode}.svg", card(t, p, data["repo_stars"].get(p[0])))
        for kind, label in LINKS:
            write(f"link-{kind}-{mode}.svg", link(t, kind, label))
        write(f"footer-{mode}.svg", footer(t))
    print(f"rendered {len(list(OUT.glob('*.svg')))} files into {OUT}")


if __name__ == "__main__":
    main()
