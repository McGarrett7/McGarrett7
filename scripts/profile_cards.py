"""Draw the banner with the profile views, the statistics cards, the contribution radar and the profile trophies as SVG (light and dark).

Runs in GitHub Actions with GITHUB_TOKEN. Standard library only.
Usage: python scripts/profile_cards.py <output_dir> [saved_response.json]
"""
import json
import math
import os
import sys
import urllib.request
from html import escape
from datetime import date
from pathlib import Path

from art_kit import fonts
from podium import podium
from radar import PLANE, radar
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
SHORT_NAMES = {"Jupyter Notebook": "Jupyter"}
TROPHIES = trophy_room  # trophy_room: football club trophy room, podium: race podium
STYLE = """<style>
@keyframes wave{0%,24%,100%{transform:none}10%{transform:scaleY(1.35)}}
.bar{transform-box:fill-box;transform-origin:bottom;animation:wave 4s ease-in-out infinite}
@keyframes needle{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}
.needle{animation:needle 1.6s ease-in-out infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def fetch(login, token, query=QUERY):
    body = json.dumps({"query": query, "variables": {"login": login}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def yearly_query(first):
    """Contributions of every calendar year since the account was opened."""
    years = "".join(f'y{year}: contributionsCollection(from: "{year}-01-01T00:00:00Z", to: "{year}-12-31T23:59:59Z") {{ contributionCalendar {{ totalContributions }} }} '
                    for year in range(first, date.today().year + 1))
    return f"query($login: String!) {{ user(login: $login) {{ {years}}} }}"


def check(payload):
    if payload.get("errors") or not (payload.get("data") or {}).get("user"):
        sys.exit(f"GitHub API error: {payload.get('errors') or payload}")
    return payload["data"]["user"]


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


def yearly_card(theme, years):
    """Contributions per year as a flight path. years: [(year, contributions), ...], oldest first."""
    shown = years[-8:]
    peak = max([count for _, count in shown] + [1])
    step = 292 / max(len(shown) - 1, 1)
    points = [(34 + step * i, 100 - 46 * count / peak) for i, (_, count) in enumerate(shown)]
    path = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    for (a, b), (c, d) in zip(points, points[1:]):
        path += f"C{(a + c) / 2:.1f} {b:.1f} {(a + c) / 2:.1f} {d:.1f} {c:.1f} {d:.1f}"
    summary = f"{sum(count for _, count in years):,} since {years[0][0]}"
    parts = [text(16, 25, 16, theme["accent"], "Contributions", "Display"), text(344, 24, 13, theme["muted"], summary, anchor="end"),
             f'<path d="{path}V104H34Z" fill="{theme["accent"]}" opacity=".12"/><path d="M16 104H344" stroke="{theme["line"]}" stroke-width="1.5"/>'
             f'<path d="{path}" fill="none" stroke="{theme["accent"]}" stroke-width="2.5" stroke-dasharray="6 5" stroke-linecap="round"/>']
    for (x, y), (year, count) in zip(points, shown):
        parts += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{theme["bg"]}" stroke="{theme["accent"]}" stroke-width="2"/>',
                  text(round(x, 1), round(y - 10, 1), 12.5, theme["ink"], f"{count:,}", "LabelBold", "middle"), text(round(x, 1), 120, 12, theme["muted"], year, anchor="middle")]
    parts.append(f'<g><animateMotion path="{path}" dur="9s" rotate="auto" repeatCount="indefinite"/><path transform="scale(.36)" d="{PLANE}" fill="#ffb020" stroke="{theme["bg"]}" stroke-width="3"/></g>')
    return card(theme, f"Contributions per year, {summary}: " + ", ".join(f"{year} {count}" for year, count in years), parts)


def gauge(x, y, r, share, color, theme):
    """Cockpit dial from 0 to 100% with a slightly trembling needle."""
    def point(part, distance):
        angle = math.radians(-225 + 270 * part)
        return f"{x + distance * math.cos(angle):.1f} {y + distance * math.sin(angle):.1f}"

    def arc(part):
        return f"M{point(0, r - 5)}A{r - 5} {r - 5} 0 {int(part > 2 / 3)} 1 {point(part, r - 5)}"

    weight = r / 11
    ticks = "".join(f"M{point(i / 10, r * .8)}L{point(i / 10, r * .69)}" for i in range(11))
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#0c1218" stroke="{theme["line"]}" stroke-width="1.5"/><path d="{ticks}" stroke="#8b98a5"/>'
            f'<path d="{arc(1)}" fill="none" stroke="#2c3742" stroke-width="{weight:.1f}" stroke-linecap="round"/><path d="{arc(share)}" fill="none" stroke="{color}" stroke-width="{weight:.1f}" stroke-linecap="round"/>'
            f'<g class="needle" style="transform-origin:{x}px {y}px"><path transform="translate({x} {y}) rotate({-225 + 270 * share:.1f})" d="M-4-{r * .045:.1f}L{r * .74:.1f} 0L-4 {r * .045:.1f}Z" fill="#ffd43b"/></g><circle cx="{x}" cy="{y}" r="{r * .09:.1f}" fill="#dfe6ec"/>')


def language_card(theme, shares):
    """Cockpit instruments: a large dial for the main language and a small one for each of the others."""
    parts = [text(344, 23, 16, theme["accent"], "Languages", "Display", "end")]
    for index, (name, share, color) in enumerate(shares):
        name = SHORT_NAMES.get(name, name)
        if index == 0:
            parts += [gauge(56, 52, 44, share, color, theme), text(56, 83, 15, "#ffffff", f"{share:.0%}", "LabelBold", "middle"),
                      text(56, 116, 14.5, theme["ink"], name, "LabelBold", "middle")]
        else:
            x = 80 + 50 * index
            parts += [gauge(x, 59, 23, share, color, theme), text(x, 99, 13.5, theme["ink"], f"{share:.0%}", "LabelBold", "middle"),
                      text(x, 115, min(12, round(84 / len(name), 1)), theme["muted"], name, "Label", "middle")]
    return card(theme, "Languages, average share per repository: " + ", ".join(f"{n} {s:.0%}" for n, s, _ in shares), parts)


def main():
    output = Path(sys.argv[1])
    if len(sys.argv) > 2:
        user = check(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
        years = [(int(year), count) for year, count in user["years"].items()]
    else:
        access = os.environ["PROFILE_LOGIN"], os.environ["GITHUB_TOKEN"]
        user = check(fetch(*access))
        yearly = check(fetch(*access, yearly_query(int(user["createdAt"][:4]))))
        years = [(int(name[1:]), part["contributionCalendar"]["totalContributions"]) for name, part in yearly.items()]
    shares = language_shares(user["own"]["nodes"])
    views = 1234 if len(sys.argv) > 2 else read_views(os.environ["PROFILE_LOGIN"])
    print(f"Profile views: {views}")
    output.mkdir(parents=True, exist_ok=True)
    for name, theme in THEMES.items():
        (output / f"header-{name}.svg").write_text(banner(name, views), encoding="utf-8")
        (output / f"activity-{name}.svg").write_text(activity_card(theme, user), encoding="utf-8")
        (output / f"yearly-{name}.svg").write_text(yearly_card(theme, years), encoding="utf-8")
        (output / f"languages-{name}.svg").write_text(language_card(theme, shares), encoding="utf-8")
        for layout in ("wide", "tall"):
            (output / f"radar-{layout}-{name}.svg").write_text(radar(name, layout, user["contributionsCollection"]["contributionCalendar"]["weeks"]), encoding="utf-8")
            (output / f"trophies-{layout}-{name}.svg").write_text(TROPHIES(name, layout, user), encoding="utf-8")


if __name__ == "__main__":
    main()
