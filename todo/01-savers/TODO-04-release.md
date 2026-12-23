---
schema_version: 1
id: release
domain: 01-savers
status: active
title: "TODO-04 -- Impossible OS, endurance and release"
---

# TODO-04 -- Impossible OS, endurance and release

> **Goal:** The savers are fit to be given away: proved over a night, safe to look at, complete with their licences, and ready for Impossible OS to import.

> **Current state:** Measured 2026-12-17. Version 0.0.0, no archive, no notices beside `LICENSE`. Impossible OS has an import section for this program (its D10 T05 §7) and a section for the selector (its D10 T05 §8), which the need `screensavers-selector` in `app.json` names.

## Inputs

- `design/SPEC.md`: "Rules for all six", "Settings" and "Licences".
- `app.json`: the needs Impossible OS reads.
- -> XREF: D01 T01 §9 -- the six programs that are packed
- -> XREF: D01 T02 §15 -- the fall back that the long run tests
- -> XREF: D01 T03 §4 -- the events that the flash rule covers
- -> XREF: D01 T05 §34 -- ten hours of the dive, run with the soak tool of §2 under the flash rule of §3

## Outcome

- A clean Windows lists, previews, sets and runs all six from one archive.
- Impossible OS can list the savers and set their choices without a window of ours.

**Adjacency:** all=not-applicable (a release adds no record; its settings belong to D01 T01 §5)

**Adjacency rationale:** The catalogue reads and sets choices that D01 T01 §11 keeps.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | What Impossible OS needs from the savers | T01 §5, T01 §9 | [ ] |
| 2 | §2 | Ten hours without a fault | T01 §12, T02 §15, T03 §5, T03 §6, T03 §7, T03 §8, T03 §9, T03 §10, T03 §11, T03 §15, T03 §16, T03 §43, T03 §44, T03 §45, T03 §46, T03 §49, T03 §50, T03 §51 | [ ] |
| 3 | §3 | Safe for every pair of eyes | T03 §5, T03 §6, T03 §7, T03 §8, T03 §9, T03 §10, T03 §11, T03 §15, T03 §16, T03 §43, T03 §44, T03 §45, T03 §46, T03 §49, T03 §50, T03 §51 | [ ] |
| 4 | §4 | Package, notices and the page | §1, §2, §3, T01 §9, T01 §12 | [ ] |
| 5 | §5 | The operator's look | §4 | [ ] |

## 1. What Impossible OS needs from the savers

Impossible OS imports this program. Its selector lists the savers, previews them and opens their settings.

**Phase:** 5
**Needs:** none
**Surface:** no
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320; seeds and settings are any bytes; one thread per saver.

**Build order:**

1. Write `docs/impossible-os.md`. Done when: a stranger can call a saver from it.
2. Try it without Windows. Done when: the engine builds for a kernel.

- [ ] List the savers, their names and their settings in `engine/catalogue.c`. Done when: a selector can show all six and read and set each choice without a window of ours. Cheaper substitute: a list in a document.
- [ ] Describe start, preview, settings and leaving in `docs/impossible-os.md`. Done when: each names its function and the test that shows it. Cheaper substitute: a sketch.
- [ ] Build `engine/` with a kernel's flags in `tests/test_kernel_build.py`. Done when: it compiles with no library and no floating point register in its code. Cheaper substitute: Windows only.
- [ ] Keep the need `screensavers-selector` in `app.json`. Done when: the OS roadmap has its section, named in `docs/impossible-os.md`. Cheaper substitute: a message.
- [ ] Set Glyphfall's colour and Clock's format through `engine/catalogue.c` in `tests/engine_tests.c`. Done when: the next frame has each, with no window open. Cheaper substitute: a window.
- [ ] Commit: `docs: what the OS needs`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

## 2. Ten hours without a fault

A saver runs all night. It must be as light and as right in the morning.

**Phase:** 5
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Rules for all six" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** Windows 11 on x64, more than one monitor, mixed DPI; Windows and other programs start, stop and kill the saver at any moment; command lines are any text.

**Build order:**

1. Write `tools/soak.py`. Done when: it finds a planted leak.
2. Run all six. Done when: the record is committed.

