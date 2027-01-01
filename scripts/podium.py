"""Results and grades behind the profile trophies, and the race podium design. Used by profile_cards.py; standard library only.

The three best results stand on the podium, the others line up below as points finishers.
Edit GOALS to change what each grade needs. Results of zero are left out.
"""
import random
from datetime import datetime, timezone

from art_kit import ICONS, THEMES, escape, fonts, text

GRADES = ("C", "B", "A", "AA", "AAA", "S", "SS", "SSS")
GOALS = {  # the value needed for each grade, in the order of GRADES
    "Commits": (1, 10, 100, 200, 500, 1000, 2000, 4000),
    "Pull requests": (1, 10, 20, 50, 100, 200, 500, 1000),
    "Repositories": (1, 10, 20, 30, 35, 40, 45, 50),
    "Stars": (1, 10, 30, 50, 100, 200, 700, 2000),
    "Followers": (1, 10, 20, 50, 100, 200, 400, 1000),
    "Issues": (1, 10, 20, 50, 100, 200, 500, 1000),
    "Reviews": (1, 3, 8, 20, 30, 45, 57, 70),
    "Experience": (1, 2, 3, 5, 8, 11, 15, 19),
}
ICON = {"Commits": "commit", "Pull requests": "pull", "Repositories": "repo", "Stars": "star",
        "Followers": "people", "Issues": "issue", "Reviews": "review", "Experience": "years"}
# light edge, body, shadow, engraving, then the text colour on light and on dark pages
METALS = {
    "gold": ("#fff3c4", "#f0b92d", "#9a6400", "#6b4300", "#8a5d00", "#f5c542"),
    "silver": ("#ffffff", "#b9c4cf", "#66727e", "#3c4650", "#56616c", "#cfd8e1"),
    "bronze": ("#ffdcc0", "#cf8147", "#7a3d12", "#54270a", "#94491a", "#e79a62"),
    "steel": ("#d6efff", "#2f9fe6", "#0a4f86", "#053154", "#0a6fb8", "#4cc0ff"),
}
LAYOUTS = {
    "wide": dict(width=900, floor=520, step=204, tops=(304, 346, 378), scale=1.12, title=(24, 62, 34), columns=5),
    "tall": dict(width=400, floor=468, step=122, tops=(262, 300, 330), scale=.8, title=(20, 52, 29), columns=2),
}
# cup shapes: 150 high, standing on (0, 0): body path, handles, rim (rx, ry, y), engraving (y, size)
CUPS = (
    ("M-43-142H43C43-92 28-64 8-55V-44C9-32 16-25 26-22V-18H-26V-22C-16-25-9-32-8-44V-55C-28-64-43-92-43-142Z",
     "M-42-130C-78-138-76-84-27-77M42-130C78-138 76-84 27-77", (43, 7, -142), (-105, 36)),
    ("M-31-142H31C29-112 13-92 13-66C13-44 18-30 27-18H-27C-18-30-13-44-13-66C-13-92-29-112-31-142Z",
     "M-29-128C-52-112-40-76-14-70M29-128C52-112 40-76 14-70", (31, 5.5, -142), (-114, 28)),
    ("M0-144A46 46 0 0 1 20-56.600L26-18H-26L-20-56.600A46 46 0 0 1 0-144Z",
     "", None, (-98, 40)),
)


def results(user):
    """Name, value, caption, grade number and progress to the next grade, podium places first."""
    work = user["contributionsCollection"]
    started = datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))
    years = (datetime.now(timezone.utc) - started).days // 365.25
    figures = [
        ("Commits", work["totalCommitContributions"], "in 12 months"),
        ("Pull requests", user["pullRequests"]["totalCount"], "opened"),
        ("Repositories", user["all"]["totalCount"], "public"),
        ("Stars", sum(repo["stargazerCount"] for repo in user["own"]["nodes"]), "received"),
        ("Followers", user["followers"]["totalCount"], "people"),
        ("Issues", user["issues"]["totalCount"], "opened"),
        ("Reviews", work["totalPullRequestReviewContributions"], "in 12 months"),
        ("Experience", int(years), "years"),
    ]
    found = []
    for name, value, caption in figures:
        goals = GOALS[name]
        grade = sum(value >= goal for goal in goals) - 1
        if grade < 0:
            continue
        last = grade == len(goals) - 1
        progress = 1 if last else (value - goals[grade]) / (goals[grade + 1] - goals[grade])
        if value == 1:
            caption = {"people": "person", "years": "year"}.get(caption, caption)
        found.append((name, value, caption, grade, progress))
    found.sort(key=lambda item: -(item[3] + item[4] * .99))
    # account age is no achievement of its own, so it only reaches the podium when a step would stay empty
    best = [item for item in found if item[0] != "Experience"][:3]
    return best + [item for item in found if item not in best]


