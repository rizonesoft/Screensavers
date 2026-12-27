#!/usr/bin/env python3
"""The record of what this repository copies from others, and what else must agree here.

    python3 tools/copies.py            each copy is the one the record names (nothing is asked of the network)
    python3 tools/copies.py --write    ask each owner, and write the record anew when every copy is the owner's

The rows of kind "copy" in family.json say what is copied and from whom. A row with "repair": "machine" holds PNG
pictures, which a scheduled job may fetch again. Code is never fetched by a machine, and an SVG drawing is code too: it may
hold a script. A person or a run takes those, tests them and pushes them.
"""
import json
import re
import sys
from hashlib import sha256
from html.parser import HTMLParser
from urllib.parse import unquote

from common import drift
from common.drift import SDK, Unreachable, blob, known, told, tree
from common.shell import PART, ROOT, facts, save

RECORD = "site/copies.json"
TEXTS = ("README.md", "AGENTS.md", "identity/README.md", "docs/savers.md")
PAGES = {"docs/savers.md"}      # pages of the website, whose build looks for a link that begins with /
HERE = {"identity/README.md", "identity/icon.ico"}      # written here: words() and icon() look at them
SIX = ("Silk", "Aurora", "Drift", "Starfield", "Glyphfall", "Clock")
SAVER = re.compile(rf"docs/pictures/({'|'.join(SIX).lower()})\.(?:jpg|png)")      # a picture of a saver that a text here may show


def copies():
    return [row for row in facts()["rows"] if row["kind"] == "copy"]


def own(folder):
    """The files of a folder. What a killed run of the kit's save() left is none, as in the kit itself, unless git or the record has it: an owner may list one."""
    skip = {"__pycache__", "node_modules"}
    has = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / folder).rglob("*") if p.is_file() and not skip & set(p.parts))
    parts = {path for path in has if PART.fullmatch(path.rpartition("/")[2])}
    return [path for path in has if path not in parts or path in known([folder]) | recorded().keys()]


def recorded():
    path = ROOT / RECORD
    return {here: digest for row in json.loads(path.read_text())["copies"] for here, digest in row["files"].items()} if path.is_file() else {}


def files(row):
    """{the file here: the file of the owner} for all that is here."""
    return {here: source for here, source in row.get("files", {}).items()} | {
        path: source + path.removeprefix(here) for here, source in row.get("folders", {}).items() for path in own(here)}


def permitted():
    """What a scheduled repair may write, and nothing else."""
    return {"family.json", RECORD} | {here for row in copies() if row.get("repair") == "machine" for here in row["files"]}


def nobodys():
    """Files among the copies that no row names."""
    named = {here for row in copies() for here in files(row)}
    return [f"{path}: no row of family.json names it" for folder in ("identity", "tools/common") for path in own(folder) if path not in named | HERE]


def digest(here):
    return sha256((ROOT / here).read_bytes()).hexdigest() if (ROOT / here).is_file() else None


def digests():
    return {here: digest(here) for row in copies() for here in files(row)}


def record():
    """The faults of the copies against the record."""
    said, has = recorded(), digests()
    return nobodys() + [f"{here}: {'not in the record' if here not in said else 'gone' if not has.get(here) else 'not the file of the record'}"
            for here in sorted(said.keys() | has.keys()) if said.get(here) != has.get(here) or not has.get(here)]