- [ ] Run the engine of each saver for ten hours of its own time in `tools/soak.py`. Done when: no overflow, no growth and the last frame within the rules, for 5 seeds. Cheaper substitute: a minute.
- [ ] Run each committed program for 20 real minutes on Windows with `tools/soak.py --windows`, apart from `prove.py`, whose time is too short for it. Done when: memory, handles and frame time at the end are within 2 percent of those after five minutes. Cheaper substitute: a run inside the tests.
- [ ] Start and end each 500 times in `tools/soak.py`. Done when: every run ends with code 0 and nothing stays behind. Cheaper substitute: once.
- [ ] Find the brightest resting pixel of an hour in `tools/soak.py`. Done when: none is above half light for more than a third of it. Cheaper substitute: a look.
- [ ] Write the record to `docs/performance.md`. Done when: it names commit, machine and card. Cheaper substitute: a line in a chat.
- [ ] Commit: `tools: ten hours without a fault`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0, and `python3 tools/soak.py --engine` and `python3 tools/soak.py --windows` exit 0 on the same commit and fail on a planted leak.

## 3. Safe for every pair of eyes

Moving light can harm. The limit is the general flash rule: no more than three flashes in a second.

**Phase:** 5
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Rules for all six" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** Windows 11 on x64, more than one monitor, mixed DPI; Windows and other programs start, stop and kill the saver at any moment; command lines are any text.

**Build order:**

1. Write `tools/check_flash.py`. Done when: a planted flash is found.
2. Check all six. Done when: none breaks the rule.

- [ ] Find opposing changes of a tenth of full light over a quarter of the screen in `tools/check_flash.py`. Done when: a planted flash of 4 a second fails and one of 2 passes. Cheaper substitute: the mean of the frame.
- [ ] Check strong red separately in `tools/check_flash.py`. Done when: a planted red flash fails. Cheaper substitute: light only.
- [ ] Run it over an hour of each saver at 60 frames a second. Done when: all six pass, with every event of T03 in the hour. Cheaper substitute: a minute.
- [ ] Check the settings windows in high contrast and with a screen reader in `tests/test_windows.py`. Done when: each control is named, reached and readable. Cheaper substitute: a look.
- [ ] Commit: `tools: the flash rule`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 4. Package, notices and the page

What a person downloads, with everything the licences ask for.

**Phase:** 5
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Rules for all six" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** Windows 11 on x64, more than one monitor, mixed DPI; Windows and other programs start, stop and kill the saver at any moment; command lines are any text.

**Build order:**

1. Write `tools/package.py`'s archive. Done when: a clean Windows runs it.
2. Correct `README.md`. Done when: it is true.

- [ ] Pack the six `.scr` files, licence and notices in `tools/package.py`. Done when: two runs give the same bytes. Cheaper substitute: a folder by hand.
- [ ] Carry the notices of both fonts, Selenium UI and the GPL in the archive with `tools/check_notices.py`. Done when: removing one fails the build. Cheaper substitute: a link.
- [ ] Install and remove on a clean Windows in `tests/test_windows.py`. Done when: all six are listed after and none is left. Cheaper substitute: the developer's machine.
- [ ] Show the six with pictures made by `saver-frames` in `README.md`. Done when: each picture equals its state and the text names no feature that is not there. Cheaper substitute: pictures of the page.
- [ ] Set the version in `app.json` and write `CHANGELOG.md`. Done when: the programs' own version equals it. Cheaper substitute: 0.0.0.
- [ ] Commit: `release: package and notices`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 5. The operator's look

The design was judged by eye, so the result is too, on a real screen at its real size. No other section waits for this one.

**Phase:** 99
**Needs:** operator
**Surface:** yes
**Fidelity:** `design/SPEC.md` "What is decided" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** Windows 11 on x64, more than one monitor, mixed DPI; Windows and other programs start, stop and kill the saver at any moment; command lines are any text.

**Build order:**

1. Show all six from the package. Done when: the operator has seen each for five minutes.
2. File what comes of it. Done when: each remark has an owner.

- [ ] Show all six from the archive of `tools/package.py` on the operator's own screen. Done when: each has Approved or a remark in `docs/operator-look.md`, in the operator's words. Cheaper substitute: a recording.
- [ ] Verify `design/screensavers.html` renders every Drift state (`drift-3`, `-38`, `-140`, `-345`, `-490`) plus Aurora and Starfield cleanly in Microsoft Edge on Windows with zero WebGL errors. Done when: Edge results are recorded in `docs/operator-look.md`. Cheaper substitute: assuming Chromium equals Edge.
- [ ] File each remark as a section with `add-todo`. Done when: `docs/operator-look.md` names the section beside each. Cheaper substitute: a note.
- [ ] Commit: `docs: the operator's look`

**Test checkpoint:** `python3 scripts/todo-graph.py validate` exits 0 with each remark of `docs/operator-look.md` owned by a section.

## Verification

- `python3 tools/package.py` gives the same archive twice, and it runs on a clean Windows.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
