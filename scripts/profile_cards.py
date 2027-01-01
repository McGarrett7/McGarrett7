"""Draw the banner with the profile views, the statistics cards, the contribution radar and the profile trophies as SVG (light and dark).

Runs in GitHub Actions with GITHUB_TOKEN. Standard library only.
Usage: python scripts/profile_cards.py <output_dir> [saved_response.json]
"""
import json
import os
import sys
import urllib.request
from html import escape
from pathlib import Path

from art_kit import fonts
from podium import podium
from radar import radar
from trophy_room import trophy_room
from views import banner, read_views

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    issues { totalCount }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestReviewContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    pullRequests { totalCount }
    all: repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    own: repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      nodes { stargazerCount languages(first: 20) { edges { size node { name color } } } }
    }
  }
}"""

THEMES = {
    "light": dict(bg="#ffffff", line="#d1d9e0", ink="#1f2328", muted="#59636e", accent="#0a84d0"),
    "dark": dict(bg="#0d1117", line="#3d444d", ink="#f0f6fc", muted="#9198a1", accent="#14a6f7"),
}
FONTS = fonts("Display", "Label", "LabelBold")
TOP_LANGUAGES = 5
TROPHIES = trophy_room  # trophy_room: football club trophy room, podium: race podium
STYLE = """<style>
@keyframes wave{0%,24%,100%{transform:none}10%{transform:scaleY(1.35)}}
.bar{transform-box:fill-box;transform-origin:bottom;animation:wave 4s ease-in-out infinite}
@keyframes sheen{0%{transform:translateX(-90px)}60%,100%{transform:translateX(450px)}}
.sheen{animation:sheen 4s ease-in-out infinite}
@keyframes pulse{0%,20%,100%{transform:none}8%{transform:scale(1.5)}}
.dot{transform-box:fill-box;transform-origin:center;animation:pulse 4s ease-in-out infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.sheen{display:none}}
</style>"""


def fetch(login, token):
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def language_shares(repositories):
    """Average each language's share over repositories, so one large notebook cannot dominate."""
    totals, colors, counted = {}, {}, 0
    for repository in repositories:
        edges = repository["languages"]["edges"]
        size = sum(edge["size"] for edge in edges)
        if not size:
            continue
        counted += 1
        for edge in edges:
            name = edge["node"]["name"]
            totals[name] = totals.get(name, 0) + edge["size"] / size
            colors[name] = edge["node"]["color"] or "#8b949e"
    ranked = sorted(totals.items(), key=lambda item: -item[1])
    shares = [(name, value / counted, colors[name]) for name, value in ranked[:TOP_LANGUAGES]]
    rest = sum(value for _, value in ranked[TOP_LANGUAGES:])
    if rest:
        shares.append(("Other", rest / counted, "#8b949e"))
    return shares


def card(theme, label, parts):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="360" height="130" viewBox="0 0 360 130" '
        f'role="img" aria-label="{escape(label)}">',
        f'<rect x=".5" y=".5" width="359" height="129" rx="12" fill="{theme["bg"]}" stroke="{theme["line"]}"/>',
        STYLE.replace("<style>", "<style>" + FONTS),
        *parts,
        "</svg>\n",
    ])


def text(x, y, size, fill, value, font="Label", anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{font},\'Segoe UI\',Helvetica,Arial,sans-serif" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(str(value))}</text>')


