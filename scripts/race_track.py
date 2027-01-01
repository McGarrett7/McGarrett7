"""Draw the Data stack as an animated race circuit (light and dark) into assets/. Run: python scripts/race_track.py

Every technology is one numbered turn; PIT holds the garage crew. Names must exist in scripts/icons.json.
The circuit has room for 26 turns (27 on phones) and 5 garages; more needs extra "slots" or "garages" in TRACKS.
"""
import math

from art_kit import ASSETS, ICONS, THEMES, escape, fonts, text

SECTORS = [
    ("Big data", "#e10600", ["NiFi", "Hadoop", "Spark", "Airflow", "Kafka", "Pentaho"]),
    ("Databases, storage", "#1e9bff", ["MySQL", "PostgreSQL", "SQL Server", "Oracle", "MongoDB", "MinIO", "Ceph"]),
    ("Programming, analysis, ML", "#f5c400", ["Python", "SQL", "R", "Java", "C++", "pandas", "NumPy", "SciPy", "Jupyter",
                                              "Tableau", "scikit-learn", "PyTorch", "PyG"]),
]
PIT = ("Pit crew: systems, tools", "#14b87a", ["Linux", "Ubuntu", "Docker", "Git", "Grafana"])
CARS = [("#e10600", "#ffffff"), ("#14a6f7", "#0b1f33"), ("#ff8000", "#1b1b1b"),
        ("#00b894", "#e8fff8"), ("#f3f4f6", "#e10600"), ("#8b5cf6", "#ffd43b")]

# Circuit corners as (x, y, radius), driven in this order. The first straight holds the start line.
TRACKS = {
    "wide": dict(
        size=(900, 926), width=34, line=345, drs=(0.30, 0.66),
        corners=[(84, 712, 52), (848, 712, 58), (848, 584, 54), (644, 572, 52), (644, 450, 52), (848, 440, 54),
                 (848, 318, 54), (644, 308, 56), (644, 150, 62), (462, 150, 62), (462, 560, 72), (286, 560, 72),
                 (286, 150, 72), (84, 150, 72)],
        slots=[(466, 648), (548, 648), (630, 648), (712, 648), (790, 648), (784, 516),
               (702, 516), (772, 384), (676, 384), (806, 244), (712, 244), (712, 162), (553, 214),
               (553, 292), (553, 370), (553, 448), (553, 526), (374, 648), (374, 476), (374, 394), (374, 312), (374, 230),
               (185, 222), (185, 336), (185, 450), (185, 564)],
        pit=dict(road=(160, 716, 766, 820), garages=[(300, 826), (405, 826), (510, 826), (615, 826), (720, 826)]), keys=(34, 900)),
    "tall": dict(
        size=(400, 1560), width=29, line=560, drs=None,
        corners=[(34, 1248, 40), (34, 150, 40), (366, 150, 58), (366, 272, 58), (104, 272, 58), (104, 394, 58),
                 (366, 394, 58), (366, 516, 58), (104, 516, 58), (104, 638, 58), (366, 638, 58), (366, 760, 58),
                 (104, 760, 58), (104, 882, 58), (366, 882, 58), (366, 1004, 58), (104, 1004, 58), (104, 1126, 58),
                 (366, 1126, 58), (366, 1248, 58)],
        slots=[(x, 204 + 122 * row) for row in range(9) for x in ((106, 196, 286) if row % 2 == 0 else (342, 256, 172))],
        pit=dict(road=(346, 1252, 1298, 54), garages=[(340, 1356), (270, 1356), (200, 1356), (130, 1356), (60, 1356)]), keys=(28, 1440)),
}
CYCLE = 31.0          # seconds for lights, race and return to the grid
LIGHTS_OUT = 5.2
FINISH = 29.2
LAPS = 2


