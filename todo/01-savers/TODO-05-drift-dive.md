---
schema_version: 1
id: drift-dive
domain: 01-savers
status: active
title: "TODO-05 -- Drift, one dive that never repeats"
---

# TODO-05 -- Drift, one dive that never repeats

> **Goal:** Drift is one unbroken swim along a living reef that never comes to the same place twice, equal to the design page in both painters, and then better.

> **Current state:** Measured 2026-12-22. The operator approved the picture after two videos ("I approve") and set three more rules: fix the night glow and the rock first (done in the page the same day), no transitions, and scenes that are never the same. On the first film of the swim he asked for a slower camera and no "black" seam "where it meets", both done in the page the same day, and gave the runner the right to "make small improvements" (`design/SPEC.md` "Small improvements by the runner"). On 2026-12-23 he approved the slower swim: "Almost perfect. But I think the runner can handle the rest." The dive is in `design/screensavers.html` behind `driftLive` (0 in the page, 1 with `#living` or L), `design/SPEC.md` "The dive" is its contract, sixteen pictures, eight large ones, 22 close-ups and 8 strips of strokes are in `docs/design-log/drift-dive/`, its models are in `engine/dive_mesh.c`, and four tools read the page itself: `tools/dive_mesh.mjs` (models), `tools/dive_shaders.py` (whole shader sources with inputs and draw states), `tools/dive_closeup.py` (one animal alone) and `tools/check_dive_route.mjs` (the viewer's way). No painter draws it. The engine's Drift is the approved sea with a simulated school. It takes the place of `TODO-03-living-scenes.md` §25 to §31.

## Inputs

- `design/SPEC.md`: "The dive" is what to build, "Enhancement passes" how it is made better, "Pixel acceptance" how it is proved, "Changing the design" what may change without asking.
- `design/screensavers.html`: the exact source. Everything between `// ---- The cast:` and `function drift(t){`, and what `drift` does when `dive` is set.
- `docs/shaders.md`: what the pinned compiler refuses and how each case was met.
- `docs/design-log.md`, 2026-12-22: what was measured, tried and dropped.
- -> XREF: D01 T01 §16 -- the CPU painter that the dive joins
- -> XREF: D01 T02 §14 -- the GPU painter that the dive joins
- -> XREF: D01 T03 §15 -- the schools that §28 puts into the dive
- -> XREF: D01 T03 §32 -- what runs and records the enhancement passes
- -> XREF: D01 T04 §2 -- the soak tool that §34 runs
- -> XREF: D01 T04 §3 -- the flash rule that the swim must keep

How to work through it, for a session that starts here: take the sections in order. `tests/test_engine.py` and the C tests run through `python3 ../SDK/tools/prove.py .`, which sets the build they read; the page's tests run on their own. Never port from memory or from this file: write the shaders out with `python3 tools/dive_shaders.py`, read the function in the page, and prove the port on numbers before looking at a picture. When a picture is off, find the first stage where the numbers part. Never leave out a thing because it is small.

How close is close enough: the operator, 2026-12-22, "about the 1:1 pixel perfect; I meant as closely as possible". Every "inside `LIMITS`", "within 1/255" and "equal to the page" about a picture in this file is the aim. After two honest searches for the cause, the rule of `design/SPEC.md` "Pixel acceptance", "The dive is as close as possible", decides: record it, hold it there, and go on. Do not spend a section chasing single pixels. Whole numbers (the deal, the way, the models) stay exact. When this file and the page disagree, the page wins and this file is corrected in the same commit.

What may be made better on the way: the operator, 2026-12-22, "The runner itself should also be able to make small improvements." Finish the section's own work first and prove it equal. Then, where something small still looks less than real beside its source, make it better inside the limits of `design/SPEC.md` "Small improvements by the runner": the page first, then the painters that draw it, one commit of its own, before and after in `docs/design-log.md`, the pinned reviewer's word on the unlabelled pair, at most two in a section. What is larger goes through the `add-todo` skill. "Equal to the page" always means the page as it then is, so an improvement never loosens a limit.

## Outcome

- With no input but a seed and the time, both painters draw one swim with no cut, no fade and no repeat, equal to the page inside the limits of the contract.
- Every animal is named by a reader who is not told what it is.
- Three to eight enhancement passes on each painter have each left it better, and `python3 scripts/enhancement-pass.py --status` prints `clean` or `filed` for both.
- Strength 0 is still the approved sea.

**Adjacency:** all=not-applicable (the dive keeps no record and adds no setting)

**Adjacency rationale:** Drift has no settings (`design/SPEC.md` "Settings"). The seed of §13 is chosen by the program and never shown or kept.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | The dive proved in the design page | -- | [x] |
| 2 | §2 | One swim, no transition, never the same place | §1 | [ ] |
| 3 | §3 | The dive's models as an asset | §1 | [ ] |
| 4 | §4 | Rock without a drawn-out head or a seam | §1 | [ ] |
| 5 | §5 | What the operator asked of the older fish, checked on the new | §1 | [ ] |
| 6 | §6 | A manta with a body and a turtle with limbs | §1 | [ ] |
| 7 | §7 | Every animal named by a reader who is not told | §5, §6 | [ ] |
| 8 | §8 | The deal of places in the engine | §2 | [ ] |
| 9 | §9 | The viewer's way in the engine | §8, §12 | [ ] |
| 10 | §10 | The light of the hour in the engine | §8 | [ ] |
| 11 | §11 | What every animal does, in the engine | §8, §9 | [ ] |
| 12 | §12 | The outcrops' plans in the engine | §8 | [ ] |
| 13 | §13 | A new dive at every start | §8 | [ ] |
| 14 | §14 | The dive's water and specks as shaders | §2 | [ ] |
| 15 | §15 | The reef's rock and colonies as shaders | §4, §14 | [ ] |
| 16 | §16 | Gardens, pinnacles and meadows as shaders | §15 | [ ] |
| 17 | §17 | Fish, sharks and whales as shaders | §7, §14 | [ ] |
| 18 | §18 | Turtle, manta and jellyfish as shaders | §6, §14 | [ ] |
| 19 | §19 | The reef on the GPU | §9, §10, §15, T02 §14 | [ ] |
| 20 | §20 | Gardens, pinnacles, meadows on the GPU | §12, §16, §19 | [ ] |
| 21 | §21 | The animals on the GPU | §11, §17, §18, §20 | [ ] |
| 22 | §22 | The dive equal to its frames on the GPU | §1, §21 | [ ] |
| 23 | §23 | The dive at the screen's own rate | §22 | [ ] |
| 24 | §24 | The dive's water in the CPU painter | §9, §10, §12, T01 §16 | [ ] |
| 25 | §25 | The reef in the CPU painter | §3, §24 | [ ] |
| 26 | §26 | The animals in the CPU painter | §11, §25 | [ ] |
| 27 | §27 | The dive accepted in the CPU painter | §1, §26 | [ ] |
| 28 | §28 | Real schools in the dive | §11, §22, T03 §15 | [ ] |
| 29 | §29 | First pass: the scenery | §22, §23, T03 §32 | [ ] |
| 30 | §30 | Second pass: every animal | §29 | [ ] |
| 31 | §31 | Third pass: movement | §30 | [ ] |
| 32 | §32 | Up to five more passes, then filed | §31 | [ ] |
| 33 | §33 | The passes on the CPU painter | §27, §29 | [ ] |
| 34 | §34 | Ten hours of the dive without a repeat | §13, §28, §32, §33, T04 §2 | [ ] |

## 1. The dive proved in the design page
> **Started:** 2026-12-23T08:09Z

The dive is in `design/screensavers.html` behind `driftLive`. Its sixteen pictures in `docs/design-log/drift-dive/` (`drift-dive-<seconds>.png`, 960 x 540) were drawn on 2026-12-22 by `draw` of `design/check_preview.py`, in Chromium with its software renderer, seed 12345. This section makes them the reference frames the painters are held to, and proves that a check can fail. It changes no look.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox; the approved picture at strength 0 and the tests that hold it must not change; a failed source must fail the check and never draw the approved sea in silence; a change to a builder changes `engine/dive_mesh.c`, rebuilt by its tool in the same commit; `STATES` and its 22 frames are read by `tools/check_frames.py` and `tests/test_check_frames.py` and must not change; `tests/test_silk_living.py` walks the whole of `LIVING` as if every entry were Silk, so it must be told to take Silk's alone before Drift's are added; a frame takes 3 to 10 seconds in the software renderer, so no test may draw more than it needs.

The plan review added to the threats: a renderer without a half-float target must never write the approved sea as a dive reference, and `tests/test_silk_living.py` hands its publication calls Silk's files alone.

**Corrected 2026-12-23:** The plan review found that a renderer without `HDR` could write the approved sea as the dive's references, that Firefox and the restored context could pass on the approved sea, that a filtered Silk test would meet missing Drift files, and that the wrong seed, the small animals, `#living`, the L key and the ways to compile had no check that can fail. Each has one below.

**Corrected 2026-12-23:** Chromium's software renderer does not give the approved pictures here, though this section says they came from it. Firefox's gives them. Two causes were in the page and are repaired there: the renderers' own sine, and half floats that one rounds and another cuts. What is left in Chromium is its coarser edges, so the dive's references are drawn in Firefox and Chromium is the second browser. Fifteen of the sixteen are inside `LIMITS["drift"]` of the approved pictures. The one at 3546 seconds is held to one and a half times what was measured, by "Pixel acceptance": the approved picture placed the sardines of the ball with an inexact sine.

**Build order:**

1. Add the states and the frames. Done when: the check draws sixteen dive states and passes.
2. Prove that each check can fail. Done when: a broken source, a moved picture and a wrong seed are each refused.

- [x] Make `tests/test_silk_living.py` take only the entries of `preview.LIVING` whose saver is `silk`. Done when: its tests see four states before and after Drift's are added, and its two publication calls pass `--savers silk`. Cheaper substitute: a second mapping the checker does not know.
- [x] Add `drift-dive-26`, `-168`, `-266`, `-346`, `-660`, `-986`, `-1146`, `-1306`, `-1786`, `-1946`, `-2586`, `-2906`, `-3386`, `-3546`, `-3706` and `-3866` to `LIVING` in `design/check_preview.py`, each `("drift", t, "driftLive=1")`. Done when: `STATES` still has 22 entries and `--living --savers drift` reads and writes only these sixteen. Cheaper substitute: fewer states.
- [x] Refuse a dive that did not run in `draw` of `design/check_preview.py`, before a file is staged. Done when: with `HDR` false, `--living --write --savers drift` exits with the state's name and every reference is byte for byte as before. Cheaper substitute: a look at the pictures.
- [x] Compare the pictures `--write` has just drawn with the published files read back, in `design/check_preview.py`. Done when: a write draws each state once and a file changed on the way is refused. Cheaper substitute: drawing twice.
- [x] Write the frames with `python3 design/check_preview.py --living --write --savers drift`. Done when: sixteen 960 x 540 PNGs are in `design/frames/living/`, and each is inside `LIMITS["drift"]` of the picture of the same name in `docs/design-log/drift-dive/`, but the one at 3546 seconds, which is held to one and a half times what was measured (**Corrected 2026-12-23**, `HELD` in the script and "Pixel acceptance" in `design/SPEC.md`). Cheaper substitute: copying the pictures.
- [x] Name what each state holds in `tests/test_drift_dive.py`. Done when: a table there gives, for each state, its place, homes and visitor from the page's `sceneOf(legAt(t))`, every kind of place and every animal of `CAST` but the remora and the chromis is in at least one, those two are in `drift-dive-2906` and `drift-dive-168`, the animals come from the lists the page really draws, so that `sailfish`, `clownfish` and `moray` count only when they are made, and the test fails when the deal changes or a follower is taken out. Cheaper substitute: a comment.
- [x] Prove the seed in `tests/test_drift_dive.py`. Done when: the page opened with `#seed=N` for another N deals another place at 168 seconds and its picture is refused against `drift-dive-168`. Cheaper substitute: setting `driftSeed`.
- [x] Prove `#living` and the L key for Drift in `tests/test_drift_dive.py`. Done when: the page opened with `#living` draws `drift-dive-168`, L brings back the approved sea and L again the dive. Cheaper substitute: setting `driftLive`.
- [x] Prove in `tests/test_drift_dive.py` that strength 0 is the approved sea. Done when: the five approved Drift frames pass with `driftLive=0` after a dive state was drawn in the same page. Cheaper substitute: a fresh page.
- [x] Prove that a failed source is loud in `tests/test_drift_dive.py`. Done when: with `CAST_FS`, `LAND_FS` and `DIVE_WATER_FS` each made invalid in turn, the page reports the error with the source's tag and the check fails. Cheaper substitute: reading `castProgram`.
- [x] Prove the fallback in `tests/test_drift_dive.py`. Done when: with `HDR` made false the page at `driftLive` 1 draws the approved sea with no WebGL error. Cheaper substitute: reading the line.
- [x] Lose and restore the context at `driftLive` 1 in `tests/test_drift_dive.py`. Done when: after `WEBGL_lose_context` and its restore the state at 168 seconds is inside `LIMITS["drift"]` of `drift-dive-168`, before the loss and after it. Cheaper substitute: a reload.
- [x] Draw the dive in both browsers in `tests/test_drift_dive.py`. Done when: `HDR` is true in Firefox and in Chromium, the check draws all sixteen in Firefox, and Chromium draws the states at 168, 1306, 1786 and 2906 seconds with zero WebGL errors, each held to one and a half times what was measured (**Corrected 2026-12-23**, `design/SPEC.md` "Pixel acceptance"). A difference between the browsers is recorded in `docs/design-log.md`, and what the page causes is solved. Cheaper substitute: one browser alone.
- [x] Keep the page's 24 program names in `tests/test_shaders.py`. Done when: the test reads every call of `program`, allows an id that is not a literal only inside `variant` and `castProgram`, allows `gl.createProgram` only inside `program`, and refuses a planted third way of each kind. Cheaper substitute: a count by hand.
- [x] Say in `design/SPEC.md` "Pixel acceptance" that `--living` also holds Drift's sixteen dive states and how to read one saver's. Done when: the paragraph names both savers, their times and `--savers drift`. Cheaper substitute: the script's help text.
- [x] Commit: `design: the dive proved in the page`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 design/check_preview.py --living` exits 0 with Silk's four and Drift's sixteen, and `python3 -m unittest tests.test_drift_dive tests.test_drift_life tests.test_shaders tests.test_silk_living` passes and fails when `driftLive` is forced to 0.

> **Verified:** 2026-12-23 | §1 | 614d3f331857c0a3c31e7ca515b64c5e81a30ffe
> **Review:** `docs/reviews/d01-t05-s1.json`

## 2. One swim, no transition, never the same place

The operator's rule of 2026-12-22: no "transitions" between scenes, "have the camera move into a scene", "scenes should never be the same". `tools/check_dive_route.mjs` already measures the way from the page's own functions. This section proves the rule on the picture too.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox; the approved picture at strength 0 and the tests that hold it must not change; a failed source must fail the check and never draw the approved sea in silence; a change to a builder changes `engine/dive_mesh.c`, rebuilt by its tool in the same commit; the way is a formula of time, so a fault can sit at one second in an hour and must be looked for, not looked at; the start (place 0 has no place before it) and the end of a chapter are special cases.

**Build order:**

1. Hold the way by numbers. Done when: the route tool runs in the tests.
2. Hold it by pictures. Done when: no frame of a swim is a cut, a fade or a pop.

- [ ] Run `node tools/check_dive_route.mjs` in `tests/test_drift_dive.py` for four seeds over 9,000 seconds. Done when: it exits 0, and exits 1 when `TRAVEL` is set to 20, when the lift over an outcrop is taken out of `diveAt`, and when `chance` ignores the place's number. Cheaper substitute: one seed.
- [ ] Compare the tool's `wall` with the page's in `tests/test_drift_dive.py`: draw `wall(X, v)` of the page's `REEF` into a float target at 1,000 seeded points. Done when: the two agree within 0.01 m, on both sides of a canyon. Cheaper substitute: trusting the copy.
- [ ] Prove that there is no cut in `tests/test_drift_dive.py`. Done when: over 240 seconds from 100 seconds, two frames 1/30 s apart sampled every 2 seconds at 320 x 180 differ by a mean of at most 5 steps (the film of 2026-12-22 measured 1.85 on average and 2.86 at most), and a planted jump of 2 m fails. Cheaper substitute: watching.
- [ ] Prove that there is no fade: no source or draw in `drawCast`, `drawReef` or `drawGarden` takes a weight of the swim. Done when: the test finds the swim's progress used in `diveAt` alone, and a planted mix of two places' pictures fails the frame at 266 seconds. Cheaper substitute: reading.
- [ ] Prove that nothing pops in `tests/test_drift_dive.py`: draw with `SIGHT` as it is and at 90. Done when: at twelve times spread over a leg the two pictures differ by over 2 steps in under 0.1 percent of the pixels. Cheaper substitute: watching.
- [ ] Prove the chapter's seam in `tests/test_drift_dive.py`. Done when: at the second `base` changes (found by search, near 3,626 seconds for seed 12345) two frames 1/60 s apart differ by no more than two such frames a second earlier. Cheaper substitute: the arithmetic of 1,800.
- [ ] Prove the flash rule over the swim and the change of light in `tests/test_drift_dive.py`: 40 seconds from 92 and 40 from 2,620, at 30 frames a second and 320 x 180. Done when: no quarter of the screen changes its mean by over 2 steps between two frames (the film of 2026-12-22 measured 1.18), and none grows brighter and darker again by over 24 steps three times in a second. Cheaper substitute: one still.
- [ ] Prove "always something new" in `tests/test_drift_dive.py` for 20 seeds. Done when: no two places next to one another share a home or a visitor, chapters' seams included, no place holds over three kinds of the deal, each kind of `HOMES` and `GUESTS` comes at least once in five hours, and the test fails when `chapterCast` stops passing over what was seen. Cheaper substitute: the default seed.
- [ ] Commit: `design: one swim that never repeats`

**Test checkpoint:** `python3 -m unittest tests.test_drift_dive` passes, and each of the planted faults named above makes it fail.

## 3. The dive's models as an asset

`engine/dive_mesh.c` and `engine/dive_mesh.h` hold every model of the dive: 22 animals, six colonies near and far, anemone, grass, tube sponges, clam and the small reef fish, 39 in all, each as a full mesh for the GPU and a reduced one with neighbours for the CPU painter. `node tools/dive_mesh.mjs` rebuilds them from the page's own builders (it takes about 16 seconds). They are in the repository and no painter reads them yet. `tools/living_mesh.mjs` and `engine/living_mesh.c` are gone with the older living fish.

**Phase:** 0
**Needs:** none
**Surface:** no
**Threat model:** generated files of about 12 MB of source and 4.5 MB in the program; two machines must build the same bytes; an index past the table or a broken neighbour reads outside memory in a kernel; a model whose builder changes in the page must be rebuilt in the same commit.

**Build order:**

1. Prove the asset against the page. Done when: a test rebuilds it and compares bytes.
2. Prove that it is safe to read. Done when: every index and neighbour is checked.

- [ ] Rebuild the asset in `tests/test_engine.py` with `node tools/dive_mesh.mjs` into a scratch file. Done when: the bytes equal `engine/dive_mesh.c`, and `node tools/fish_mesh.mjs` still gives `engine/fish_mesh.c` byte for byte. Cheaper substitute: trusting the file.
- [ ] Add `engine/dive_mesh.c` to the engine's sources in the build. Done when: `python3 ../SDK/tools/prove.py .` builds it with no warning. Cheaper substitute: none.
- [ ] Check every mesh in `tests/drift_tests.c`. Done when: each index is under its mesh's `count`, each neighbour is 65535 or under `faces` and mutual, no name is out of the order of `enum dive_id`, a schooling kind's reduced mesh has at most 120 faces and no other over 520. Cheaper substitute: one mesh.
- [ ] Check the round trip in `tests/test_engine.py`: read each full mesh back to metres. Done when: every point is within 1/30,000 of the model's largest measure of the page's, and every normal within 0.0001. Cheaper substitute: a picture.
- [ ] Compare the outlines in `tests/test_engine.py`: fill the reduced mesh's side view and the full one's at 400 pixels long. Done when: they differ in under 6 percent of the full one's area for every animal but the jellyfish, whose tentacles are lines, and the pairs are saved in `docs/design-log/drift-dive/reduced-models.png`. Cheaper substitute: none.
- [ ] Bake the ground tile for the CPU painter with a new `tools/reef_tile.py`: draw `GROUND_FS` in the browser as `needReef` does, take mip level 2 (256 x 256), write height and colony number as bytes to `engine/reef_tile.c`. Done when: two runs give the same bytes, and the file's mean and spread of height are within 1/255 of the page's level 2. Cheaper substitute: other noise.
- [ ] Commit: `engine: the dive's models`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` runs `tests/test_engine.py` and exits 0 after the commit, and fails when one number of `CAST` in the page is changed without rebuilding.

## 4. Rock without a drawn-out head or a seam

The operator approved the dive on condition that the smeared rock is fixed "first". It was fixed on 2026-12-22 by reading the relief from three axes (`relief`, `facing`, `skinAll`), and compared in `docs/design-log/drift-dive/`. On the first film of the swim he then saw "a slight" black "seam where it meets". It had three causes, all taken out the same day and shown in `docs/design-log/drift-dive/rock/`: tiles read with slopes that jump where the axis changes (dotted black lines), patches cut hard where one axis took over from another, and a steep step where the reef met sand. He then said of any seams still left: "Let the runner do it while building." So this section, and every later one that draws the reef, takes out each seam it sees. One other fault is left, seen close up at 1920 x 1080: a few coral heads are drawn out where a mound is steep. This section is design work and changes the page without asking again (`design/SPEC.md` "Changing the design").

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox; the approved picture at strength 0 and the tests that hold it must not change; a failed source must fail the check and never draw the approved sea in silence; a change to a builder changes `engine/dive_mesh.c`, rebuilt by its tool in the same commit; the rock covers half the screen, so its cost a pixel is the dive's cost; a change to `GROUND_FS` changes the tile of §3.

**Build order:**

1. Take out the fault, and prove that the seams stay out. Done when: neither is seen in the four close-ups.
2. Record it. Done when: before and after are in the design log.

- [ ] Save the four close-ups before, 960 x 540 pixels cut from 1920 x 1080 at 100, 540, 986 and 1786 seconds, to `docs/design-log/drift-dive/rock/`. Done when: each holds rock over at least half its area. Cheaper substitute: the whole frames.
- [ ] Keep each head round in `SKIN` of `design/screensavers.html`: fade a head's colour and cups where the raised face turns over 50 degrees from the face it was raised on, and let the crust show there. Done when: of the heads over 40 pixels wide in the close-ups none is over 2.2 times as long as wide. Cheaper substitute: smaller heads.
- [ ] Prove in `tests/test_drift_dive.py` that `SKIN` reads its tiles with `textureGrad` alone. Done when: the test fails when one is made a `texture`. Cheaper substitute: a comment in the page.
- [ ] Look along every line where two parts of the reef meet in the sixteen states at 1920 x 1080: head to head, head to rock, rock to sand, outcrop to wall, and take out what is found, in the page first. Done when: the pinned reviewer, shown a close-up of each kind of meeting, finds no line, dots or step in any. Cheaper substitute: one state.
- [ ] Show cracks and holes on bare faces in `skin`: dark clefts from the baked tile's large noise, two sizes, only where neither head nor sand lies. Done when: the darkest twentieth of a bare face is at most a third as bright as its middle, in the close-up of 986 seconds. Cheaper substitute: more noise.
- [ ] Measure the cost with `gl.readPixels` as the clock. Done when: a frame at 1920 x 1080 at 986 and 1786 seconds costs at most 1.1 times what it did, both pairs recorded. Cheaper substitute: one time without the other.
- [ ] Write the frames of §1 again, look at all sixteen, and put the four pairs in `docs/design-log.md`. Done when: the entry names what changed and `design/SPEC.md` "The dive", "Known limits" no longer lists the fault. Cheaper substitute: a sentence.
- [ ] Commit: `design: rock that holds up close`

**Test checkpoint:** `python3 design/check_preview.py --living --savers drift` exits 0 on the new frames, and the pinned reviewer, shown the four pairs without captions, calls each after better.

## 5. What the operator asked of the older fish, checked on the new

On 2026-12-21 the operator said of the first living fish: "the fin rendering is still incorrect, and it looks like some fish got a texture downgrade. Also, it should look like the real fish it is imitating. The Mantar and Turtle still can be much improved." `TODO-03-living-scenes.md` §28 to §31 turned that into work on fish that the dive has since replaced, and are withdrawn. This section makes sure that nothing he asked is lost: each point is checked on the dive's animals and what is short is built here. The close-ups are drawn by `python3 tools/dive_closeup.py`.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox; the approved picture at strength 0 and the tests that hold it must not change; a failed source must fail the check and never draw the approved sea in silence; a change to a builder changes `engine/dive_mesh.c`, rebuilt by its tool in the same commit; rays finer than a pixel flicker as a fish moves, so every ray fades by its footprint; "Our own art" holds, so no photograph is used or traced.

**Build order:**

1. Draw and judge. Done when: a table says for each point met or short, with the picture.
2. Build what is short. Done when: no point is short.

- [ ] Draw each fish at 3840 x 2160 with `python3 tools/dive_closeup.py --size 3840x2160 --out <scratch>`, and write the table of points to `docs/design-log.md`: rays on every fin, rays within 2 of the animal's count, spines thicker than soft rays, a root where the fin meets the body, scales that catch the light, no fin an opaque sheet. Done when: 12 fish times 6 points are each marked with a reason. Cheaper substitute: a sentence.
- [ ] Prove in `tests/test_dive_fish.py` that no fish swims against its own heading, from positions read back from the page's fish vertex stage: the operator said of the older fish "The movement of the fish in drift are not realistic" (2026-12-22, D01 T03 §47). Done when: over one whole stay and the swim after it, for each kind of fish, no fish moves backwards along its heading, no tail beats backwards, under half a percent climb steeper than 0.36 of their forward speed, the distance swum in one beat of the tail is between 0.5 and 0.88 of its length for the middle eight in ten of each schooling kind with a median between 0.62 and 0.72, and the heading, the climb and the beat each fail with that one put wrong. Cheaper substitute: a look at a film.
- [ ] Fold the spiny back fin of the trevally, the tuna and the amberjack while they cruise and raise it in a turn, in `flex` of `CAST_FLEX`. Done when: in a strip of 8 moments of a turn the fin is down on the straight and up within half a second. Cheaper substitute: always up.
- [ ] Branch the soft rays towards the edge in `CAST_FS`. Done when: in each close-up a soft ray splits in two over its outer third and fades before it is finer than a pixel. Cheaper substitute: more straight lines.
- [ ] Give each fin a root in `makeCast`: its first cells follow the body and its thickness falls to nothing over a tenth of its height. Done when: no fin meets the body in a hard line at 3840 x 2160. Cheaper substitute: a darker line.
- [ ] Rebuild `engine/dive_mesh.c`, write the frames of §1 again and save before and after to `docs/design-log/drift-dive/fins/`. Done when: twelve pairs are there and the table says met for every point. Cheaper substitute: one sheet.
- [ ] Commit: `design: fins and skin that are right on every fish`

**Test checkpoint:** `python3 tools/dive_closeup.py` draws all 22 animals without a fault, `python3 ../SDK/tools/prove.py .` exits 0 with the rebuilt asset, and the table in `docs/design-log.md` has no point marked short.

## 6. A manta with a body and a turtle with limbs

"The turtle I think needs the most work" (2026-12-22). The turtle was built again from measured strokes and he approved it. The manta took only a new skin. Seen in `docs/design-log/drift-dive/animals/manta.jpg` and `manta-stroke.jpg`: the belly is lit nearly flat, the mouth is a dark patch without depth, the head fins never roll or open, the tail is stiff. Seen in `turtle.jpg`: the scales' pale lines are of one width, the beak has no notch, the front flippers have no claw, the hind flippers are plain.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox; the approved picture at strength 0 and the tests that hold it must not change; a failed source must fail the check and never draw the approved sea in silence; a change to a builder changes `engine/dive_mesh.c`, rebuilt by its tool in the same commit; the manta's and the turtle's reaches are read by the schools, so a moved path moves the reach with it; a nearer animal covers more of the screen and must keep "Nothing rests".

**Build order:**

1. Give the manta volume. Done when: its close-up is told from today's at a glance.
2. Finish the turtle. Done when: its head and limbs stand a close-up at 3840 x 2160.

- [ ] Light the manta's belly by its shape in `MANTA_FS`: hollows where the wings meet the body and behind the gills, a bulge along the middle. Done when: in the close-up the brightness across the body at the gills varies by at least 25 steps. Cheaper substitute: a painted gradient.
- [ ] Give the manta a mouth with depth in `makeRayLive` and `MANTA_FS`: an opening whose inside is darker towards the throat, with a pale lower lip. Done when: at 3840 x 2160 three tones are told apart inside it. Cheaper substitute: the patch.
- [ ] Roll and open the head fins in `MANTA_VS`: horns while it cruises, paddles for part of its pass. Done when: a strip of 8 moments shows both and the change takes at least 2 seconds. Cheaper substitute: one shape.
- [ ] Let the tail trail the turn in `MANTA_VS`. Done when: its tip lags the body's turn by at least a tenth of its length. Cheaper substitute: none.
- [ ] Vary the pale skin between the turtle's scales in `TURTLE_FS`. Done when: the gaps' width varies by at least a factor of two along a flipper and no gap is brighter than the scales' highlights. Cheaper substitute: thinner lines.
- [ ] Prove in `tests/test_dive_turtle.py` that the turtle's flippers are joined and do not glow: the operator said "the turtle's flippers seems detached and moving throug hthe turtle" and "the glowing tips of the back flippers" (2026-12-22, D01 T03 §47). Done when: at 24 stages of the stroke each flipper's root lies inside the shell's outline, no point past a quarter of a front flipper's length lies inside the shell, at three distances no pixel of a hind flipper's outer third is brighter than 110 of 255 by day, and the test fails with a flipper moved off the body and with the skin's direction read at the tip, which made it glow. Cheaper substitute: a look at the strip.
- [ ] Notch the turtle's beak and fold its neck in `makeTurtleCast`. Done when: both are seen in the head's close-up at 3840 x 2160. Cheaper substitute: marks painted on.
- [ ] Give each front flipper one claw and the hind flippers scales and a thick root in `makeTurtleCast` and `TURTLE_FS`. Done when: a hind flipper shows at least five scales. Cheaper substitute: none.
- [ ] Rebuild `engine/dive_mesh.c`, write the frames of §1 again and save pairs and strips of both to `docs/design-log/drift-dive/animals/`. Done when: the entry in `docs/design-log.md` names what changed. Cheaper substitute: one picture.
- [ ] Commit: `design: a manta with a body and a turtle with limbs`

**Test checkpoint:** `python3 -m unittest tests.test_drift_dive` passes, `python3 ../SDK/tools/prove.py .` exits 0 with the rebuilt asset, and the pinned reviewer, shown both before and after without captions, calls each after much better.

## 7. Every animal named by a reader who is not told

The operator wants each kind "as close to the original as possible, including textures, proportions, etc". The measure is a reader who is not told: the pinned reviewer is shown one close-up at a time from `python3 tools/dive_closeup.py` with a number for a name and says which animal it is and what is wrong with it against the living one. It takes the place of `TODO-03-living-scenes.md` §30.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox; the approved picture at strength 0 and the tests that hold it must not change; a failed source must fail the check and never draw the approved sea in silence; a change to a builder changes `engine/dive_mesh.c`, rebuilt by its tool in the same commit; a file name, an order or a caption that gives the answer away proves nothing; a reviewer that fails or times out is no answer.

**Build order:**

1. Ask. Done when: 22 answers are recorded.
2. Mend. Done when: every animal is named and no fault is left that the source contradicts.

- [ ] Draw the 22 close-ups at 1920 x 1080 and copy them to a scratch folder under random numbers, the key kept outside it. Done when: neither the folder nor the prompt holds a name. Cheaper substitute: the named files.
- [ ] Ask the pinned reviewer (`python3 scripts/review_pin.py`, read only) for each: the species or genus, how sure, and up to five faults of proportion, colour, marks or fins. Done when: 22 replies are quoted in `docs/enhancements/drift/species.md` with the key. Cheaper substitute: the planner's own eye.
- [ ] Check each fault against the species' published description before acting on it. Done when: each is marked true or not, with the source's name and address. Cheaper substitute: believing the reply.
- [ ] Mend every true fault in the animal's row of `CAST`, its branch of `CAST_FS` (by `sp`) or its own source. Done when: the same question asked again names the animal and no longer names the fault. Cheaper substitute: a list of known faults.
- [ ] Check the lengths in `SCHOOLS` and `VISITS` against the published range of an adult. Done when: `docs/design-log.md` has a row for each with length, range and source, and none is outside but the calf, the young trevallies and those the operator settled ("The size of the fish is not the problem"). Cheaper substitute: none.
- [ ] Rebuild `engine/dive_mesh.c`, write the frames of §1 again and correct the two tables of `design/SPEC.md` "The dive". Done when: the asset's test and the frames pass. Cheaper substitute: the page alone.
- [ ] Commit: `design: every animal named`

**Test checkpoint:** `docs/enhancements/drift/species.md` holds 22 answers that each name the animal's species or genus, and `python3 -m unittest tests.test_drift_dive` passes and `python3 ../SDK/tools/prove.py .` exits 0 with the rebuilt asset.

## 8. The deal of places in the engine

Which place comes next, who is home and who visits, in whole numbers in a new `engine/dive_plan.c` with `engine/dive.h`. It is the page's `chance`, `dealt`, `chapterOrder`, `chapterCast` and `sceneOf`, exactly. Both painters read it.

**Phase:** 4
**Needs:** none
**Surface:** no
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; any 32-bit seed; saver times up to 2^63 milliseconds; two compilers must give the same bytes; `chance` yields a fraction of 2^32, so every comparison in the page (`<.42`) becomes a comparison of 32-bit integers with a constant written down once.

**Build order:**

1. Write the deal. Done when: 100,000 places equal the page's.
2. Bound it. Done when: a place far ahead costs no more than a near one.

- [ ] Write `dive_chance(seed, a, b)` in `engine/dive_plan.c`. Done when: 10,000 seeded triples, negative `a` and the default seed among them, equal the page's times 2^32. Cheaper substitute: another hash.
- [ ] Write `dive_dealt` for decks of up to 24 cards, sorting on the pair (chance, place in the deck). Done when: it equals the page's `dealt` for every deck of `HOMES`, `GUESTS`, `DAYDECK` and the way's five, over 1,000 rounds and 20 seeds. Cheaper substitute: an unstable sort.
- [ ] Write `dive_chapter`: the order of 24 places, with the page's three repairs (no kind twice running, late ones put back, never a blue before the closing blue). Done when: 1,000 chapters of 20 seeds equal the page's, and no loop can run over 24 times 24 steps. Cheaper substitute: a plain shuffle.
- [ ] Write `dive_cast`: who is home and who visits in the 24 places of a chapter, a card seen in the place before passed over, the last place leaving out what the next chapter opens with. Done when: it equals the page's `chapterCast` for 200 chapters of 20 seeds, and no two places running share a kind. Cheaper substitute: the plain deal.
- [ ] Write `dive_place(seed, k, out)`: habitat, x, side, homes, visitor, way, the rock's numbers and the outcrop, as the page's `sceneOf` has them, lengths in Q16. Done when: for 100,000 places every choice is equal and every length within 1/65536 of the page's. Cheaper substitute: a table of places.
- [ ] Write the vectors with a new `tools/dive_vectors.mjs`, which runs the page's functions as `tools/check_dive_route.mjs` does. Done when: `tests/scene_vectors.h` is untouched, the new `tests/dive_vectors.h` is built by the tool alone and a second run gives the same bytes. Cheaper substitute: numbers typed by hand.
- [ ] Test the extremes in `tests/drift_tests.c`. Done when: seeds 0, 1 and 4294967295 and place 2^40 give valid places in under a microsecond each, natively. Cheaper substitute: the default seed.
- [ ] Commit: `engine: the deal of places`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit with the new tests of `tests/drift_tests.c`, and each fails when one salt in `engine/dive_plan.c` is changed.

## 9. The viewer's way in the engine

Where the viewer is and where it looks at a given millisecond, in `engine/dive_way.c`: the page's `glideTo`, `viewIn`, `diveAt`, `diveCam` and `inSight`, in the Q24.40 of `engine/scene.h`. It fills the same `camera` the painters read today, with a lean.

**Phase:** 4
**Needs:** none
**Surface:** no
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; any 32-bit seed; saver times up to 2^63 milliseconds; two compilers must give the same bytes; `viewIn` takes square roots, sines and an exponential sum over five points of an outcrop, whose heights come from §12; a rounding step of a tenth of a millimetre is seen as a shiver in a close-up.

**Build order:**

1. Write the way. Done when: it equals the page's to a tenth of a millimetre.
2. Prove the bounds on it. Done when: the route's bounds hold in whole numbers.

- [ ] Write `dive_glide` with the page's ramp `s^3 - s^4 / 2`. Done when: 10,000 arguments agree within 2^-30. Cheaper substitute: a smoothstep.
- [ ] Write `dive_view` with the seven moves of `viewIn`. Done when: 10,000 seeded places and seconds agree within 0.0001 m. Cheaper substitute: fewer moves.
- [ ] Write `dive_at` with the swing, the breathing and the lift over outcrops. Done when: 10,000 seeded moments agree within 0.0002 m, the first and last second of a leg among them. Cheaper substitute: no lift.
- [ ] Fill `camera` in `dive_camera` from heading, pitch and lean, with the x of the page's `base` taken off. Done when: forward, right and up are within 0.00002 of the page's and at right angles to one another. Cheaper substitute: no lean.
- [ ] Write `dive_sight`: up to three places in sight, in the page's order, with their offset and age. Done when: 10,000 moments give the page's list. Cheaper substitute: always three.
- [ ] Prove the bounds in `tests/drift_tests.c` over ten hours for eight seeds at 60 steps a second. Done when: speed, jolt and turn keep the numbers of `design/SPEC.md` "Bounds of the way", and no step moves the eye by over 0.04 m. Cheaper substitute: an hour.
- [ ] Commit: `engine: the viewer's way`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit with the new tests of `tests/drift_tests.c`, and the test of bounds fails when `TRAVEL` is 20 seconds.

## 10. The light of the hour in the engine

The page's `MOODS`, `moodAt`, `dayAt` and `toneAt` in `engine/dive_light.c`: the colour of the water, of the sun and of the shafts, the sun's height, and how much it is night.

**Phase:** 4
**Needs:** none
**Surface:** no
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; any 32-bit seed; saver times up to 2^63 milliseconds; two compilers must give the same bytes; two painters must read one light; a mood that jumps breaks the flash rule.

**Build order:**

1. Write the light. Done when: it equals the page's.
2. Hold it slow. Done when: no colour changes by over a hundredth in a second.

- [ ] Write the eight moods as a table in `engine/dive_light.c`. Done when: each number equals the page's in Q16. Cheaper substitute: fewer moods.
- [ ] Write `dive_light(seed, ms, out)`. Done when: 10,000 moments over three days of saver time agree with the page within 1/4096 in every number. Cheaper substitute: one mood.
- [ ] Set the sun's two directions from the mood's height as `drift` does (`sunW`, and `sunA` through the surface at 1.333). Done when: both agree within 0.0001. Cheaper substitute: a fixed sun.
- [ ] Prove the slowness in `tests/drift_tests.c`. Done when: over a day no number changes by over 0.01 a second. Cheaper substitute: one change.
- [ ] Commit: `engine: the light of the hour`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit with the new tests of `tests/drift_tests.c`, and they fail when `MELT` is 5 seconds.

## 11. What every animal does, in the engine

The page's `poseOn`, `rolled`, `VISITS`, `SCHOOLS`, `turtleCast`, `mantaCast`, `jellyPose` and the first half of `drawCast` in `engine/dive_cast.c`: for a moment, the list of animals with place, forward, up, length, stroke, strength of stroke and turn, the lanes of schools, and the reaches that others give way to.

**Phase:** 4
**Needs:** none
**Surface:** no
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; any 32-bit seed; saver times up to 2^63 milliseconds; two compilers must give the same bytes; at most 64 single animals and 6 lanes a place, three places in sight; `poseOn` differentiates a path over 0.3 s, so a path must be computed to a millimetre or the heading shivers.

**Build order:**

1. Write one animal from path to pose. Done when: the turtle equals the page's.
2. Write the rest from a table. Done when: the whole list does.

- [ ] Write `dive_pose` (the page's `poseOn`: heading from the path, bank from its bend). Done when: 10,000 seeded moments of the dolphin's and the sailfish's paths agree within 0.001 in each direction. Cheaper substitute: level animals.
- [ ] Write the eight visits of `VISITS` with the whale shark's followers, the calf and the ball's three hunters. Done when: at 1,000 moments each, every place is within 0.001 m and every direction within 0.001. Cheaper substitute: one path for all.
- [ ] Write `turtleCast` with its stroke, glide and steer, `mantaCast` and `jellyPose`. Done when: the same bounds hold. Cheaper substitute: none.
- [ ] Write the lanes of `SCHOOLS` for homes and for the way, moved by place as `drawCast` does (`KEEP`, the wall's and the canyon's lanes, the far lane left out). Done when: all numbers equal the page's in Q16. Cheaper substitute: one lane.
- [ ] Write the reaches `pack`, `wide` and `plankton` (nearest first, at most twelve) and `alarm`. Done when: 1,000 moments agree within 0.002, order among equals included. Cheaper substitute: four reaches.
- [ ] Write `outcrop_life`, the page's `gardenLife`: clownfish, chromis and moray. Done when: 1,000 moments agree within 0.001 m. Cheaper substitute: still fish.
- [ ] Keep the numbers of the contract in `tests/drift_tests.c`. Done when: a test names the turtle's 4.2 s, the whale shark's 0.81 m/s, the sunfish's 0.43 strokes a second and the humpback's 1.85 m/s and fails when one leaves the range of `design/SPEC.md`. Cheaper substitute: a comment.
- [ ] Commit: `engine: what every animal does`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit with the new tests of `tests/drift_tests.c`, and each fails when one path's number is changed.

## 12. The outcrops' plans in the engine

What stands where on a garden, a pinnacle or a meadow: the page's `gardenHeight` and `outcropPlan` in `engine/dive_outcrop.c`. The viewer's way reads it, and both painters.

**Phase:** 4
**Needs:** none
**Surface:** no
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; any 32-bit seed; saver times up to 2^63 milliseconds; two compilers must give the same bytes; a plan tries up to 24 spots for each of up to 330 colonies against all placed before it, so it is worked out once a place and kept for the three in sight; the order of draws from the generator is the picture, so none may be skipped or added.

**Build order:**

1. Write the ground and the generator. Done when: heights equal the page's.
2. Write the plan. Done when: every colony equals the page's.

- [ ] Write `dive_ground` (the page's `gardenHeight`) in Q16. Done when: 10,000 points on the three kinds agree within 0.0005 m. Cheaper substitute: a flat top.
- [ ] Write the generator `s = s * 1664525 + 1013904223` in 32 bits, started at `number * 7919 + 13 + seed - 12345`, nine draws thrown away. Done when: 1,000 draws equal the page's `R`. Cheaper substitute: the engine's own generator.
- [ ] Write the groups of `GROWS` as a table with their place rules by number. Done when: a test counts 33, 24 and 7 groups for garden, pinnacle and meadow, asking for 253, 166 and 330 colonies. Cheaper substitute: fewer groups.
- [ ] Write `dive_outcrop(seed, place, out)`. Done when: for 500 places each colony's kind, spot, size, lean and two draws agree within 0.001 and in number. Cheaper substitute: a table of one garden.
- [ ] Decide equal cases as the page does: compare distances and slopes in a precision that gives the page's answer. Done when: over the 500 places no colony is kept by one and dropped by the other, or each case is listed with its two numbers and the nearer precision is taken. Cheaper substitute: ignoring one lost colony, which moves all after it.
- [ ] Measure a plan. Done when: the slowest of 500 takes under 3 ms on the reference machine, or it is built over several frames before its place comes into sight. Cheaper substitute: a stall.
- [ ] Commit: `engine: the outcrops' plans`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit with the new tests of `tests/drift_tests.c`, and they fail when one draw is left out.

## 13. A new dive at every start

"Scenes should never be the same": the same seed gives the same dive, so each start of the program takes a new one. The page keeps 12345, and so do the frame checks.

**Phase:** 4
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** a screensaver starts from the lock screen, the preview pane and the settings window, on several screens at once; every screen of one start must agree or differ on purpose; the seed must never be read from anything that identifies the person or the machine; the checks need the fixed seed.

**Build order:**

1. Choose the seed. Done when: two starts differ.
2. Keep the checks fixed. Done when: they still draw seed 12345.

- [ ] Take 32 bits from the system's random numbers (`ProcessPrng` or `BCryptGenRandom`, through Impossible SDK's tier) at start in `src/main.c`, or from the performance counter mixed with the time when that fails. Done when: 100 starts give 100 seeds and a planted failure still gives different ones. Cheaper substitute: seconds since midnight.
- [ ] Give the seed to every saver that has one in `im_saver_config.seed`. Done when: Drift shows a new dive, and Silk's, Starfield's and Glyphfall's approved frames still pass at seed 12345. Cheaper substitute: Drift alone.
- [ ] Give each screen its own dive: the start's seed plus the screen's number times 40503. Done when: on two screens the first places differ. Cheaper substitute: the same on both.
- [ ] Keep the seed through a lost device, a changed size and a pause. Done when: after each the dive goes on where it was. Cheaper substitute: a new start.
- [ ] Take a seed from the command line for the checks alone (`/seed:N`, named in `src/arguments.c`). Done when: `tests/test_windows.py` draws the sixteen states with it and an invalid number is refused like any other argument. Cheaper substitute: a build of its own.
- [ ] Commit: `savers: a new dive at every start`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 14. The dive's water and specks as shaders

Programs `water~dive`, `shafts~dive`, `snow~dive` and `snow~bubble`, as `dive_water.hlsl`, `dive_shafts.hlsl`, `dive_specks.hlsl` and `dive_bubbles.hlsl`. `python3 tools/dive_shaders.py --out <scratch>` writes each of the 17 programs whole, as the page compiles it, with `draws.md`: attributes, uniforms, blending, depth, coverage and counts. Port from those files, one HLSL file a program pair under `src/gpu/`, and share what is shared through `src/gpu/dive_common.hlsl`. The rules of `docs/shaders.md` "Compiler Refusals and Translation Notes" all apply: `[loop]` on constant loops, `SampleLevel` in vertex stages and loops, `glsl_mod`, turned matrices written out, clip depth, texture rows from the top, points as quads.

**Phase:** 4
**Needs:** none
**Surface:** no
**Threat model:** no shader compiler on the machine; `vkd3d-compiler 2.2` unrolls loops and refuses implicit derivatives in them; `pow` of a negative base and a reversed `smoothstep` are undefined and differ between cards; a constant buffer packs vectors in 16 bytes, so arrays of `float` waste three quarters and `vec3` followed by `float` shares a row.

**Build order:**

1. Port. Done when: `python3 tools/build_shaders.py --shader <names>` compiles each file.
2. Prove against the page. Done when: the probe agrees.

- [ ] Write `src/gpu/dive_common.hlsl`: `ambient`, `wave`, `focus`, `sunlight` with `sunTone`, `view` and one constant buffer of the frame (`eye`, `camF`, `camR`, `camU`, `lens`, `res`, `t`, `sun`, `sunAir`, `day`, `sunTone`, `rayTone`, `night`). Done when: every later file of the dive includes it and none repeats a name of it. Cheaper substitute: a copy a file.
- [ ] Port `shafts-dive.frag` with its 38 steps under `[loop]`. Done when: it compiles, and `tools/shader_probe.py` finds 256 seeded pixels of the state at 168 seconds within 0.002 of the page's half floats. Cheaper substitute: 30 steps.
- [ ] Port `water-dive.frag` with the clouds in the bright window. Done when: the same probe holds at 168, 1306 and 2586 seconds. Cheaper substitute: the approved sky.
- [ ] Port `snow-dive`: quads for points, the box round the viewer, the twelve reaches. Done when: 1,000 specks at 2906 seconds land within a tenth of a pixel of the page's and their colours within 1/255. Cheaper substitute: the approved specks.
- [ ] Port `snow-bubble`. Done when: 200 bubbles do. Cheaper substitute: none.
- [ ] Name the four in `tools/build_shaders.py` and in the table of `docs/shaders.md`, with their wave reads. Done when: the inventory test counts them. Cheaper substitute: the files alone.
- [ ] Commit: `gpu: the dive's water as shaders`

**Test checkpoint:** `python3 tools/build_shaders.py` compiles every entry point, `python3 -m unittest tests.test_shaders` passes, and the probe of this section fails when one constant of its shader is changed.

## 15. The reef's rock and colonies as shaders

Programs `waves~ground`, `water~land`, `water~spot`, `water~coral` and `water~tiny`, as `reef_ground.hlsl`, `reef_land.hlsl`, `reef_spots.hlsl`, `reef_coral.hlsl` and `reef_small.hlsl`, with `reef_common.hlsl` for the page's `REEF`, `REEFLIGHT` and `SKIN`. `python3 tools/dive_shaders.py --out <scratch>` writes each of the 17 programs whole, as the page compiles it, with `draws.md`: attributes, uniforms, blending, depth, coverage and counts. Port from those files, one HLSL file a program pair under `src/gpu/`, and share what is shared through `src/gpu/dive_common.hlsl`. The rules of `docs/shaders.md` "Compiler Refusals and Translation Notes" all apply: `[loop]` on constant loops, `SampleLevel` in vertex stages and loops, `glsl_mod`, turned matrices written out, clip depth, texture rows from the top, points as quads.

**Phase:** 4
**Needs:** none
**Surface:** no
**Threat model:** no shader compiler on the machine; `vkd3d-compiler 2.2` unrolls loops and refuses implicit derivatives in them; `pow` of a negative base and a reversed `smoothstep` are undefined and differ between cards; a constant buffer packs vectors in 16 bytes, so arrays of `float` waste three quarters and `vec3` followed by `float` shares a row.

**Build order:**

1. Port. Done when: `python3 tools/build_shaders.py --shader <names>` compiles each file.
2. Prove against the page. Done when: the probe agrees.

- [ ] Port `REEF` to `src/gpu/reef_common.hlsl`: `formAt`, `knoll`, `pres`, `wall`, `wallN`, `relief`, `reefAt`. Done when: the probe finds 1,000 seeded points of both sides within 0.002 m of the page's. Cheaper substitute: a height map.
- [ ] Port `GROUND_FS` to a 1024 x 1024 tile with mip levels. Done when: level 0 is within 1/2048 of the page's and each lower level is the mean of four. Cheaper substitute: the baked tile of §3.
- [ ] Port `SKIN` and `REEFLIGHT`, each `textureGrad` as `SampleGrad` with the slopes of the unbroken position. `Sample` brings the black seams back. Done when: 256 pixels of rock at 26, 986 and 1786 seconds are within 1/255 in every channel, 64 of them on lines where the axis changes. Cheaper substitute: one colour.
- [ ] Port `land.vert` and `land.frag`, the sheet slid in whole cells of 128/280 m. Done when: clip places of 1,000 points are within a tenth of a pixel. Cheaper substitute: a sheet fixed to the reef.
- [ ] Turn `SPOT_VS` into a compute shader or a vertex stage that writes a buffer of 512 x 24 `float4`. Done when: each colony's height, depth, size and slope equal the page's within 0.002, on both sides. Cheaper substitute: working it out in every point of a colony, which costs over a thousand times as much.
- [ ] Port `coral.vert` and `coral.frag` with the six kinds and the fan's holes. Done when: a crop of each kind at 1,000 pixels agrees within `LIMITS["drift"]`. Cheaper substitute: fewer kinds.
- [ ] Port `tiny.vert` and `tiny.frag`. Done when: 870 fish are within a tenth of a pixel. Cheaper substitute: none.
- [ ] Name the five in `tools/build_shaders.py` and `docs/shaders.md`. Done when: the inventory test counts them. Cheaper substitute: the files alone.
- [ ] Commit: `gpu: the reef as shaders`

**Test checkpoint:** `python3 tools/build_shaders.py` compiles every entry point, `python3 -m unittest tests.test_shaders` passes, and the probe of this section fails when one constant of its shader is changed.

## 16. Gardens, pinnacles and meadows as shaders

Programs `water~gland`, `water~placed` and `water~placedcoral`, as `outcrop_land.hlsl` and `outcrop_grown.hlsl`. `python3 tools/dive_shaders.py --out <scratch>` writes each of the 17 programs whole, as the page compiles it, with `draws.md`: attributes, uniforms, blending, depth, coverage and counts. Port from those files, one HLSL file a program pair under `src/gpu/`, and share what is shared through `src/gpu/dive_common.hlsl`. The rules of `docs/shaders.md` "Compiler Refusals and Translation Notes" all apply: `[loop]` on constant loops, `SampleLevel` in vertex stages and loops, `glsl_mod`, turned matrices written out, clip depth, texture rows from the top, points as quads.

**Phase:** 4
**Needs:** none
**Surface:** no
**Threat model:** no shader compiler on the machine; `vkd3d-compiler 2.2` unrolls loops and refuses implicit derivatives in them; `pow` of a negative base and a reversed `smoothstep` are undefined and differ between cards; a constant buffer packs vectors in 16 bytes, so arrays of `float` waste three quarters and `vec3` followed by `float` shares a row.

**Build order:**

1. Port. Done when: `python3 tools/build_shaders.py --shader <names>` compiles each file.
2. Prove against the page. Done when: the probe agrees.

- [ ] Port `gland.vert`: `lie`, `lay`, `put`. Done when: 1,000 points on each of the three kinds are within 0.002 m of the page's. Cheaper substitute: the height of §12 without relief.
- [ ] Port `gland.frag` with sand and ripples on a meadow. Done when: 256 pixels at 168, 346 and 1146 seconds are within 1/255. Cheaper substitute: the reef's rock.
- [ ] Port `placed.vert` with the swell in tentacles, grass and soft corals. Done when: 1,000 points of the anemone and the grass at two moments are within a tenth of a pixel. Cheaper substitute: still plants.
- [ ] Port `placed.frag`: anemone, weed, tube sponge and clam. Done when: a crop of each agrees within `LIMITS["drift"]`. Cheaper substitute: one skin.
- [ ] Name both in `tools/build_shaders.py` and `docs/shaders.md`. Done when: the inventory test counts them. Cheaper substitute: the files alone.
- [ ] Commit: `gpu: outcrops as shaders`

**Test checkpoint:** `python3 tools/build_shaders.py` compiles every entry point, `python3 -m unittest tests.test_shaders` passes, and the probe of this section fails when one constant of its shader is changed.

## 17. Fish, sharks and whales as shaders

Programs `fish~school` and `fish~one`, as `cast.hlsl` with two vertex entries and one fragment entry. `python3 tools/dive_shaders.py --out <scratch>` writes each of the 17 programs whole, as the page compiles it, with `draws.md`: attributes, uniforms, blending, depth, coverage and counts. Port from those files, one HLSL file a program pair under `src/gpu/`, and share what is shared through `src/gpu/dive_common.hlsl`. The rules of `docs/shaders.md` "Compiler Refusals and Translation Notes" all apply: `[loop]` on constant loops, `SampleLevel` in vertex stages and loops, `glsl_mod`, turned matrices written out, clip depth, texture rows from the top, points as quads.

**Phase:** 4
**Needs:** none
**Surface:** no
**Threat model:** no shader compiler on the machine; `vkd3d-compiler 2.2` unrolls loops and refuses implicit derivatives in them; `pow` of a negative base and a reversed `smoothstep` are undefined and differ between cards; a constant buffer packs vectors in 16 bytes, so arrays of `float` waste three quarters and `vec3` followed by `float` shares a row.

**Build order:**

1. Port. Done when: `python3 tools/build_shaders.py --shader <names>` compiles each file.
2. Prove against the page. Done when: the probe agrees.

- [ ] Port `CAST_FLEX` (`flex`): body wave from side to side, up and down for dolphin and whale, the sunfish's fins, the sail, the moray's gape. Done when: 1,000 points of each of the 19 animals at two strokes are within 0.0005 body lengths. Cheaper substitute: one wave for all.
- [ ] Port `SCHOOL_VS`: `course`, `place`, `dodge`, the bait ball, gait and bank. Done when: 1,000 fish of three schools and the ball of 1,700 are within 0.002 m, and 1,000 points within a tenth of a pixel. Cheaper substitute: places from the CPU, which §28 will need and which may be built now as a second entry.
- [ ] Port `SINGLE_VS`. Done when: the same holds for every single animal. Cheaper substitute: none.
- [ ] Port the light and the shared skin of `CAST_FS`: scales, fins' rays, clear skin, eye, wet shine, the glow at night. Done when: the amberjack's close-up at 1920 x 1080 is inside `LIMITS["drift"]`. Cheaper substitute: the approved fish's skin.
- [ ] Port the 20 branches of `CAST_FS` by `sp`, one commit for each five. Done when: each animal's close-up at 1920 x 1080 is inside `LIMITS["drift"]` of the page's. Cheaper substitute: a colour a kind.
- [ ] Keep one program for all kinds: branch on `sp` with `[branch]`. Done when: the bytecode is under 256 KB and `docs/shaders.md` names it. Cheaper substitute: 20 programs.
- [ ] Commit: `gpu: the cast as shaders`

**Test checkpoint:** `python3 tools/build_shaders.py` compiles every entry point, `python3 -m unittest tests.test_shaders` passes, and the probe of this section fails when one constant of its shader is changed.

## 18. Turtle, manta and jellyfish as shaders

Programs `turtle~cast`, `manta~cast` and `jelly~cast`, as `dive_turtle.hlsl`, `dive_manta.hlsl` and `dive_jelly.hlsl`. The files of the approved sea stay as they are. `python3 tools/dive_shaders.py --out <scratch>` writes each of the 17 programs whole, as the page compiles it, with `draws.md`: attributes, uniforms, blending, depth, coverage and counts. Port from those files, one HLSL file a program pair under `src/gpu/`, and share what is shared through `src/gpu/dive_common.hlsl`. The rules of `docs/shaders.md` "Compiler Refusals and Translation Notes" all apply: `[loop]` on constant loops, `SampleLevel` in vertex stages and loops, `glsl_mod`, turned matrices written out, clip depth, texture rows from the top, points as quads.

**Phase:** 4
**Needs:** none
**Surface:** no
**Threat model:** no shader compiler on the machine; `vkd3d-compiler 2.2` unrolls loops and refuses implicit derivatives in them; `pow` of a negative base and a reversed `smoothstep` are undefined and differ between cards; a constant buffer packs vectors in 16 bytes, so arrays of `float` waste three quarters and `vec3` followed by `float` shares a row.

**Build order:**

1. Port. Done when: `python3 tools/build_shaders.py --shader <names>` compiles each file.
2. Prove against the page. Done when: the probe agrees.

- [ ] Port `turtle.vert` with its five stages, twist and glide. Done when: 1,000 points at eight moments of a stroke are within 0.0005 of its length. Cheaper substitute: the approved turtle.
- [ ] Port `turtle.frag`. Done when: the close-up at 1920 x 1080 is inside `LIMITS["drift"]`. Cheaper substitute: none.
- [ ] Port `manta.vert` and `manta.frag`. Done when: back and belly close-ups are. Cheaper substitute: the approved manta.
- [ ] Port `jelly.vert` and `jelly.frag`. Done when: the close-up is. Cheaper substitute: the approved jellyfish.
- [ ] Name the three in `tools/build_shaders.py` and `docs/shaders.md`. Done when: the inventory test counts them. Cheaper substitute: the files alone.
- [ ] Commit: `gpu: turtle, manta and jellyfish as shaders`

**Test checkpoint:** `python3 tools/build_shaders.py` compiles every entry point, `python3 -m unittest tests.test_shaders` passes, and the probe of this section fails when one constant of its shader is changed.

## 19. The reef on the GPU

The rock, its colonies and its small fish, drawn by a new `src/gpu/dive_reef.c` into the target of T02 §2, with the frame's constants from §9 and §10. The order of the page's `drawReef`: spots, land, colonies, small fish; twice where a canyon is in sight.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine.

**Build order:**

1. Draw the reef alone. Done when: the page with its animals and outcrops switched off is matched.
2. Keep it over a lost device. Done when: it comes back.

- [ ] Make the tile, the sheet's vertex and index buffers and the table of spots in `src/gpu/dive_reef.c`. Done when: their counts equal `draws.md` of `tools/dive_shaders.py`. Cheaper substitute: a coarser sheet.
- [ ] Upload the six colonies and their light shapes from `engine/dive_mesh.c`, and the instances from the generator started at 4242 (`makeCorals`) and 777 (`makeTiny`). Done when: each buffer equals the page's within the asset's rounding. Cheaper substitute: other instances.
- [ ] Fill the rock's constants from §8: five `float4` pairs, the far sides, `form0`, `phase`, `wallSide`. Done when: a dump at 986 seconds equals the page's `formsAt`. Cheaper substitute: none.
- [ ] Draw with alpha to coverage for colonies and depth for all. Done when: with `gardenLife`, animals and outcrops off in both, the states at 26, 986, 1786 and 2586 seconds are inside `LIMITS["drift"]` at 960 x 540, 1920 x 1080 and 3840 x 2160. Cheaper substitute: one size.
- [ ] Build it all again after a lost device in `src/gpu/dive_reef.c`. Done when: the frame after a planted loss equals the one before. Cheaper substitute: the CPU painter for the rest of the run.
- [ ] Commit: `gpu: the reef`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 20. Gardens, pinnacles, meadows on the GPU

`src/gpu/dive_outcrop.c` draws the up to three outcrops in sight from the plans of §12, as the page's `outcropOf` and `drawGarden`: the shapes are uploaded once, and a slot is filled again when its place is left behind.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine.

**Build order:**

1. Draw one outcrop. Done when: the garden at 168 seconds is matched.
2. Reuse the slots. Done when: an hour allocates nothing.

- [ ] Upload the shapes of `engine/dive_mesh.c` once and make three slots of instance buffers. Done when: a colony with a size under 0.42 is drawn from the far shape, as in the page. Cheaper substitute: near shapes alone.
- [ ] Fill a slot from `dive_outcrop` when its place comes into sight, over several frames. Done when: no frame of a swim takes over 2 ms more than the one before for it. Cheaper substitute: all at once.
- [ ] Draw ground, coral kinds, then grown kinds, with their constants. Done when: the states at 168, 346, 660, 1146, 1946 and 3386 seconds, animals off in both, are inside `LIMITS["drift"]` at three sizes. Cheaper substitute: one kind of outcrop.
- [ ] Prove the slots in `tests/test_windows.py`. Done when: over an hour of saver time run fast the count of buffers and the memory of the device do not grow. Cheaper substitute: reading the code.
- [ ] Commit: `gpu: outcrops`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 21. The animals on the GPU

`src/gpu/dive_cast.c` draws every animal and school of §11 from `engine/dive_mesh.c`, in the page's order: outcrops' animals, schools, the ball, single visitors, mantas, turtles, then jellyfish blended, then bubbles.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine.

**Build order:**

1. Draw one of each. Done when: 22 close-ups pass.
2. Draw the company. Done when: the sixteen states pass but for water and specks.

- [ ] Upload the 22 full meshes and the schools' seeds (`kindSeeds` with the page's starts). Done when: seeds and counts equal the page's. Cheaper substitute: reduced meshes.
- [ ] Draw one animal in open water with a test entry that mirrors `tools/dive_closeup.py`. Done when: 22 close-ups at 1920 x 1080 are inside `LIMITS["drift"]`. Cheaper substitute: six of them.
- [ ] Draw schools and the ball in one instanced call each. Done when: the ball at 3546 seconds is 1,700 fish in one call. Cheaper substitute: a call a fish.
- [ ] Leave out what is past sight as `drawCast` does. Done when: the list drawn at 1,000 moments equals the page's. Cheaper substitute: drawing all.
- [ ] Draw the jellyfish and the bubbles after all that is solid. Done when: no solid thing behind a jellyfish is lost, at 1306 seconds. Cheaper substitute: any order.
- [ ] Join water, shafts, reef, outcrops, animals and specks in the painter of Drift, by strength. Done when: strength 0 is the approved painter untouched and strength 1 the dive. Cheaper substitute: a second program.
- [ ] Commit: `gpu: the animals of the dive`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 22. The dive equal to its frames on the GPU

The whole picture, held to the page. The limits are `LIMITS["drift"]`, measured between two correct renderers, and are never raised to make a frame pass.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine.

**Build order:**

1. Compare the sixteen states. Done when: they pass at three sizes.
2. Compare movement. Done when: moments between the states pass too.

- [ ] Add the sixteen states to `tools/check_frames.py` as Drift's living set. Done when: `python3 tools/check_frames.py drift --living` or the form Silk's section settled draws and compares all of them. Cheaper substitute: four.
- [ ] Pass them at 960 x 540, 1920 x 1080 and 3840 x 2160, the larger references drawn with `--size` and `--out`. Done when: 48 comparisons are inside the limits. Cheaper substitute: the small size.
- [ ] Pass 40 more moments drawn by the page for the run: every 16 seconds from 90 to 714. Done when: all are inside the limits, so that a swim is right and not only its stops. Cheaper substitute: the sixteen.
- [ ] Pass three other seeds at 190, 1306 and 2586 seconds. Done when: nine more are inside. Cheaper substitute: the default seed.
- [ ] Pass the other shapes: 540 x 960, 720 x 720, 3440 x 1440. Done when: the states at 168 and 986 seconds are inside the limits in each. Cheaper substitute: 16 to 9 alone.
- [ ] Explain every pixel over 24 steps in one difference picture a state, before any code is changed for it. Done when: `docs/design-log.md` says where they lie (edges, holes of a fan, specks) and none is a missing thing. Cheaper substitute: a passing number.
- [ ] Measure the limits again between the operator's card and the software renderer if a state fails on edges alone, and record both in `design/SPEC.md` "Pixel acceptance". Done when: the measurement is there or was not needed. Cheaper substitute: a raised limit.
- [ ] Commit: `drift: the dive equal to its frames`

**Test checkpoint:** `python3 tools/check_frames.py drift` passes the approved states and the sixteen of the dive on the GPU painter at three sizes, and refuses a frame moved by one pixel.

## 23. The dive at the screen's own rate

The dive draws about 2 to 4 million points a frame and rock over half the screen, and was never timed on a graphics card. The target is the rule of `design/SPEC.md` "Speed": the screen's own rate up to 60 a second, on the operator's RTX 2060 at 1920 x 1080 with room to spare, and a smaller picture, never slower motion, on a weaker card.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine.

**Build order:**

1. Measure. Done when: each pass has a time.
2. Save where it is spent. Done when: the budget holds.

- [ ] Time each pass with the device's timestamps in `src/gpu/dive_reef.c`, `dive_outcrop.c` and `dive_cast.c`. Done when: a table for the sixteen states at 1920 x 1080 and 3840 x 2160 is in `docs/design-log.md`. Cheaper substitute: one number.
- [ ] Hold the budget on the RTX 2060: 8 ms at 1920 x 1080 for the slowest state. Done when: the table shows it. Cheaper substitute: an average.
- [ ] Draw far colonies from the far shape and leave out those smaller than two pixels, melting by size and never by a switch. Done when: points a frame fall by at least a third at 2586 seconds and all states still pass. Cheaper substitute: fewer colonies.
- [ ] Draw the solid from near to far, the rock first where it covers most. Done when: pixels shaded twice fall under 1.6 a pixel at 986 seconds. Cheaper substitute: any order.
- [ ] Let the render size fall in the steps of the contract when a frame is late. Done when: with a planted load the motion keeps time and the size comes back within 5 seconds after it. Cheaper substitute: dropped frames.
- [ ] Measure on the software renderer of Direct3D. Done when: the program falls back to the CPU painter there if a frame takes over 100 ms, as T02 §15 does. Cheaper substitute: none.
- [ ] Commit: `gpu: the dive at full rate`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 24. The dive's water in the CPU painter

For a machine without a usable GPU and for Impossible OS. `engine/sea.c` draws the approved water at a reduced size and `engine/drift.c` lays the rest over it. This section draws the dive's water by the light of §10 and the camera of §9, in a new `engine/dive_paint.c`, and adds `drift_dive_ops` beside `drift_ops` and `drift_live_ops`. `im_engine_render` goes on drawing the approved picture byte for byte.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; any 32-bit seed; saver times up to 2^63 milliseconds; two compilers must give the same bytes; the painter fills the whole target from 1 x 1 to 7680 x 4320 with no allocation; a triangle or a neighbour may never index outside its table.

**Build order:**

1. Turn the camera free. Done when: water is right in any direction the way looks.
2. Add the light. Done when: evening and night are told apart.

- [ ] Let `look` and `march_ray` of `engine/sea.c` take the camera's three directions, the approved ones built from its yaw as today. Done when: the approved frames are byte for byte as before. Cheaper substitute: a copy of the file.
- [ ] Multiply water, sun and shafts by the mood in `engine/dive_paint.c`. Done when: the mean light of the 16 x 9 tiles of the water of 1306, 2586 and 2906 seconds is within 12 steps of the page's with all else off. Cheaper substitute: one light.
- [ ] Draw clouds in the window overhead from `engine/noise.c`. Done when: they move as the page's do at 1306 seconds. Cheaper substitute: none.
- [ ] Draw specks and, at night, the glow round the twelve reaches. Done when: at 2906 seconds the count of bright blue specks is within a quarter of the page's. Cheaper substitute: the approved specks.
- [ ] Add `drift_dive_ops`, chosen by the player in `src/saver.c` where there is no usable GPU. Done when: the player draws the dive and `drift_ops` the approved bytes. Cheaper substitute: replacing the approved painter.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `drift: the dive's water on the CPU`

**Test checkpoint:** `python3 tools/check_frames.py drift` still passes the approved states byte for byte, and the new tests in `tests/drift_tests.c` fail when the mood is left out.

## 25. The reef in the CPU painter

The rock as a coarse sheet of triangles shaded by the tile of §3, and the colonies as reduced meshes of `engine/dive_mesh.c`, nearest first, through the painter's own triangle routine in `engine/fish.c`. It draws the same reef with less detail: the same crest, the same knolls, the same colony in the same spot.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; any 32-bit seed; saver times up to 2^63 milliseconds; two compilers must give the same bytes; the painter fills the whole target from 1 x 1 to 7680 x 4320 with no allocation; a triangle or a neighbour may never index outside its table.

**Build order:**

1. Draw the rock. Done when: its outline is the page's.
2. Draw what grows on it. Done when: the tiles pass.

- [ ] Write `reef_wall` in `engine/dive_paint.c`: the page's `formAt`, `knoll`, `wall` and `relief` in Q16. Done when: 10,000 points of both sides are within 0.01 m of the page's. Cheaper substitute: a silhouette.
- [ ] Draw a sheet of 70 x 38 cells with one light a corner and the tile's colour a pixel. Done when: the crest's line is within 6 pixels of the page's at 960 x 540 in every state with a reef. Cheaper substitute: flat triangles.
- [ ] Draw the colonies within 40 m from their reduced meshes, at most 400 a frame by size on the screen. Done when: each colony over 30 pixels high in the page is there within 8 pixels of its spot. Cheaper substitute: painted dots.
- [ ] Draw the outcrops from the plans of §12 in the same way, anemones first. Done when: the anemones at 168 and 3386 seconds are where the page has them. Cheaper substitute: the reef alone.
- [ ] Fade by the haze and the end of sight as the page does. Done when: nothing pops over a leg at 320 x 180. Cheaper substitute: a hard edge.
- [ ] Measure the cost in `tools/measure_drift.c`. Done when: the reef takes under 25 ms at 960 x 540 on one core of the reference machine, and `docs/design-log.md` has the numbers. Cheaper substitute: an unmeasured claim.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `drift: the reef on the CPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit with the new tests of `tests/drift_tests.c`, and they fail when `knoll` returns 0, and a frame of every size from 1 x 1 to 7680 x 1 keeps its guard bytes under the sanitizer.

## 26. The animals in the CPU painter

The company of §11 from the reduced meshes, bent by a fixed-point copy of `flex`, with each kind's colours and its strongest marks.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; any 32-bit seed; saver times up to 2^63 milliseconds; two compilers must give the same bytes; the painter fills the whole target from 1 x 1 to 7680 x 4320 with no allocation; a triangle or a neighbour may never index outside its table.

**Build order:**

1. Draw one of each. Done when: its outline and marks name it.
2. Draw the company. Done when: the states hold the same animals as the page.

- [ ] Bend a reduced mesh in `engine/dive_paint.c`: `flex` for the 19 of `CAST`, and the shapes of turtle, manta and jellyfish. Done when: 1,000 posed points are within 0.004 body lengths of the page's. Cheaper substitute: stiff animals.
- [ ] Place a school's fish: `course`, `place`, `dodge` and the ball. Done when: 1,000 fish are within 0.01 m of the page's. Cheaper substitute: other places.
- [ ] Colour each kind from a row of its own: back, flank, belly, fins and up to three marks (stripe, bars, spots). Done when: the pinned reviewer names at least 18 of 22 from the CPU's close-ups at 1920 x 1080, not told what they are. Cheaper substitute: a tone a kind.
- [ ] Light by place, sun and mood, and glow at night. Done when: in every school of the states the brightest tenth is at least four times as bright as the darkest by day. Cheaper substitute: one light.
- [ ] Limit a frame to 60,000 faces by leaving out the smallest first. Done when: the ball at 3546 seconds keeps its outline and no fish flickers in and out over 10 seconds. Cheaper substitute: every second fish.
- [ ] Measure in `tools/measure_drift.c`. Done when: the slowest state at 960 x 540 takes under 60 ms on one core of the reference machine, recorded. Cheaper substitute: an unmeasured claim.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `drift: the animals on the CPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit with the new tests of `tests/drift_tests.c`, and they fail when `flex` is left out.

## 27. The dive accepted in the CPU painter

The CPU painters of Aurora, Drift and Starfield are held to the same state, the same composition and the same light in each of 16 x 9 tiles within 12 steps of 255 (`design/SPEC.md` "Pixel acceptance"). This section holds the dive to that.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; any 32-bit seed; saver times up to 2^63 milliseconds; two compilers must give the same bytes; the painter fills the whole target from 1 x 1 to 7680 x 4320 with no allocation; a triangle or a neighbour may never index outside its table.

**Build order:**

1. Compare tiles. Done when: sixteen states pass.
2. Compare movement. Done when: a swim passes.

- [ ] Add the sixteen states to the tile mode of `tools/check_frames.py --tiles drift`. Done when: each tile's mean is within 12 steps of the page's in every state. Cheaper substitute: the mean of the frame.
- [ ] Compare 20 moments of the swim, every 17 seconds from 90 to 413, the same way. Done when: all pass. Cheaper substitute: the stops alone.
- [ ] Refuse a wrong scene. Done when: each state's frame fails against each other state's reference. Cheaper substitute: one pair.
- [ ] Run it in the build of Impossible OS's profile, no floating point and no system call. Done when: the engine's own check of both passes. Cheaper substitute: the native host.
- [ ] Keep a frame in time: let the render size fall as the player does for a late frame. Done when: on one core of the reference machine the player keeps at least 20 frames a second at 1920 x 1080 with the motion on time. Cheaper substitute: a slower dive.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `drift: the dive accepted on the CPU`

**Test checkpoint:** `python3 tools/check_frames.py --tiles drift` passes the approved states and the dive's, and fails on a frame of another moment.

## 28. Real schools in the dive

The operator asked on 2026-12-17 that Drift's schools "behave like real schools of fish", with "collision detection and proper physics". `engine/school.h` has a simulated school that never overlaps, and `TODO-03-living-scenes.md` §3 to §6 and §15 give it swimming, answers and moods. In the dive the schools of the page still ride set lanes (`SCHOOL_VS`). This section puts the simulated school in their place, at strength 1 alone; the page's lanes stay as the fixture that proves the painter.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; any 32-bit seed; saver times up to 2^63 milliseconds; two compilers must give the same bytes; a simulation has a past, so the seed and time must give the same school at any frame rate and after a pause; places come and go every 108 s, and a school must exist before it is seen; a visitor on a set path does not give way.

**Build order:**

1. Give a place's school its own water. Done when: it lives in the place's metres.
2. Hand it to both painters. Done when: both draw the same fish.

- [ ] Start a school for each home and each way when its place comes within 150 m, from the place's number, and step it at 60 a second. Done when: a dive entered at second 0 and one stepped from 90 seconds before show the same school at a place 300 seconds on. Cheaper substitute: starting it in sight.
- [ ] Bound it by the place: in front of a wall, between a canyon's walls, over a crest, never inside 0.6 m of rock by the heights of §12 and §25. Done when: over ten hours and eight seeds no fish enters rock. Cheaper substitute: the box of the old lanes.
- [ ] Give way to every reach of §11 and draw together when a hunter comes. Done when: the fountain of T03 §15 is seen round the reef sharks at 346 seconds. Cheaper substitute: the page's `dodge`.
- [ ] Turn three sardine schools in ten in the blue into a bait ball by the same rules when sailfish hunt. Done when: a ball forms within 20 seconds and no two fish overlap. Cheaper substitute: the page's ball.
- [ ] Read places, headings and bends of the simulated fish from a buffer in `src/gpu/cast.hlsl` and in the CPU painter. Done when: both draw each fish within a pixel of the other. Cheaper substitute: the GPU alone.
- [ ] Keep the lanes as the fixture in `tools/check_frames.py`. Done when: the sixteen states still pass with it. Cheaper substitute: new frames.
- [ ] Commit: `drift: real schools in the dive`

**Test checkpoint:** The new tests in `tests/school_tests.c` run ten hours for eight seeds with no overlap and no fish in rock and fail when the rock is left out of the steering, `python3 tools/check_school.py` passes, and the sixteen states still pass with the fixture.

## 29. First pass: the scenery

Pass 1 makes the places more real: rock, coral, plants, sand, water and light. It is one of the passes of `design/SPEC.md` "Enhancement passes", run and recorded by `scripts/enhancement-pass.py` (`TODO-03-living-scenes.md` §32): it is not a review pass, it is judged by the pinned reviewer, it counts only if the saver looks better, and nothing may get worse. A change of the look is made in `design/screensavers.html` first, then in both painters, so that the page stays the picture both are equal to.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; a pass that makes one thing better can make another worse, so every pass is compared whole; the reviewer favours a label, so pairs are unlabelled; "Our own art" holds, so sources are studied and never copied.

**Build order:**

1. Look before building. Done when: the gaps are written down with their pictures.
2. Build, compare, record. Done when: the pinned reviewer calls it better and nothing is worse.

- [ ] Collect at least 12 recent photographs or film stills a kind of place (reef slope, drop-off, anemone garden, canyon, pinnacle, seagrass meadow, open water, night reef) from public observation sites and museums, and write to `docs/enhancements/drift/scenery-study.md` what they share: cover in percent, colours at 5, 12 and 20 m, how far one sees, what lies between the corals, with each address. Done when: seven kinds have a paragraph and a list of sources, and no picture is in the repository. Cheaper substitute: memory.
- [ ] Name the ten widest gaps between the study and the states of the dive, largest first, each with a box in a state. Done when: the list is in the record. Cheaper substitute: "more detail".
- [ ] Save the pairs' before: one box for each gap at 1920 x 1080 and at 3840 x 2160. Done when: ten boxes are saved. Cheaper substitute: whole frames.
- [ ] Close at least the first six gaps in `REEF`, `SKIN`, `makeCorals`, `CORAL_FS`, `GROWS`, `PLACED_FS`, `DIVE_WATER_FS` or `MOODS`. Done when: each has its after beside its before. Cheaper substitute: a brighter picture.
- [ ] Give no two colonies on the screen the same shape and turn: vary height, spread and bend by the instance's own draws. Done when: in a crop of twelve table corals no two outlines match within 5 percent. Cheaper substitute: a new colour.
- [ ] Keep the operator's words: "make it high quality and as realistic as possible". Done when: the reviewer's reply answers, for each kind of place, whether it could be a photograph at a glance and what gives it away. Cheaper substitute: a score.
- [ ] Carry each change to `src/gpu/` and `engine/`, rebuild `engine/dive_mesh.c` if a shape changed, write the sixteen frames again and look at every one. Done when: both painters pass on the new frames and `LIMITS` is untouched. Cheaper substitute: the page alone.
- [ ] Ask the pinned reviewer with `python3 scripts/enhancement-pass.py --saver drift --painter gpu --pass 1` and the pairs. Done when: the record says better and counts, or the change was mended or taken out and asked again. Cheaper substitute: the writer's own eye.
- [ ] Commit: `drift: first pass, the scenery`

**Test checkpoint:** `python3 scripts/enhancement-pass.py --status --saver drift` counts this pass, the sixteen states have new frames written with `--write` and looked at, `node tools/check_dive_route.mjs` exits 0, and `python3 -m unittest tests.test_drift_dive` passes.

## 30. Second pass: every animal

Pass 2 makes the 22 animals more real: shape, skin, eye, fins, and how light falls on them. It is one of the passes of `design/SPEC.md` "Enhancement passes", run and recorded by `scripts/enhancement-pass.py` (`TODO-03-living-scenes.md` §32): it is not a review pass, it is judged by the pinned reviewer, it counts only if the saver looks better, and nothing may get worse. A change of the look is made in `design/screensavers.html` first, then in both painters, so that the page stays the picture both are equal to.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; a pass that makes one thing better can make another worse, so every pass is compared whole; the reviewer favours a label, so pairs are unlabelled; "Our own art" holds, so sources are studied and never copied.

**Build order:**

1. Look before building. Done when: the gaps are written down with their pictures.
2. Build, compare, record. Done when: the pinned reviewer calls it better and nothing is worse.

- [ ] Study each animal in at least eight recent photographs from two sides, and write its proportions as shares of its length (head, depth, fins' places and heights, tail's spread, eye) to `docs/enhancements/drift/animal-study.md` with the addresses. Done when: 22 rows have at least seven shares each. Cheaper substitute: the page's own numbers.
- [ ] Measure the same shares on the close-ups. Done when: each that is over 8 percent off is listed. Cheaper substitute: looking.
- [ ] Correct every listed share in `CAST`, `makeTurtleCast`, `makeRayLive` or `makeJellyLive`. Done when: none is over 4 percent off, or the row says why. Cheaper substitute: the worst three.
- [ ] Bring the four that rest on descriptions (mahi-mahi, sailfish, dolphin, humpback) to the study of the rest. Done when: `design/SPEC.md` "Known limits" no longer names them. Cheaper substitute: none.
- [ ] Give each skin what is seen only up close: pores and scars on sharks, scratches on dolphins, barnacles on the humpback, algae on the turtle, parasites on the sunfish. Done when: each is seen at 3840 x 2160 and none at 960 x 540. Cheaper substitute: noise.
- [ ] Make no two of a school alike in size, tone and marks. Done when: in a crop of ten fish of each school the reviewer finds no twins. Cheaper substitute: sizes alone.
- [ ] Ask again as in §7. Done when: all 22 are named and no fault of the last reply is left. Cheaper substitute: the pairs alone.
- [ ] Carry each change to `src/gpu/` and `engine/`, rebuild `engine/dive_mesh.c` if a shape changed, write the sixteen frames again and look at every one. Done when: both painters pass on the new frames and `LIMITS` is untouched. Cheaper substitute: the page alone.
- [ ] Ask the pinned reviewer with `python3 scripts/enhancement-pass.py --saver drift --painter gpu --pass 2` and the pairs. Done when: the record says better and counts, or the change was mended or taken out and asked again. Cheaper substitute: the writer's own eye.
- [ ] Commit: `drift: second pass, the animals`

**Test checkpoint:** `python3 scripts/enhancement-pass.py --status --saver drift` counts this pass, the sixteen states have new frames written with `--write` and looked at, `node tools/check_dive_route.mjs` exits 0, and `python3 -m unittest tests.test_drift_dive` passes.

## 31. Third pass: movement

Pass 3 makes everything move as it does in the sea: strokes, turns, schools, plants, light and the viewer's own way. It is one of the passes of `design/SPEC.md` "Enhancement passes", run and recorded by `scripts/enhancement-pass.py` (`TODO-03-living-scenes.md` §32): it is not a review pass, it is judged by the pinned reviewer, it counts only if the saver looks better, and nothing may get worse. A change of the look is made in `design/screensavers.html` first, then in both painters, so that the page stays the picture both are equal to.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; a pass that makes one thing better can make another worse, so every pass is compared whole; the reviewer favours a label, so pairs are unlabelled; "Our own art" holds, so sources are studied and never copied.

**Build order:**

1. Look before building. Done when: the gaps are written down with their pictures.
2. Build, compare, record. Done when: the pinned reviewer calls it better and nothing is worse.

- [ ] Study film of each animal and write to `docs/enhancements/drift/movement-study.md` its stroke a second, swing as a share of its length, speed in lengths a second, how it turns, how often it glides, with the source: measured papers first, then film timed by frames. Done when: 22 rows are filled or say what was not found. Cheaper substitute: the table of the contract.
- [ ] Measure the same numbers from the page's paths and strokes with a new `tools/dive_motion.mjs`. Done when: it prints a row an animal, and beat times swing over speed lies between 0.2 and 0.4 for every one that swims by its tail. Cheaper substitute: a look.
- [ ] Correct every number outside its source's range in `SCHOOLS`, `VISITS`, `turtleCast`, `mantaCast` or `CAST_FLEX`. Done when: the tool finds none. Cheaper substitute: the worst three.
- [ ] Draw strips of 8 moments of one stroke and of one turn for each with `python3 tools/dive_closeup.py --strip --frames`, which names them as the pass takes them. Done when: 22 pairs of strips are in the record. Cheaper substitute: eight animals.
- [ ] Give each animal a thing it does beside swimming: a turtle lifts its head, a manta opens its head fins, a shark checks its gliding, a dolphin looks at the viewer, a clownfish darts back. Done when: each happens one to four times in its visit and never at the same second of two visits. Cheaper substitute: one animal.
- [ ] Let plants, fans and anemones answer one swell that runs through the place, and small fish and sand answer a large animal's passing. Done when: in a strip of 8 seconds the swell is seen to travel. Cheaper substitute: each for itself.
- [ ] Watch ten minutes of the swim at the screen's size and write down every second that looks wrong. Done when: the list is in the record and each entry is mended or filed. Cheaper substitute: one minute.
- [ ] Film 60 seconds before and after from 90 seconds. Done when: both films are named in `docs/design-log.md` and the flash rule holds on them. Cheaper substitute: stills.
- [ ] Carry each change to `src/gpu/` and `engine/`, rebuild `engine/dive_mesh.c` if a shape changed, write the sixteen frames again and look at every one. Done when: both painters pass on the new frames and `LIMITS` is untouched. Cheaper substitute: the page alone.
- [ ] Ask the pinned reviewer with `python3 scripts/enhancement-pass.py --saver drift --painter gpu --pass 3` and the pairs. Done when: the record says better and counts, or the change was mended or taken out and asked again. Cheaper substitute: the writer's own eye.
- [ ] Commit: `drift: third pass, movement`

**Test checkpoint:** `python3 scripts/enhancement-pass.py --status --saver drift` counts this pass, the sixteen states have new frames written with `--write` and looked at, `node tools/check_dive_route.mjs` exits 0, and `python3 -m unittest tests.test_drift_dive` passes.

## 32. Up to five more passes, then filed

The operator's rule: at least three passes, and if clear gaps remain, on "until resolved, capped at 5 more", and what is still open then is filed, not brought to him. It is one of the passes of `design/SPEC.md` "Enhancement passes", run and recorded by `scripts/enhancement-pass.py` (`TODO-03-living-scenes.md` §32): it is not a review pass, it is judged by the pinned reviewer, it counts only if the saver looks better, and nothing may get worse. A change of the look is made in `design/screensavers.html` first, then in both painters, so that the page stays the picture both are equal to.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; a pass that makes one thing better can make another worse, so every pass is compared whole; the reviewer favours a label, so pairs are unlabelled; "Our own art" holds, so sources are studied and never copied.

**Build order:**

1. Look before building. Done when: the gaps are written down with their pictures.
2. Build, compare, record. Done when: the pinned reviewer calls it better and nothing is worse.

- [ ] Read the open gaps with `python3 scripts/enhancement-pass.py --status --saver drift --painter gpu`. Done when: it prints `clean`, and this section is closed with that line quoted, or it lists the gaps. Cheaper substitute: deciding by eye that it is enough.
- [ ] Look for gaps the reviewer was not shown: six other seeds, the swims, night, dawn, a tall screen and a very wide one. Done when: each is asked once. Cheaper substitute: the sixteen states.
- [ ] Run pass 4 on the gaps, each named, with before and after. Done when: the record counts and says which are closed. Cheaper substitute: a general polish.
- [ ] Run passes 5 to 8 in the same way, one at a time, only while clear gaps are left. Done when: `--status` prints `clean`, or pass 8 is recorded. Cheaper substitute: stopping early, or a ninth.
- [ ] File each gap still open after pass 8 through the `add-todo` skill with its close-ups and what was tried. Done when: `--status` prints `clean` or `filed`. Cheaper substitute: a note, or a question to the operator.
- [ ] Compare the last state with the first pass's before, whole. Done when: the reviewer calls all sixteen states better and none worse. Cheaper substitute: the last pair.
- [ ] Commit: `drift: passes until no gap is left`

**Test checkpoint:** `python3 scripts/enhancement-pass.py --status --saver drift` counts this pass, the sixteen states have new frames written with `--write` and looked at, `node tools/check_dive_route.mjs` exits 0, and `python3 -m unittest tests.test_drift_dive` passes.

## 33. The passes on the CPU painter

The rule holds for both painters. The CPU painter has less detail by design, so its passes ask what a viewer without a graphics card sees. It is one of the passes of `design/SPEC.md` "Enhancement passes", run and recorded by `scripts/enhancement-pass.py` (`TODO-03-living-scenes.md` §32): it is not a review pass, it is judged by the pinned reviewer, it counts only if the saver looks better, and nothing may get worse. A change of the look is made in `design/screensavers.html` first, then in both painters, so that the page stays the picture both are equal to.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; a pass that makes one thing better can make another worse, so every pass is compared whole; the reviewer favours a label, so pairs are unlabelled; "Our own art" holds, so sources are studied and never copied.

**Build order:**

1. Look before building. Done when: the gaps are written down with their pictures.
2. Build, compare, record. Done when: the pinned reviewer calls it better and nothing is worse.

- [ ] Run its first pass on the scenery: the rock's outline and shade, the colonies that carry a place. Done when: `python3 scripts/enhancement-pass.py --saver drift --painter cpu --pass 1` counts. Cheaper substitute: the GPU's record.
- [ ] Run its second on the animals: the marks that name them, their edges. Done when: pass 2 counts and the reviewer names at least 20 of 22. Cheaper substitute: none.
- [ ] Run its third on movement: no shiver of edges, no flicker of what is left out, no step in the light. Done when: pass 3 counts, with two films of 30 seconds named in `docs/design-log.md`. Cheaper substitute: stills.
- [ ] Go on for at most five more while clear gaps are left, then file them. Done when: `--status --saver drift --painter cpu` prints `clean` or `filed`. Cheaper substitute: a question to the operator.
- [ ] Keep the time. Done when: after the last pass the slowest state still meets the numbers of §27. Cheaper substitute: a slower dive.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `drift: the passes on the CPU painter`

**Test checkpoint:** `python3 scripts/enhancement-pass.py --status --saver drift` counts this pass, the sixteen states have new frames written with `--write` and looked at, `node tools/check_dive_route.mjs` exits 0, and `python3 -m unittest tests.test_drift_dive` passes.

## 34. Ten hours of the dive without a repeat

What a night on a desk asks of it.

**Phase:** 5
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The dive" and "Pixel acceptance", `docs/design-log/drift-dive/`, `design/screensavers.html` at `driftLive` 1.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; memory that grows by a kilobyte a place is a fault after a week; a chapter ends every 64 minutes; the clock can be changed, the machine can sleep.

**Build order:**

1. Run it. Done when: ten hours pass on both painters.
2. Look for a repeat. Done when: none is found.

- [ ] Run ten hours of saver time on the GPU painter with `tools/soak.py`, at the screen's rate for one hour and fast for the rest. Done when: no error, no late frame but where the machine was busy, and memory at the end within 1 MB of that after ten minutes. Cheaper substitute: an hour.
- [ ] Run the same on the CPU painter natively. Done when: the same holds. Cheaper substitute: none.
- [ ] Save a small frame at the middle of each place and compare all pairs. Done when: of 225 places no two frames are within a mean of 4 steps, the blue ones included. Cheaper substitute: comparing names.
- [ ] Pass 9 chapters' seams. Done when: at each, two frames 1/60 s apart differ no more than their neighbours. Cheaper substitute: the first.
- [ ] Sleep and wake, change the size, lose the device, pull a screen, each at a place and in a swim. Done when: the dive goes on where it was. Cheaper substitute: a restart.
- [ ] Watch one spot: no edge brighter than 200 of 255 stays on one pixel for over 60 seconds. Done when: the soak's own map shows it. Cheaper substitute: the way's slowness.
- [ ] List every small improvement made on the way in `docs/design-log.md`, from `git log --grep '^improve: drift'`. Done when: each has its pair and the reviewer's word, those not called better are reverted, and the sixteen states still pass. Cheaper substitute: a sentence.
- [ ] Commit: `drift: ten hours of the dive`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## Verification

- `python3 design/check_preview.py` and `python3 design/check_preview.py --living` pass.
- `node tools/check_dive_route.mjs` exits 0 and `node tools/dive_mesh.mjs` gives `engine/dive_mesh.c` byte for byte.
- The sixteen states pass on the GPU painter at three sizes and on the CPU painter in tiles, and the approved five still pass at strength 0.
- `python3 tools/soak.py --engine drift` runs ten hours with no overlap, no fish in rock and no place twice.
- `python3 scripts/enhancement-pass.py --status` prints `clean` or `filed` for Drift on both painters.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
