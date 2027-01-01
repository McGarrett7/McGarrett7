"""Draw the animated Overview universe (flat, line-drawn, light and dark) into assets/. Run: python scripts/universe.py

Areas of interest are planets on uneven, tilted orbits around SONTUNG (faster when closer, as in Kepler's laws).
Hobbies are the moons of a ringed planet. Names can be edited below; "start" values were chosen so labels rarely meet.
"""
import math
import random

from art_kit import ASSETS, ICONS, THEMES, escape, fonts, text

# icon, label, colour, radius, orbit (half-width, half-height, tilt), seconds per lap, direction, start
LAYOUTS = {
    "wide": dict(
        size=(900, 660), sun=(290, 334, 40), giant=(746, 430, 40), title=(28, 46), galaxy=(792, 104, 1.0), belt=(200, 170, 176),
        planets=[("statistics", "Statistics", "orange", 18, (98, 80, -24), 40, 1, 0.646), ("graph", "Graph learning", "teal", 22, (142, 120, 22), 80, 1, 0.104),
                 ("brain", "Machine learning", "violet", 26, (182, 152, -158), 80, 1, 0.854), ("knowledge", "Knowledge graphs", "gold", 21, (220, 190, 198), 80, 1, 0.229),
                 ("data", "Data engineering", "blue", 32, (250, 228, 166), 80, 1, 0.125)],
        moons=[("tennis", "Tennis", "green", 14, (76, 72, -30), 60, 1, 0.604), ("football", "Football", "green", 17, (76, 72, -30), 60, 1, 0.375),
               ("music", "Music", "green", 15, (104, 108, 58), 60, 1, 0.667), ("volleyball", "Volleyball", "green", 18, (104, 108, 58), 60, 1, 0.792),
               ("film", "Films", "green", 15, (122, 142, 20), 60, 1, 0.375), ("camera", "Photography", "green", 18, (122, 142, 20), 60, 1, 0.646),
               ("plane", "Travelling", "green", 16, (116, 178, 8), 60, 1, 0.104)]),
    "tall": dict(
        size=(400, 1020), sun=(200, 326, 34), giant=(200, 796, 36), title=(20, 42), galaxy=(334, 84, .7), belt=(182, 122, 82),
        planets=[("statistics", "Statistics", "orange", 15, (84, 66, 70), 40, 1, 0.625), ("graph", "Graph learning", "teal", 18, (126, 90, 98), 80, 1, 0.042),
                 ("brain", "Machine learning", "violet", 21, (162, 110, 78), 80, 1, 0.479), ("knowledge", "Knowledge graphs", "gold", 17, (204, 126, 94), 80, 1, 0.625),
                 ("data", "Data engineering", "blue", 26, (230, 132, 86), 80, 1, 0.917)],
        moons=[("tennis", "Tennis", "green", 13, (74, 66, -30), 60, 1, 0.167), ("football", "Football", "green", 15, (74, 66, -30), 60, 1, 0.479),
               ("music", "Music", "green", 14, (106, 100, 58), 60, 1, 0.562), ("volleyball", "Volleyball", "green", 16, (106, 100, 58), 60, 1, 0.417),
               ("film", "Films", "green", 14, (140, 128, 84), 60, 1, 0.708), ("camera", "Photography", "green", 16, (140, 128, 84), 60, 1, 0.604),
               ("plane", "Travelling", "green", 15, (172, 136, 94), 60, 1, 0.938)]),
}
NAME = "SONTUNG"
STEPS = 40
PALETTE = {
    "light": dict(blue="#0a84d0", orange="#d1560f", teal="#0b8a83", violet="#7a45d6", gold="#a8740a", green="#1f8a42"),
    "dark": dict(blue="#3db4ff", orange="#ff9152", teal="#3fd6c6", violet="#b28bff", gold="#f0c14b", green="#56d37a"),
}


