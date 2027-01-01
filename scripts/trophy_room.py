"""Draw the profile trophies as a trophy room in flat line art, with football, volleyball, tennis, badminton and pickleball. Used by profile_cards.py; standard library only.

Results, grades and their goals come from podium.py, so both designs always show the same numbers.
"""
import math

from art_kit import ICONS, THEMES, escape, fonts, text
from podium import GRADES, ICON, results

COLORS = {"light": dict(gold="#b27a00", silver="#6b7885", bronze="#b0622b", red="#c0392f"), "dark": dict(gold="#e8b93c", silver="#aab6c2", bronze="#d58a55", red="#e0675d")}
LAYOUTS = {
    "wide": dict(width=900, crop=18, cabinet=(206, 694, 28), first=(146, 158, (.86, .76, .76)), others=(136, 5, 95, .45),
                 shirt=(72, 142, .82), board=(796, 104, .74), rack=(104, None), pennant=(160, 76, .6), rackets=(796, None, 1), pickleball=(834, 222, -82, .84, (4, -28))),
    "tall": dict(width=400, crop=46, cabinet=(14, 386, 346), first=(172, 118, (.86, .74, .78)), others=(160, 3, 118, .56),
                 shirt=(74, 136, .82), board=(326, 136, .74), rack=(112, 300), pennant=(200, 66, .66), rackets=(306, 330, .74), pickleball=(212, 328, 8, .8, (20, -122))),
}


def mix(back, color, amount):
    """Solid tint, so shapes hide whatever is behind them."""
    a, b = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (back, color))
    return "#" + "".join(f"{round(x + (y - x) * amount):02x}" for x, y in zip(a, b))


def sign(name, x, y, size, color):
    return (f'<path transform="translate({x - size / 2:.1f} {y - size / 2:.1f}) scale({size / 24:.3f})" d="{ICONS["_lines"][ICON[name]]}" '
            f'fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')


def football(radius, color, back, key, seconds):
    """Outlined football centred on (0, 0), rolling slowly."""
    def spot(angle, distance):
        a = math.radians(angle)
        return f"{distance * radius * math.sin(a):.1f} {-distance * radius * math.cos(a):.1f}"

    def patch(angle, distance, turn):
        cx, cy = distance * radius * math.sin(math.radians(angle)), -distance * radius * math.cos(math.radians(angle))
        return "M" + "L".join(f"{cx + .34 * radius * math.sin(math.radians(turn + 72 * i)):.1f} {cy - .34 * radius * math.cos(math.radians(turn + 72 * i)):.1f}" for i in range(5)) + "Z"
    patches = patch(0, 0, 0) + "".join(patch(72 * i, .98, 72 * i + 180) for i in range(5))
    seams = "".join(f"M{spot(72 * i, .34)}L{spot(72 * i, .64)}M{spot(72 * i + 36, .74)}L{spot(72 * i, .64)}M{spot(72 * i + 36, .74)}L{spot(72 * i + 72, .64)}M{spot(72 * i + 36, .74)}L{spot(72 * i + 36, 1)}" for i in range(5))
    return (f'<clipPath id="{key}"><circle r="{radius}"/></clipPath><circle r="{radius}" fill="{back}"/><g clip-path="url(#{key})"><g>'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{seconds}s" repeatCount="indefinite"/>'
            f'<path d="{patches}" fill="{mix(back, color, .3)}"/><path d="{patches}{seams}"/></g></g><circle r="{radius}"/>')


def ball(sport, radius, color, back, key, seconds, weight=2):
    """Outlined ball centred on (0, 0): "football", "volleyball" or "tennis"."""
    if sport == "football":
        return football(radius, color, back, key, seconds)
    k = radius / 9
    return (f'<circle r="{radius}" fill="{mix(back, color, .16)}"/><g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{seconds}s" repeatCount="indefinite"/>'
            f'<path transform="scale({k:.3f}) translate(-12 -12)" d="{ICONS["_lines"][sport]}" stroke-width="{weight / k:.3f}"/></g>')


def shuttlecock(color, back):
    """Shuttlecock about 46 units high, cork at the bottom, centred on (0, 0)."""
    return (f'<path d="M-7 11L-19-20Q-15-25-11-20Q-7-26-3.500-21Q0-26 3.500-21Q7-26 11-20Q15-25 19-20L7 11Z" fill="{back}"/><path d="M-3 11L-7-22M3 11L7-22M-13-4H13M-10 4H10"/>'
            f'<path d="M-8 11H8V15A8 8 0 0 1-8 15Z" fill="{mix(back, color, .3)}"/>')


