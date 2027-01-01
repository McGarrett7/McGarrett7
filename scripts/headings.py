"""Draw the animated section headings into assets/. Run: python scripts/headings.py"""
from art_kit import ASSETS, THEMES, fonts, text

HEADINGS = {"overview": "Overview", "stack": "Tech stack", "numbers": "GitHub in numbers", "trophies": "GitHub profile trophies"}


def heading(title, t):
    """Title over a row of slanted blocks that light up one after another, a thin line and a passing glow."""
    css = (fonts("Display") +
           "@keyframes block{0%,55%,100%{opacity:.28}18%{opacity:1}}.block{animation:block 2.4s ease-in-out infinite}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    blocks = "".join(f'<path class="block" style="animation-delay:{i * .13:.2f}s" d="M{i * 15 + 6} 40h9l-6 9h-9Z" fill="{t["sea"]}"/>' for i in range(10))
    # no viewBox on purpose: the line stretches with the page while the letters keep their size
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="56" role="img" aria-label="{title}">
<style>{css}</style>
<defs>
<linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="260" y2="0" spreadMethod="reflect"><stop offset="0" stop-color="{t["sea"]}"/><stop offset="1" stop-color="{t["deep"]}"/><animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="520 0" dur="6s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="rule"><stop offset="0" stop-color="{t["sea"]}" stop-opacity=".8"/><stop offset=".85" stop-color="{t["sea"]}" stop-opacity="0"/></linearGradient>
<linearGradient id="glow"><stop offset="0" stop-color="{t["glow"]}" stop-opacity="0"/><stop offset=".8" stop-color="{t["glow"]}"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></linearGradient>
</defs>
{text(2, 27, 27, "url(#ink)", title, "Display")}
{blocks}
<svg x="160" width="100%" height="56"><rect y="43.750" width="100%" height="1.500" fill="url(#rule)"/><rect y="43" width="150" height="3" rx="1.500" fill="url(#glow)"><animate attributeName="x" values="-20%;100%" dur="4.5s" repeatCount="indefinite"/></rect></svg>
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
            (ASSETS / f"heading-{name}-{theme}.svg").write_text(heading(title, t), encoding="utf-8")
        greens = ["#0e4429", "#006d32", "#26a641", "#39d353"] if theme == "dark" else ["#9be9a8", "#40c463", "#30a14e", "#216e39"]
        (ASSETS / f"snake-caption-{theme}.svg").write_text(snake_caption(t, greens), encoding="utf-8")