def activity_card(theme, user):
    collection = user["contributionsCollection"]
    calendar = collection["contributionCalendar"]
    weeks = [sum(day["contributionCount"] for day in week["contributionDays"]) for week in calendar["weeks"]]
    peak = max(weeks + [1])
    total = calendar["totalContributions"]
    parts = [
        text(20, 36, 24, theme["accent"], f"{total:,}", "Display"),
        text(340, 35, 13.5, theme["muted"], "contributions in the last year", anchor="end"),
    ]
    step = 320 / max(len(weeks), 1)
    for index, count in enumerate(weeks):
        height = max(2, 32 * count / peak)
        fill = theme["accent"] if count else theme["line"]
        parts.append(f'<rect class="bar" style="animation-delay:{index * .05:.2f}s" x="{20 + index * step:.1f}" y="{87 - height:.1f}" width="{step - 2:.1f}" '
                     f'height="{height:.1f}" rx="1" fill="{fill}"/>')
    figures = [
        (collection["totalCommitContributions"], "commits"),
        (user["pullRequests"]["totalCount"], "pull requests"),
        (user["all"]["totalCount"], "repositories"),
    ]
    for (value, name), x, anchor in zip(figures, (20, 180, 340), ("start", "middle", "end")):
        parts.append(f'<text x="{x}" y="114" font-family="Label,\'Segoe UI\',Helvetica,Arial,sans-serif" font-size="13.500" fill="{theme["muted"]}" text-anchor="{anchor}">'
                     f'<tspan font-family="LabelBold,\'Segoe UI\',Helvetica,Arial,sans-serif" font-size="16" fill="{theme["ink"]}">{value:,}</tspan> {name}</text>')
    return card(theme, f"{total} contributions in the last year", parts)


def language_card(theme, shares):
    parts = [
        text(20, 33, 16, theme["accent"], "Languages", "Display"),
        text(340, 33, 13, theme["muted"], "average share per repository", anchor="end"),
        '<clipPath id="bar"><rect x="20" y="46" width="320" height="9" rx="4.500"/></clipPath><g clip-path="url(#bar)">',
    ]
    x = 20.0
    for _, share, color in shares:
        parts.append(f'<rect x="{x:.2f}" y="46" width="{share * 320 + 0.3:.2f}" height="9" fill="{color}"/>')
        x += share * 320
    parts.append('<path class="sheen" d="M0 46H40L31 55H-9Z" fill="#fff" opacity=".45"/></g>')
    for index, (name, share, color) in enumerate(shares):
        left, top = 20 + 168 * (index % 2), 78 + 19 * (index // 2)
        parts += [
            f'<circle class="dot" style="animation-delay:{index * .35:.2f}s" cx="{left + 4}" cy="{top - 4.5}" r="4" fill="{color}"/>',
            text(left + 14, top, 13, theme["ink"], name),
            text(left + 152, top, 13, theme["muted"], f"{share:.0%}", anchor="end"),
        ]
    return card(theme, "Languages: " + ", ".join(f"{n} {s:.0%}" for n, s, _ in shares), parts)


def main():
    output = Path(sys.argv[1])
    if len(sys.argv) > 2:
        payload = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    else:
        payload = fetch(os.environ["PROFILE_LOGIN"], os.environ["GITHUB_TOKEN"])
    if payload.get("errors") or not payload.get("data", {}).get("user"):
        sys.exit(f"GitHub API error: {payload.get('errors') or payload}")
    user = payload["data"]["user"]
    shares = language_shares(user["own"]["nodes"])
    views = 1234 if len(sys.argv) > 2 else read_views(os.environ["PROFILE_LOGIN"])
    print(f"Profile views: {views}")
    output.mkdir(parents=True, exist_ok=True)
    for name, theme in THEMES.items():
        (output / f"header-{name}.svg").write_text(banner(name, views), encoding="utf-8")
        (output / f"activity-{name}.svg").write_text(activity_card(theme, user), encoding="utf-8")
        (output / f"languages-{name}.svg").write_text(language_card(theme, shares), encoding="utf-8")
        for layout in ("wide", "tall"):
            (output / f"radar-{layout}-{name}.svg").write_text(radar(name, layout, user["contributionsCollection"]["contributionCalendar"]["weeks"]), encoding="utf-8")
            (output / f"trophies-{layout}-{name}.svg").write_text(TROPHIES(name, layout, user), encoding="utf-8")


if __name__ == "__main__":
    main()