def icon(name, x, y, size, color):
    k = size / 24
    return (f'<path transform="translate({x - size / 2:.1f} {y - size / 2:.1f}) scale({k:.3f})" d="{ICONS["_lines"][ICON[name]]}" '
            f'fill="none" stroke="{color}" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/>')


def cup(shape, metal, name, delay):
    """One trophy standing on (0, 0)."""
    light, _, dark, ink, *_ = METALS[metal]
    body, handles, rim, (ey, size) = CUPS[shape]
    key = f"cup-{metal}-{name.replace(' ', '')}"
    out = [f'<path d="M-32 0V-15Q-32-19-28-19H28Q32-19 32-15V0Z" fill="#20262e" stroke="{dark}"/>'
           f'<rect x="-17" y="-13.500" width="34" height="8" rx="1.500" fill="url(#{metal})"/>']
    if handles:
        out.append(f'<path d="{handles}" fill="none" stroke="{dark}" stroke-width="8.500" stroke-linecap="round"/>'
                   f'<path d="{handles}" fill="none" stroke="url(#{metal}-line)" stroke-width="5.500" stroke-linecap="round"/>')
    out.append(f'<path d="{body}" fill="url(#{metal})" stroke="{dark}" stroke-width="1.500" stroke-linejoin="round"/>')
    if rim:
        rx, ry, y = rim
        out.append(f'<ellipse cy="{y}" rx="{rx}" ry="{ry}" fill="{dark}" stroke="{light}" stroke-width="2"/>')
    else:  # a winner's plate
        out.append(f'<circle cy="{ey}" r="37" fill="none" stroke="{dark}" stroke-width="1.500" stroke-dasharray="2 4"/>'
                   f'<circle cy="{ey}" r="31" fill="{light}" opacity=".35"/>')
    out.append(icon(name, 0, ey, size, ink))
    out.append(f'<clipPath id="{key}"><path d="{body}"/></clipPath><g clip-path="url(#{key})">'
               f'<path class="sheen" style="animation-delay:{delay}s" d="M-96-150H-74L-96 0H-118Z" fill="#fff" opacity=".6"/></g>')
    return "".join(out)


def laurel(x, y, color):
    """Winner's wreath around the number one."""
    side = "".join(f'<ellipse transform="rotate({angle}) translate(0 38) rotate(62)" rx="9" ry="3.800"/>' for angle in range(14, 150, 19))
    return (f'<g transform="translate({x} {y})" fill="{color}"><g>{side}</g><g transform="scale(-1 1)">{side}</g></g>')


def grade_bar(x, y, width, grade, progress, metal, t, anchor="middle"):
    """Grade letters with the way to the next grade drawn below."""
    left = x - width / 2 if anchor == "middle" else x
    color = METALS[metal][5 if t is THEMES["dark"] else 4]
    return (text(x, y, 14, color, f"Grade {GRADES[grade]}", "LabelBold", anchor) +
            f'<rect x="{left:.1f}" y="{y + 7}" width="{width}" height="5" rx="2.500" fill="{t["line"]}"/>'
            f'<rect x="{left:.1f}" y="{y + 7}" width="{max(5, width * progress):.1f}" height="5" rx="2.500" fill="{METALS[metal][1]}"/>')


def bottle(x, y, tilt, peak, landing, dice, t):
    """Champagne bottle with its mouth at (x, y), spraying over the podium."""
    drops = []
    for _ in range(30):
        px, py = peak[0] + dice.uniform(-60, 60), peak[1] + dice.uniform(-50, 60)
        ex, ey = landing[0] + dice.uniform(-110, 110), landing[1] + dice.uniform(-20, 40)
        seconds = dice.uniform(1.5, 2.5)
        timing = f'dur="{seconds:.2f}s" begin="{-dice.uniform(0, 3):.2f}s" repeatCount="indefinite"'
        drops.append(f'<circle r="{dice.uniform(1.3, 3.6):.1f}" fill="{dice.choice(t["drops"])}" opacity="0">'
                     f'<animateMotion path="M{x:.0f} {y:.0f}Q{px:.0f} {py:.0f} {ex:.0f} {ey:.0f}" {timing}/>'
                     f'<animate attributeName="opacity" values="0;.95;.8;0" keyTimes="0;.06;.7;1" {timing}/></circle>')
    return ("".join(drops) +
            f'<g transform="translate({x} {y}) rotate({tilt})"><g class="shake">'
            f'<path d="M-6 0H6V36C6 50 18 52 18 70V132Q18 138 12 138H-12Q-18 138-18 132V70C-18 52-6 50-6 36Z" fill="#14532d" stroke="#0a2e19" stroke-width="1.500"/>'
            f'<path d="M-7-2H7V36H-7Z" fill="url(#gold)"/><path d="M-12 62V128" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".28"/>'
            f'<rect x="-18" y="82" width="36" height="34" fill="#f8f5e9"/><rect x="-18" y="86" width="36" height="2" fill="#e10600"/>'
            f'<rect x="-18" y="110" width="36" height="2" fill="#e10600"/>' + text(0, 105, 19, "#14532d", "S", "Race", "middle") + "</g></g>")


