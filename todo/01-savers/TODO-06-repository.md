---
schema_version: 1
id: repository
domain: 01-savers
status: active
title: "TODO-06 -- Limits, README, website and drift"
---

# TODO-06 -- Limits, README, website and drift

> **Goal:** The savers are light on every machine, their repository shows them as well as the program does, and nothing about them goes stale.

> **Current state:** Written 2026-12-23. No check of speed or resources, a README without banner or pictures, nothing published at `screensavers.impossibleos.co`, no check of drift.

## Inputs

- `app.json`, `sdk.json` and `design/SPEC.md`.
- Impossible Brand's banners for this program.
- The ten hours stay with `TODO-04-release.md`, and so do the package and its notices.

## Outcome

- A slow or greedy change fails the build by the name of its limit.
- A stranger sees the six on GitHub and runs them in the browser.
- Every copy, picture and page is repaired or named when it is out of date.

**Adjacency:** all=not-applicable (the sections add no record that people edit)

**Adjacency rationale:** Settings belong to D01 T01 §5, and choices to D01 T01 §11.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Speed and resource limits | T01 §4, T01 §5 | [ ] |
| 2 | §2 | README, banner, pictures and docs | T01 §4 | [ ] |
| 3 | §3 | Website where the six savers run | §2 | [ ] |
| 4 | §4 | In step with the family | §3 | [ ] |

## 1. Speed and resource limits

Operator, 2026-12-22 20:44: "Speed tests and low resource usage tests should be build into all Impossible repos." A saver that heats the machine or stutters fails its tests here, in every run.

Impossible SDK owns the shared check in `tools/app_build.py` and its first limits; it reads the limits of a program from `app.json`. When the pinned SDK has no such check, move the pin; when no SDK commit has it, ask `impossible/apps` and go on with the next row. D01 T04 §2 keeps the ten hours; this section keeps the short check of every build.

| Limit | At most |
| --- | --- |
| Start to first picture | 500 ms |
| Input in the settings window to its picture, at 150 percent | 50 ms |
| Leaving at a key or a movement | 100 ms |
| Processor time in ten idle seconds of the settings window | none |
| Memory, handles and drawing objects after 1,000 actions | what they were after 100 |
| Processor and graphics use while a saver runs | as measured when this is built, plus a tenth, on mains and on battery |

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** no
**Threat model:** other programs that use the computer while it is measured; a missing or absurd limit; a computer without a graphics card; a battery that saves power; six savers on several screens at once.

**Build order:**

1. Write the limits. Done when: a missing one fails the build.
2. Measure all six on both painters. Done when: each number stands beside its limit.
3. Keep it in every build. Done when: each planted fault fails by name.

- [ ] Write the limits of all six and of the settings window in `app.json`. Done when: the check reads each, and a missing, a misspelt and a negative one are refused by name. Cheaper substitute: numbers in a document.
- [ ] Measure start, input and leaving in the pixels of the real window with `tools/measure.py`. Done when: each saver passes on the CPU painter, and on the GPU painter for those that have one. Cheaper substitute: the time of an event without its picture.
- [ ] Measure processor, graphics card and memory of each saver for thirty seconds, on mains and on battery. Done when: the numbers are in `docs/performance.md` with the machine they were made on, and what was not measured says so. Cheaper substitute: one saver.
- [ ] Count drawn pixels, frames and allocations where a busy computer would blur a time. Done when: one frame too many fails. Cheaper substitute: times alone.
- [ ] Prove the check with planted faults in `tests/test_measure.py`: a draw that waits 60 ms, a timer that never rests, a leaked handle, a painter that is a fifth slower. Done when: each fails with the name of its limit. Cheaper substitute: a check that only passes.
- [ ] Commit: `tests: speed and resource limits`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 2. README, banner, pictures and docs

Operator, 2026-12-22 20:53: "For Sudoku, Minesweeper, Calculator, and Screensavers, give their repos the premium treatment like SDK, Fonts, Brand, and OS. Update the README, add branding, add badges, add screenshots, complete the docs, etc."

The order and look follow the README of Impossible SDK. It names only what is on `main` and proved, and says that there is no release yet. Impossible Brand has drawn the banners, light and dark, and sent them to this lane (message 1797972636118615-b78247). Sudoku D01 T01 §30 is the model and its `tools/readme.py` the pattern.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** no
**Threat model:** a picture or a sentence older than the program; a promise of something not built; a dead link; a reader with a dark page, on a phone or with a screen reader; a picture that shows a person's name or file.

**Build order:**

1. Make the pictures. Done when: the check fails for an old one.
2. Write README and docs. Done when: every link and claim is checked.
3. Set the GitHub page. Done when: it says what the README says.

