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
| 3 | §3 | Website where the six savers run | -- | [ ] |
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

> **Started:** 2026-12-23T19:46Z

Operator, 2026-12-22 21:57: "For Brand, Fonts, Screensavers, its GitHub pages should showcase all the assets in a clever way with drift detection and repair for all assets". GitHub Pages is on with the build type workflow, and `screensavers.impossibleos.co` points to it.

The six run live in the page from `engine/`, compiled to WebAssembly, so the website cannot differ from the program. `design/screensavers.html` stands in for a saver until its painter is verified, and the page says which is which.

**Corrected 2026-12-23:** All six CPU painters are verified (D01 T01 §2, §3, §7, §14, §15, §16), so all six run from `engine/` and nothing stands in. The page runs the host's own loop too, `src/saver.c`, which keeps the pace and draws smaller when a device is slow. The site kit is the one the family's sites have, `tools/common/` of Impossible Icons, copied byte for byte. It needs no newer SDK and no picture of §2, so this section waits for neither. A lane asked for the website next, which the operator's words above already ask for, so §3 and §4 move to phase 0.

**Phase:** 0
**Needs:** none
**Surface:** no
**Threat model:** a site older than `main`; a phone that gets hot; a reader who asked for less movement or without scripts; a flash that can hurt; a family list that cannot be fetched; a workflow token with more rights than it needs.

**Added by the plan review of 2026-12-23** to the threats: a check that passes without checking; the engine that does not load, a worker that ends, no memory for a size and a full screen that is refused; a family address that is not https; a build that stops half way, a publication that fails and two that overlap.

**Build order:**

1. Copy the kit and build the engine for the page. Done when: its frames are those of the program.
2. Build the page with the kit. Done when: all six run and can be set.
3. Publish. Done when: the live site is the built one.

- [ ] Copy the site kit `tools/common/` of Impossible Icons and give it this repository's facts in `family.json`. Done when: `tools/website.py` builds the frame, the guides and `site.json`, a test compares each copied file with the digest it was copied with, and a family address that is no https address, or is missing, refuses the build. Cheaper substitute: an own template.
- [ ] Compile `engine/` and `src/saver.c` to WebAssembly in `tools/website.py`, with `site/engine.c` as the host. Done when: a test draws the same seed, second, size and settings with a native build and with the page's, for all six, both as one frame and through the loop, byte for byte. Cheaper substitute: a film of each.
- [ ] Show all six in one view, each full screen at a click and with its real settings, in `site/`. Done when: a browser test in Chromium, Firefox and WebKit starts, sets and leaves each by pointer, touch and keyboard, with Glyphfall's colour and its Reset and Clock's 24 hours as the only settings, by `design/SPEC.md` "Settings". A setting shows at once, Reset gives `#248CFF`, Clock starts with the format of the reader's system, choices are kept for the next visit, and the other four say that they have no settings. The test reads changed pixels, and the checkpoint fails when `tools/browser/product.mjs` is missing. Cheaper substitute: links to six pages.
- [ ] Draw the still picture of each saver at the build with the same engine. Done when: the page shows all six without scripts, without WebAssembly and before the engine has loaded, and keeps it, with a sentence that says why, when the engine does not load, its worker ends or there is no memory. A browser test makes each of these happen, and a full screen that is refused fills the window instead. Cheaper substitute: an empty panel.
- [ ] Run one saver at a time in a worker, at rest when it is out of view, in a hidden tab, on a battery at or under a fifth, or when less movement is asked. Done when: a test counts no frame in each of these cases and frames again when the cause ends, one worker at most is alive, Pause and Play say what they do, Play starts one for a reader who asked for less movement but not out of view or in a hidden tab, and a browser that does not tell its battery plays. Cheaper substitute: a pause button.
- [ ] Bound what a device has to do. Done when: a panel is drawn at 640 x 360 at most and a full screen at 1280 x 720 at most, a test reads both, the worker gives the time of each frame to `saver_cost`, and a test with slow frames sees the loop draw smaller, stop at half and come back while its time goes on. Cheaper substitute: the size of the screen.
- [ ] Prove in `tests/test_site.py` that no saver flashes. Done when: twenty seconds of each at 30 frames a second, drawn by the page's engine, have no more than three flashes in any second in a quarter of any ten degree field, for light and for strong red, and a planted flash of each kind is refused. Cheaper substitute: a sentence.
- [ ] Publish with `.github/workflows/pages.yml` on a push to `main`, after the browser test. Done when: `https://screensavers.impossibleos.co/` gives the built files byte for byte, read back by the workflow with `python3 tools/drift.py --built build/site --live-only`, which fails for a missing, a changed and an unreachable file. The whole site is built and tested before the job that publishes starts, one publication runs at a time from the newest `main`, a failed one leaves the last site, and a test refuses a workflow in which any job but the publishing one can write. Cheaper substitute: the github.io address.
- [ ] Tell lanes `impossible/apps`, `impossible/brand`, `impossible/watcher` and `cadence/oliver-grant` that the address answers. Done when: the family list of the SDK has `https://screensavers.impossibleos.co` and its site links the others. Cheaper substitute: links from here alone.
- [ ] Commit: `site: screensavers.impossibleos.co`