class Circuit:
    """Closed circuit made of straights and true circular corners, so lanes can be offset exactly."""

    def __init__(self, corners):
        self.parts = []
        count, turns = len(corners), []
        for i, (x, y, radius) in enumerate(corners):
            px, py, _ = corners[i - 1]
            nx, ny, _ = corners[(i + 1) % count]
            u = self.unit(px, py, x, y)
            v = self.unit(x, y, nx, ny)
            cross = u[0] * v[1] - u[1] * v[0]
            angle = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1])))
            cut = radius * math.tan(angle / 2)
            turns.append(dict(u=u, v=v, side=1 if cross > 0 else -1, angle=angle, radius=radius,
                              start=(x - u[0] * cut, y - u[1] * cut), end=(x + v[0] * cut, y + v[1] * cut)))
        for i, turn in enumerate(turns):  # the straight after corner i, then corner i + 1
            after = turns[(i + 1) % count]
            self.parts.append(("line", turn["end"], after["start"], turn["v"]))
            self.parts.append(("arc", after))
        self.length = sum(self.size(part) for part in self.parts)

    @staticmethod
    def unit(ax, ay, bx, by):
        d = math.hypot(bx - ax, by - ay)
        return (bx - ax) / d, (by - ay) / d

    @staticmethod
    def size(part, offset=0.0):
        if part[0] == "line":
            return math.dist(part[1], part[2])
        return part[1]["angle"] * (part[1]["radius"] - offset * part[1]["side"])

    def at(self, distance, offset=0.0):
        """Point and heading at a centre-line distance, moved sideways by offset (right-hand side positive)."""
        distance %= self.length
        for part in self.parts:
            size = self.size(part)
            if distance <= size:
                break
            distance -= size
        if part[0] == "line":
            (x, y), u = part[1], part[3]
            return x + u[0] * distance - u[1] * offset, y + u[1] * distance + u[0] * offset, u
        turn = part[1]
        u, side, radius = turn["u"], turn["side"], turn["radius"]
        cx, cy = turn["start"][0] - u[1] * side * radius, turn["start"][1] + u[0] * side * radius
        a = distance / radius * side
        heading = (u[0] * math.cos(a) - u[1] * math.sin(a), u[0] * math.sin(a) + u[1] * math.cos(a))
        reach = radius - offset * side
        return cx + heading[1] * side * reach, cy - heading[0] * side * reach, heading

    def path(self, offset=0.0, laps=1):
        x, y, _ = self.at(0, offset)
        out, travelled = [f"M{x:.1f} {y:.1f}"], 0.0
        for part in self.parts * laps:
            travelled += self.size(part)
            x, y, _ = self.at(travelled - 1e-6, offset)
            if part[0] == "line":
                out.append(f"L{x:.1f} {y:.1f}")
            else:
                r = part[1]["radius"] - offset * part[1]["side"]
                out.append(f"A{r:.1f} {r:.1f} 0 0 {1 if part[1]['side'] > 0 else 0} {x:.1f} {y:.1f}")
        return "".join(out)

    def piece(self, start, end, offset=0.0, step=7.0):
        n = max(2, math.ceil((end - start) / step))
        return "M" + "L".join("{:.1f} {:.1f}".format(*self.at(start + (end - start) * i / n, offset)[:2]) for i in range(n + 1))

    def corners(self):
        travelled = 0.0
        for part in self.parts:
            size = self.size(part)
            if part[0] == "arc":
                yield travelled, travelled + size, part[1]
            travelled += size

    def lane_fraction(self, distance, offset, laps):
        """Convert a centre-line distance over several laps into a fraction of the offset lane's length."""
        lap_size = sum(self.size(p, offset) for p in self.parts)
        whole, rest = divmod(distance, self.length)
        covered = whole * lap_size
        for part in self.parts:
            size = self.size(part)
            if rest <= size:
                covered += self.size(part, offset) * rest / size
                break
            rest -= size
            covered += self.size(part, offset)
        return covered / (lap_size * laps)