def trophy(kind, color, name, key, back, scale):
    """One outlined trophy, about 150 units high, standing on (0, 0): "cup", "lidded", "shield", "football", "volleyball", "tennis" or "badminton"."""
    tint = mix(back, color, .16)
    base = f'<path d="M-28 0V-13H28V0ZM-20-13V-20H20V-13" fill="{tint}"/>'
    if kind == "cup":
        art = (f'<path d="M-42-122C-76-142-78-88-29-74M42-122C76-142 78-88 29-74"/>'
               f'<path d="M-44-138H44C44-96 28-66 8-56V-42C9-32 14-25 20-20H-20C-14-25-9-32-8-42V-56C-28-66-44-96-44-138Z" fill="{tint}"/><path d="M-50-138H50M-12-50H12"/>')
        mark = (-106, 34)
    elif kind == "lidded":
        art = (f'<path d="M-29-102C-54-106-52-70-20-66M29-102C54-106 52-70 20-66"/>'
               f'<path d="M-30-112H30C30-80 21-62 7-52V-40C8-32 13-25 20-20H-20C-13-25-8-32-7-40V-52C-21-62-30-80-30-112Z" fill="{tint}"/>'
               f'<path d="M-30-112C-28-132-12-136 0-136C12-136 28-132 30-112Z" fill="{tint}"/><circle cy="-142" r="5.500" fill="{tint}"/><path d="M-36-112H36"/>')
        mark = (-89, 28)
    elif kind == "shield":
        art = (f'<path d="M-16-42L-24-20H24L16-42" fill="{tint}"/><path d="M0-144C14-136 28-134 42-136V-88C42-58 22-40 0-30C-22-40-42-58-42-88V-136C-28-134-14-136 0-144Z" fill="{tint}"/>'
               f'<path d="M0-132C11-127 22-125 32-126V-88C32-65 17-50 0-42C-17-50-32-65-32-88V-126C-22-125-11-127 0-132Z" stroke-opacity=".5"/>')
        mark = (-90, 34)
    else:  # the sport itself on a column
        top = f'<g transform="translate(0 -110) scale(1.15)">{shuttlecock(color, back)}</g>' if kind == "badminton" else f'<g transform="translate(0 -117)">{ball(kind, 30, color, back, key, 24, 2 / scale)}</g>'
        art = f'<path d="M-15-86C-6-74-10-60-14-48C-18-36-20-28-22-20H22C20-28 18-36 14-48C10-60 6-74 15-86Z" fill="{tint}"/><path d="M-20-86H20"/>{top}'
        mark = (-46, 20)
    return f'<g fill="none" stroke="{color}" stroke-width="{2 / scale:.2f}" stroke-linejoin="round" stroke-linecap="round">{art}{base}{sign(name, 0, *mark, color)}</g>'


def caption(x, y, item, color, t, big):
    name, value, note, grade, progress = item
    bar = 84 if big else 64
    return (text(round(x, 1), y, 16 if big else 13.5, t["ink"], name, "LabelBold", "middle")
            + text(round(x, 1), y + 17, 13 if big else 12.5, t["muted"], f"{value:,} {note}", "Label", "middle")
            + text(round(x, 1), y + 34, 13 if big else 12.5, color, f"Grade {GRADES[grade]}", "LabelBold", "middle")
            + f'<path d="M{x - bar / 2:.1f} {y + 43}h{bar}" stroke="{t["line"]}" stroke-width="3" stroke-linecap="round"/>'
              f'<path d="M{x - bar / 2:.1f} {y + 43}h{max(.1, bar * progress):.1f}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')


def shirt(x, y, scale, t, color):
    tint = mix(t["bg"], color, .2)
    return (f'<g transform="translate({x} {y}) scale({scale})"><g class="hang" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">'
            f'<path d="M0-66V-72C0-78 8-78 8-84C8-91-4-91-4-84" stroke="{t["muted"]}"/><path d="M-22-56L0-66L22-56" stroke="{t["muted"]}"/>'
            f'<path d="M-20-58L-46-47L-62-10L-42-2L-35-17V58H35V-17L42-2L62-10L46-47L20-58Q0-42-20-58Z" fill="{tint}"/><path d="M-25-56Q0-34 25-56M-59-17L-39-9M59-17L39-9M-35 50H35"/></g>'
            f'<g class="hang">' + text(0, -20, 12.5, color, "SONTUNG", "LabelBold", "middle") + text(0, 31, 46, color, "20", "Race", "middle") + "</g></g>")