**Test checkpoint:** `python3 -m unittest tests.test_site`, `python3 tools/website.py --out build/site` and `node tools/common/browser/check.mjs build/site --all` exit 0, and `python3 tools/drift.py --built build/site --live-only` exits 0 against the live address.

## 4. In step with the family

> **Started:** 2026-12-23T20:45Z

Operator, 2026-12-22: "everything should be kept in sync, and there should be no drift. So implement the mechanisms for this. We also need to implement mechanisms for doc and GitHub pages drift." The operator, 2026-12-23: "please make sure that all repos push promptly when it is safe or appropriate."

**Corrected 2026-12-23:** The shared check and repair is `tools/common/drift.py` of the site kit, which §3 copied from Impossible Icons, and not a tool of the SDK. It reads the `rows` of `family.json`, and only the website and the links have a row today. The icons come from Impossible Icons now, and the banners stay with Impossible Brand. Brand is the maker of `identity/`'s banners at `identity/programs/screensavers/`. README and docs are written by hand here, so there is no made part of them to renew until §2: what a check can hold is their pictures, links and names. The program's own Build tests the program, so a repair may only touch what the website, the README and the desktop shortcuts show.

**Phase:** 0
**Needs:** none
**Surface:** no
**Threat model:** a copy that nobody updated; a repair that would overwrite prose; a source that cannot be reached; work that only one computer holds; code or a file of another repository that a scheduled job runs or puts on `main`; two repairs at once, and a repair of an older `main`; a pull that changes the program without its Build.

**Build order:**

1. Name every copy and its source. Done when: a copy without a source fails.
2. Find drift. Done when: each planted drift is named.
3. Repair it. Done when: what is generated is repaired without a hand.

- [ ] List what is copied here with its owner in the `rows` of `family.json`: `tools/common/`, the icons and the site's icon files from Impossible Icons, the three banners from Impossible Brand, the family, the box on GitHub, the SDK pin and the kits. Done when: `tests/test_family.py` reads the files that git holds under `identity/`, `tools/common/` and the kits' own list, and fails for one that no row and no list names. Cheaper substitute: a paragraph.
- [ ] Keep one record of the digests, `site/copies.json`, made by `tools/copies.py` from the rows. Done when: `python3 tools/copies.py` exits 1 for a changed copy, `--write` renews the record after a repair, and `tests/test_readme.py` and `tests/test_site.py` read their digests there. Cheaper substitute: two lists.
- [ ] Check what is no copy in `tools/copies.py`: the pictures and links that `README.md`, `AGENTS.md` and `docs/*.md` name exist, `sdk.json` names a commit that is on `main` of Impossible SDK, each file of `.conclave/kits.json` has its digest, and `identity/icon.ico` shows the picture of `identity/icon-256.png` and `-64.png`. Done when: one planted drift of each fails by name. Cheaper substitute: a check of links.
- [ ] Compare the live site and its six savers with `main` in GitHub. Done when: `tools/drift.py --built build/site` compares every served file, `engine.wasm` and the still pictures with the ones built from `main`, and one planted old file fails by name. Cheaper substitute: a look at the page.
- [ ] Repair every six hours with `.github/workflows/drift.yml`, on the model of Impossible Icons. Done when: a changed copy is fetched, tested, put on `main` without force and published, prose is never written, what a machine may not repair becomes one issue that closes by itself, a source that cannot be reached changes nothing, the job that runs the copied code can write nothing, and `tests/test_family.py` refuses a workflow in which it can. Cheaper substitute: a mail.
- [ ] Prove the repair on a planted drift. Done when: a run of the workflow on GitHub finds nothing on a `main` in step, and in a test the repair of a planted old copy gives the owner's bytes, a new record and a site that builds, while a planted change of prose stays as it was and is named. Cheaper substitute: reading the workflow.
- [ ] Write in `AGENTS.md`, `docs/codex-runner-prompt.md` and `docs/unattended-prompt.md` when to push: at each stamp, at the latest when the oldest commit is 4 hours old or there are 15, and a refused push is repaired before new work. Done when: all three say it. Cheaper substitute: a habit.
- [ ] Put the description, the address and the topics of `family.json` in the box on GitHub with `python3 tools/drift.py --about`. Done when: the row `about` is in step. Cheaper substitute: the old line.
- [ ] Commit: `tools: in step with the family`

**Test checkpoint:** `python3 -m unittest tests.test_family tests.test_readme tests.test_site` exits 0, `python3 tools/copies.py` exits 0, and `python3 tools/drift.py --built build/site` exits 0 with every row in step against the live address.

## Verification

- `python3 ../SDK/tools/app_build.py .` measures every limit.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