def orbit(centre, shape, direction):
    """Ellipse path starting at its closest point, plus Kepler-paced fractions and positions."""
    a, b, tilt = shape
    angle = math.radians(tilt)
    shift = .32 * math.sqrt(max(a * a - b * b, 0))  # the sun sits off-centre
    cx, cy = centre[0] - shift * math.cos(angle), centre[1] - shift * math.sin(angle)

    def point(u):
        x, y = a * math.cos(u), b * math.sin(u) * direction
        return cx + x * math.cos(angle) - y * math.sin(angle), cy + x * math.sin(angle) + y * math.cos(angle)

    fine = [point(2 * math.pi * i / 1440) for i in range(1441)]
    lengths, clock = [0.0], [0.0]
    for p, q in zip(fine, fine[1:]):
        gap, middle = math.dist(p, q), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        lengths.append(lengths[-1] + gap)
        clock.append(clock[-1] + gap * math.dist(middle, centre))  # slower when farther away
    fractions, places, i = [], [], 0
    for step in range(STEPS + 1):
        while i < 1440 and clock[i] < clock[-1] * step / STEPS:
            i += 1
        fractions.append(lengths[i] / lengths[-1])
        places.append(fine[i])
    sweep = 1 if direction > 0 else 0
    (x0, y0), (x1, y1) = point(0), point(math.pi)
    path = f"M{x0:.1f} {y0:.1f}A{a} {b} {tilt} 0 {sweep} {x1:.1f} {y1:.1f}A{a} {b} {tilt} 0 {sweep} {x0:.1f} {y0:.1f}"
    return path, fractions, places


def label(name, r, size, t):
    return text(0, r + size + 3, size, t["ink"], name, "LabelBold", "middle", t["bg"], 5)


def travel(path, fractions, seconds, begin, turn=False):
    times = ";".join(f"{i / STEPS:.3f}" for i in range(STEPS + 1))
    return (f'<animateMotion path="{path}" dur="{seconds}s" begin="{begin}" repeatCount="indefinite" calcMode="linear" '
            f'keyTimes="{times}" keyPoints="{";".join(f"{f:.4f}" for f in fractions)}"{" rotate=" + chr(34) + "auto" + chr(34) if turn else ""}/>')


def unwrap(angles):
    out = [angles[0]]
    for value in angles[1:]:
        while value - out[-1] > 180:
            value -= 360
        while value - out[-1] < -180:
            value += 360
        out.append(value)
    return out


def line_icon(name, size, color, weight=2.0):
    k = size / 24
    return (f'<path transform="translate({-size / 2:.1f} {-size / 2:.1f}) scale({k:.3f})" d="{ICONS["_lines"][name]}" fill="none" stroke="{color}" '
            f'stroke-width="{weight}" stroke-linecap="round" stroke-linejoin="round"/>')


def spin(art, seconds, start=0):
    return f'<g><animateTransform attributeName="transform" type="rotate" from="{start}" to="{start + (360 if seconds > 0 else -360)}" dur="{abs(seconds)}s" repeatCount="indefinite"/>{art}</g>'


