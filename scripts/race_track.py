"""Draw the Tech stack as an animated race on the Hanoi Street Circuit (light and dark) into assets/. Run: python scripts/race_track.py

Each sector holds one kind of technology and every technology is one turn; PIT holds the tools. Names must exist in scripts/icons.json.
Adding a name needs one more place in "slots" (or one more of the "garages") of the wide layout; the phone layout arranges itself.
"""
import math

from art_kit import ASSETS, ICONS, THEMES, escape, fonts, text

SECTORS = [
    ("Big data", "#e10600", ["NiFi", "Hadoop", "Spark", "Airflow", "Kafka", "Pentaho"]),
    ("Languages", "#f5c400", ["Python", "SQL", "R", "Java", "C++"]),
    ("Databases, storage", "#1e9bff", ["MySQL", "PostgreSQL", "Oracle", "MongoDB", "MinIO", "Ceph"]),
    ("Libraries", "#9b5cf6", ["pandas", "NumPy", "SciPy", "PyG", "PyTorch", "scikit-learn"]),
]
PIT = ("Tools", "#14b87a", ["Jupyter", "Git", "Tableau", "Linux", "Grafana", "Docker", "Ubuntu"])
CARS = [("#e10600", "#ffffff"), ("#14a6f7", "#0b1f33"), ("#ff8000", "#1b1b1b"),
        ("#00b894", "#e8fff8"), ("#f3f4f6", "#e10600"), ("#8b5cf6", "#ffd43b")]

# The Hanoi Street Circuit around My Dinh stadium: corners (x, y, radius) in driving order, read off the published map of its 22 turns.
# The two long arms are drawn a little wider apart than in reality, so that both directions stay visible.
# The first straight, from turn 22 to turn 1, holds the start line.
HANOI = [(592, 70, 22), (714, 612, 14), (757, 532, 30), (826, 556, 55), (828, 636, 55), (783, 690, 16), (722, 636, 34), (682, 680, 45),
         (68, 812, 10), (48, 778, 12), (8, 800, 32), (4, 880, 34), (66, 900, 26), (92, 850, 34), (735, 718, 150), (950, 788, 300), (1100, 870, 300),
         (1222, 960, 14), (1205, 880, 34), (1060, 768, 250), (900, 722, 10), (920, 650, 60), (920, 606, 80), (948, 550, 22), (914, 500, 50),
         (912, 450, 40), (805, 390, 50), (835, 255, 45), (728, 200, 45), (700, 95, 40)]


def hanoi(left, top, across, down):
    """HANOI placed in a picture, with one scale across and one down."""
    return [(left + x * across, top + y * down, r * across) for x, y, r in HANOI]


