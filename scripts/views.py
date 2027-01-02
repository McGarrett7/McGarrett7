"""Profile views counter drawn inside the banner. Used by profile_cards.py; standard library only.

The count comes from the Cloudflare Worker in counter/, which also counts the visits (through a 1 x 1 image at the end of README.md).
"""
import re
import urllib.request

from art_kit import ASSETS, THEMES, text

COUNTER = "https://profile-views.mcgarrett7.workers.dev/count"
PUBLISHED = "https://raw.githubusercontent.com/{login}/{login}/output/header-light.svg"
LEFT, TOP, SCALE = 3, 124, .72  # place and size inside the banner


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (profile README)"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8", "replace")


def read_views(login):
    """Current count; the last published count if the counter is down; None if neither is available."""
    for url, pattern in ((COUNTER, r'"views":\s*(\d+)'), (PUBLISHED, r'data-views="(\d+)"')):
        try:
            found = re.findall(pattern, get(url.format(login=login)))
        except OSError as error:
            print(f"{url.split('?')[0]}: {error}")
            continue
        if found:
            return int(re.sub(r"\D", "", found[-1]))
    return None


def counter(views, t):
    """A blinking eye, the label and the count on small scoreboard tiles."""
    x, tiles = 142, []
    for i, sign in enumerate(f"{views:,}"):
        if sign == ",":
            tiles.append(text(x + 1, 21, 16, t["muted"], ",", "LabelBold"))
            x += 8
            continue
        tiles.append(f'<rect x="{x}" y="3" width="17" height="24" rx="4" fill="{t["tile"]}" stroke="{t["line"]}"/><path d="M{x} 15h17" stroke="{t["line"]}" stroke-width=".8"/>'
                     f'<g class="digit" style="animation-delay:{i * .12:.2f}s">' + text(x + 8.5, 21, 16, t["sea"], sign, "LabelBold", "middle") + "</g>")
        x += 20
    eye = (f'<g fill="none" stroke="{t["sea"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><g class="lid"><path d="M12 15Q23 3 34 15Q23 27 12 15Z"/>'
           f'<circle class="look" cx="23" cy="15" r="3.600" fill="{t["sea"]}"/></g></g>')
    return (f'<style>@keyframes lid{{0%,90%,100%{{transform:scaleY(1)}}95%{{transform:scaleY(.08)}}}}.lid{{transform-origin:23px 15px;animation:lid 5s ease-in-out infinite}}'
            f'@keyframes look{{0%,35%,100%{{transform:none}}45%,60%{{transform:translateX(-3.500px)}}70%,85%{{transform:translateX(3.500px)}}}}.look{{animation:look 7s ease-in-out infinite}}'
            f'@keyframes digit{{0%{{transform:translateY(7px);opacity:0}}100%{{transform:none;opacity:1}}}}.digit{{animation:digit .5s ease-out both}}</style>'
            f'<g data-views="{views}" transform="translate({LEFT} {TOP}) scale({SCALE})"><rect x=".5" y="-2.500" width="{x + 7}" height="35" rx="17.500" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.500"/>'
            + eye + text(42, 20, 14.5, t["muted"], "Profile views", "LabelBold") + "".join(tiles) + "</g>")


def banner(theme, views):
    svg = (ASSETS / f"header-{theme}.svg").read_text(encoding="utf-8")
    return svg if views is None else svg.replace("<!--views-->", counter(views, THEMES[theme]))
