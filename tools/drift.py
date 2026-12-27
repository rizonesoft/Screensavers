#!/usr/bin/env python3
"""Is what is taken, made or published here still what its source says?

    python3 tools/drift.py [--built build/site]          name each difference and change nothing
    python3 tools/drift.py --repair                      fetch the pictures and the family list again, and renew the record
    python3 tools/drift.py --permitted                   the only files that a repair may write
    python3 tools/drift.py --about                       this computer: description, address and topics on GitHub
    python3 tools/drift.py --built build/site --live-only --wait 900     after a publication

The rows of family.json are looked at by tools/common/drift.py, and those of the kinds in tools/copies.py there. It ends
with 0 when all is in step, 2 when a row could not be asked, whatever else was found, and 1 when a person has something to do.
A row of links with a lost address and a silent one is changed, not unreachable: the report names both, and the issue as many as its room holds.
"""
import argparse
import json
import subprocess
import sys
from http.client import HTTPException
from pathlib import Path

import copies
from common import drift
from common.shell import MARK, ROOT


def safe(row, given):
    """One row that breaks on what an owner sent, or on a connection that ended in the middle, says so itself. The others are looked at all the same."""
    try:
        return look(row, given)
    except (OSError, HTTPException, subprocess.SubprocessError, AttributeError, KeyError, IndexError, TypeError, ValueError) as error:
        said = [f"what came could not be read: {type(error).__name__}: {error}"]
        return dict(name=row["name"], state="unreachable", faults=said, repaired=[], left=said)


def look(row, given):
    if row["kind"] not in copies.CHECKS:
        by_machine = row["kind"] == "family" or row.get("repair") == "machine"
        return drift.look(row, argparse.Namespace(**vars(given) | {"repair": given.repair and by_machine}))
    done, state = [], "in step"
    try:
        faults = copies.CHECKS[row["kind"]]()
        left = faults
        if given.repair and row["kind"] == "record" and faults:
            before = drift.now(copies.ROOT / copies.RECORD)
            left = copies.write(repair=True)
            done = [copies.RECORD] if drift.now(copies.ROOT / copies.RECORD) != before else []
        state = "changed" if faults else state
    except drift.Unreachable as error:
        faults, left, state = [str(error)], [str(error)], "unreachable"
    return dict(name=row["name"], state=state, faults=faults, repaired=done, left=left)


def current(built):
    """A folder that was built from another commit says nothing about this one."""
    here = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    made = json.loads((built / MARK).read_bytes())["commit"]
    return [] if here.startswith(made) and made else [f"{built} is built from {made[:12] or 'nothing'}, and this is {here[:12]}: build it again"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--built", type=Path)
    for name in ("--repair", "--about", "--live-only", "--permitted"):
        parser.add_argument(name, action="store_true")
    parser.add_argument("--wait", type=int, help="seconds a publication may take to arrive")
    parser.add_argument("--report", type=Path)
    given = parser.parse_args()
    others = [said is not None and said is not False for said in (given.built, given.repair, given.live_only, given.wait, given.report)]
    if given.about and (given.permitted or any(others)) or given.permitted and any(others):
        parser.error("--about writes the box on GitHub, --permitted prints a list, and each stands alone")
    if given.live_only and given.repair or given.wait is not None and not given.built:
        parser.error("--live-only repairs nothing, and --wait is for a website with --built")
    if given.permitted:
        print("\n".join(sorted(copies.permitted())))
        return 0
    if given.about:
        try:
            faults = drift.about(write=True)
        except drift.Unreachable as error:
            print(error)
            return 2
        print("\n".join(faults) or "GitHub says what family.json says")
        return int(bool(faults))
    if given.live_only and not given.built:
        parser.error("--live-only needs --built")
    if given.built and (old := current(given.built)):
        print(old[0])
        return 1
    order = [*drift.ORDER[:2], *copies.CHECKS, *drift.ORDER[2:]]
    rows = [r for r in drift.facts()["rows"] if (given.built if r["kind"] == "live" else not given.live_only)]
    if given.live_only and not rows:
        parser.error("no row of family.json is of the kind live: nothing was looked at")
    found = [safe(row, given) for row in sorted(rows, key=lambda r: order.index(r["kind"]))]
    for r in found:
        print(f"{r['name']}: {r['state']}" + "".join(f"\n  {f}" for f in r["faults"][:8]) + (f"\n  repaired: {', '.join(r['repaired'][:8])}" if r["repaired"] else ""))
    if given.report:
        given.report.write_text(json.dumps(found, ensure_ascii=False))
    if any(r["state"] == "unreachable" for r in found):
        return 2
    return int(any(r["left"] and r["state"] == "changed" for r in found))


if __name__ == "__main__":
    sys.exit(main())