- [ ] Put the banners of Impossible Brand in `identity/` and show them by theme in `README.md`. Done when: `tests/test_readme.py` finds the bytes Brand published. Cheaper substitute: the icon and the name.
- [ ] Make a picture of each of the six in `docs/pictures/` from the real program with `tools/pictures.py`. Done when: `tools/pictures.py --check` passes and fails for a picture the program no longer draws. Cheaper substitute: pictures of the design page.
- [ ] Write `README.md`: badges, the family's links, status, the six with their pictures, what works today, build, docs and licence. Done when: each feature names its verified section in a comment that `tests/test_readme.py` reads. Cheaper substitute: a list of plans.
- [ ] Write `docs/using.md`, `docs/settings.md`, `docs/accessibility.md` and `docs/building.md`. Done when: each setting and key the program has is in them and none that it lacks. Cheaper substitute: one page.
- [ ] Set description and topics of the GitHub page with `gh repo edit`. Done when: `gh repo view --json description,repositoryTopics` gives those that `tools/readme.py` has. Cheaper substitute: the description of today.
- [ ] Commit: `docs: README, pictures and docs`

**Test checkpoint:** `python3 -m unittest tests.test_readme` and `python3 tools/pictures.py --check` exit 0, and each planted fault fails.

## 3. Website where the six savers run

Operator, 2026-12-22 21:57: "For Brand, Fonts, Screensavers, its GitHub pages should showcase all the assets in a clever way with drift detection and repair for all assets". GitHub Pages is on with the build type workflow, and `screensavers.impossibleos.co` points to it. Impossible SDK owns the kit: template, family list, checks and repair.

The six run live in the page from `engine/`, compiled to WebAssembly, so the website cannot differ from the program. `design/screensavers.html` stands in for a saver until its painter is verified, and the page says which is which.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** a site older than `main`; a phone that gets hot; a reader who asked for less movement or without scripts; a flash that can hurt; a family list that cannot be fetched; a workflow token with more rights than it needs.

**Build order:**

1. Build the engine for the page. Done when: its frames are those of the program.
2. Build the page with the kit. Done when: all six run and can be set.
3. Publish. Done when: the live site is the built one.

- [ ] Compile `engine/` to WebAssembly in `tools/site.py`. Done when: the same seed and second give the same picture as the program's CPU painter, byte for byte. Cheaper substitute: a film of each.
- [ ] Show all six in one view, each full screen at a click and with its real settings. Done when: a browser test starts, sets and leaves each by pointer, touch and keyboard. Cheaper substitute: links to six pages.
- [ ] Run one saver at a time, at rest when it is out of view, on battery saving or when less movement is asked. Done when: a test sees no frame drawn in each of these cases. Cheaper substitute: a pause button.
- [ ] Publish with `.github/workflows/site.yml` on a push to `main`. Done when: `https://screensavers.impossibleos.co/` gives the built files byte for byte. Cheaper substitute: the github.io address.
- [ ] Tell lanes `impossible/apps`, `impossible/brand` and `impossible/watcher` that the address answers. Done when: the family list has Screensavers and its site links the others. Cheaper substitute: links from here alone.
- [ ] Commit: `site: screensavers.impossibleos.co`

**Test checkpoint:** the kit's own checks and `python3 -m unittest tests.test_site` exit 0 on this repository and its live address.

## 4. In step with the family

Operator, 2026-12-22: "everything should be kept in sync, and there should be no drift. So implement the mechanisms for this. We also need to implement mechanisms for doc and GitHub pages drift." Impossible SDK owns the shared check and repair; this section runs it here and gives it what only this repository has.

The operator, 2026-12-23: "please make sure that all repos push promptly when it is safe or appropriate."

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** a copy that nobody updated; a repair that would overwrite prose; a source that cannot be reached; work that only one computer holds.

**Build order:**

1. Name every copy and its source. Done when: a copy without a source fails.
2. Find drift. Done when: each planted drift is named.
3. Repair it. Done when: what is generated is repaired without a hand.

- [ ] List what is copied here with its source and commit: SDK pin, kits, banners, icons, family links. Done when: the check fails for a copy that is not in the list. Cheaper substitute: a paragraph.
- [ ] Check README, pictures, docs, settings, the live site and its six savers against the program in the build and in GitHub's. Done when: one planted drift of each fails by name. Cheaper substitute: a check of links.
- [ ] Repair generated parts on a schedule with the kit's workflow. Done when: planted drift is committed and published again, and prose is left alone and becomes an issue. Cheaper substitute: a mail.
- [ ] Write in `AGENTS.md` and `docs/codex-runner-prompt.md` when to push: at each stamp, at the latest when the oldest commit is 4 hours old or there are 15, and a refused push is repaired before new work. Done when: both say it. Cheaper substitute: a habit.
- [ ] Commit: `tools: in step with the family`

**Test checkpoint:** `python3 -m unittest tests.test_family` exits 0 on this repository and its live address, and each planted drift fails by name.

## Verification

- `python3 ../SDK/tools/app_build.py .` measures every limit.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
