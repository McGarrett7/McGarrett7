"""Draw the animated section headings into assets/. Run: python scripts/headings.py"""
from art_kit import ASSETS, THEMES, fonts, text

HEADINGS = {"overview": "Overview", "stack": "Tech stack", "numbers": "GitHub in numbers", "trophies": "GitHub profile trophies"}
RADAR = "My contributions on the radar"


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


def radar_caption(t):
    """Line above the contribution radar, between two radar signals."""
    css = (fonts("Display") +
           "@keyframes ping{0%{transform:scale(.3);opacity:1}100%{transform:scale(1);opacity:0}}.ping{transform-box:fill-box;transform-origin:center;animation:ping 2.4s ease-out infinite}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    signals = "".join(f'<g fill="none" stroke="#2fb970" stroke-width="2"><circle class="ping" cx="{x}" cy="24" r="17"/><circle class="ping" style="animation-delay:-1.2s" cx="{x}" cy="24" r="17"/><circle cx="{x}" cy="24" r="4" fill="#2fb970"/></g>' for x in (40, 626))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 666 48" role="img" aria-label="{RADAR}">
<style>{css}</style>
<defs><linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="260" y2="0" spreadMethod="reflect"><stop offset="0" stop-color="{t["sea"]}"/><stop offset="1" stop-color="{t["deep"]}"/><animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="520 0" dur="6s" repeatCount="indefinite"/></linearGradient></defs>
{signals}{text(333, 32, 23, "url(#ink)", RADAR, "Display", "middle")}
</svg>
'''


if __name__ == "__main__":
    for theme, t in THEMES.items():
        for name, title in HEADINGS.items():
            (ASSETS / f"heading-{name}-{theme}.svg").write_text(heading(title, t), encoding="utf-8")
        (ASSETS / f"radar-caption-{theme}.svg").write_text(radar_caption(t), encoding="utf-8")
