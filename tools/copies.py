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
from html import unescape
from urllib.parse import unquote

from common.drift import SDK, Unreachable, blob, get, tree
from common.shell import ROOT, facts

RECORD = "site/copies.json"
TEXTS = ("README.md", "AGENTS.md", "identity/README.md", "docs/savers.md")
HERE = {"identity/README.md", "identity/icon.ico"}      # written here: words() and icon() look at them
SIX = ("Silk", "Aurora", "Drift", "Starfield", "Glyphfall", "Clock")


def copies():
    return [row for row in facts()["rows"] if row["kind"] == "copy"]


def own(folder):
    skip = {"__pycache__", "node_modules"}
    return sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / folder).rglob("*") if p.is_file() and not skip & set(p.parts))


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


def digests():
    return {here: sha256((ROOT / here).read_bytes()).hexdigest() if (ROOT / here).is_file() else None for row in copies() for here in files(row)}


def record():
    """The faults of the copies against the record."""
    said = {here: digest for row in json.loads((ROOT / RECORD).read_text())["copies"] for here, digest in row["files"].items()}
    has = digests()
    return nobodys() + [f"{here}: {'not in the record' if here not in said else 'gone' if not has.get(here) else 'not the file of the record'}"
            for here in sorted(said.keys() | has.keys()) if said.get(here) != has.get(here) or not has.get(here)]


def write():
    """The record is written only from what the owners list now. Returns the faults, and then nothing was written."""
    rows, faults, seen = [], nobodys(), set()
    for row in copies():
        commit, there = tree(row["owner"])
        pairs = files(row)
        for source_here, source in row.get("folders", {}).items():
            pairs |= {source_here + p.removeprefix(source): p for p in there if p.startswith(source + "/")}
        for here, source in sorted(pairs.items()):
            path = ROOT / here
            if here in seen:
                faults.append(f"{here}: two rows name it")
            elif source not in there:
                faults.append(f"{here}: {row['owner']} has no {source}")
            elif not path.is_file() or blob(path.read_bytes()) != there[source][0]:
                faults.append(f"{here}: not the file of {row['owner']}")
            seen.add(here)
        rows.append({"name": row["name"], "owner": row["owner"], "commit": commit, "pairs": pairs})
    if faults:
        return faults
    has = digests()
    rows = [{k: r[k] for k in ("name", "owner", "commit")} | {"files": {here: has[here] for here in sorted(r["pairs"])}} for r in rows]
    path = ROOT / RECORD
    old = json.loads(path.read_text()) if path.is_file() else {}
    # The commit alone is no news: a record that names the same files keeps the commit it had.
    before = {r["name"]: r for r in old.get("copies", [])}
    rows = [before[r["name"]] if before.get(r["name"], {}).get("files") == r["files"] and before[r["name"]]["owner"] == r["owner"] else r for r in rows]
    new = path.with_name(path.name + ".new")
    new.write_text(json.dumps({"copies": rows, "told": old.get("told")}, indent=2) + "\n")
    new.replace(path)
    return []


def by_hand():
    """GitHub takes the social picture from a person only. "told" is the digest of the last one the operator was asked to put there."""
    told = json.loads((ROOT / RECORD).read_text()).get("told")
    now = sha256((ROOT / "identity/social-preview.png").read_bytes()).hexdigest()
    return [f"identity/social-preview.png changed: ask for it to be put in the settings on GitHub, then write {now} as told in site/copies.json"] if told != now else []


def anchors(text):
    plain = re.sub(r"```.*?```", "", text, flags=re.S)
    return {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in re.findall(r"^#+ +(.+?) *#*$", plain, re.M)} | set(re.findall(r'\bid="([^"]+)"', text))


def words():
    """The links, anchors, pictures and names of the texts. They are written by people, so nothing here repairs them."""
    faults = []
    for name in TEXTS:
        text = (ROOT / name).read_text(encoding="utf-8")
        plain = re.sub(r"`[^`\n]*`", "", re.sub(r"```.*?```", "", text, flags=re.S))
        asked = re.findall(r"\]\(<?([^)>\s]+)", plain) + re.findall(r"^ {0,3}\[[^\]]+\]: *<?([^>\s]+)", plain, re.M) + [part.split()[0] for value in re.findall(r'\b(?:src|srcset|href)="([^"]+)"', plain) for part in unescape(value).split(",")]
        for link in asked:
            if re.match(r"[a-z][a-z0-9+.-]*:|/", link):     # one that begins with / is the website's, and its build looks for it
                continue
            path, _, anchor = link.partition("#")
            there = ((ROOT / name).parent / unquote(path)).resolve() if path else ROOT / name
            if not there.exists():
                faults.append(f"{name}: {link} is not there")
            elif anchor and there.suffix == ".md" and anchor not in anchors(there.read_text(encoding="utf-8")):
                faults.append(f"{name}: {link} names no heading")
        for theme, picture in re.findall(r'prefers-color-scheme: (\w+)\)" srcset="([^"]+)"', text):
            if theme not in picture:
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
    said = json.loads(get(f"https://api.github.com/repos/{SDK}/compare/main...{commit}") or b"{}").get("status")
    return [] if said in ("behind", "identical") else [f"sdk.json: {commit} is not on main of {SDK}"]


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
