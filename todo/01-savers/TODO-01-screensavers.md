---
schema_version: 1
id: screensavers
domain: 01-savers
status: active
title: "TODO-01 -- Screensavers"
---

# TODO-01 -- Screensavers

> **Goal:** Six original screensavers run as Windows screensavers, smooth on any screen and light on the machine.

> **Current state:** Measured 2026-11-23. The repository holds only the template program. Nothing here waits for Impossible OS.

## Inputs

- Impossible SDK `docs/specs/2026-11-23-interface-and-apps-design.md`: where a feature belongs.
- `sdk.json`: the SDK commit. Windows use Impossible UI as its controls arrive, and the window sample's drawing until then.


## Outcome

- Silk, Starfield, Aurora, Glyphfall, Drift and Clock run from one engine as `.scr` programs.
- Each settles at the screen's own rate and uses under a fifth of one core at 1080p.


**Adjacency:** all=not-applicable (keeps only its own settings or saved game, owned by its own section)

**Adjacency rationale:** Nothing else is recorded.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Frame engine and noise | -- | [ ] |
| 2 | §2 | Silk, Aurora and Drift | §1 | [ ] |
| 3 | §3 | Starfield, Glyphfall and Clock | §1 | [ ] |
| 4 | §4 | Windows screensaver programs | §2, §3 | [ ] |
| 5 | §5 | Settings and what is kept | §4 | [ ] |

## 1. Frame engine and noise

A deterministic clock-driven frame loop, fixed-point maths, seeded random numbers and smooth noise.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Write `engine/frame.c`. Done when: the same seed and time give the same bytes
2. Cover it in `tests/engine_tests.c`. Done when: the checks fail on a planted fault.

- [ ] Write fixed-point sine, square root and noise in `engine/maths.c`. Done when: each is within its stated error of a reference table. Cheaper substitute: floating point.
- [ ] Draw additive lines, glows and fades into a pixel buffer in `engine/paint.c`. Done when: reference frames match. Cheaper substitute: one brush.
- [ ] Scale quality to the time a frame takes. Done when: a test clock that runs slow lowers the work within 10 frames. Cheaper substitute: fixed work.
- [ ] Commit: `engine: frames, maths and paint`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

## 2. Silk, Aurora and Drift

The flowing ones: brand ribbons, northern lights and the logo drifting through soft light. All art is ours.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Write `engine/flow.c`. Done when: three savers give their reference frames
2. Cover it in `tests/engine_tests.c`. Done when: the checks fail on a planted fault.

- [ ] Draw Silk's ribbons from noise in `engine/silk.c`. Done when: 100 frames match for a seed. Cheaper substitute: a looped picture.
- [ ] Draw Aurora's curtains in `engine/aurora.c`. Done when: 100 frames match for a seed. Cheaper substitute: a gradient.
- [ ] Move the logo in `engine/drift.c` without ever resting in one place. Done when: every pixel is dark at least a third of an hour's frames. Cheaper substitute: a bounce.
- [ ] Commit: `engine: silk, aurora and drift`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

## 3. Starfield, Glyphfall and Clock

The particle and text ones. Glyphfall uses our own signs; the clock moves so that nothing burns in.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Write `engine/particles.c`. Done when: three savers give their reference frames
2. Cover it in `tests/engine_tests.c`. Done when: the checks fail on a planted fault.

- [ ] Fly through stars with depth and streaks in `engine/starfield.c`. Done when: 100 frames match for a seed. Cheaper substitute: dots.
- [ ] Let our own signs fall in `engine/glyphfall.c`. Done when: 100 frames match for a seed. Cheaper substitute: letters of a font.
- [ ] Draw the time large and moving in `engine/clock.c`. Done when: every minute of a day draws, in 12 and 24 hours. Cheaper substitute: one format.
- [ ] Commit: `engine: starfield, glyphfall and clock`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

## 4. Windows screensaver programs

The Windows contract: full screen on every monitor, preview in the settings dialog, configuration, and leaving at once.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** WinUI's controls and spacing through Impossible UI; own drawing only where the program is its own picture.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** WinUI's controls through Impossible UI where there are controls; its own drawing elsewhere.
**Chrome:** none while running; a small settings window.

**Build order:**

1. Write `src/saver.c`. Done when: Windows lists and runs all six
2. Walk it by keyboard alone. Done when: the walk in `tests/` passes.

- [ ] Answer `/s`, `/p` and `/c` in `src/saver.c`. Done when: each is driven by a test and exits cleanly. Cheaper substitute: `/s` only.
- [ ] Cover every monitor at its own size and DPI. Done when: a two monitor run fills both. Cheaper substitute: the first monitor.
- [ ] Leave at key, click or real pointer movement, never at the first stray one. Done when: the event table passes. Cheaper substitute: any event.
- [ ] Stop drawing when the screen is off. Done when: a test sees no frames. Cheaper substitute: drawing on.
- [ ] Raise the program from tier 0 to tier 1 in `app.json` and `CMakeLists.txt` with the first window call. Done when: the build's measured tier equals the declared one. The SDK refuses a program that declares more than it uses (2026-12-16).
- [ ] Commit: `savers: the Windows contract`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 5. Settings and what is kept

Each saver's choices is kept between runs in the user's folder, safely.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** WinUI's controls and spacing through Impossible UI; own drawing only where the program is its own picture.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** WinUI's controls through Impossible UI where there are controls; its own drawing elsewhere.
**Chrome:** none while running; a small settings window.

**Build order:**

1. Write `src/settings.c`. Done when: a restart brings it back
2. Walk it by keyboard alone. Done when: the walk in `tests/` passes.

- [ ] Save with a version and a checksum in `src/settings.c`. Done when: killing the program at any moment leaves the old or the new file. Cheaper substitute: writing in place.
- [ ] Set a damaged file aside and start. Done when: every cut-off prefix of the file starts cleanly. Cheaper substitute: deleting it.
- [ ] Show the settings and their effect at once. Done when: each setting has a test that reads it back. Cheaper substitute: a restart to apply.
- [ ] Commit: `settings and what is kept`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## Verification

- All six run for ten minutes on Windows without growing in memory.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