def tactics(x, y, scale, t):
    """Tactics board: one move from the back line to the goal, over and over."""
    ours = [(0, 62), (-42, 38), (-15, 44), (15, 44), (42, 38), (-26, 12), (0, 18), (26, 12), (-38, -28), (0, -40), (38, -28)]
    theirs = [(-30, -56), (30, -58), (-12, -22), (18, -8), (0, -68)]
    move = "M15 44L0 18L-26 12L-38-28L0-40L3-74"
    return (f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<rect x="-66" y="-84" width="132" height="168" rx="6" stroke="{t["muted"]}"/>'
            f'<path d="M-56-76H56V76H-56ZM-56 0H56M-24-76V-54H24V-76M-24 76V54H24V76M-16 0A16 16 0 0 0 16 0A16 16 0 0 0-16 0" stroke="{t["line"]}" stroke-width="1.500"/>'
            f'<path d="{move}" stroke="{t["sea"]}" stroke-width="1.500" stroke-dasharray="4 5"/>'
            + "".join(f'<path d="M{px - 3.5} {py - 3.5}l7 7m0-7l-7 7" stroke="{t["muted"]}"/>' for px, py in theirs)
            + "".join(f'<circle cx="{px}" cy="{py}" r="4.500" fill="{mix(t["bg"], t["sea"], .25)}" stroke="{t["sea"]}" stroke-width="1.800"/>' for px, py in ours)
            + f'<circle r="3.400" fill="{t["ink"]}"><animateMotion path="{move}" dur="7s" keyPoints="0;.17;.17;.33;.33;.6;.6;.8;.8;1;1" keyTimes="0;.09;.16;.25;.32;.45;.52;.62;.7;.8;1" calcMode="linear" repeatCount="indefinite"/></circle></g>')


def pennant(x, y, scale, year, t):
    """Club pennant with the year the GitHub account was opened."""
    sea, tint = t["sea"], mix(t["bg"], t["sea"], .16)
    return (f'<g transform="translate({x} {y}) scale({scale})"><g fill="none" stroke="{sea}" stroke-width="2.400" stroke-linejoin="round" stroke-linecap="round">'
            f'<path d="M-58 12L0-10L58 12" stroke="{t["muted"]}"/><circle cy="-12" r="3" stroke="{t["muted"]}"/></g><g class="sway"><g fill="none" stroke="{sea}" stroke-width="2.400" stroke-linejoin="round" stroke-linecap="round">'
            f'<path d="M-56 14H56L0 176Z" fill="{tint}"/><path d="M-66 12H66"/>'
            f'<path transform="translate(0 30)" d="M0 24C7 29 14 30 20 29V47C20 60 10 68 0 73C-10 68-20 60-20 47V29C-14 30-7 29 0 24Z" fill="{t["bg"]}"/></g>'
            + text(0, 42, 25, sea, year, "LabelBold", "middle") + text(0, 87, 25, sea, "S", "Race", "middle") + "</g></g>")


def racket(sport, color, back, key):
    """Outlined racket, grip at (0, 0), head upwards."""
    rx, ry, cy, neck = (27, 34, -116, -58) if sport == "tennis" else (20, 26, -132, -106)
    strings = "".join(f"M{x} {cy - ry}V{cy + ry}" for x in range(-21, 22, 7)) + "".join(f"M{-rx} {y}H{rx}" for y in range(cy - 28, cy + 29, 7))
    throat = f"M-17 {cy + 27}L-3 {neck}M17 {cy + 27}L3 {neck}M-3 {neck}V-36M3 {neck}V-36" if sport == "tennis" else f"M0 {neck}V-36"
    return (f'<ellipse cy="{cy}" rx="{rx}" ry="{ry}" fill="{back}"/><clipPath id="{key}"><ellipse cy="{cy}" rx="{rx}" ry="{ry}"/></clipPath><path clip-path="url(#{key})" d="{strings}" stroke-width="1" stroke-opacity=".55"/>'
            f'<ellipse cy="{cy}" rx="{rx}" ry="{ry}"/><path d="{throat}"/><path d="M-4.500-38H4.500V0H-4.500Z" fill="{mix(back, color, .3)}"/><path d="M-4.500-28L4.500-32M-4.500-18L4.500-22M-4.500-8L4.500-12" stroke-width="1.400"/>')


