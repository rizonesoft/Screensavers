"""Check the complete font notices against the approved design source."""

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONTS = {
    "Cobalt-Mono.txt": "Cobalt Mono Bold subset",
    "Droid-Sans.txt": "Droid Sans Fallback subset",
}


def notices():
    page = (ROOT / "design/screensavers.html").read_text(encoding="utf8")
    for name, title in FONTS.items():
        start = page.index("<!-- " + title) + 5
        text = page[start : page.index("-->", start)]
        yield (
            name,
            "\n".join(line.rstrip() for line in text.strip().splitlines()) + "\n",
        )


def check(folder):
    for name, expected in notices():
        path = folder / name
        if not path.is_file() or path.read_text(encoding="utf8") != expected:
            raise SystemExit(f"Missing or altered font notice in {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=ROOT / "licenses")
    check(parser.parse_args().directory)
    print("Both Glyphfall font notices match the page")