def confetti(width, height, count, dice):
    colors = ("#e10600", "#1e9bff", "#f5c400", "#14b87a", "#8b5cf6", "#ff8000")
    return "".join(
        f'<g transform="translate({dice.randint(12, width - 12)} 0)"><g class="fall" style="--d:{height}px;animation-duration:{(s := dice.uniform(6, 11)):.1f}s;'
        f'animation-delay:{-dice.uniform(0, s):.1f}s"><rect class="flip" style="animation-duration:{dice.uniform(.9, 2.2):.1f}s" '
        f'x="-3" y="-5" width="{dice.randint(5, 8)}" height="{dice.randint(8, 12)}" rx="1" fill="{dice.choice(colors)}"/></g></g>'
        for _ in range(count))


def podium(theme, layout, user):
    plan, dice = LAYOUTS[layout], random.Random(7)
    dark, wide = theme == "dark", layout == "wide"
    t = THEMES[theme]
    drops = {**t, "drops": ("#ffffff", "#fdf0b8", "#ffd966") if dark else ("#f0b92d", "#8fd0f7", "#f7d774")}
    ranked = results(user)
    best, others = ranked[:3], ranked[3:]
    width, floor, step, scale = plan["width"], plan["floor"], plan["step"], plan["scale"]
    middle = width / 2
    rows = -(-len(others) // plan["columns"])
    height = floor + 24 + (rows * 92 + 20 if rows else 0)

    css = (fonts("Race", "Label", "LabelBold") +
           "@keyframes sheen{0%,35%{transform:none}75%,100%{transform:translateX(215px)}}.sheen{animation:sheen 4.5s ease-in-out infinite}"
           "@keyframes fall{from{transform:translateY(-20px)}to{transform:translateY(var(--d))}}.fall{animation:fall 8s linear infinite}"
           "@keyframes flip{0%{transform:rotate(0) scaleY(1)}50%{transform:rotate(180deg) scaleY(.2)}100%{transform:rotate(360deg) scaleY(1)}}"
           ".flip{transform-box:fill-box;transform-origin:center;animation:flip 1.5s linear infinite}"
           "@keyframes turn{to{transform:rotate(360deg)}}.rays{animation:turn 40s linear infinite}"
           "@keyframes sway{0%,100%{transform:rotate(-9deg)}50%{transform:rotate(9deg)}}.beam{animation:sway 7s ease-in-out infinite}"
           "@keyframes shake{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}.shake{animation:shake .35s ease-in-out infinite}"
           "@keyframes lift{0%,100%{transform:none}50%{transform:translateY(-7px)}}.lift{animation:lift 3.2s ease-in-out infinite}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    defs = [f'<clipPath id="frame"><rect width="{width}" height="{height}" rx="12"/></clipPath>',
            f'<pattern id="flag" width="12" height="12" patternUnits="userSpaceOnUse"><rect width="12" height="12" fill="#fff"/><path d="M0 0H6V6H0ZM6 6H12V12H6Z" fill="#111"/></pattern>',
            f'<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["glow"]}" stop-opacity="{.3 if dark else .26}"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></linearGradient>',
            f'<radialGradient id="ray" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{190 * scale:.0f}"><stop offset=".15" stop-color="#f5c400" stop-opacity="{.4 if dark else .45}"/><stop offset="1" stop-color="#f5c400" stop-opacity="0"/></radialGradient>',
            f'<linearGradient id="block" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["tile"]}"/><stop offset="1" stop-color="{t["bg"]}"/></linearGradient>']
    for metal, (light, body, shade, *_) in METALS.items():
        stops = "".join(f'<stop offset="{at}" stop-color="{c}"/>' for at, c in ((0, shade), (.18, body), (.36, light), (.55, body), (.85, shade), (1, body)))
        defs += [f'<linearGradient id="{metal}">{stops}</linearGradient>',
                 f'<linearGradient id="{metal}-line" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{light}"/><stop offset=".5" stop-color="{body}"/><stop offset="1" stop-color="{shade}"/></linearGradient>']

    season = datetime.now(timezone.utc).year
    label = "Podium of my best GitHub results. " + ". ".join(
        f"P{i + 1}: {name}, {value:,} {caption}, grade {GRADES[grade]}" for i, (name, value, caption, grade, _) in enumerate(ranked))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">',
           f"<style>{css}</style><defs>{''.join(defs)}</defs>",
           f'<g clip-path="url(#frame)"><rect width="{width}" height="{height}" fill="{t["bg"]}"/>']
    # stage: spotlights, and rays behind the winner
    for x in ((150, 320, 580, 750) if wide else (60, 340)):
        out.append(f'<g transform="translate({x} 0)"><path class="beam" style="animation-delay:{-x / 90:.1f}s" d="M-12 0H12L{80 if wide else 60} {floor}H{-80 if wide else -60}Z" fill="url(#beam)"/></g>')
    top = plan["tops"][0]
    rays = "".join(f'<path transform="rotate({a})" d="M0 0L-17-200H17Z" fill="url(#ray)"/>' for a in range(0, 360, 30))
    out.append(f'<g transform="translate({middle} {top - 96 * scale:.1f})"><g class="rays">{rays}</g></g>')
    out.append(confetti(width, floor, 44 if wide else 26, dice))
    out.append(f'<rect width="{width}" height="9" fill="url(#flag)"/>')
    tx, ty, size = plan["title"]
    out.append(text(tx, ty, size, t["sea"], "SONTUNG PODIUM", "Race"))
    out.append(text(tx + 2, ty + 25, 15 if wide else 14, t["muted"], "My best GitHub results, graded C to SSS"))
    if wide:
        out.append(text(width - 24, ty - 2, 26, t["ink"], f"SEASON {season}", "Race", "end"))
        out.append(bottle(112, 362, 22, (230, 20), (330, 300), dice, drops))
        out.append(bottle(width - 112, 362, -22, (width - 230, 20), (width - 330, 300), dice, drops))

    # steps, drawn outside in so the winner's step stands in front
    for place, metal in ((2, "bronze"), (1, "silver"), (0, "gold")):
        x = middle + (0, -step, step)[place]
        y, half = plan["tops"][place], step / 2
        tone = METALS[metal][5 if dark else 4]
        out.append(f'<path d="M{x - half} {floor}V{y}H{x + half}V{floor}Z" fill="url(#block)" stroke="{t["line"]}" stroke-width="1.500"/>'
                   f'<rect x="{x - half - 3}" y="{y - 5}" width="{step + 6}" height="10" rx="3" fill="url(#{metal})" stroke="{METALS[metal][2]}"/>')
        number = y + (58 if wide else 50)
        if place == 0:
            number += 12 if wide else 8
            out.append(f'<g transform="translate({x} {number - 17}) scale({1 if wide else .8})">{laurel(0, 0, "#14b87a")}</g>')
        out.append(text(x - 2, number, 50 if wide else 42, tone, place + 1, "Race", "middle"))
        if place >= len(best):
            continue
        name, value, caption, grade, progress = best[place]
        below = floor - 62
        out.append(text(x, below, 18 if wide else 15, t["ink"], name, "LabelBold", "middle"))
        out.append(text(x, below + 19, 14 if wide else 13, t["muted"], f"{value:,} {caption}", "Label", "middle"))
        out.append(grade_bar(x, below + 39, 110 if wide else 88, grade, progress, metal, t))
        out.append(f'<g transform="translate({x} {y - 5}) scale({scale * (1, .92, .86)[place]:.3f})"><g class="lift" style="animation-delay:{-place * 1.1}s">'
                   f'{cup(place, metal, name, place * .5)}</g></g>')
    out.append(f'<rect y="{floor}" width="{width}" height="8" fill="url(#flag)"/>')

    # the remaining results
    columns = min(plan["columns"], len(others)) or 1
    cell = (width - 32) / columns if wide else 184
    for i, (name, value, caption, grade, progress) in enumerate(others):
        row, column = divmod(i, columns)
        in_row = min(columns, len(others) - row * columns)
        x = middle + (column - in_row / 2) * min(cell, 200) + (16 if wide else 6)
        y = floor + 30 + row * 92
        out.append(f'<g transform="translate({x + 24:.1f} {y + 66}) scale(.42)">{cup(0, "steel", name, .3 * i)}</g>')
        out.append(text(round(x + 62, 1), y + 16, 15, t["ink"], name, "LabelBold"))
        out.append(text(round(x + 62, 1), y + 34, 13, t["muted"], f"{value:,} {caption}"))
        out.append(grade_bar(round(x + 62, 1), y + 54, 84, grade, progress, "steel", t, "start"))
    out.append(f'</g><rect x=".75" y=".75" width="{width - 1.5}" height="{height - 1.5}" rx="12" fill="none" stroke="{t["line"]}" stroke-width="1.500"/></svg>\n')
    return "\n".join(out)