def rackets(x, y, scale, t, colors):
    """Tennis and badminton rackets leaning on each other, a shuttlecock hopping between them and a tennis ball bouncing beside."""
    line = 'fill="none" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"'
    return (f'<g transform="translate({x} {y}) scale({scale})" {line}><g transform="translate(34 0) rotate(-35)" stroke="{t["muted"]}">{racket("badminton", t["muted"], t["bg"], "net1")}</g>'
            f'<g transform="translate(-30 0) rotate(34)" stroke="{t["sea"]}">{racket("tennis", t["sea"], t["bg"], "net2")}</g>'
            f'<g transform="translate(-3 -136) rotate(8) scale(.7)" stroke="{t["ink"]}" stroke-width="2.600"><g class="hop">{shuttlecock(t["ink"], t["bg"])}</g></g>'
            f'<g transform="translate(62 -14)"><g class="hop" stroke="{colors["gold"]}">{ball("tennis", 13, colors["gold"], t["bg"], "court", 9)}</g></g></g>')


def pickleball(x, y, turn, scale, ball_at, t, colors):
    """Pickleball paddle with its grip at (x, y), and a bouncing ball with holes at ball_at, measured from the grip."""
    red, gold = colors["red"], colors["gold"]
    holes = "".join(f'<circle cx="{a}" cy="{b}" r="1.500" fill="{gold}" stroke="none"/>' for a, b in ((0, 0), (-5.5, -2), (5.5, 2), (-2, 5.5), (2, -5.5)))
    return (f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke-width="2.200" stroke-linejoin="round" stroke-linecap="round"><g transform="rotate({turn})" stroke="{red}">'
            f'<path d="M-5-32C-7-40-25-42-25-56V-88Q-25-102-11-102H11Q25-102 25-88V-56C25-42 7-40 5-32Z" fill="{mix(t["bg"], red, .16)}"/>'
            f'<path d="M-19-58V-86Q-19-96-9-96H9Q19-96 19-86V-58" stroke-width="1.400" stroke-opacity=".6"/>'
            f'<path d="M-5-32H5V0H-5Z" fill="{mix(t["bg"], red, .3)}"/><path d="M-5-22L5-26M-5-13L5-17M-5-4L5-8" stroke-width="1.400"/></g>'
            f'<g transform="translate({ball_at[0]} {ball_at[1]})"><g class="hop" stroke="{gold}"><circle r="10.500" fill="{mix(t["bg"], gold, .2)}"/>{holes}</g></g></g>')


def rack(x, y, floor, t, colors):
    """Football and volleyball on a stand (or wall shelf), a plain supporter's scarf over the edge."""
    line = 'fill="none" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"'
    top, red = y or floor - 74, colors["red"]
    legs = f"M{x - 76} {top}H{x + 76}" + (f"M{x - 76} {top + 22}L{x - 62} {top}M{x + 76} {top + 22}L{x + 62} {top}" if y else f"M{x - 62} {top}V{floor}M{x + 62} {top}V{floor}M{x - 62} {top + 52}H{x + 62}")
    cloth = mix(t["bg"], red, .3)
    size = 30 if y else 46
    scarf = (f'<g transform="translate({x + 22} {top})" stroke="{red}"><path d="M0-2H20V{size}H0Z" fill="{cloth}"/><path d="M0 {size * .3:.1f}H20V{size * .5:.1f}H0ZM0 {size * .7:.1f}H20V{size * .86:.1f}H0Z" fill="{t["bg"]}"/>'
             f'<path d="M2 {size}v7M7.300 {size}v7M12.600 {size}v7M18 {size}v7"/></g>')
    return (f'<g {line}><path d="{legs}" stroke="{t["muted"]}"/><g transform="translate({x - 35} {top - 35})" stroke="{t["sea"]}">{ball("football", 34, t["sea"], t["bg"], "match", 26)}</g>'
            f'<g transform="translate({x + 35} {top - 35})" stroke="{t["sea"]}">{ball("volleyball", 34, t["sea"], t["bg"], "volley", 32)}</g>'
            f'{scarf}</g>')