def race_pace(circuit, start, duration, step=4.0):
    """Times and distances for a standing start, braking into corners and stopping back on the grid."""
    count = int(circuit.length * LAPS / step)
    step = circuit.length * LAPS / count
    limit = []
    corners = list(circuit.corners())
    for i in range(count + 1):
        place = (start + i * step) % circuit.length
        speed = 1.0
        for a, b, turn in corners:
            if a <= place <= b:
                speed = .34 + .0022 * turn["radius"]
        limit.append(speed)
    limit[0] = limit[-1] = .05
    for i in range(1, count + 1):
        limit[i] = min(limit[i], math.sqrt(limit[i - 1] ** 2 + .0042 * step))
    for i in range(count - 1, -1, -1):
        limit[i] = min(limit[i], math.sqrt(limit[i + 1] ** 2 + .0085 * step))
    clock = [0.0]
    for a, b in zip(limit, limit[1:]):
        clock.append(clock[-1] + 2 * step / (a + b))
    return [c / clock[-1] * duration for c in clock], [i * step for i in range(count + 1)]


def lookup(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    low, high = 0, len(xs) - 1
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (middle, high) if xs[middle] <= x else (low, middle)
    return ys[low] + (ys[high] - ys[low]) * (x - xs[low]) / (xs[high] - xs[low])


def car(body, accent, racing=True):
    """A single-seater seen from above, nose pointing right."""
    wheels = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="4.6" rx="1.4" fill="#07090c" stroke="#aeb6c0" stroke-width=".5"/>'
                     for x, y, w in ((-15, -9.6, 9), (-15, 5, 9), (7.5, -9, 7.5), (7.5, 4.4, 7.5)))
    slipstream = steps([(0, 0), (LIGHTS_OUT + .5, 1), (FINISH - 1.2, 0)], "opacity")
    wake = f'<g opacity="0">{slipstream}<path class="trail" d="M-20-4L-62 0L-20 4Z" fill="url(#trail)"/></g>' if racing else ""
    return (wake + wheels +
            f'<path d="M-12-5H10M-12 5H10" stroke="#9aa3ad" stroke-width="1"/>'
            f'<rect x="-21" y="-7.500" width="4.500" height="15" rx="1" fill="{body}"/>'
            f'<path d="M-18-2.500L-12-5.500Q-4-7.500 2-4.500L10-2L20-1.300V1.300L10 2L2 4.500Q-4 7.500-12 5.500L-18 2.500Z" fill="{body}"/>'
            f'<path d="M17-8.500Q21.500-8 21-3V3Q21.500 8 17 8.500Z" fill="{accent}" stroke="{body}" stroke-width="1"/>'
            f'<path d="M-16 0H-4" stroke="{accent}" stroke-width="2"/><ellipse cx="0" cy="0" rx="4.200" ry="2.700" fill="#07090c"/>'
            f'<circle cx="-.5" r="1.700" fill="{accent}"/>')


def steps(pairs, attribute):
    """Discrete SMIL animation from (second, value) pairs over the whole cycle."""
    return (f'<animate attributeName="{attribute}" calcMode="discrete" values="{";".join(str(v) for _, v in pairs)}" '
            f'keyTimes="{";".join(f"{s / CYCLE:.4f}" for s, _ in pairs)}" dur="{CYCLE}s" repeatCount="indefinite"/>')


def paint(icon, theme):
    if icon.get("line"):
        return f'fill="none" stroke="{icon[theme]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    return f'fill="{icon[theme]}"'