def details(icon, r, color, bg):
    """Line details that give each planet its own look: (behind the ball, on its surface, in front)."""
    thin = f'fill="none" stroke="{color}" stroke-linecap="round"'
    if icon == "statistics":  # craters
        return "", "".join(f'<circle cx="{x * r:.1f}" cy="{y * r:.1f}" r="{k * r:.1f}" {thin} stroke-width="1.300" opacity=".6"/>'
                           for x, y, k in ((-.72, -.34, .17), (.68, -.5, .12), (.74, .36, .2), (-.5, .74, .14), (-.1, -.84, .1))), ""
    if icon == "graph":  # meridians
        return "", (f'<ellipse rx="{r * .55:.1f}" ry="{r}" {thin} stroke-width="1.100" opacity=".35"/><path d="M{-r} {-r * .5:.1f}Q0 {-r * .8:.1f} {r} {-r * .5:.1f}M{-r} {r * .5:.1f}Q0 {r * .8:.1f} {r} {r * .5:.1f}" {thin} stroke-width="1.100" opacity=".35"/>'), ""
    if icon == "brain":  # thin atmosphere and one moon
        moon = f'<circle cx="{r + 11}" r="4.500" fill="{bg}" stroke="{color}" stroke-width="2"/><circle cx="{r + 10}" cy="-1" r="1" fill="{color}"/>'
        return (f'<circle r="{r + 5}" {thin} stroke-width="1.300" stroke-dasharray="3 6" opacity=".7"/>', "", spin(moon, 7))
    if icon == "knowledge":  # rings, back half then front half
        def ring(sweep):
            return "".join(f'<path d="M{-r * k:.1f} 0A{r * k:.1f} {r * k * .3:.1f} 0 0 {sweep} {r * k:.1f} 0" {thin} stroke-width="{w}"/>' for k, w in ((1.6, 2.6), (1.95, 1.5)))
        return f'<g transform="rotate(-18)">{ring(1)}</g>', "", f'<g transform="rotate(-18)">{ring(0)}</g>'
    if icon == "data":  # bands and two small moons
        bands = "".join(f'<path d="M{-r} {y * r:.1f}q{r * .5:.1f} {d} {r} 0t{r} 0" {thin} stroke-width="{w}" opacity=".5"/>' for y, d, w in ((-.72, 4, 2), (-.56, -3, 1.2), (.58, 4, 1.2), (.74, -3, 2)))
        moons = spin(f'<circle cx="{r + 9}" r="3.200" fill="{color}"/>', 5, 20) + spin(f'<circle cx="{r + 15}" r="2.400" fill="{bg}" stroke="{color}" stroke-width="1.600"/>', 9, 200)
        return "", bands, moons
    return "", "", ""


def crescent(r, color, turn=""):
    """Flat cartoon shadow on the side facing away from the star."""
    return f'<g>{turn}<path d="M0 {-r}A{r} {r} 0 0 1 0 {r}A{r * 1.7:.1f} {r * 1.7:.1f} 0 0 0 0 {-r}Z" fill="{color}" opacity=".26"/></g>'