def trophy_room(theme, layout, user):
    plan, t, metal, wide = LAYOUTS[layout], THEMES[theme], COLORS[theme], layout == "wide"
    ranked = results(user)
    best, others = ranked[:3], ranked[3:]
    width, middle = plan["width"], plan["width"] / 2
    left, right, top = plan["cabinet"]
    drop, step, scales = plan["first"]
    gap, columns, cell, small = plan["others"]
    shelves = [top + drop] + [top + drop + gap * (i + 1) for i in range(max(wide, -(-len(others) // columns)))]  # the wide room always has two shelves
    bottom = shelves[-1] + 74
    floor, height = bottom + 24, bottom + 48
    css = (fonts("Race", "Label", "LabelBold") +
           "@keyframes sway{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}.sway{animation:sway 5s ease-in-out infinite}"
           "@keyframes hang{0%,100%{transform:rotate(1.5deg)}50%{transform:rotate(-1.5deg)}}.hang{transform-origin:0 -84px;animation:hang 6s ease-in-out infinite}"
           "@keyframes hop{0%,55%,100%{transform:none}75%{transform:translateY(-16px)}}.hop{animation:hop 3.4s ease-in-out infinite}"
           "@keyframes twinkle{0%,65%,100%{transform:scale(0)}82%{transform:scale(1)}}.twinkle{animation:twinkle 4s ease-in-out infinite}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}.twinkle{display:none}}")
    label = "Trophy room with my best GitHub results. " + ". ".join(f"{name}, {value:,} {note}, grade {GRADES[grade]}" for name, value, note, grade, _ in ranked)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {plan["crop"]} {width} {height - plan["crop"]}" role="img" aria-label="{escape(label)}"><style>{css}</style>',
           ]
    out += [shirt(*plan["shirt"], t, metal["red"]), tactics(*plan["board"], t), pennant(*plan["pennant"], user["createdAt"][:4], t)]
    # floor and cabinet
    out.append(f'<g fill="none" stroke="{t["muted"]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"><path d="M{24 if wide else 10} {floor}H{width - (24 if wide else 10)}" stroke="{t["line"]}"/>'
               f'<path d="M{left + 20} {bottom + 12}V{floor}M{right - 20} {bottom + 12}V{floor}"/><rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top + 12}" rx="6" fill="{t["bg"]}"/>'
               f'<path d="M{left} {bottom}H{right}" stroke="{t["line"]}"/></g>')
    out.append(f'<path d="M{left + 14} {top + 62}L{left + 58} {top + 14}M{left + 14} {top + 86}L{left + 80} {top + 14}" stroke="{t["line"]}" stroke-width="2" stroke-linecap="round"/>')
    for shelf in shelves:
        out.append(f'<path d="M{left} {shelf}H{right}" stroke="{t["muted"]}" stroke-width="2"/>')
    out.append(rack(*plan["rack"], floor, t, metal))
    x, y, scale = plan["rackets"]
    out.append(rackets(x, y or floor - 2, scale, t, metal))
    out.append(pickleball(*plan["pickleball"], t, metal))
    places = [(middle + (0, -step, step)[i], shelves[0], scales[i], ("cup", "lidded", "football")[i], metal[("gold", "silver", "bronze")[i]], item) for i, item in enumerate(best)]
    for i, item in enumerate(others):
        row, column = divmod(i, columns)
        in_row = min(columns, len(others) - row * columns)
        places.append((middle + (column - (in_row - 1) / 2) * cell, shelves[row + 1], small, ("shield", "volleyball", "cup", "badminton", "tennis")[i % 5], t["sea"], item))
    for i, (x, shelf, scale, kind, color, item) in enumerate(places):
        art = trophy(kind, color, item[0], f"b{i}", t["bg"], scale)
        out.append(f'<g transform="translate({x:.1f} {shelf - 1}) scale({scale})">{art}</g>')
        if i < 3:
            for sx, sy, delay in ((-52, -150, 0), (56, -128, 1.3)):
                out.append(f'<g transform="translate({x + sx * scale:.1f} {shelf + sy * scale:.1f})"><path class="twinkle" style="animation-delay:{-delay - i * .9:.1f}s" d="M0-7V7M-7 0H7" stroke="{color}" stroke-width="2" stroke-linecap="round"/></g>')
        out.append(caption(x, shelf + 22, item, color, t, i < 3 and wide))
    out.append("</svg>\n")
    return "\n".join(out)
