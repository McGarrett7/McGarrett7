"""Put the logo and its light effects into assets/header-light.svg and assets/header-dark.svg.

Usage: python scripts/add_logo.py [image file or URL]
SVG files shown on GitHub cannot load outside images, so the logo is stored inside them.
Standard library only; if Pillow is installed the logo is also scaled down to keep the files small.
"""
import base64
import io
import re
import sys
import urllib.request
from pathlib import Path

DEFAULT = "https://i.pinimg.com/originals/b2/25/21/b22521f99784402f59ed0eda7c6fdba8.png"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
CENTER_X, CENTER_Y, SIZE = 735, 112, 172  # raise SIZE for a larger logo


def read(source):
    if source.startswith(("http://", "https://")):
        request = urllib.request.Request(source, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read()
    return Path(source).read_bytes()


def mime_type(data):
    if data.startswith(b"\x89PNG"):
        return "image/png"
    if data.startswith(b"\xff\xd8"):
        return "image/jpeg"
    if data.startswith(b"GIF8"):
        return "image/gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    sys.exit("The source is not a PNG, JPEG, GIF or WebP image.")


def main():
    data = read(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    kind = mime_type(data)
    try:
        from PIL import Image
        if kind != "image/gif":
            image = Image.open(io.BytesIO(data)).convert("RGBA")
            image = image.crop(image.getbbox())  # trim empty margins
            image.thumbnail((520, 520))
            buffer = io.BytesIO()
            image.save(buffer, "PNG")
            data, kind = buffer.getvalue(), "image/png"
    except ImportError:
        print("Pillow is not installed, so the logo keeps its original size.")
    tag = (f'<image id="logo" x="{CENTER_X - SIZE / 2}" y="{CENTER_Y - SIZE / 2}" width="{SIZE}" height="{SIZE}" '
           f'preserveAspectRatio="xMidYMid meet" href="data:{kind};base64,{base64.b64encode(data).decode()}"/>')
    for name in ("header-light.svg", "header-dark.svg"):
        path = ASSETS / name
        svg, count = re.subn(r"<!--logo-->.*?<!--/logo-->", lambda _: f"<!--logo-->{tag}<!--/logo-->",
                             path.read_text(encoding="utf-8"), flags=re.S)
        if count != 1:
            sys.exit(f"Logo position not found in {path}")
        path.write_text(svg, encoding="utf-8")
        print(f"{name}: {path.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
