"""Shared pieces for the SVG artwork: colours, fonts, icons and text. Standard library only."""
import base64
import json
from html import escape
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
ASSETS = SCRIPTS.parent / "assets"
ICONS = json.loads((SCRIPTS / "icons.json").read_text(encoding="utf-8"))
THEMES = {
    "light": dict(bg="#ffffff", tile="#f6f8fa", line="#d1d9e0", ink="#1f2328", muted="#59636e",
                  sea="#0a84d0", deep="#064a80", glow="#14a6f7"),
    "dark": dict(bg="#0d1117", tile="#161b22", line="#3d444d", ink="#f0f6fc", muted="#9198a1",
                 sea="#14a6f7", deep="#8adbff", glow="#4cc0ff"),
}


def fonts(*names):
    """@font-face rules with the font data inside, because GitHub images cannot load outside files."""
    return "".join(
        f"@font-face{{font-family:{name};src:url(data:font/woff2;base64,"
        f"{base64.b64encode((SCRIPTS / 'fonts' / f'{name}.woff2').read_bytes()).decode()}) format('woff2');font-display:swap}}"
        for name in names)


def text(x, y, size, fill, value, font="Label", anchor="start", halo=None, width=5, extra=""):
    outline = f' stroke="{halo}" stroke-width="{width}" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    return (f'<text x="{x}" y="{y}" font-family="{font},\'Segoe UI\',Helvetica,Arial,sans-serif" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}"{outline}{extra}>{escape(str(value))}</text>')