def pit_lane(t, theme, plan, road):
    """Service road beside the straight. One car visits every garage, stopping briefly at each."""
    title, color, items = PIT
    garages = plan["pit"]["garages"]
    if len(items) > len(garages):
        raise SystemExit(f"{len(items)} pit tools, but only {len(garages)} garages.")
    x0, y0, y1, x1 = plan["pit"]["road"]
    way = 1 if x1 > x0 else -1
    ramp = 74
    points = []
    for i in range(21):  # leave the track, run level, rejoin
        u = i / 20
        points.append((x0 + way * ramp * u, y0 + (y1 - y0) * (3 * u * u - 2 * u ** 3)))
    points += [(x1 - (x - x0), y) for x, y in reversed(points)]
    path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    lengths = [0.0]
    for a, b in zip(points, points[1:]):
        lengths.append(lengths[-1] + math.dist(a, b))
    total = lengths[-1]
    grass = "#dff1e2" if theme == "light" else "#10231a"
    out = [f'<path d="{path}" fill="none" stroke="{grass}" stroke-width="{road * .62 + 22}"/>',
           f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{road * .62 + 7}"/>',
           f'<path d="{path}" fill="none" stroke="#f4f6f8" stroke-width="{road * .62 + 2}"/>',
           f'<path d="{path}" fill="none" stroke="#454b54" stroke-width="{road * .62 - 1}"/>',
           f'<path d="{path}" fill="none" stroke="#9aa3ad" stroke-width="1" stroke-dasharray="4 8"/>']
    clock, where, speed, wait = 0.0, 0.0, 150, 2.1
    keys, stops = [(0.0, 0.0)], []
    level = abs(points[21][0] - points[20][0])
    reach = [(gx - points[20][0]) * way for gx, _ in garages]
    if min(reach) < 0 or max(reach) > level:  # garages wider than the level road: share its length evenly
        reach = [level * (i + .1) / (len(garages) - .8) for i in range(len(garages))]
    for place in reach[:len(items)]:
        target = lengths[20] + place
        clock += (target - where) / speed + .35
        stops.append(clock)
        keys.append((clock, target / total))
        clock += wait
        keys.append((clock, target / total))
        where = target
    clock += (total - where) / speed
    lap = clock + 1.5
    keys += [(clock, 1.0), (lap, 1.0)]
    top = y1 + road * .31 + 5
    for (x, y), name, stop in zip(garages, items, stops):
        icon = ICONS[name]
        box = f'd="M-27 {top - y:.1f}H27V20H-27Z"'
        glow = f'<animate attributeName="opacity" calcMode="discrete" values="0;1;0" keyTimes="0;{stop / lap:.4f};{(stop + wait) / lap:.4f}" dur="{lap:.2f}s" repeatCount="indefinite"/>'
        out.append(f'<g transform="translate({x} {y})"><path {box} fill="{t["tile"]}" stroke="{t["line"]}" stroke-width="1.500"/>'
                   f'<path {box} fill="{color}" fill-opacity=".25" stroke="{color}" stroke-width="3" opacity="0">{glow}</path>'
                   f'<path transform="translate(-12.500 -21) scale(1.042)" {paint(icon, theme)} d="{icon["path"]}"/>'
                   + text(0, 37, 14, t["ink"], name, "LabelBold", "middle") + "</g>")
    fade = f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.02;{clock / lap - .02:.3f};{clock / lap:.3f};1" dur="{lap:.2f}s" repeatCount="indefinite"/>'
    out.append(f'<g opacity="0">{fade}<animateMotion path="{path}" dur="{lap:.2f}s" repeatCount="indefinite" rotate="auto" calcMode="linear" '
               f'keyTimes="{";".join(f"{a / lap:.4f}" for a, _ in keys)}" keyPoints="{";".join(f"{b:.4f}" for _, b in keys)}"/><g transform="scale(.8)">{car("#ffd43b", "#111111", False)}</g></g>')
    return out


