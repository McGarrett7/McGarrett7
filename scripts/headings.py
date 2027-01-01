"""Draw the animated section headings into assets/. Run: python scripts/headings.py"""
from art_kit import ASSETS, THEMES, fonts, text

HEADINGS = {"overview": "Overview", "stack": "Data stack", "numbers": "GitHub in numbers", "trophies": "Profile trophies"}


def runner(name, t):
    """The small object that travels along each underline, pointing right, centred on (0, 0)."""
    if name == "overview":  # ringed planet with a comet tail
        return (f'<path d="M-8-5L-120 0L-8 5Z" fill="url(#tail)"/><circle r="9" fill="{t["sea"]}"/><circle cx="-3" cy="-3" r="3" fill="#fff" opacity=".55"/>'
                f'<ellipse rx="17" ry="4.500" transform="rotate(-18)" fill="none" stroke="{t["deep"]}" stroke-width="2.500"/>')
    if name == "stack":  # racing car, side view
        return (f'<path d="M-24-3L-130 1L-24 3Z" fill="url(#tail)"/>'
                f'<path d="M-25-9H-17V-4Q-10-11-2-7L4-3L24 1V5H-25Z" fill="{t["sea"]}"/><path d="M-6-8Q0-12 4-4" fill="none" stroke="{t["deep"]}" stroke-width="2"/>'
                + "".join(f'<g transform="translate({x} 4)"><g class="wheel"><circle r="6" fill="{t["ink"]}"/><path d="M-5 0H5M0-5V5" stroke="{t["bg"]}" stroke-width="1.500"/></g></g>' for x in (-15, 13)))
    if name == "trophies":  # winner's cup, hopping along with a tail of light
        cup = f'fill="none" stroke="{t["sea"]}" stroke-width="2.200"'
        return (f'<path d="M-10-7L-120 0L-10 7Z" fill="url(#tail)"/><g class="bit"><path d="M-8-10H-14Q-14-1-6 0M8-10H14Q14-1 6 0" {cup}/>'
                f'<path d="M-9-13H9V-6Q9 3 2 5V9H7V13H-7V9H-2V5Q-9 3-9-6Z" fill="{t["sea"]}"/>'
                f'<path d="M0-10L1.500-6.500L5-6L2.400-3.600L3.100 0L0-1.800L-3.100 0L-2.400-3.600L-5-6L-1.500-6.500Z" fill="{t["bg"]}"/></g>')
    return "".join(  # a short snake made of contribution squares
        f'<rect class="bit" style="animation-delay:{i * -.12:.2f}s" x="{-i * 15 - 6}" y="-6" width="12" height="12" rx="3" fill="{t["sea"]}" opacity="{1 - i * .13:.2f}"/>'
        for i in range(7)) + f'<circle cx="2" cy="-2" r="1.600" fill="{t["bg"]}"/>'


def heading(name, title, t):
    css = (fonts("Display") +
           "@keyframes wheel{to{transform:rotate(360deg)}}.wheel{animation:wheel .5s linear infinite}"
           "@keyframes bit{0%,100%{transform:translateY(-3px)}50%{transform:translateY(3px)}}.bit{animation:bit .9s ease-in-out infinite}"
           "@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}.pulse{animation:pulse 2.4s ease-in-out infinite}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    # no viewBox on purpose: the line stretches with the page while the letters keep their size
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="56" role="img" aria-label="{title}">
<style>{css}</style>
<defs>
<linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="260" y2="0" spreadMethod="reflect"><stop offset="0" stop-color="{t["sea"]}"/><stop offset="1" stop-color="{t["deep"]}"/><animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="520 0" dur="6s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="rule"><stop offset="0" stop-color="{t["sea"]}"/><stop offset=".6" stop-color="{t["sea"]}" stop-opacity=".55"/><stop offset="1" stop-color="{t["sea"]}" stop-opacity=".12"/></linearGradient>
<linearGradient id="tail" gradientUnits="userSpaceOnUse" x1="-8" y1="0" x2="-125" y2="0"><stop offset="0" stop-color="{t["glow"]}" stop-opacity=".9"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></linearGradient>
</defs>
{text(2, 28, 27, "url(#ink)", title, "Display")}
<rect x="0" y="43" width="100%" height="3" rx="1.500" fill="url(#rule)"/>
<rect class="pulse" x="0" y="40" width="64" height="9" rx="4.500" fill="{t["sea"]}"/>
<svg x="-10%" y="44" overflow="visible"><animate attributeName="x" values="-10%;116%" dur="7s" repeatCount="indefinite"/>{runner(name, t)}</svg>
</svg>
'''


def snake_caption(t, greens):
    """Line above the contribution snake. The snake itself is the emoji, so it looks native on every device."""
    words = text(22, 0, 21, "url(#ink)", "Watch a", "Display") + text(166, 0, 21, "url(#ink)", "eating my contribution graph", "Display")
    cells = "".join(f'<rect class="cell" style="animation-delay:{i * .22:.2f}s" x="{x}" y="-15" width="15" height="15" rx="3" fill="{c}"/>'
                    for i, (x, c) in enumerate(zip((-66, -46, -26, -6, 521, 541, 561, 581), greens + greens[::-1])))
    css = (fonts("Display") +
           "@keyframes wiggle{0%,100%{transform:translate(-3px,1px) rotate(-10deg)}50%{transform:translate(3px,-3px) rotate(10deg)}}"
           ".snake{transform-box:fill-box;transform-origin:center;animation:wiggle 1.1s ease-in-out infinite}"
           "@keyframes cell{0%,60%,100%{transform:none;opacity:1}75%{transform:scale(.1);opacity:0}}.cell{transform-box:fill-box;transform-origin:center;animation:cell 2.6s ease-in-out infinite}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 666 48" role="img" aria-label="Watch a snake eating my contribution graph">
<style>{css}</style>
<defs><linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="260" y2="0" spreadMethod="reflect"><stop offset="0" stop-color="{t["sea"]}"/><stop offset="1" stop-color="{t["deep"]}"/><animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="520 0" dur="6s" repeatCount="indefinite"/></linearGradient></defs>
<g transform="translate(68 32)">{words}{cells}<g class="snake"><text x="140" y="3" font-size="30" text-anchor="middle" font-family="'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif">\U0001f40d</text></g></g>
</svg>
'''


if __name__ == "__main__":
    for theme, t in THEMES.items():
        for name, title in HEADINGS.items():
            (ASSETS / f"heading-{name}-{theme}.svg").write_text(heading(name, title, t), encoding="utf-8")
        greens = ["#0e4429", "#006d32", "#26a641", "#39d353"] if theme == "dark" else ["#9be9a8", "#40c463", "#30a14e", "#216e39"]
        (ASSETS / f"snake-caption-{theme}.svg").write_text(snake_caption(t, greens), encoding="utf-8")
