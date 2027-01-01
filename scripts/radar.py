"""Draw the contribution calendar as an air traffic control radar. Used by profile_cards.py; standard library only.

One turn of the radar is one year: every day with contributions is an aircraft (larger for more contributions),
placed by date around the dial and by weekday from the centre outwards. The busiest days are listed as flights.
"""
import math
from datetime import date

from art_kit import THEMES, escape, fonts, text

GREEN = "#3ddc84"
TURN = 8  # seconds per sweep
PLANE = "M30 0C30-3 24-4 18-4H6L-8-26H-14L-7-4H-20L-27-12H-31L-28 0L-31 12H-27L-20 4H-7L-14 26H-8L6 4H18C24 4 30 3 30 0Z"
# dial: centre and radius; flights: left, top, width and number of busiest days listed; month: letter size on the dial
LAYOUTS = {
    "wide": dict(size=(900, 272), dial=(160, 136, 112), flights=(330, 6, 544, 6), month=10.3),
    "tall": dict(size=(400, 444), dial=(200, 130, 106), flights=(12, 270, 376, 4), month=10),
}


def amount(count):
    return f"{count:,} contribution{'' if count == 1 else 's'}"


def dial(cx, cy, r, month, days, peak, t):
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r + 22}" fill="#07160f" stroke="{t["line"]}" stroke-width="2"/>']
    out += [f'<circle cx="{cx}" cy="{cy}" r="{r * i / 4:.0f}" fill="none" stroke="{GREEN}" opacity=".28"/>' for i in range(1, 5)]
    out.append(f'<path d="M{cx - r} {cy}H{cx + r}M{cx} {cy - r}V{cy + r}" stroke="{GREEN}" opacity=".22"/>')

    def place(index, distance):
        angle = 2 * math.pi * index / len(days)
        return cx + distance * math.sin(angle), cy - distance * math.cos(angle)

    for index, (day, _) in enumerate(days):
        if day.day == 1 and index < len(days) - 14:  # the newest month would sit on top of the oldest
            x, y = place(index, r + 10)
            out.append(text(round(x, 1), round(y + month / 3, 1), month, GREEN, f"{day:%b}", anchor="middle"))

    def edge(back):
        angle = math.radians(back)
        return f"{cx - r * math.sin(angle):.1f} {cy - r * math.cos(angle):.1f}"

    beam = "".join(f'<path d="M{cx} {cy}L{edge(b)}A{r} {r} 0 0 1 {edge(b - 6)}Z" fill="{GREEN}" opacity="{.5 - b / 110:.2f}"/>' for b in range(6, 54, 6))
    out.append(f'<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{TURN}s" repeatCount="indefinite"/>'
               f'{beam}<path d="M{cx} {cy}V{cy - r}" stroke="{GREEN}" stroke-width="2"/></g>')
    for index, (day, count) in enumerate(days):
        if count:
            x, y = place(index, r * (.3 + .107 * (day.isoweekday() % 7)))
            size = math.sqrt(count / peak)
            # the delay makes each aircraft light up at the moment the beam passes it
            out.append(f'<g class="blip" style="animation-delay:{TURN * index / len(days) - TURN:.2f}s"><path transform="translate({x:.1f} {y:.1f}) rotate({360 * index / len(days):.0f}) scale({.2 + .2 * size:.2f})" '
                       f'd="{PLANE}" fill="#d6ffe6"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{6 + 6 * size:.1f}" fill="none" stroke="{GREEN}"/></g>')
    return out


def flight(x, y, width, day, count, peak, wide, t):
    """One strip of the flight list."""
    out = [f'<rect x="{x}" y="{y}" width="{width}" height="36" rx="6" fill="{t["tile"]}" stroke="{t["line"]}"/><path d="M{x + 6} {y}h6v36h-6a6 6 0 0 1-6-6v-24a6 6 0 0 1 6-6z" fill="{GREEN}"/>'
           f'<path transform="translate({x + 38} {y + 18}) scale(.42)" d="{PLANE}" fill="{t["sea"]}"/>',
           text(x + 66, y + 23, 15, t["ink"], f"{day:%b} {day.day}", "LabelBold"), text(x + 132, y + 23, 13, t["muted"], f"{day:%A}"),
           text(x + width - 14, y + 23, 14, t["ink"], amount(count), "LabelBold", "end")]
    if wide:
        out.append(f'<path d="M{x + 230} {y + 18}h170" stroke="{t["line"]}" stroke-width="5" stroke-linecap="round"/>'
                   f'<path d="M{x + 230} {y + 18}h{170 * count / peak:.0f}" stroke="{GREEN}" stroke-width="5" stroke-linecap="round"/>')
    return out


def radar(theme, layout, weeks):
    """weeks: contributionCalendar.weeks from the GitHub API, with date and contributionCount for every day."""
    t, plan = THEMES[theme], LAYOUTS[layout]
    x, y, strip, listed = plan["flights"]
    days = [(date.fromisoformat(day["date"]), day["contributionCount"]) for week in weeks for day in week["contributionDays"]]
    busiest = sorted((d for d in days if d[1]), key=lambda d: (-d[1], d[0]))[:listed]
    peak = busiest[0][1] if busiest else 1
    width, height = plan["size"]
    label = f"Radar with {amount(sum(count for _, count in days))} in the last year. Busiest days: " + ", ".join(f"{day:%b} {day.day}, {amount(count)}" for day, count in busiest)
    css = (fonts("Label", "LabelBold") + f"@keyframes blip{{0%{{opacity:1}}70%,100%{{opacity:.3}}}}.blip{{animation:blip {TURN}s linear infinite}}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}"><style>{css}</style>']
    out += dial(*plan["dial"], plan["month"], days, peak, t)
    for i, (day, count) in enumerate(busiest):
        out += flight(x, y + 44 * i, strip, day, count, peak, layout == "wide", t)
    return "\n".join(out + ["</svg>\n"])