def write(repair=False):
    """The record is written only from what the owners list now. Returns the faults that a person has to settle.

    A repair by a machine has fetched the rows it may. The others are a person's to renew: such a row keeps its place in the record as long
    as every file of it is the one recorded, so an owner's newer code does not hold up a picture. Like the kit's own, it replaces a record only when git has it as it is.

    What is recorded are the bytes that were compared with the owner. A file that somebody changed meanwhile is named at the end."""
    path = ROOT / RECORD
    if way := drift.link(path):
        return [f"{RECORD}: {way.relative_to(ROOT)} is a link here, and no folder"]
    was = drift.now(path)
    old = json.loads(path.read_text()) if path.is_file() else {}
    rows, faults, seen = [], nobodys(), set()
    said, has = {r["name"]: r for r in old["copies"]} if repair else {}, digests()
    for row in copies():
        pairs, kept = files(row), said.get(row["name"])
        if kept and row.get("repair") != "machine" and kept["owner"] == row["owner"] and kept["files"] == {here: has[here] for here in pairs}:
            faults += [f"{here}: two rows name it" for here in pairs if here in seen]
            seen |= set(pairs)
            rows.append({"name": row["name"], "owner": row["owner"], "commit": kept["commit"], "files": kept["files"]})
            continue
        commit, there = tree(row["owner"])
        for source_here, source in row.get("folders", {}).items():
            pairs |= {source_here + p.removeprefix(source): p for p in there if p.startswith(source + "/")}
        taken = {}
        for here, source in sorted(pairs.items()):
            data = (ROOT / here).read_bytes() if (ROOT / here).is_file() else None
            if here in seen:
                faults.append(f"{here}: two rows name it")
            elif source not in there:
                faults.append(f"{here}: {row['owner']} has no {source}")
            elif data is None or blob(data) != there[source][0]:
                faults.append(f"{here}: not the file of {row['owner']}")
            else:
                taken[here] = sha256(data).hexdigest()
            seen.add(here)
        rows.append({"name": row["name"], "owner": row["owner"], "commit": commit, "files": taken})
    if faults:
        return faults
    # The commit alone is no news: a record that names the same files keeps the commit it had.
    before = {r["name"]: r for r in old.get("copies", [])}
    rows = [before[r["name"]] if before.get(r["name"], {}).get("files") == r["files"] and before[r["name"]]["owner"] == r["owner"] else r for r in rows]
    new = (json.dumps({"copies": rows, "told": old.get("told")}, indent=2) + "\n").encode()
    if was == blob(new):
        return record()
    if repair and not drift.kept(path, known([RECORD])):
        return [f"{RECORD}: git here does not have it as it is, so it is not written again"]
    if not save(path, new, sure=lambda: drift.now(path) == was):
        return [f"{RECORD}: it was changed here while it was made anew"]
    drift.WROTE[path] = blob(new)
    return record()


def whole():
    """The pictures that a machine may fetch are whole and have the size their place asks for: an owner can publish half a file too."""
    from PIL import Image
    faults = []
    for here in sorted(permitted() - {"family.json", RECORD}):
        size = (1280, 640) if here.endswith("social-preview.png") else (2560, 720)
        try:
            with Image.open(ROOT / here) as shown:
                shown.verify()      # every chunk to the last one
            with Image.open(ROOT / here) as shown:
                shown.load()
                if (shown.format, shown.size) != ("PNG", size):
                    faults.append(f"{here}: a {shown.format} of {shown.size[0]} x {shown.size[1]}, and its place asks for a PNG of {size[0]} x {size[1]}")
        except (OSError, SyntaxError, ValueError) as error:
            faults.append(f"{here}: is no whole picture: {error}")
    return faults


def by_hand():
    """GitHub takes the social picture from a person only. "told" is the digest of the last one the operator was asked to put there."""
    told = json.loads((ROOT / RECORD).read_text()).get("told")
    now = sha256((ROOT / "identity/social-preview.png").read_bytes()).hexdigest()
    return [f"identity/social-preview.png changed: ask for it to be put in the settings on GitHub, then write {now} as told in site/copies.json"] if told != now else []


class Text:
    """What a text shows as GitHub reads it: CommonMark with tables and HTML in it. Every way to write a link, a picture or a heading is
    the parser's to know, and a word in a code block is none of them."""

    def __init__(self, text):
        from markdown_it import MarkdownIt      # here, because the Build of the program has no need of it
        reader, given = MarkdownIt("commonmark", {"html": True}).enable("table"), {}
        parts = reader.parse(text, given)
        tags = Tags(reader.renderer.render(parts, reader.options, given))
        self.themes, self.pictures = tags.themes, [unquote(p) for p in tags.pictures]
        self.links = tags.links + [r["href"] for r in given.get("references", {}).values()]      # a named address that nothing uses as well
        self.anchors = set(tags.ids)
        for before, part in zip(parts, parts[1:]):
            if before.type == "heading_open":
                shown = "".join(c.content for c in part.children or [] if c.type in ("text", "code_inline"))
                name = re.sub(r"[^\w\- ]", "", shown.lower()).strip().replace(" ", "-")
                again = sum(1 for a in self.anchors if re.fullmatch(re.escape(name) + r"(-\d+)?", a))
                self.anchors.add(f"{name}-{again}" if name in self.anchors else name)