def draw(t, theme, layout):
    plan = TRACKS[layout]
    width, height = plan["size"]
    wide = layout == "wide"
    road = plan["width"]
    circuit = Circuit(plan["corners"])
    first = circuit.parts[0]
    line = plan["line"] - first[1][0] if wide else plan["line"]  # start line, as distance along the first straight
    names = [(name, color) for _, color, items in SECTORS for name in items]
    if len(names) > len(plan["slots"]):
        raise SystemExit(f"{len(names)} technologies, but the {layout} circuit has {len(plan['slots'])} turns.")

    # match every turn board with a nearby piece of road, keeping the driving order (shortest total distance)
    road_points = [line + 6 * i for i in range(1, int(circuit.length / 6))]
    spots = [circuit.at(d)[:2] for d in road_points]
    best, trail = [0.0] * len(spots), []
    for board, _ in zip(plan["slots"], names):
        lowest, source, row, came = math.inf, 0, [], []
        for k, spot in enumerate(spots):
            if best[k] < lowest:
                lowest, source = best[k], k
            row.append(lowest + math.dist(board, spot))
            came.append(source)
        best = row
        trail.append(came)
    k = min(range(len(spots)), key=best.__getitem__)
    marks = []
    for came in reversed(trail):
        marks.append(road_points[k])
        k = came[k]
    marks.reverse()
    borders, index = [line], 0
    for _, _, items in SECTORS[:-1]:
        index += len(items)
        borders.append((marks[index - 1] + marks[index]) / 2)
    borders.append(line + circuit.length)

    css = (fonts("Race", "Label", "LabelBold") + "@keyframes trail{0%,100%{opacity:.25}50%{opacity:.6}}.trail{animation:trail .22s linear infinite}"
           "@keyframes flag{0%,100%{transform:skewY(-7deg)}50%{transform:skewY(7deg)}}.flag{transform-box:fill-box;transform-origin:right center;animation:flag .7s ease-in-out infinite}"
           "@keyframes drs{to{stroke-dashoffset:-32}}.drs{animation:drs .8s linear infinite}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    label = "Race circuit. " + ". ".join(f"Sector {i + 1}, {title}: {', '.join(items)}" for i, (title, _, items) in enumerate(SECTORS)) + f". {PIT[0]}: {', '.join(PIT[2])}"
    squares = f'<rect width="5" height="5" fill="#fff"/><rect x="5" width="5" height="5" fill="#111"/><rect y="5" width="5" height="5" fill="#111"/><rect x="5" y="5" width="5" height="5" fill="#fff"/>'
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">',
           f"<style>{css}</style><defs>",
           f'<pattern id="check" width="10" height="10" patternUnits="userSpaceOnUse">{squares}</pattern>',
           '<linearGradient id="trail" gradientUnits="userSpaceOnUse" x1="-20" y1="0" x2="-62" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
           f'<clipPath id="frame"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12"/></clipPath>',
           f'<path id="lane0" d="{circuit.path(-road * .235, LAPS + 2)}"/><path id="lane1" d="{circuit.path(road * .235, LAPS + 2)}"/></defs>',
           f'<rect x=".75" y=".75" width="{width - 1.5}" height="{height - 1.5}" rx="12" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.5"/>',
           f'<g clip-path="url(#frame)"><rect width="{width}" height="10" fill="url(#check)"/></g>']

    out += pit_lane(t, theme, plan, road)

    # road: run-off, sector colour, white edge, asphalt, kerbs
    full = circuit.path() + "Z"
    grass = "#dff1e2" if theme == "light" else "#10231a"
    out.append(f'<path d="{full}" fill="none" stroke="{grass}" stroke-width="{road + 30}" stroke-linejoin="round"/>')
    for (a, b), (_, color, _) in zip(zip(borders, borders[1:]), SECTORS):
        out.append(f'<path d="{circuit.piece(a, b)}" fill="none" stroke="{color}" stroke-width="{road + 9}"/>')
    out.append(f'<path d="{full}" fill="none" stroke="#f4f6f8" stroke-width="{road + 2}"/>'
               f'<path d="{full}" fill="none" stroke="#33383f" stroke-width="{road - 1}"/>')
    for a, b, turn in circuit.corners():
        for offset in (road / 2 + 1.5, -road / 2 - 1.5):
            kerb = circuit.piece(a, b, offset, 4)
            out.append(f'<path d="{kerb}" fill="none" stroke="#fff" stroke-width="6"/><path d="{kerb}" fill="none" stroke="#e10600" stroke-width="6" stroke-dasharray="7 7"/>')
    out.append(f'<path d="{full}" fill="none" stroke="#565d66" stroke-width="1.5" stroke-dasharray="10 14"/>')

    # grid boxes, start line, flag and DRS zone
    gap = 29 if wide else 26
    grid = [line - 18 - gap * i for i in range(len(CARS))]
    for i, place in enumerate(grid):
        x, y, u = circuit.at(place + 20, (-1 if i % 2 == 0 else 1) * road * .235)
        angle = math.degrees(math.atan2(u[1], u[0]))
        out.append(f'<path transform="translate({x:.1f} {y:.1f}) rotate({angle:.1f})" d="M-7-6.500H0V6.500H-7" fill="none" stroke="#fff" stroke-width="1.500" opacity=".85"/>')
    x, y, u = circuit.at(line + 6)
    angle = math.degrees(math.atan2(u[1], u[0]))
    out.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:.1f})"><svg x="-5" y="{-road / 2}" width="10" height="{road}" viewBox="0 0 10 {road}"><rect width="10" height="{road}" fill="url(#check)"/></svg></g>')
    if wide:
        flag_x, flag_y, _ = circuit.at(line - 2, -road / 2 - 46)
        out.append(f'<path d="M{flag_x:.0f} {flag_y + 30:.0f}V{flag_y:.0f}" stroke="{t["ink"]}" stroke-width="2.5" stroke-linecap="round"/>'
                   f'<g class="flag"><svg x="{flag_x - 31:.0f}" y="{flag_y:.0f}" width="30" height="20" viewBox="0 0 30 20"><rect width="30" height="20" fill="url(#check)"/></svg></g>')
        a, b = (150 + (712 - 150) * part for part in plan["drs"])
        out.append(f'<path class="drs" d="M36 {a:.0f}V{b:.0f}" fill="none" stroke="#00b050" stroke-width="4" stroke-dasharray="20 12"/>'
                   f'<g transform="translate(25 {(a + b) / 2:.0f}) rotate(-90)">' + text(0, 0, 13, t["muted"], "DRS zone", "LabelBold", "middle") + "</g>")

    # race timing shared by cars, boards and the lap counter
    clock, distance = race_pace(circuit, grid[0], FINISH - LIGHTS_OUT - .5)

    def travelled(second, car_index=0):
        return lookup(clock, distance, second - LIGHTS_OUT - .07 * car_index)

    def moment(target):
        return LIGHTS_OUT + lookup(distance, clock, target)

    # turn boards
    for number, ((x, y), (name, color), mark) in enumerate(zip(plan["slots"], names, marks), 1):
        icon = ICONS[name]
        passes = [moment(mark - grid[0] + lap * circuit.length) for lap in range(LAPS)]
        flash = [(0, 0)]
        for second in passes:
            flash += [(second - .1, 1), (min(second + .75, CYCLE - .05), 0)]
        out.append(
            f'<g transform="translate({x} {y})"><rect x="-21" y="-27" width="42" height="42" rx="10" fill="{t["tile"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
            f'<rect x="-21" y="-27" width="42" height="42" rx="10" fill="{color}" fill-opacity=".28" stroke="{color}" stroke-width="3" opacity="0">{steps(flash, "opacity")}</rect>'
            f'<path transform="translate(-12.500 -18.500) scale(1.042)" {paint(icon, theme)} d="{icon["path"]}"/>'
            f'<circle cx="-20" cy="-26" r="9.500" fill="{color}" stroke="{t["bg"]}" stroke-width="2"/>'
            + text(-20, -22, 11.5, "#111111" if color == "#f5c400" else "#ffffff", str(number), "LabelBold", "middle")
            + text(0, 32, 14, t["ink"], name, "LabelBold", "middle", t["bg"], 4) + "</g>")

    # cars
    samples = [0.0] + [LIGHTS_OUT + i * .14 for i in range(int((FINISH - LIGHTS_OUT) / .14) + 1)] + [CYCLE]
    for i in reversed(range(len(CARS))):
        lane = i % 2
        offset = (-1 if lane == 0 else 1) * road * .235
        spots = []
        for second in samples:
            progress = min(max((second - LIGHTS_OUT) / (FINISH - LIGHTS_OUT), 0), 1)
            swing = (26 if lane else -26) * math.sin(progress * math.pi * 3) * math.sin(progress * math.pi)  # the lanes trade places
            spots.append(circuit.lane_fraction(grid[i] + circuit.length + travelled(second, i) + swing, offset, LAPS + 2))
        out.append(f'<g><animateMotion dur="{CYCLE}s" repeatCount="indefinite" rotate="auto" calcMode="linear" '
                   f'keyTimes="{";".join(f"{s / CYCLE:.4f}" for s in samples)}" keyPoints="{";".join(f"{v:.5f}" for v in spots)}">'
                   f'<mpath href="#lane{lane}"/></animateMotion><g transform="scale({1 if wide else .86})">{car(*CARS[i])}</g></g>')

    # header: title, start lights, lap counter
    out.append(text(24, 62 if wide else 48, 34 if wide else 29, t["sea"], "SONTUNG GRAND PRIX", "Race"))
    out.append(text(26, 84 if wide else 68, 15, t["muted"], f"{len(names) + len(PIT[2])} technologies, {len(SECTORS)} sectors, {LAPS} laps"))
    lx, ly = (430, 26) if wide else (22, 82)
    out.append(f'<rect x="{lx}" y="{ly}" width="172" height="{44 if wide else 34}" rx="8" fill="#14171b" stroke="#444c56"/>')
    for i in range(5):
        on = .9 + i * .8
        out.append(f'<circle cx="{lx + 22 + i * 32}" cy="{ly + (22 if wide else 17)}" r="{11 if wide else 10}" fill="#2b3036" stroke="#05070a" stroke-width="2">'
                   f'{steps([(0, "#2b3036"), (on, "#ff1e12"), (LIGHTS_OUT, "#2b3036")], "fill")}</circle>')
    lap_two = moment(circuit.length + line - grid[0])
    board = [("ON THE GRID", 0, LIGHTS_OUT), ("LIGHTS OUT!", LIGHTS_OUT, LIGHTS_OUT + 1.6), ("LAP 1/2", LIGHTS_OUT + 1.6, lap_two),
             ("LAP 2/2", lap_two, FINISH - 1.2), ("FINISH", FINISH - 1.2, CYCLE)]
    bx = width - 24 if wide else 376
    by = ly + (29 if wide else 23)
    for words, start, end in board:
        pairs = [(0, 1 if start == 0 else 0)] + ([(start, 1)] if start else []) + ([(end, 0)] if end < CYCLE else [])
        out.append(text(bx, by + 2, 26 if wide else 21, t["ink"], words, "Race", "end", extra=' opacity="0"').replace(">", ">" + steps(pairs, "opacity"), 1))

    # colour key
    kx, ky = plan["keys"]
    places = [(kx + dx, ky) for dx in (0, 128, 334, 594)] if wide else [(kx, ky + 27 * i) for i in range(4)]
    for (x, y), (title, color, _) in zip(places, SECTORS + [PIT]):
        out.append(f'<rect x="{x}" y="{y - 11}" width="26" height="13" rx="3" fill="{color}"/>'
                   + text(x + 33, y, 16, t["ink"], title, "Label"))
    return "\n".join(out + ["</svg>\n"])


if __name__ == "__main__":
    for theme, t in THEMES.items():
        for layout in TRACKS:
            (ASSETS / f"stack-{layout}-{theme}.svg").write_text(draw(t, theme, layout), encoding="utf-8")