def universe(theme, layout):
    t, colors = THEMES[theme], PALETTE[theme]
    plan = LAYOUTS[layout]
    width, height = plan["size"]
    wide = layout == "wide"
    dice = random.Random(21)
    names = [p[1] for p in plan["planets"]], [m[1] for m in plan["moons"]]
    sea = t["sea"]
    css = (fonts("Display", "LabelBold") +
           "@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}.tw{animation:tw 4s ease-in-out infinite}"
           "@keyframes glow{0%{transform:scale(1);opacity:.55}100%{transform:scale(1.8);opacity:0}}.glow{transform-box:fill-box;transform-origin:center;animation:glow 4s ease-out infinite}"
           "@keyframes ray{0%,100%{stroke-dashoffset:0}50%{stroke-dashoffset:5}}.ray{animation:ray 1.8s ease-in-out infinite}"
           "@keyframes belt{to{stroke-dashoffset:-310}}.belt{animation:belt 60s linear infinite}.belt.b{animation-duration:84s}"
           "@keyframes meteor{0%,88%{transform:none;opacity:0}89%{opacity:1}100%{transform:translate(-300px,160px);opacity:0}}.meteor{animation:meteor 10s ease-in infinite}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(NAME)}. Areas of interest: {escape(", ".join(names[0]))}. Hobbies: {escape(", ".join(names[1]))}">',
           f'<style>{css}</style><defs><clipPath id="frame"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="13"/></clipPath>'
           f'<linearGradient id="comet" gradientUnits="userSpaceOnUse" x1="0" x2="110"><stop offset="0" stop-color="{sea}"/><stop offset="1" stop-color="{sea}" stop-opacity="0"/></linearGradient></defs>',
           f'<rect x=".75" y=".75" width="{width - 1.5}" height="{height - 1.5}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.500"/><g clip-path="url(#frame)">']

    # drawn sky: dots, plus signs, four-point stars, a spiral galaxy and a meteor
    dots = "".join(f"M{dice.randint(10, width - 10)} {dice.randint(10, height - 10)}h0" for _ in range(width * height // 6500))
    out.append(f'<path d="{dots}" stroke="{t["muted"]}" stroke-width="2.200" stroke-linecap="round" opacity=".55"/>')
    for i in range(width * height // 26000):
        x, y, k = dice.randint(24, width - 24), dice.randint(70, height - 24), dice.uniform(3.5, 7)
        if math.dist((x, y), plan["galaxy"][:2]) < 80:
            continue
        tone = dice.choice((sea, colors["gold"], colors["violet"]))
        shape = f"M0-{k:.1f}V{k:.1f}M-{k:.1f} 0H{k:.1f}" if i % 3 else f"M0-{k * 1.5:.1f}Q.8-.8 {k * 1.5:.1f} 0Q.8.8 0 {k * 1.5:.1f}Q-.8.8-{k * 1.5:.1f} 0Q-.8-.8 0-{k * 1.5:.1f}Z"
        out.append(f'<path class="tw" style="animation-delay:-{dice.random() * 4:.1f}s" transform="translate({x} {y})" d="{shape}" fill="{"none" if i % 3 else tone}" stroke="{tone}" stroke-width="{1.6 if i % 3 else 0}" stroke-linecap="round"/>')
    gx, gy, scale = plan["galaxy"]
    arm = "M" + "L".join(f"{(3 + 7.4 * a) * math.cos(a):.1f} {(3 + 7.4 * a) * math.sin(a):.1f}" for a in (i * .22 for i in range(29)))
    swirl = "".join(f'<path d="{arm}" transform="rotate({turn})" fill="none" stroke="{colors[c]}" stroke-width="2.600" stroke-linecap="round" stroke-dasharray="{dash}"/>' for turn, c, dash in ((0, "violet", "14 7"), (180, "blue", "14 7"), (90, "violet", "1 9"), (270, "blue", "1 9")))
    out.append(f'<g transform="translate({gx} {gy}) rotate(-22) scale({scale} {scale * .5:.2f})" opacity=".8">{spin(swirl, -70)}<circle r="6" fill="{colors["gold"]}"/></g>')
    out.append(f'<g transform="translate({width * .62:.0f} 44)"><path class="meteor" opacity="0" d="M0 0L46-24" stroke="{sea}" stroke-width="2.500" stroke-linecap="round"/></g>')

    sx, sy, sr = plan["sun"]
    gx, gy, gr = plan["giant"]
    size = 15 if wide else 13.5
    tracks, movers = [], []
    belt_path = orbit((sx, sy), plan["belt"], 1)[0]
    for cls, dash, weight in (("belt", "0 12 0 22 0 9 0 29 0 15 0 7 0 36", 3), ("belt b", "0 53 0 37 0 65", 5.5)):
        tracks.append(f'<path class="{cls}" d="{belt_path}" fill="none" stroke="{t["muted"]}" stroke-width="{weight}" stroke-linecap="round" stroke-dasharray="{dash}" opacity=".6"/>')

    for centre, group in (((sx, sy), plan["planets"]), ((gx, gy), plan["moons"])):
        for index, (icon, name, tone, r, shape, seconds, direction, start) in enumerate(group):
            color = colors[tone]
            path, fractions, places = orbit(centre, shape, direction)
            begin = f"-{seconds * start:.2f}s"
            dash = ("none", "3 8", "none", "12 7", "none")[index % 5]
            tracks.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="1.500" stroke-linecap="round" stroke-dasharray="{dash}" opacity=".38"/>')
            angles = unwrap([math.degrees(math.atan2(y - sy, x - sx)) for x, y in places])
            turn = f'<animateTransform attributeName="transform" type="rotate" values="{";".join(f"{v:.0f}" for v in angles)}" dur="{seconds}s" begin="{begin}" repeatCount="indefinite"/>'
            back, face, front = details(icon, r, color, t["bg"])
            ball = (f'{back}<circle r="{r}" fill="{t["bg"]}"/><circle r="{r}" fill="{color}" opacity=".16"/><clipPath id="{icon}"><circle r="{r}"/></clipPath><g clip-path="url(#{icon})">{face}</g>{crescent(r, color, turn)}'
                    f'<circle r="{r}" fill="none" stroke="{color}" stroke-width="2.800"/>{line_icon(icon, r * 1.16, color)}{front}')
            movers.append(f"<g>{travel(path, fractions, seconds, begin)}{ball}{label(name, r, size if group is plan['planets'] else size - 1, t)}</g>")

    # comet: its tail always points away from the star
    comet = ((width * .47, height * .42), (width * .62, height * .3, -16)) if wide else ((width * .5, height * .4), (height * .5, width * .62, 78))
    path, fractions, places = orbit(*comet, -1)
    away = ";".join(f"{math_value:.0f}" for math_value in unwrap([math.degrees(math.atan2(y - sy, x - sx)) for x, y in places]))
    out.append(f'<g>{travel(path, fractions, 46, "-8s")}<g><animateTransform attributeName="transform" type="rotate" values="{away}" dur="46s" begin="-8s" repeatCount="indefinite"/>'
               f'<path d="M6-5L84-9M9 0H110M6 5L72 10" stroke="url(#comet)" stroke-width="2.500" stroke-linecap="round" fill="none"/><circle r="6.500" fill="{t["bg"]}" stroke="{sea}" stroke-width="2.500"/></g></g>')
    out += tracks

    # the star, with drawn rays of uneven length
    out += [f'<circle class="glow" style="animation-delay:{d}s" cx="{sx}" cy="{sy}" r="{sr + 4}" fill="none" stroke="{sea}" stroke-width="2" opacity="0"/>' for d in (0, 2)]
    rays = "".join(f'<path class="ray" style="animation-delay:-{i * .31 % 1.8:.2f}s" transform="rotate({i * 22.5})" d="M0-{sr + 6}V-{sr + (17 if i % 2 else 11)}" stroke-dasharray="30"/>' for i in range(16))
    out.append(f'<g transform="translate({sx} {sy})"><g stroke="{sea}" stroke-width="3" stroke-linecap="round">{spin(rays, 80)}</g><circle r="{sr}" fill="{sea}"/>'
               f'<path d="M{-sr * .66:.1f}-{sr * .36:.1f}A{sr * .75:.1f} {sr * .75:.1f} 0 0 1-{sr * .2:.1f}-{sr * .72:.1f}" fill="none" stroke="#fff" stroke-width="3.500" stroke-linecap="round" opacity=".7"/>'
               + text(0, 4.5, 12 if wide else 10.3, "#ffffff", NAME, "Display", "middle") + "</g>")

    # the ringed planet that holds the hobbies
    green = colors["green"]
    def ring(sweep):
        return "".join(f'<path d="M{-gr * k:.1f} 0A{gr * k:.1f} {gr * k * .24:.1f} 0 0 {sweep} {gr * k:.1f} 0" fill="none" stroke="{green}" stroke-width="{w}" stroke-linecap="round"/>' for k, w in ((1.3, 3), (1.52, 1.6)))
    light = math.degrees(math.atan2(gy - sy, gx - sx))
    out.append(f'<g transform="translate({gx} {gy})"><g transform="rotate(-14)">{ring(1)}</g><circle r="{gr}" fill="{t["bg"]}"/><circle r="{gr}" fill="{green}" opacity=".18"/>'
               f'<g transform="rotate({light:.0f})">{crescent(gr, green)}</g><circle r="{gr}" fill="none" stroke="{green}" stroke-width="3"/>'
               f'<g transform="translate(0 {-gr * .52:.1f})"><path transform="translate(-8 -8) scale(.667)" d="{ICONS["_lines"]["heart"]}" fill="{green}"/></g>'
               f'<g transform="rotate(-14)">{ring(0)}</g>' + text(0, 4, 13 if wide else 11.5, t["ink"], "Hobbies", "Display", "middle", t["bg"], 4) + "</g>")
    out += movers
    tx, ty = plan["title"]
    out.append(text(tx, ty, 21 if wide else 18, sea, "Areas of interest", "Display"))
    return "\n".join(out + ["</g></svg>\n"])


if __name__ == "__main__":
    for theme in THEMES:
        for layout in LAYOUTS:
            (ASSETS / f"overview-{layout}-{theme}.svg").write_text(universe(theme, layout), encoding="utf-8")