class Tags(HTMLParser):
    """The links, pictures and names in HTML, and the pictures it keeps for one theme."""

    def __init__(self, text):
        super().__init__()
        self.links, self.themes, self.pictures, self.ids = [], [], [], []
        self.feed(text)
        self.close()

    def handle_starttag(self, _, given):
        given = {name: value or "" for name, value in given}
        pictures = [part.split()[0] for part in given.get("srcset", "").split(",") if part.strip()] + [given[each] for each in ["src"] if each in given]
        self.pictures += pictures
        self.links += pictures + [given[each] for each in ["href"] if each in given]
        self.ids += [given[each] for each in ("id", "name") if each in given]
        # CSS knows no capitals here. What asks for a theme in a way that is not read is named as "unknown", which no picture's name holds.
        media = re.sub(r"/\*.*?\*/|\s", "", given.get("media", "").lower())
        if "color-scheme" in media:
            theme = re.fullmatch(r"(?:(?:only)?(?:screen|all)and)?\(prefers-color-scheme:(dark|light)\)", media)
            self.themes += [(theme[1] if theme else "unknown", picture) for picture in pictures]
        self.themes += [(theme[1], picture) for picture in pictures if (theme := re.search(r"#gh-(dark|light)-mode-only$", picture))]


ANCHORS = {".md": lambda text: Text(text).anchors, ".html": lambda text: set(Tags(text).ids)}


def words():
    """The links, anchors, pictures and names of the texts. They are written by people, so nothing here repairs them."""
    faults = []
    for name in TEXTS:
        text = (ROOT / name).read_text(encoding="utf-8")
        read = Text(text)
        for link in read.links:
            if re.match(r"[a-z][a-z0-9+.-]*:|//", link, re.I) or link.startswith("/") and name in PAGES:
                continue
            path, _, anchor = link.partition("#")
            path = path.partition("?")[0]
            base = ROOT if path.startswith("/") else (ROOT / name).parent       # GitHub begins at the top of the repository
            there = (base / unquote(path).lstrip("/")).resolve() if path else ROOT / name
            if not there.exists():
                faults.append(f"{name}: {link} is not there")
            elif anchor and there.suffix in ANCHORS and unquote(anchor) not in ANCHORS[there.suffix](there.read_text(encoding="utf-8")):
                faults.append(f"{name}: {link} names no heading")
        for theme, picture in read.themes:
            if theme not in picture.partition("#")[0]:
                faults.append(f"{name}: {picture} stands for the {theme} theme")
    given = facts()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    sites = [given["about"]["homepage"] + "/"] + [m["site"] for m in given["links"] if m["site"] and m["kind"] != "program"]
    faults += [f"README.md: {site} is not linked" for site in sites if f"]({site})" not in readme]
    for name in ("README.md", "docs/savers.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        faults += [f"{name}: {saver} is not named" for saver in SIX if not re.search(rf"\b{saver}\b", text)]
    return faults


def icon():
    """The icon of the desktop shortcuts shows the pictures beside it."""
    from PIL import Image, ImageChops
    faults = []
    with Image.open(ROOT / "identity/icon.ico") as shown:
        for size in (64, 256):
            with Image.open(ROOT / f"identity/icon-{size}.png") as picture:
                if (size, size) not in shown.ico.sizes() or ImageChops.difference(shown.ico.getimage((size, size)).convert("RGBA"), picture.convert("RGBA")).getbbox(alpha_only=False):
                    faults.append(f"identity/icon.ico: its picture of {size} is not identity/icon-{size}.png")
    return faults


def pin():
    """The pinned commit of the SDK is on its main."""
    commit = json.loads((ROOT / "sdk.json").read_text())["commit"]
    answer = told(f"https://api.github.com/repos/{SDK}/compare/main...{commit}")
    if answer is not None and answer.get("status") not in ("ahead", "behind", "diverged", "identical"):
        raise Unreachable(f"GitHub does not say whether {commit} is on main of {SDK}")
    return [] if answer and answer["status"] in ("behind", "identical") else [f"sdk.json: {commit} is not on main of {SDK}"]


CHECKS = {"record": record, "social picture": by_hand, "words": words, "icon": icon, "sdk": pin}


def main():
    try:
        faults = write() if sys.argv[1:] == ["--write"] else record()
    except Unreachable as error:
        print(error)
        return 2
    print("\n".join(faults) or f"{len(digests())} copies are those of the record")
    return bool(faults)


if __name__ == "__main__":
    sys.exit(main())
