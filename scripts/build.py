#!/usr/bin/env python3
"""Render the images the profile README uses, in dark and light. Standard library only.

    GITHUB_TOKEN=$(gh auth token) python3 scripts/build.py

Output is deterministic: files only change when the art or the numbers do.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

from art.harbor import harbor
from art.kit import THEMES
from art.scenes import LINKS, PROJECTS, button, cluster, freight, pipeline, project, skyline, work

USER = "yuciferr"
OUT = Path(__file__).resolve().parent.parent / "assets"
QUERY = """query($login: String!) { user(login: $login) {
  contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } }
} }"""


def fetch():
    token = os.environ.get("GITHUB_TOKEN") or sys.exit("GITHUB_TOKEN is required")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        sys.exit(f"GraphQL: {body['errors']}")
    cal = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return (cal["totalContributions"],
            [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]])


def main():
    total, days = fetch()
    files = {}
    for mode, t in THEMES.items():
        for name, art in (("harbor", harbor(t)), ("cluster", cluster(t)), ("pipeline", pipeline(t)),
                          ("work", work(t)), ("freight", freight(t)), ("skyline", skyline(t, total, days))):
            files[f"{name}-{mode}.svg"] = art.svg()
        for i, p in enumerate(PROJECTS):
            files[f"project-{p[0]}-{mode}.svg"] = project(t, p, i).svg()
        for key, label, logo in LINKS:
            files[f"link-{key}-{mode}.svg"] = button(t, label, logo).svg()
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        if old.name not in files:
            old.unlink()
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")
    print(f"{len(files)} files, {sum(map(len, files.values())) // 1024} KB")


if __name__ == "__main__":
    main()
