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

**Requests that end with this section:** `1798054539685880-71b187` (the website), `1798056287269833-196a11` (the texts), `1798057112462357-402054` (the icon) and `1798058744387930-c44729` (the link in the README and in GitHub's website field). All are built and wait for the publication.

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

- [x] Copy the site kit `tools/common/` of Impossible Icons and give it this repository's facts in `family.json`. Done when: `tools/website.py` builds the frame, the guides and `site.json`, a test compares each copied file with the digest it was copied with, and a family address that is no https address, or is missing, refuses the build. Cheaper substitute: an own template.
- [x] Compile `engine/` and `src/saver.c` to WebAssembly in `tools/website.py`, with `site/engine.c` as the host. Done when: a test draws the same seed, second, size and settings with a native build and with the page's, for all six, both as one frame and through the loop, byte for byte. Cheaper substitute: a film of each.
- [x] Show all six in one view, each full screen at a click and with its real settings, in `site/`. Done when: a browser test in Chromium, Firefox and WebKit starts, sets and leaves each by pointer, touch and keyboard, with Glyphfall's colour and its Reset and Clock's 24 hours as the only settings, by `design/SPEC.md` "Settings". A setting shows at once, Reset gives `#248CFF`, Clock starts with the format of the reader's system, choices are kept for the next visit, and the other four say that they have no settings. The test reads changed pixels, and the checkpoint fails when `tools/browser/product.mjs` is missing. Cheaper substitute: links to six pages.
- [x] Draw the still picture of each saver at the build with the same engine. Done when: the page shows all six without scripts, without WebAssembly and before the engine has loaded, and keeps it, with a sentence that says why, when the engine does not load, its worker ends or there is no memory. A browser test makes each of these happen, and a full screen that is refused fills the window instead. Cheaper substitute: an empty panel.
- [x] Run one saver at a time in a worker, at rest when it is out of view, in a hidden tab, on a battery at or under a fifth, or when less movement is asked. Done when: a test counts no frame in each of these cases and frames again when the cause ends, one worker at most is alive, Pause and Play say what they do, Play starts one for a reader who asked for less movement but not out of view or in a hidden tab, and a browser that does not tell its battery plays. Cheaper substitute: a pause button.
- [x] Bound what a device has to do. Done when: a panel is drawn at 640 x 360 at most and a full screen at 1280 x 720 at most, a test reads both, the worker gives the time of each frame to `saver_cost`, and a test with slow frames sees the loop draw smaller, stop at half and come back while its time goes on. Cheaper substitute: the size of the screen.
- [x] Prove in `tests/test_site.py` that no saver flashes. Done when: twenty seconds of each at 30 frames a second, drawn by the page's engine, have no more than three flashes in any second in a quarter of any ten degree field, for light and for strong red, and a planted flash of each kind is refused. Cheaper substitute: a sentence.
- [x] Publish with `.github/workflows/pages.yml` on a push to `main`, after the browser test. Done when: `https://screensavers.impossibleos.co/` gives the built files byte for byte, read back by the workflow with `python3 tools/drift.py --built build/site --live-only`, which fails for a missing, a changed and an unreachable file. The whole site is built and tested before the job that publishes starts, one publication runs at a time from the newest `main`, a failed one leaves the last site, and a test refuses a workflow in which any job but the publishing one can write. Cheaper substitute: the github.io address.
- [x] Tell lanes `impossible/apps`, `impossible/brand`, `impossible/watcher` and `cadence/oliver-grant` that the address answers. Done when: the family list of the SDK has `https://screensavers.impossibleos.co` and its site links the others. Cheaper substitute: links from here alone.
- [ ] Commit: `site: screensavers.impossibleos.co`

**Test checkpoint:** `python3 -m unittest tests.test_site`, `python3 tools/website.py --out build/site` and `node tools/common/browser/check.mjs build/site --all` exit 0, and `python3 tools/drift.py --built build/site --live-only` exits 0 against the live address.

## 4. In step with the family

> **Started:** 2026-12-24T08:27Z

**Corrected 2026-12-24:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-23T20:45Z; its review chain is kept as `docs/reviews/01-savers/D01-T06-s4-chain1.md`.

Operator, 2026-12-22: "everything should be kept in sync, and there should be no drift. So implement the mechanisms for this. We also need to implement mechanisms for doc and GitHub pages drift." The operator, 2026-12-23: "please make sure that all repos push promptly when it is safe or appropriate."

**Request that ends with this section:** `1798058048824566-46263b` (each new look follows by itself).

**Corrected 2026-12-23:** The shared check and repair is `tools/common/drift.py` of the site kit, which §3 copied from Impossible Icons, and not a tool of the SDK. It reads the `rows` of `family.json`, and only the website and the links have a row today. The icons come from Impossible Icons now, and the banners stay with Impossible Brand. Brand is the maker of `identity/`'s banners at `identity/programs/screensavers/`. README and docs are written by hand here, so there is no made part of them to renew until §2: what a check can hold is their pictures, links and names. The program's own Build tests the program, so a repair may only touch what the website, the README and the desktop shortcuts show.

**Corrected after the plan review of 2026-12-23:** Code of another repository is never put on `main` by a machine, so the job that writes needs no patch from a job that ran foreign code, and no repair can change the program without its Build. A repair works in a checkout that is thrown away, which answers a full disk and a crash. Lane `cadence/oliver-grant` reported the operator's words of 2026-12-23 22:33: the old screens may stay on the site "as long as, as they are being build the site gets updated and also in all other repos where the screens are shown". The site is drawn by `engine/`, so it follows a painter by itself, and an item below holds the other places to it.

**Corrected 2026-12-24, what a run that breaks off leaves:** The item on the repair asked that such a run leaves `main` and the website as they were. Git and GitHub Pages are two services with no common commit, so between the landing on `main` and the publication there is always a moment in which a run can end, whatever the order, and two reviews in a row found it. What can be kept, and is asked now: before the landing nothing has changed; after it `main` is whole, tested and right, the website of before stays whole in its place, and the next look finds the website behind `main` and publishes it without a hand. A look is planned every six hours, and GitHub may start it later. The run's last job names in the issue a publication that failed or was cancelled. A run that ends so early that this job does not run either names nothing, and the next look's own record shows the website that was behind. The other way round, the website first, was not taken: a push in between would leave a website that no commit of `main` stands for.

**Corrected 2026-12-24, how a text is read:** The checks of the texts looked for links and pictures with patterns, and each review found another way to write one. `tools/copies.py` reads a text with a CommonMark parser now, as GitHub does, and looks at the HTML that comes out.

**Corrected after the plan review of 2026-12-24:** A machine repairs the three banners of Impossible Brand and the family's list, and no icon: the program's icon is a set with two SVG drawings, which are code, and an ICO made here from two of its pictures, so a person or a run takes it whole, and drift only names it. An owner's newer code or a text that needs a person holds up neither the repair of a picture nor the publication of the website. A picture that a machine fetched has to be a whole PNG of the size of its place before it lands.

**Phase:** 0
**Needs:** none
**Surface:** no
**Threat model:** a copy that nobody updated; a repair that would overwrite prose; a source that cannot be reached; work that only one computer holds; code or a file of another repository that a scheduled job runs or puts on `main`; two repairs at once, and a repair of an older `main`; a run that ends before the landing, between the landing and the publication, or during the publication; a pull that changes the program without its Build.
**Added by the plan review of 2026-12-24** to the threats: a picture that its owner published half or in another size, a drawing that holds a script, and a fault that waits for a person while another copy or the website has to be renewed.

**Build order:**

1. Name every copy and its source. Done when: a copy without a source fails.
2. Find drift. Done when: each planted drift is named.
3. Repair it. Done when: what is generated is repaired without a hand.

- [x] Take the kit `tools/common/` as Impossible Icons has it on `main` today, whose repair, issue and report were mended since §3. Done when: the copy, its digests and its own tests pass here. Cheaper substitute: the older copy.
- [x] List what is copied here with its owner in the `rows` of `family.json`. The three banners from Impossible Brand and the family's list are repaired by a machine. The icons and the site's icon files from Impossible Icons are only named, and so is code: `tools/common/`, `sdk.json` and the kits, whose own list `.conclave/kits.json` and own check stay as they are. Done when: `tests/test_family.py` reads what git holds under `identity/` and `tools/common/`, and fails for a file that no row names or two rows name. Cheaper substitute: a paragraph.
- [x] Keep one record of the digests, `site/copies.json`, made by `tools/copies.py`, in place of the table in `identity/README.md`. Done when: `--write` asks the owner's `main` for the digest of each file and refuses a copy that is not the owner's, a missing source and an incomplete list, a local edit followed by `--write` is refused, a repair by the machine keeps the recorded row of what it may not fetch and renews the others, and `tests/test_readme.py` and `tests/test_site.py` read the record. The social picture that GitHub shows is put there by hand, so a changed one is named until the record says it was. Cheaper substitute: two lists.
- [x] Check in `tools/copies.py` what is no copy. Done when: every local link, anchor and picture of `README.md`, `AGENTS.md`, `identity/README.md` and `docs/savers.md` exists however CommonMark or HTML lets it be written, a light picture stands behind the light theme and a dark one behind the dark, a condition on the theme that is not understood is named, both texts name the six as `tools/website.py` does, `sdk.json` names a commit on `main` of Impossible SDK, and `identity/icon.ico` shows the pictures beside it, with one planted drift of each named. Cheaper substitute: a check of links.
- [x] Compare the live site and its six savers with `main` in `tools/drift.py`. Done when: every served file is compared with the one built from this commit, a build of another commit is refused, an old live file is named, and a source or site that cannot be reached gives exit 2 and not 0, also after a row that passed. Cheaper substitute: a look at the page.
- [x] Repair every six hours with `.github/workflows/drift.yml`. Done when: the job that writes runs only the code of `main`, takes only the pictures and the list named above, and puts them on a branch, the pictures are whole PNGs of the size of their place, the site is built and tested from that very commit whatever prose waits for a person, `main` takes it without force and only when it still stands where the repair began, the site is published again when it alone differs, prose and code become one issue that an outage never closes, a run that breaks off before the landing leaves `main` and the site as they were, one that breaks off after it leaves a whole site of before that the next look brings up to date, and the issue names what did not come. `tests/test_family.py` refuses a second repair at once, a tested job that may write and a path outside the list. Cheaper substitute: a mail.
- [x] Prove the repair at the workflow's real borders. Done when: on a branch `waiting/drift` with a planted old picture and a planted wrong link, a run on GitHub puts the owner's picture back, tests it and lands it on that branch, and names the link; a push in between refuses the landing; a run on `main` in step changes nothing; and a website whose publication was broken off is found behind `main` by the next look, which builds, tests and publishes it and reads it back. Cheaper substitute: reading the workflow.
- [x] Let every place that shows a saver follow the engine. Done when: the site names in `docs/savers.md` one ready picture of each saver at a fixed address, `stills/<name>.jpg`, whose digest is in `site.json`; `tests/test_site.py` fails when a picture of a saver in this repository's README or site is not the one the engine draws; each section that builds an accepted look into a CPU painter (`D01 T03` and `D01 T05`) says in its last item that the site, its stills and the README's pictures follow in the same push; and lane `impossible/apps` has the addresses. Cheaper substitute: new pictures by hand.
- [x] Write in `AGENTS.md`, `docs/codex-runner-prompt.md` and `docs/unattended-prompt.md` when to push: at each stamp, at the latest when the oldest commit is 4 hours old or there are 15, and a refused push is repaired before new work. Done when: all three say it, with the one way to take `main` in: a merge when a review has seen a commit, a rebase when none has. Cheaper substitute: a habit.
- [x] Put the description, the address and the topics of `family.json` in the box on GitHub with `python3 tools/drift.py --about`. Done when: the row `about` is in step, which the command reads back, and a second run after a half one finishes it. Cheaper substitute: the old line.
- [ ] Commit: `tools: in step with the family`

**Test checkpoint:** `SITE=1 python3 -m unittest tests.test_family tests.test_readme tests.test_site` exits 0 with the website's tests run and none skipped but those that say why, on GitHub in the Site run of the same commit, `python3 tools/copies.py` exits 0, and `python3 tools/drift.py --built build/site` exits 0 with every row in step against the live address, where `build/site` is the artifact that GitHub built from the same commit: another version of the compiler gives other bytes of the same engine.

## Verification

- `python3 ../SDK/tools/app_build.py .` measures every limit.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
