#!/usr/bin/env python3
"""Generate assets/top-langs.svg from the owner's public, non-fork repos."""
import collections
import json
import os
import urllib.request

OWNER = "nicoe-x"
COLORS = {
    "HTML": "#e34c26", "Python": "#3572A5", "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6", "CSS": "#563d7c", "Go": "#00ADD8",
    "Java": "#b07219", "Kotlin": "#A97BFF", "Shell": "#89e051",
    "PowerShell": "#012456", "Vue": "#41b883", "Astro": "#ff5a03",
    "其他": "#8b949e",
}
FALLBACK = ["#E3C078", "#7ee787", "#79c0ff", "#d2a8ff", "#ffa657", "#a5d6ff"]


def api(path):
    req = urllib.request.Request(
        f"https://api.github.com{path}",
        headers={"Accept": "application/vnd.github+json",
                 **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
                    if os.environ.get("GITHUB_TOKEN") else {})},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    repos = api(f"/users/{OWNER}/repos?per_page=100&type=owner")
    total = collections.Counter()
    for repo in repos:
        if repo["private"] or repo["fork"]:
            continue
        total.update(api(f"/repos/{OWNER}/{repo['name']}/languages"))
    top = total.most_common(5)
    rest = sum(total.values()) - sum(v for _, v in top)
    if rest > 0:
        top.append(("其他", rest))
    grand = sum(total.values())

    width, bar_x, bar_w, bar_y, bar_h = 560, 24, 512, 28, 12
    rows = (len(top) + 1) // 2
    height = 64 + rows * 28
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="常用语言占比">',
        f'<rect width="{width}" height="{height}" rx="12" fill="#0B1424"/>',
        f'<rect x="0.5" y="0.5" width="{width-1}" height="{height-1}" rx="12" '
        'fill="none" stroke="#1E2A3F"/>',
        f'<clipPath id="bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" '
        f'height="{bar_h}" rx="6"/></clipPath>',
        '<g clip-path="url(#bar)">',
    ]
    x = bar_x
    for i, (name, value) in enumerate(top):
        w = bar_w * value / grand
        color = COLORS.get(name, FALLBACK[i % len(FALLBACK)])
        parts.append(f'<rect x="{x:.1f}" y="{bar_y}" width="{max(w, 2):.1f}" '
                     f'height="{bar_h}" fill="{color}"/>')
        x += w
    parts.append("</g>")
    for i, (name, value) in enumerate(top):
        col, row = i % 2, i // 2
        lx = 24 + col * 264
        ly = 72 + row * 28
        color = COLORS.get(name, FALLBACK[i % len(FALLBACK)])
        pct = value / grand * 100
        parts.append(f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>')
        parts.append(
            f'<text x="{lx + 18}" y="{ly}" font-family="-apple-system, '
            f"'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif\" "
            f'font-size="14" fill="#C7D0DE">{name} '
            f'<tspan fill="#8FA3BC">{pct:.2f}%</tspan></text>')
    parts.append("</svg>")
    out = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "top-langs.svg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    print("wrote", out, top)


if __name__ == "__main__":
    main()