# slots: one place per technology, grouped by sector in the same order as SECTORS
# pit: where the lane leaves and joins the start straight, distance to the first garage and between garages
TRACKS = {
    "wide": dict(
        size=(900, 690), width=18, line=235, corners=hanoi(14, -22, .7, .72),
        slots=[(414 - 67 * i, 410 + 14 * i) for i in range(6)] + [(150 + 76 * i, 636) for i in range(5)] +
              [(x, y) for y in (456, 380) for x in (862, 794, 726)] + [(x, y) for y in (205, 128) for x in (836, 758, 680)],
        pit=dict(ends=(14, 366), garages=(54, 39)), keys=(30, 130), lights=(30, 50, 1)),
    "tall": dict(size=(400, 782), width=10, line=105, corners=hanoi(10, -8, .31, .33), rows=(370, 92), lights=(14, 22, .7)),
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


def pit_lane(t, theme, circuit, plan, road):
    """Service road beside the start straight. One car visits every garage, stopping briefly at each."""
    title, color, items = PIT
    enter, leave = plan["pit"]["ends"]
    first, step = plan["pit"]["garages"]
    ramp, away = 50, 36
    (x0, y0), _, u = circuit.parts[0][1:]

    def beside(along, distance):
        return x0 + u[0] * along - u[1] * distance, y0 + u[1] * along + u[0] * distance

    if first + step * (len(items) - 1) > leave - ramp:
        raise SystemExit(f"{len(items)} pit tools are too many for the pit lane.")
    points = []
    for i in range(21):  # leave the track and run beside it, then the same backwards
        k = i / 20
        points.append((enter + ramp * k, away * (3 * k * k - 2 * k ** 3)))
    points += [(enter + leave - along, distance) for along, distance in reversed(points)]
    points = [beside(*point) for point in points]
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
    for i in range(len(items)):
        target = lengths[20] + first + step * i - enter - ramp
        clock += (target - where) / speed + .35
        stops.append(clock)
        keys.append((clock, target / total))
        clock += wait
        keys.append((clock, target / total))
        where = target
    clock += (total - where) / speed
    lap = clock + 1.5
    keys += [(clock, 1.0), (lap, 1.0)]
    for i, (name, stop) in enumerate(zip(items, stops)):
        x, y = beside(first + step * i, away + road * .31 + 27)
        icon = ICONS[name]
        box = 'x="-19" y="-18.500" width="42" height="37" rx="6"'
        glow = f'<animate attributeName="opacity" calcMode="discrete" values="0;1;0" keyTimes="0;{stop / lap:.4f};{(stop + wait) / lap:.4f}" dur="{lap:.2f}s" repeatCount="indefinite"/>'
        out.append(f'<g transform="translate({x:.1f} {y:.1f})"><rect {box} fill="{t["tile"]}" stroke="{color}" stroke-width="1.800"/>'
                   f'<rect {box} fill="{color}" fill-opacity=".25" stroke="{color}" stroke-width="3" opacity="0">{glow}</rect>'
                   f'<path transform="translate(-10 -12)" {paint(icon, theme)} d="{icon["path"]}"/>'
                   + text(-27, 5, 14, t["ink"], name, "LabelBold", "end") + "</g>")
    fade = f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.02;{clock / lap - .02:.3f};{clock / lap:.3f};1" dur="{lap:.2f}s" repeatCount="indefinite"/>'
    out.append(f'<g opacity="0">{fade}<animateMotion path="{path}" dur="{lap:.2f}s" repeatCount="indefinite" rotate="auto" calcMode="linear" '
               f'keyTimes="{";".join(f"{a / lap:.4f}" for a, _ in keys)}" keyPoints="{";".join(f"{b:.4f}" for _, b in keys)}"/><g transform="scale(.6)">{car("#ffd43b", "#111111", False)}</g></g>')
    return out


def tile(x, y, name, color, flash, size, t, theme):
    """Board with the icon and name of one technology; flash is the animation that lights it when the leader passes."""
    icon = ICONS[name]
    light = f'<rect x="-21" y="-27" width="42" height="42" rx="10" fill="{color}" fill-opacity=".28" stroke="{color}" stroke-width="3" opacity="0">{flash}</rect>' if flash else ""
    return (f'<g transform="translate({x} {y})"><rect x="-21" y="-27" width="42" height="42" rx="10" fill="{t["tile"]}" stroke="{color}" stroke-width="1.8"/>{light}'
            f'<path transform="translate(-12.500 -18.500) scale(1.042)" {paint(icon, theme)} d="{icon["path"]}"/>' + text(0, 32, size, t["ink"], name, "LabelBold", "middle") + "</g>")


def nearest_road(circuit, line, slots, names):
    """Match every board with a nearby piece of road, keeping the driving order (shortest total distance)."""
    if len(names) > len(slots):
        raise SystemExit(f"{len(names)} technologies, but the circuit has {len(slots)} places.")
    road_points = [line + 6 * i for i in range(1, int(circuit.length / 6))]
    spots = [circuit.at(d)[:2] for d in road_points]
    best, trail = [0.0] * len(spots), []
    for board, _ in zip(slots, names):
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
    return marks[::-1]


def draw(t, theme, layout):
    plan = TRACKS[layout]
    width, height = plan["size"]
    wide = layout == "wide"
    road = plan["width"]
    circuit = Circuit(plan["corners"])
    line = plan["line"]  # start line, as distance along the first straight
    names = [(name, color) for _, color, items in SECTORS for name in items]
    if wide:
        slots, marks = plan["slots"], nearest_road(circuit, line, plan["slots"], names)
    else:  # phones: the circuit on top, one row of boards per sector below it
        first, step = plan["rows"]
        slots = [(200 + 64 * (i - (len(items) - 1) / 2), first + step * row) for row, (_, _, items) in enumerate(SECTORS) for i in range(len(items))]
        marks = [line + circuit.length * (i + .5) / len(names) for i in range(len(names))]
    borders, index = [line], 0
    for _, _, items in SECTORS[:-1]:
        index += len(items)
        borders.append((marks[index - 1] + marks[index]) / 2)
    borders.append(line + circuit.length)

    css = (fonts("Label", "LabelBold") + "@keyframes trail{0%,100%{opacity:.25}50%{opacity:.6}}.trail{animation:trail .22s linear infinite}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    label = "Race circuit. " + ". ".join(f"Sector {i + 1}, {title}: {', '.join(items)}" for i, (title, _, items) in enumerate(SECTORS)) + f". {PIT[0]}: {', '.join(PIT[2])}"
    squares = f'<rect width="5" height="5" fill="#fff"/><rect x="5" width="5" height="5" fill="#111"/><rect y="5" width="5" height="5" fill="#111"/><rect x="5" y="5" width="5" height="5" fill="#fff"/>'
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">',
           f"<style>{css}</style><defs>",
           f'<pattern id="check" width="10" height="10" patternUnits="userSpaceOnUse">{squares}</pattern>',
           '<linearGradient id="trail" gradientUnits="userSpaceOnUse" x1="-20" y1="0" x2="-62" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
           f'<path id="lane0" d="{circuit.path(-road * .235, LAPS + 2)}"/><path id="lane1" d="{circuit.path(road * .235, LAPS + 2)}"/></defs>',
           ]

    if wide:
        out += pit_lane(t, theme, circuit, plan, road)

    # road: run-off, sector colour, white edge, asphalt, kerbs
    full = circuit.path() + "Z"
    grass = "#dff1e2" if theme == "light" else "#10231a"
    out.append(f'<path d="{full}" fill="none" stroke="{grass}" stroke-width="{road * 2.1:.0f}" stroke-linejoin="round"/>')
    for (a, b), (_, color, _) in zip(zip(borders, borders[1:]), SECTORS):
        out.append(f'<path d="{circuit.piece(a, b)}" fill="none" stroke="{color}" stroke-width="{road + (8 if wide else 5)}"/>')
    out.append(f'<path d="{full}" fill="none" stroke="#f4f6f8" stroke-width="{road + 2}"/>'
               f'<path d="{full}" fill="none" stroke="#33383f" stroke-width="{road - 1}"/>')
    kerbs = 4.5 if wide else 2.5
    for a, b, turn in circuit.corners():
        if turn["angle"] < .6:  # the gentle bends have no kerbs
            continue
        for offset in (road / 2 + 1.5, -road / 2 - 1.5):
            kerb = circuit.piece(a, b, offset, 3)
            out.append(f'<path d="{kerb}" fill="none" stroke="#fff" stroke-width="{kerbs}"/><path d="{kerb}" fill="none" stroke="#e10600" stroke-width="{kerbs}" stroke-dasharray="{kerbs + 1} {kerbs + 1}"/>')
    out.append(f'<path d="{full}" fill="none" stroke="#565d66" stroke-width="1.5" stroke-dasharray="10 14"/>')

    # grid boxes and start line
    gap = 23 if wide else 12
    grid = [line - gap * (i + .65) for i in range(len(CARS))]
    for i, place in enumerate(grid):
        x, y, u = circuit.at(place + (14 if wide else 8), (-1 if i % 2 == 0 else 1) * road * .235)
        angle = math.degrees(math.atan2(u[1], u[0]))
        out.append(f'<path transform="translate({x:.1f} {y:.1f}) rotate({angle:.1f}) scale({road / 30:.2f})" d="M-7-6.500H0V6.500H-7" fill="none" stroke="#fff" stroke-width="1.500" opacity=".85"/>')
    x, y, u = circuit.at(line + 6)
    angle = math.degrees(math.atan2(u[1], u[0]))
    out.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:.1f})"><svg x="-5" y="{-road / 2}" width="10" height="{road}" viewBox="0 0 10 {road}"><rect width="10" height="{road}" fill="url(#check)"/></svg></g>')

    # race timing shared by cars and boards
    clock, distance = race_pace(circuit, grid[0], FINISH - LIGHTS_OUT - .5)

    def travelled(second, car_index=0):
        return lookup(clock, distance, second - LIGHTS_OUT - .07 * car_index)

    def moment(target):
        return LIGHTS_OUT + lookup(distance, clock, target)

    # turn boards
    for (x, y), (name, color), mark in zip(slots, names, marks):
        passes = [moment(mark - grid[0] + lap * circuit.length) for lap in range(LAPS)]
        flash = [(0, 0)]
        for second in passes:
            flash += [(second - .1, 1), (min(second + .75, CYCLE - .05), 0)]
        out.append(tile(x, y, name, color, steps(flash, "opacity"), 14 if wide else 12.5, t, theme))

    # cars
    samples = [0.0] + [LIGHTS_OUT + i * .14 for i in range(int((FINISH - LIGHTS_OUT) / .14) + 1)] + [CYCLE]
    for i in reversed(range(len(CARS))):
        lane = i % 2
        offset = (-1 if lane == 0 else 1) * road * .235
        spots = []
        for second in samples:
            progress = min(max((second - LIGHTS_OUT) / (FINISH - LIGHTS_OUT), 0), 1)
            swing = (gap if lane else -gap) * math.sin(progress * math.pi * 3) * math.sin(progress * math.pi)  # the lanes trade places
            spots.append(circuit.lane_fraction(grid[i] + circuit.length + travelled(second, i) + swing, offset, LAPS + 2))
        out.append(f'<g><animateMotion dur="{CYCLE}s" repeatCount="indefinite" rotate="auto" calcMode="linear" '
                   f'keyTimes="{";".join(f"{s / CYCLE:.4f}" for s in samples)}" keyPoints="{";".join(f"{v:.5f}" for v in spots)}">'
                   f'<mpath href="#lane{lane}"/></animateMotion><g transform="scale({.66 if wide else .4})">{car(*CARS[i])}</g></g>')

    # header: start lights
    lx, ly, scale = plan["lights"]
    out.append(f'<g transform="translate({lx} {ly}) scale({scale})"><rect width="172" height="38" rx="8" fill="#14171b" stroke="#444c56"/>')
    for i in range(5):
        on = .9 + i * .8
        out.append(f'<circle cx="{22 + i * 32}" cy="19" r="11" fill="#2b3036" stroke="#05070a" stroke-width="2">'
                   f'{steps([(0, "#2b3036"), (on, "#ff1e12"), (LIGHTS_OUT, "#2b3036")], "fill")}</circle>')
    out.append("</g>")

    # colour key, or on phones the titles of the rows
    if wide:
        places = [(plan["keys"][0], plan["keys"][1] + 27 * i) for i in range(len(SECTORS) + 1)]
    else:
        places = [(12, first + step * i - 38) for i in range(len(SECTORS) + 1)]
        for i, name in enumerate(PIT[2]):
            out.append(tile(200 + 55 * (i - (len(PIT[2]) - 1) / 2), first + step * len(SECTORS), name, PIT[1], "", 12.5, t, theme))
    for (x, y), (title, color, _) in zip(places, SECTORS + [PIT]):
        out.append(f'<rect x="{x}" y="{y - 11}" width="26" height="13" rx="3" fill="{color}"/>'
                   + text(x + 33, y, 16 if wide else 15, t["ink"], title, "Label"))
    return "\n".join(out + ["</svg>\n"])


if __name__ == "__main__":
    for theme, t in THEMES.items():
        for layout in TRACKS:
            (ASSETS / f"stack-{layout}-{theme}.svg").write_text(draw(t, theme, layout), encoding="utf-8")
