---
schema_version: 1
id: living-scenes
domain: 01-savers
status: active
title: "TODO-03 -- Living scenes"
---

# TODO-03 -- Living scenes

> **Goal:** Each saver moves because something causes it: fish that see and avoid each other, cloth in moving air, a night with a course.

> **Current state:** Measured 2026-12-17. In the design every motion is a formula of time. Drift's fish follow set paths and can pass through one another. The operator asked on 2026-12-17 for collision detection, proper physics, realistic light and movement in Drift, and for improvements of this kind to all six; then for clouds less like cotton, more kinds of fish, schools that behave like real ones, and realistic mountains. §12 to §14 change the design page before anything is ported, so each picture is built once. On 2026-12-20 the operator began a round of fixes and improvements, one saver at a time, each shown as a video before it is imported: the living Silk is in the page behind `silkLive` and in `design/SPEC.md`, drawn so far only by Mesa llvmpipe, and §17 to §20 and §7 prove and build it. He said of Aurora that "the mountains are pixelated and look unrealistic": the winter land is in the page behind `auroraLive` and in `design/SPEC.md`, drawn so far only by Mesa llvmpipe, §21 to §23 prove and build it, and §24 is its snow up close. On 2026-12-21 he accepted Drift's living sea life after a second pass on four points of his (fins, skin, likeness to the real animal, the manta and the turtle): it is in the page behind `driftLive` and in `design/SPEC.md`, drawn so far only by Mesa llvmpipe, §25 to §27 prove and build it, and §28 to §31 hold what is still short of each point. The same day he set the rule of detail and movement passes for all six savers: §32. Also on 2026-12-21 he accepted Starfield's living star clouds, asked for as "realistic clouds that don't look like cotton": they are in the page behind `starLive` and in `design/SPEC.md`, drawn so far only by Mesa llvmpipe, §33 to §35 prove and build them and time them on his card, and §36 holds the clouds that pass near, which still look smooth. The same day he accepted Glyphfall's living rain, which is the planner's own work on a saver he had approved: it is in the page behind `glyphLive` and in `design/SPEC.md`, drawn so far only by Mesa llvmpipe, §37 to §39 prove and build it, and §10 still holds the shared run of signs, which is not designed. He accepted the living clock the same day, the last of the six and also the planner's own work on a saver he had approved: it is in the page behind `clockLive` and in `design/SPEC.md`, drawn so far only by the planner's stand-in for a browser's 2D drawing, §40 proves it in a browser, starting with the cause of the rough rim in the approved frames, and §41 makes the living painter that §11 landed draw it. On 2026-12-22 he approved a new Drift, the dive, which takes the place of the living sea life: §25 to §31 are withdrawn and the work is in `TODO-05-drift-dive.md`. §1 to §6 and §15 still hold for its schools, which join it in T05 §28. On 2026-12-22 the operator accepted a second look on top of the living Silk, Aurora, Starfield and Clock: it is in the page behind `secondLook` and in `design/SPEC.md`, §42 proves it and §43 to §51 build it. Glyphfall has none, and Drift's is withdrawn with §47 and §48 for the dive.

## Inputs

- `design/SPEC.md`: "What is decided" holds the operator's words, and "Changing the design" the rule that the reference state stays drawable.
- `engine/drift_state.c` from D01 T01 §13: the fixture that proves the painter after the motion changes.
- -> XREF: D01 T01 §13 -- the state that the simulation replaces
- -> XREF: D01 T02 §13 -- the painter that draws the simulated fish
- -> XREF: D01 T04 §3 -- the flash rule that every event here must keep
- -> XREF: D01 T05 §28 -- the dive takes the place of §25 to §31, and the schools of §3 to §6 and §15 join it there

## Outcome

- No two fish overlap in an hour of simulated time, and each swims by its own tail.
- An hour of any saver never repeats, and its approved frames can still be drawn and still pass.

**Adjacency:** all=not-applicable (motion and light keep no record and add no setting)

**Adjacency rationale:** No section here adds a setting: the improvements are the saver, not an option of it.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | A simulated school | T01 §13 | [x] |
| 2 | §2 | Fish that never pass through each other | §1, T01 §16 | [x] |
| 3 | §3 | Swimming as a fish swims | §2 | [ ] |
| 4 | §4 | A school that answers | §3 | [ ] |
| 5 | §5 | Light on moving fish | §3, T02 §13 | [ ] |
| 6 | §6 | Water that feels the fish | §3, T02 §14, T01 §16 | [ ] |
| 7 | §7 | Living Silk on the GPU | §20, T02 §4 | [ ] |
| 8 | §8 | A night of northern lights | T02 §11 | [ ] |
| 9 | §9 | Places to fly through | T02 §7 | [ ] |
| 10 | §10 | Rain that comes in showers | T01 §3, T02 §5, §38, §39 | [ ] |
| 11 | §11 | A clock in living light | T01 §7 | [ ] |
| 12 | §12 | Star clouds that look like clouds | -- | [x] |
| 13 | §13 | Real mountains for Aurora | -- | [x] |
| 14 | §14 | More kinds of life in Drift | -- | [x] |
| 15 | §15 | Schools that behave like real schools | §4, §14 | [ ] |
| 16 | §16 | A slow glide through the fjord | T02 §11 | [ ] |
| 17 | §17 | Living Silk proved in the design page | -- | [x] |
| 18 | §18 | Silk in its true shape on every screen | §17, T01 §2 | [ ] |
| 19 | §19 | Gusts of air through Silk on the CPU | §18 | [ ] |
| 20 | §20 | Shade and slope light on the living Silk | §17, §19 | [ ] |
| 21 | §21 | Winter mountains proved in the design page | §17 | [x] |
| 22 | §22 | Winter mountains baked for the CPU painter | §21, T01 §15 | [ ] |
| 23 | §23 | Winter mountains on the GPU | §21, T02 §9, T02 §11 | [ ] |
| 24 | §24 | Snow that holds up close | §21 | [ ] |
| 25 | §25 | Living sea life proved in the design page | §17 | [-] |
| 26 | §26 | Living sea life in the CPU painter | §25, T01 §16 | [-] |
| 27 | §27 | Living sea life on the GPU | §25, T02 §13, T02 §14 | [-] |
| 28 | §28 | Fins that are right on every fish | §25 | [-] |
| 29 | §29 | Fish skin as rich as the approved fish's | §25 | [-] |
| 30 | §30 | Every animal true to its species | §25 | [-] |
| 31 | §31 | A manta and a turtle much improved | §25 | [-] |
| 32 | §32 | Detail and movement passes on every saver | -- | [x] |
| 33 | §33 | Living star clouds proved in the design page | §17 | [x] |
| 34 | §34 | Living star clouds in the CPU painter | §33, T01 §14 | [ ] |
| 35 | §35 | Living star clouds on the GPU | §33, T02 §6, T02 §7 | [ ] |
| 36 | §36 | Star clouds that hold up when they pass near | §33 | [ ] |
| 37 | §37 | Living rain proved in the design page | §17 | [x] |
| 38 | §38 | Living rain in the CPU painter | §37, T01 §3 | [ ] |
| 39 | §39 | Living rain on the GPU | §37, T02 §5 | [ ] |
| 40 | §40 | Living clock proved in the design page | §17 | [x] |
| 41 | §41 | The made clock in the CPU painter | §40, T01 §7 | [ ] |
| 42 | §42 | The second look proved in the design page | §17, §21, §33, §37, §40 | [ ] |
| 43 | §43 | Folds and one light on Silk on the CPU | §20, §42 | [ ] |
| 44 | §44 | Folds and one light on Silk on the GPU | §7, §42 | [ ] |
| 45 | §45 | Aurora's rays, mist and boat on the CPU | §22, §42 | [ ] |
| 46 | §46 | Aurora's rays, mist and boat on the GPU | §23, §42 | [ ] |
| 47 | §47 | Drift's eye, flippers and swim on the CPU | §4, §26, §42 | [-] |
| 48 | §48 | Drift's eye, flippers and swim on the GPU | §27, §47 | [-] |
| 49 | §49 | Star points and a Milky Way on the CPU | §34, §42 | [ ] |
| 50 | §50 | Star points and a Milky Way on the GPU | §35, §42 | [ ] |
| 51 | §51 | Clock's hour, moon and night glow | §41, §42 | [ ] |

## 1. A simulated school
> **Started:** 2026-12-20T15:57Z

Today each fish follows a path drawn in advance. Here each one looks at its neighbours and decides, in fixed steps, the same on every machine.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** no system call and no floating point; seeds are any bytes; a run lasts ten hours; the number of fish and the size of the sea are fixed at the start; steps come late and in bursts.

**Corrected 2026-12-20:** The initial 257 are 120 far and 130 near yellowlines and seven jacks. Preserve a slot per bony fish in all seven lanes and advance the scheduled groups, with the original three overlapping ages, entry and exit, individual attributes and the three slow species from §14. Keep positions and headings across slot changes. The live CPU player consumes the simulation. The reference ops and stateless engine still draw the design. Body contacts, tail propulsion and coordinated behaviour belong to §2, §3 and §15.

**Build order:**

1. Write `engine/school.c`. Done when: 257 fish live for an hour.
2. Register both engine sources and tests in CMake. Wire persistent per-instance state through Drift into the player. Done when: equal 60 Hz steps give equal state under regular and burst delivery, repaints and long-gap restart do not advance, changes to a fish and to the current reach the pixels, and all five reference states still pass at three sizes.
3. Exercise a ten-hour run and one full rotation at minute edges. Done when: arithmetic and lane bounds hold, only scheduled groups are drawn, and identity, approach and departure survive transitions. Run long checks separately from the short engine suite with a 60-minute budget per native run.

- [x] Hold place, velocity, heading, tone and kind of each fish in `engine/school.h`. Done when: the state after 216,000 steps is the same defined bytes on Windows and the native host. Check repeatable initialization and distinct nonconstant histories with zero, maximum and mixed-bit seeds. Cheaper substitute: a path of time.
- [x] Find neighbours through a grid of cells in `engine/school_grid.c`. Done when: every fish's neighbours equal those of a plain search over 1,000 random schools plus sparse, crowded, tied and boundary cases, and distant cells are not visited. Cheaper substitute: comparing all pairs.
- [x] Steer each by the seven nearest of its kind it can see: keep apart, keep direction, keep together, in `engine/school.c`. Done when: a scattered school is one group within 60 seconds for 100 seeds. Require one connected component per depth lane at two body lengths. Use the closest seven visible same-kind fish within two metres (five for the larger hunters), fewer when necessary, breaking ties by index and excluding the 30-degree half-angle rear blind cone. Perturb each steering input separately and prove invisible, wrong-kind and eighth neighbours have no influence. Cheaper substitute: a leader.
- [x] Keep the school inside its part of the sea in `engine/school.c`. Done when: it turns before the edge, never leaves the view for over 8 seconds, and never comes nearer than its distance in `design/SPEC.md`. Keep each lane inside its lateral amplitude and behind its listed depth, with measured inward turns. Track projected centre visibility of at least one fish per active school on landscape, square and portrait displays outside scheduled dives. Single-pixel slits clip the same scene. Cheaper substitute: a wall.
- [x] Move water and school by slow currents in `engine/school.c`. Done when: a controlled current change affects both surface sampling and fish displacement. No two consecutive ten-second centroid paths in an hour match another such segment to a centimetre at one-second intervals. Cheaper substitute: a circle.
- [x] Measure a step in `tools/measure_school.c`. The Tier 0 engine test has no CPU timer. Done when: 257 fish take under 0.5 ms on one core of the reference machine (i5-11600K, freestanding Clang -O3, median of warmed batches of complete active steps timed with the host thread CPU clock). Prove an over-budget measurement fails. Cheaper substitute: an unmeasured claim.
- [x] Commit: `engine: a simulated school`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted. Run the host and Windows hour comparison, ten-hour soak, host timing and three Drift tile comparisons separately. Include the 262-fish peak as well as the opening 257.

> **Verified:** 2026-12-20 | §1 | f5e09e4f20dce2d6bc6d243f72c79feef0e310fd
> **Review:** `docs/reviews/d01-t03-s1.json`

## 2. Fish that never pass through each other
> **Started:** 2026-12-20T19:26Z

Bodies, not points. The operator asked for collision detection by name.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** no system call and no floating point; seeds are any bytes; a run lasts ten hours; the number of fish and the size of the sea are fixed at the start; steps come late and in bursts.

**Corrected 2026-12-20:** The fixed population has changing active membership. Test the actual live 60 Hz path from initialization through every change of cast. Include both yellowline lanes, the other five bony kinds and the scheduled manta, turtle and jellyfish in world space including dives. Slow visitors keep their authored paths and have right of way. Require zero intersection of the three protective spheres after correction, stricter than 2 percent of the smaller diameter. Bound radii by the mesh sections they cover with clearance for bend and rounding. Retain transformed mesh containment as swimming changes in §3. Include the bony trunk, the central 35 percent of the manta disc with its tail and horns, the turtle shell and head and the jelly bell and tentacles. Exclude fins, including the outer pectoral wings and rowing flippers. Use world positions from one simulation tick for prediction, separation and painting. A projected crossing at distinct depths is permitted.

**Build order:**

1. Write `engine/school_touch.c`. Done when: no two bodies overlap.
2. Register in CMake and integrate into initialization and the live simulation before paint. Done when: tests cover overlapping and clear controls independently, including coincident clusters, grazing, head-on, rear, eighth-neighbour and mixed crossings. Guard motion between steps by swept tests or a measured bound, including burst delivery. Check the live player and demonstrate failures with the calls, prediction, a pair and separation disabled.
3. Compare independent sphere distances after each step including initialization and rotation boundaries. Done when: prediction starts at least 30 ticks before independently computed contact with misses as controls. Separate within lane bounds, preserve integrated speed and heading during correction, and check continued displacement and correction size in moving encounters. Retain the §1 heading dot minimum of 0.98.

- [x] Give each fish a body of three balls along its bent spine in `engine/school_touch.c`. Done when: the body holds every point of the mesh but the fins, at every bend. Cheaper substitute: one ball.
- [x] See a meeting before it happens in `engine/school.c`. Done when: a fish steers round another at least half a second ahead in 1,000 crossing cases. Cheaper substitute: pushing apart after.
- [x] Part two bodies that still touch in `engine/school_touch.c`. Done when: after each step no overlap is deeper than 2 percent of a body's width, in an hour for each of 100 seeds. Cheaper substitute: a random jump.
- [x] Keep both moving on in `engine/school_touch.c`. Done when: no fish stops, spins or gains speed from a touch. Cheaper substitute: stopping both.
- [x] Keep fish and manta, and the two kinds of fish, apart in `engine/school_touch.c`. Done when: the same test passes for all pairs of kinds. Cheaper substitute: the school alone.
- [x] Commit: `engine: fish never overlap`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted. Link `tools/check_contacts.c` against the freestanding engine objects. Run it with `0 100` for the hourly seeds and `12345 12346 10` for the ten-hour swept soak. Also run the §1 native and Windows hour comparison, warmed timing, `tools/check_school.py` and all 15 Drift reference captures.

> **Verified:** 2026-12-21 | §2 | 0163f2642ad8ff01c96ae8d6149553da52e2bb25
> **Review:** `docs/reviews/d01-t03-s2.json`

## 3. Swimming as a fish swims

A fish is pushed by its tail, slowed by water and turned by its bend. The picture follows from that.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** no system call and no floating point; seeds are any bytes; a run lasts ten hours; the number of fish and the size of the sea are fixed at the start; steps come late and in bursts.

**Build order:**

1. Write `engine/swim.c`. Done when: speed follows the tail.
2. Compare with the numbers of real fish. Done when: they are in range.

- [ ] Drive each fish by its tail's beat and slow it by drag that grows with the square of its speed in `engine/swim.c`. Done when: a fish that stops beating glides and slows as the formula says. Cheaper substitute: a set speed.
- [ ] Tie beat, swing and speed together in `engine/swim.c`. Done when: beat times swing over speed stays between 0.2 and 0.4 while cruising, the range known for swimming fish. Cheaper substitute: a beat by the clock.
- [ ] Beat and glide in turns in `engine/swim.c`. Done when: small fish glide for a quarter to a half of the time and no two keep time. Cheaper substitute: an even beat.
- [ ] Bend the body along its turn and lean into it in `engine/swim.c`. Done when: no turn is tighter than half a body length and the tail follows the head's path. Cheaper substitute: turning on the spot.
- [ ] Give bend, beat and lean to the painters in `engine/scene.h` and draw them in `engine/fish.c`. Done when: the CPU painter's fish has the spine of the state at 100 random moments. Cheaper substitute: a sine in the painter.
- [ ] Keep the larger fish heavy in `engine/swim.c`. Done when: they speed up and turn at under half the rate of the small ones. Cheaper substitute: one kind.
- [ ] Commit: `engine: swimming`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

## 4. A school that answers

The sea becomes alive when one thing causes another.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** no system call and no floating point; seeds are any bytes; a run lasts ten hours; the number of fish and the size of the sea are fixed at the start; steps come late and in bursts.

**Build order:**

1. Write `engine/school_events.c`. Done when: each event has its course.
2. Keep it calm. Done when: an hour is mostly quiet.

- [ ] Open the school round the manta in `engine/school_events.c`. Done when: the gap follows it and closes within 10 seconds. Cheaper substitute: passing through.
- [ ] Send a turn through the school from neighbour to neighbour in `engine/school_events.c`. Done when: it crosses the school faster than any fish swims. Cheaper substitute: all at once.
- [ ] Let the larger fish hunt now and then in `engine/school_events.c`. Done when: the school draws together and parts, and no fish is caught. Cheaper substitute: a chase without end.
- [ ] Let a fish fall behind and come back in `engine/school_events.c`. Done when: every one is back within 30 seconds. Cheaper substitute: strays for good.
- [ ] Keep hunts and strays rare in `engine/school_events.c`. Done when: an hour has 4 to 12 of them and never two within two minutes; the manta's regular crossing is not counted. Cheaper substitute: a show.
- [ ] Commit: `engine: a school that answers`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

## 5. Light on moving fish

Light as the water gives it, from the true places of all bodies.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Extend `src/gpu/fish.c`. Done when: shade comes from bodies.
2. Compare light and dark. Done when: the school keeps its depth.

- [ ] Draw the sun's view of all bodies into a depth target in `src/gpu/fish_shadow.c`. Done when: a fish under another is darker, and the shade moves with it. Cheaper substitute: shade by place in the school.
- [ ] Throw the moving net of light on backs and sides in `src/gpu/fish.hlsl`. Done when: the net on a fish is the one in the water at that place. Cheaper substitute: a fixed pattern.
- [ ] Turn the silver side with the body in `src/gpu/fish.hlsl`. Done when: a turning school flashes in a wave and not all at once. Cheaper substitute: random sparkle.
- [ ] Darken water under a dense school in `src/gpu/shafts.hlsl`. Done when: a shaft is weaker below the school. Cheaper substitute: nothing.
- [ ] Keep bright and dark fish together in `tests/test_windows.py`. Done when: over an hour the brightest tenth stays at least four times as bright as the darkest. Cheaper substitute: one light.
- [ ] Take bend, beat and lean from `engine/scene.h` in `src/gpu/fish.hlsl`. Done when: the GPU and the CPU painter bend the same fish alike at 100 random moments. Cheaper substitute: a sine in the shader.
- [ ] Keep the fixture of the page drawable in `tools/check_frames.py`. Done when: with shadow off and the fixture state every drift state still passes. Cheaper substitute: new frames.
- [ ] Commit: `gpu: light on moving fish`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 6. Water that feels the fish

Specks are carried by what swims past them.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `engine/wake.c`. Done when: a speck swirls behind a fish.
2. Switch it off. Done when: the reference frames pass.

- [ ] Leave a short wake behind each larger fish and the manta in `engine/wake.c`. Done when: it dies away within 3 seconds. Cheaper substitute: a trail of bubbles.
- [ ] Carry specks by wake and current in `engine/wake.c`. Done when: no speck passes through a body or jumps. Cheaper substitute: a drift in one direction.
- [ ] Draw the specks from that state in both painters. Done when: the same speck is at the same place in both. Cheaper substitute: a formula in the shader.
- [ ] Keep it under 0.2 ms a step in `tests/engine_tests.c`. Done when: 700 specks and 8 wakes are measured. Cheaper substitute: an unmeasured claim.
- [ ] Commit: `engine: water that feels the fish`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 7. Living Silk on the GPU

The living Silk of `design/SPEC.md` "The living Silk", drawn by the GPU painter. Strength 0 is the approved picture. §17 proves the design in a browser and writes its reference frames, §18 to §20 draw it on the CPU, and this section ports the same shader to HLSL. Re-planned 2026-12-20 from the operator's review of the living Silk video ("Yes, bring it in"): the gusts, the shade and the light that this section once described in four items are now specified in the contract and owned by §17 to §20, and only the GPU painter is left here.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Silk", "The living Silk" and "Pixel acceptance", `design/frames/` and the living frames of §17.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; the pinned `vkd3d-compiler 2.2` unrolls constant loops unless told not to.

**Build order:**

1. Port the page's `gust`, `ribbon`, `wide`, `top` and the living `main` to `src/gpu/silk.hlsl`. Done when: `python3 tools/build_shaders.py --shader silk` compiles it.
2. Hold both pictures. Done when: strength 0 passes the approved frames and strength 1 the living ones.

- [ ] Add `live` to `SilkParams` in `src/gpu/silk.hlsl` in place of `_pad`. Done when: the constant buffer is still 16 bytes and the painter sets it from the same strength the CPU painter uses. Cheaper substitute: a second shader.
- [ ] Port `gust` from the `silk` program of `design/screensavers.html` to `src/gpu/silk.hlsl`, with `[loop]` on its two-slot loop and `h1` from `src/gpu/common.hlsl`. Done when: `python3 tools/build_shaders.py --shader silk` compiles in under 10 seconds. Cheaper substitute: a sine in place of the slots.
- [ ] Port `ribbon`, `wide` and `top` to `src/gpu/silk.hlsl`. Done when: each returns what the page's returns, with `glsl_mod` wherever the page uses `mod`. Cheaper substitute: the approved centre alone.
- [ ] Port the box (`U`, `K`, `bx`, `by`) and the row `y = ce + (by - ce + lift) / widening` to `main` of `src/gpu/silk.hlsl`, leaving the approved equations as they are. Done when: a 16:9 target at strength 0 gives the bytes it gave before. Cheaper substitute: screen fractions.
- [ ] Port the shade, the light on the slopes, the sheen and the glow's drift to `main` of `src/gpu/silk.hlsl`, with `[loop]` on the loop over nearer ribbons. Done when: the compiled shader has real loops and no texture read. Cheaper substitute: the gusts alone.
- [ ] Prove strength 0 in `tools/check_frames.py`. Done when: `python3 tools/check_frames.py silk` passes the three approved states on the GPU painter at 960 x 540, 1920 x 1080 and 3840 x 2160. Cheaper substitute: one size.
- [ ] Prove strength 1 in `tools/check_frames.py`. Done when: the living states of §17 pass inside `LIMITS["silk"]` on the GPU painter at the same three sizes and at 540 x 960 and 1720 x 720. Cheaper substitute: a look.
- [ ] Measure the living states on a graphics card and on the software renderer and record them in `design/SPEC.md` "Pixel acceptance". Done when: the table has a living Silk row and `LIMITS` is unchanged, or changed only by that measurement. Cheaper substitute: the approved row.
- [ ] Record the port in `docs/shaders.md`. Done when: the Silk row names `live` and every compiler refusal met is listed with its file and line. Cheaper substitute: nothing.
- [ ] Commit: `silk: living on the GPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, `python3 tools/check_frames.py silk` passes the approved and the living states on the GPU painter, and the living states fail when `live` is forced to 0 in `src/gpu/silk.hlsl`.

## 8. A night of northern lights

A real display has a course: a quiet arc, a surge, a slow fading. Now it is one steady state.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `engine/storm.c`. Done when: a night has its course.
2. Hold the quiet state. Done when: the frames pass.

- [ ] Move through quiet, surge and fading over 8 to 15 minutes in `engine/storm.c`. Done when: an hour has each at least twice and no change is faster than 4 seconds. Cheaper substitute: a random brightness.
- [ ] Let a surge travel along a curtain in `engine/storm.c`. Done when: it starts in one place and runs to both sides. Cheaper substitute: the whole sky at once.
- [ ] Light snow and water by the surge in `src/gpu/shore.c`. Done when: the land brightens with the sky above it. Cheaper substitute: a constant land.
- [ ] Let a meteor fall now and then in `engine/storm.c`. Done when: one to three in ten minutes, mirrored in the water. Cheaper substitute: a shower.
- [ ] Keep the sky within the flash rule in `tests/test_windows.py`. Done when: no quarter of the screen changes more than three times a second. Cheaper substitute: a look.
- [ ] Keep the fixture state drawable in `tools/check_frames.py`. Done when: the three aurora states pass with the storm off. Cheaper substitute: new frames.
- [ ] Commit: `aurora: a night with a course`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 9. Places to fly through

The flight has one kind of space. It gets open reaches, dust lanes and rare sights, and stays a flight between stars.

**Corrected 2026-12-21:** the living star clouds of §33 to §36 already light each cloud by a star inside it (`design/SPEC.md` "The living star clouds"). Where they are built, this section's route works on those clouds and its item on a near star's light is met by them, not by a second light.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Starfield" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `engine/voyage.c`. Done when: an hour has a route.
2. Measure the clouds. Done when: they never take over.

- [ ] Pass open space, thin dust and star clusters in turn in `engine/voyage.c`. Done when: each lasts 60 to 180 seconds and blends into the next. Cheaper substitute: a cut.
- [ ] Let a near star light the cloud it passes in `src/gpu/clouds.hlsl`. Done when: the glow is on the side that faces the star. Cheaper substitute: a lamp at the screen.
- [ ] Let something rare pass far off, a ringed planet or a double star, in `engine/voyage.c`. Done when: one in 6 to 12 minutes, never over a tenth of the height. Cheaper substitute: a tour.
- [ ] Keep the clouds behind the stars in `tests/test_windows.py`. Done when: over an hour at least half the sky is open in every frame: "The clouds are too much and overwhelming". Cheaper substitute: a look.
- [ ] Keep the fixture state drawable in `tools/check_frames.py`. Done when: the three starfield states pass with the route off. Cheaper substitute: new frames.
- [ ] Commit: `starfield: places to fly through`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 10. Rain that comes in showers

The approved rain at one strength for ever becomes weather, with the approved frame as its middle.

**Corrected 2026-12-21:** the swell and thinning are designed: `design/SPEC.md` "The living rain", "Showers", in the page behind `glyphLive` since 2026-12-21, with a run's strength between 0.6 and 1.2 of the approved one. §38 writes them into `engine/shower.c` and §39 into `src/gpu/rain.hlsl`, so this section's first item is met when their shower checks pass, and its strength is `glyphLive`. What this section still has to make is the shared run of signs, which is in no page and no picture yet: it is designed in the page first, as the new item below says, and only then built.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Glyphfall" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `engine/shower.c`. Done when: the rain swells and thins.
2. Hold the middle. Done when: the approved frames pass.

- [ ] Let the number of falling columns swell and thin across the screen in `engine/shower.c`. Done when: it stays within 60 and 120 percent of the approved density and no change is sudden. Cheaper substitute: a blank screen.
- [ ] Design the shared run of signs in `design/screensavers.html` behind `glyphLive`, in `RAIN_FS`, and write it into `design/SPEC.md` "The living rain". Done when: at strength 1 two neighbouring columns of the front sheet share a run 5 to 15 times a minute, counted over ten minutes at 1920 x 1080, strength 0 has no pixel different, the six living frames of §37 are written again and the operator has seen the change. Cheaper substitute: the painters alone.
- [ ] Let two neighbouring columns now and then share a run of signs in `engine/shower.c`. Done when: it happens 5 to 15 times a minute and reads as no word. Cheaper substitute: a message.
- [ ] Draw the showers alike in both painters in `engine/shower.c`. Done when: every cell has the same sign in both. Cheaper substitute: the GPU only.
- [ ] Keep strength zero as the approved picture in `tools/check_frames.py`. Done when: the four glyphfall states pass with it. Cheaper substitute: new frames.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `glyphfall: showers`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 11. A clock in living light
> **Started:** 2026-12-20T18:19Z

The approved clock under a light that moves, as on a wall through a day.

**Corrected 2026-12-21:** the living light now has a picture: `design/SPEC.md` "The living clock", in the page behind `clockLive` since 2026-12-21. The light's turn, the night and the new minute there are this section's, number for number. The glass, AM or PM's place and size, the cap and the dial as a made thing differ from what this section built, and §41 brings `clock_live_ops` to the contract. This section keeps its fixture and its last open item, the system's language for the date, which stays parked on the SDK.

**Phase:** 4
**Needs:** sdk-short-date

**Parked 2026-12-20:** Impossible SDK owns system date formatting. Requests 1797790756146068-28cea2 and 1797791344210107-c10a2c ask impossible/apps for Tier 0 im_short_date with regional order and punctuation in D06 T01 §13. The player accepts a bounded UTF-16 date stamped with the civil day, with English fallback. After the SDK ships, pin a green build, supply the label from the host and compare 20 cultures against the system before sign-off.
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Clock" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320; seeds and settings are any bytes; one thread per saver.

**Corrected 2026-12-20:** The original plan omitted integration, timing and locale inputs. Keep the seekable reference via im_engine_render, clock_ops and saver-frames with the original light, English and no glass. The player selects clock_live_ops sharing the painter. Cache the static dial by radius and light direction, including resize and interleaved instances. Supply a bounded host UTF-16 date tagged with the civil day, rejecting stale, malformed or unsupported text in favour of English. The Tier 0 system formatter belongs to Impossible SDK (1797790756146068-28cea2).

**Build order:**

1. Register `engine/clock_light.c` in CMake and host probes and wire its live painter to the player. Done when: the shine moves.
2. Hold the design's light. Done when: the approved frames pass.

- [x] Move the light slowly round the dial in `engine/clock_light.c`. Done when: rim, facets and shadows agree on where it is at 100 times in an hour. One revolution takes two elapsed hours. Compare cached and uncached output. Cheaper substitute: a shine on its own.
- [x] Lay a faint reflection of glass over the dial in `engine/clock.c`. Done when: the hands stay readable: their contrast falls by under 10 percent and a moving curved reflection measurably alters dial pixels. Cheaper substitute: a white streak.
- [x] Dim the clock at night in `engine/clock_light.c`. Done when: from 22:00 to 06:00 it has half the light, and the change takes ten minutes. Ramp down from 21:50 and up from 06:00 by wall time, halving displayed RGB values throughout the scene. Cheaper substitute: a switch.
- [x] Change the figures of a new minute by a half-second fade in `engine/clock.c`. Done when: the right minute is readable at every moment of it. Fade the new figures from 75 percent to full over the first 500 wall milliseconds, never showing stale digits, including sleep, edits and midnight. Disabled animation shows full intensity. Cheaper substitute: a slide.
- [ ] Follow the system's language for date and order in `engine/clock.c`. Done when: a table of 20 languages gives the system's own short form and English gives `THU 17 DEC`. Cheaper substitute: English only.
- [x] Keep the design's light as a fixture in `tools/check_frames.py`. Done when: the four clock states pass with it at 960 x 540, 1080p and 4K. Cheaper substitute: new frames.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `clock: living light`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted. Run tools/check_clock.py, the live Clock probe, UBSan, design lint and python3 tools/check_frames.py clock at all three sizes.

## 12. Star clouds that look like clouds

> **Started:** 2026-12-17T01:53Z

**Corrected 2026-12-17:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-17T01:55Z; its review chain is kept as `docs/reviews/01-savers/D01-T03-s12-chain1.md`.

The operator on 2026-12-17: "make it look less like cotton and more like clouds". Cotton is what round noise gives: the same soft lump at every size, one brightness, one edge. The page is changed first, so that the picture is ported once.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Starfield" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict standard WebGL 2 / GLSL ES 3.00 shaders (no vendor extensions) running in current Chromium, Edge, and Firefox and verified automatically via headless Chromium SwiftShader on Linux/WSL and Windows (Edge/Firefox visual look covered by `D01 T04 §5`); concurrent or interrupted reference regeneration (`design/check_preview.py --write --savers starfield`), full disks, and Windows sharing violations preserve archived originals in `docs/design-log/starfield-old/`, write each PNG atomically via unique temp files and `os.replace`, detect any partially updated set via `design/check_preview.py`, and recover cleanly on retry; output paths refuse symlinks/junctions and `..` traversal; inputs are deterministic fixed-seed shader uniforms with zero external input; all 17 non-Starfield reference frames must remain byte-exact.

**Corrected 2026-12-17:** Addressed all 9 plan-review findings from `D01-T03-s12-chain1.md` and all 9 follow-up findings from `D01-T03-s12.md`: (1) archive the 3 immutable pre-change Starfield PNGs from `d378b77` into `docs/design-log/starfield-old/` before running `python3 design/check_preview.py --write --savers starfield`, and verify byte-exact equality of the archive and all 17 non-Starfield PNGs; (2) verify EVERY old Starfield state (`starfield-3`, `starfield-38`, `starfield-140`) individually fails pixel limits against its replacement and every mixed old/new subset fails; (3) keep GLSL ES 3.00 strictly portable across Chromium, Edge, and Firefox by also replacing undefined reversed `smoothstep` calls (`smoothstep(24., 15., x)` and `smoothstep(far, far*.72, z)`) and negative-base `pow(..., 2.)` across `clouds`, `cloudmix`, and `star`, verified in headless Chromium SwiftShader (and Firefox/Edge where installed); (4) render the archived `d378b77` page through the same cloud-only (`q.half()`) capture path in `tests/test_starfield_clouds.py` as a reproducible negative control proving directional flow-pulled wisps (higher structure-tensor anisotropy and wider edge-sharpness spread than the cotton baseline); (5) verify depth-qualified occlusion with the actual star+cloud shaders: dense cloud cores (`T < 0.05`) block far stars (`deep == 1`), outer veils (`0.35 <= T <= 0.85`) show far stars through, and near stars (`deep == 0`) pass unattenuated in front of dense cores; (6) segment connected cloud banks (`1 - T > 0.12`, area `>= 400` half-res pixels) on `q.half()` and verify EVERY qualifying bank has brightest-tenth/darkest-tenth `>= 8.0`, light-facing rim brighter than shadow side along `L`, dark dust lanes (`1 - T > 0.35`) in front of lit gas, and both rose emission (`R > B * 1.15`) and blue scattering (`B > R * 1.15`) covering `>= 5%` of lit bank pixels; (7) verify open sky (`T > 0.90`, `>= 50%`) and star peak > cloud peak at `t = 3, 38, 140` AND across 60 frames taken 60 s apart (`t = 0..3540`); (8) benchmark fixed full-resolution 1920 x 1080 (`quality = 1`, asserting `q.hdr.w == 1920 && q.hdr.h == 1080`) with warm-up + `gl.finish()` comparing `d378b77` baseline vs new median frame time (`<= 1.33x`); (9) document old vs new side by side in `docs/design-log.md`, update `design/SPEC.md` "Starfield" without raising `LIMITS`, and run both `design/check_preview.py` and `tests.test_starfield_clouds` in the checkpoint. **Corrected 2026-12-17:** calibrated qualifying bank area threshold in (6) to area >= 2000 half-res pixels (~1.5% of frame, excluding tiny detached wisps and viewport-edge slivers like t=38 y=0..16) while keeping all four criteria including 1 - T > 0.35 dust lanes (>= 20 pixels) mandatory on 100% of qualifying banks.

**Build order:**

1. Change `makeCloudNoise` and `clouds` in `design/screensavers.html`. Done when: the items below hold in the frames.
2. Write the frames again as `design/SPEC.md` "Changing the design" says. Done when: the checker passes and the contract describes the new clouds.

- [x] Shape each bank from a large form, a middle form and fine wisps pulled along a flow in `design/screensavers.html`. Done when: the outline has torn and thin edges beside firm ones, and no round lump is repeated in a frame. Cheaper substitute: more of the same noise.
- [x] Let density grow inward and fade to a veil outward in `design/screensavers.html`. Done when: a bank shows stars through its edge and none through its core. Cheaper substitute: one density.
- [x] Light it as a gas between stars: a bright rim towards the light, dark lanes of dust across it, a deep core, in `design/screensavers.html`. Done when: in each bank the brightest tenth is at least eight times as bright as the darkest, with a lane in front of light. Cheaper substitute: a soft grey shade.
- [x] Colour by what the gas does, rose where it glows and blue where it scatters, in `design/screensavers.html`. Done when: two colours meet inside one bank and no bank is a single tint. Cheaper substitute: a tint for each bank.
- [x] Keep the operator's earlier word in `design/screensavers.html`: "too much and overwhelming". Done when: open sky stays at least half of 60 frames taken a minute apart, and the stars are the brightest thing in each. Cheaper substitute: bigger clouds.
- [x] Keep the page at speed in `design/screensavers.html`. Done when: a 1920 x 1080 frame takes at most a third longer than before on the same card. Cheaper substitute: any cost.
- [x] Compare old and new side by side in `docs/design-log.md`. Done when: both pictures, the numbers and the operator's words stand together. Cheaper substitute: a sentence.
- [x] Commit: `design: star clouds that look like clouds`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with all 20 states (including the new starfield frames), `python3 design/check_preview.py --frames docs/design-log/starfield-old --savers starfield` fails on all 3 archived starfield states, and `python3 -m unittest tests.test_starfield_clouds` passes.

> **Verified:** 2026-12-17 | §12 | 4bcec6bb896ca76e282f528fd3765323560c058e
> **Review:** `docs/reviews/d01-t03-s12.json`

## 13. Real mountains for Aurora

> **Started:** 2026-12-17T03:12Z

The operator on 2026-12-17: "can the mountains be realistic 3D mountains?" They are a traced height field now, smooth as dough. Water, ice and rock give a mountain its form, and this gives them theirs, in the page first.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict standard WebGL 2 / GLSL ES 3.00 shaders (no vendor extensions, no undefined reversed `smoothstep` or negative-base `pow`, signed terrain heights normalized to `[0, 1]` so `RGBA8` fallback works without floating-point colour-buffer extensions) running in current Chromium, Edge, and Firefox and verified automatically via headless Chromium SwiftShader (Edge/Firefox visual look covered by `D01 T04 §5`); no single draw call may stall the GPU (> 50 ms on the slowest test card, hardware timing re-verified in `D01 T02 §9`); concurrent or interrupted reference regeneration (`design/check_preview.py --write --savers aurora`), full disks, and Windows sharing violations preserve archived originals in `docs/design-log/aurora-old/` and previously committed PNGs, exit nonzero on write/flush/sync/replace failures, write atomically with PID-safe orphan cleanup, detect partial sets, and recover cleanly on retry; inputs are deterministic fixed-seed shader/heightfield parameters with zero external input; all 17 non-Aurora reference frames must remain byte-exact.

**Corrected 2026-12-17:** Plan details verified against `design/screensavers.html:605-690` and tightened for all 10 plan-review findings: (1) archive the 3 immutable pre-change Aurora PNGs (`aurora-3`, `aurora-38`, `aurora-140`) from `77f77e1` into `docs/design-log/aurora-old/` before running `python3 design/check_preview.py --write --savers aurora`, and verify byte-exact equality of the archive and all 17 non-Aurora PNGs; (2) verify EVERY old Aurora state (`aurora-3`, `aurora-38`, `aurora-140`) individually fails pixel limits against its replacement, all 6 non-trivial mixed old/new subsets fail, injected save/flush/sync/replace failures exit nonzero while preserving prior PNGs and archive and recover cleanly on retry, and PID-safe orphan cleanup / live-writer preservation works for Aurora filenames; (3) fix undefined GLSL ES 3.00 reversed `smoothstep` calls (`smoothstep(2.6, 1.2, y)`, `smoothstep(13., 7., q)`) and negative-base `pow` (`pow((tn-.22)/.20, 2.)`) in `curtains` so the entire Aurora pipeline is strictly GLSL ES 3.00 compliant while verifying `curtains` output matches `77f77e1` within `1e-4`; (4) generate the base terrain via deterministic D8 hydraulic flow-accumulation + stream-power incision and thermal talus relaxation (settling loose rock to 30-40 degrees) plus steep U-shaped glacier fjord walls, hanging side valleys ending above the waterline (`y > 0.08`), and multi-direction horizon sky-visibility AO, encoding signed heights `y in [-0.30, 2.20]` into normalized `[0, 1]` in `peaks.r` (decoded as `tex.r * 2.50 - 0.30` in `H(p)`) so `RGBA8` fallback works identically without float extensions, uploaded to `peaks` and upsampled/detailed to `2048 x 2048` on the GPU, verifying world-space geometry (`dx = 20/2048`, `dz = 14/2048`) on the final `2048 x 2048` `peaks` texture and testing both float and `RGBA8` fallback + context restoration; (5) render `land` in 16 separate jittered passes with slope/height/wind snow (bare cliffs > 50 deg, snow-filled lee sides and gullies, broken snowline), stratified rock with tilted strata layers, cracks, and wet dark shoreline stone (`p.y < 0.035`), coniferous treeline thinning monotonically with height on lower slopes, ridge self-shadowing + valley sky-AO occlusion, and 3-range aerial perspective (near, middle, far progressively paler and bluer), verifying each shading/shadow/AO/range contribution with controlled comparisons; (6) verify cache lifecycle (`peaks` built once per context, `land` traced 16 passes once per size and not retraced over 100 frames, clean rebuild after `webglcontextlost`/`webglcontextrestored`) and retain 7-slope water reflections, star occlusion behind land, dark blue-green low sky, and wedge-free shoreline; (7) keep `land` dark under the curtains so sky luminance strictly exceeds land luminance in all 3 Aurora reference frames, measure cold-start first-picture, per-draw max, steady-state warm, and resize timings in Chromium SwiftShader (`gl.readPixels` sync) with hardware WebGL vs SwiftShader 1080p/4K acceptance (`<= 50 ms` per draw, `<= 100 ms` first picture, passing unchanged `LIMITS`) owned by `D01 T02 §9`; (8) add `tests/test_aurora_mountains.py`, update `design/SPEC.md` "Aurora" in the same commit without raising `LIMITS`, inspect all 3 changed frames with mandatory one-shot Opus design check, name downstream sections (`D01 T02 §1`, `§9`, `§10`, `§11`, `D01 T01 §11`, `§12`; none stamped), and record old-vs-new side-by-side comparison and numbers in `docs/design-log.md`.

**Build order:**

1. Change `peaks` and `land` in `design/screensavers.html`. Done when: the items below hold in the frames.
2. Write the frames again as `design/SPEC.md` "Changing the design" says. Done when: the checker passes and the contract describes the new land.

- [x] Carve the height field by running water and sliding rock in `design/screensavers.html`. Done when: valleys join downhill into larger ones, ridges are sharp and slopes of loose rock lie at 30 to 40 degrees. Cheaper substitute: one more layer of noise.
- [x] Cut glacier troughs and hanging valleys down to the fjord in `design/screensavers.html`. Done when: the fjord's walls are steep and its side valleys end above the water. Cheaper substitute: a straight shore.
- [x] Lay snow by slope, height and wind in `design/screensavers.html`. Done when: cliffs over 50 degrees are bare, lee sides and gullies are filled, and the edge of the snow is broken. Cheaper substitute: white above a line.
- [x] Show rock as rock, with layers, cracks and wet dark stone at the shore, in `design/screensavers.html`. Done when: an enlarged cliff shows layers that run through it. Cheaper substitute: one dark colour.
- [x] Stand trees on the lower slopes in `design/screensavers.html`. Done when: they thin out with height and give the mountains their true size. Cheaper substitute: none.
- [x] Let ridges throw shadows and hide sky light from deep valleys in `design/screensavers.html`. Done when: a valley is darker than its ridges under an even sky. Cheaper substitute: light by angle only.
- [x] Set near, middle and far ranges apart by air in `design/screensavers.html`. Done when: each farther range is paler and bluer, and at least three can be told apart. Cheaper substitute: one range.
- [x] Keep the land dark under the curtains in `design/screensavers.html`. Done when: the sky stays the brightest half of each frame and the first picture still comes within 100 ms. Cheaper substitute: a lit postcard.
- [x] Compare old and new side by side in `docs/design-log.md`. Done when: both pictures and the numbers stand together. Cheaper substitute: a sentence.
- [x] Commit: `design: real mountains`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with the new aurora frames, and fails against the old ones.

> **Verified:** 2026-12-17 | §13 | 36175045f7a5466977285503eb1bb20ed045688b
> **Review:** `docs/reviews/d01-t03-s13.json`

## 14. More kinds of life in Drift

> **Started:** 2026-12-17T04:25Z

The operator on 2026-12-17: "Drift needs more variety". There are two bodies now, one of them in two sizes.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict standard WebGL 2 / GLSL ES 3.00 shaders (no vendor extensions, no undefined reversed `smoothstep` or negative-base `pow` across all Drift shaders including `fish`, `manta`, `turtle`, `jellyfish`, `water`, `shafts`, `snow`) running in current Chromium, Edge, and Firefox and verified automatically via headless Chromium SwiftShader and Playwright Firefox (Edge covered by `D01 T04 §5`); reference regeneration (`design/check_preview.py --write --savers drift`) uses transactional set publication with cross-process locking, persisted backups, and rollback on failure; archived originals in `docs/design-log/drift-old/` and all non-Drift reference frames remain byte-exact; inputs are deterministic fixed-seed parameters with zero external input; adding states to `STATES` keeps `tests/test_starfield_clouds.py`, `tests/test_aurora_mountains.py`, and `tests/test_check_frames.py` passing.

**Corrected 2026-12-17:** Plan details verified against `design/screensavers.html:430-603`, `design/check_preview.py:33-38`, and `design/SPEC.md:74-90`: (1) archive the 3 immutable pre-change Drift PNGs (`drift-3`, `drift-38`, `drift-140`) from `35e2f17` into `docs/design-log/drift-old/` before regenerating; (2) replace the 3 hardcoded fish draw rows with a unified data-driven `KINDS` table where every kind (3 schooling kinds: `yellowline`, slim silver `sardine`, deep flat `bannerfish`; 3 hunters: `jack`, long `barracuda`, heavy `tuna`; 3 slow swimmers: rowing `turtle`, pulsing `jellyfish`, existing `manta`) is one row, and all 6 bony-fish kinds share one parametric `makeFish(kind)` mesh builder + one `fish` shader (a new fish kind is a new row and zero new shaders); (3) fix undefined GLSL ES 3.00 reversed `smoothstep` and negative-base `pow` calls across Drift's shaders; (4) vary per-instance length (`>= 15%` spread), body depth, colour tint, and scars within each kind so no two individuals in a frame are equal; (5) drive visible company by deterministic minute-based `chooseCompany(t)` so 3 to 5 kinds appear over any 2-minute window and no single frame holds all 9 kinds, while keeping `yellowline` (0.80 m at 18/-9.4/-25 and 10.8/-9.6/-13.2) and `jack` (1.55 m at 11/-10.9/-10.5) at their approved `design/SPEC.md` sizes and distances; (6) add `drift-210` and `drift-280` (or exact timestamps needed) to `STATES` in `design/check_preview.py` so every kind is present in at least one reference state, and update historical frame-count checks in `tests/test_starfield_clouds.py`, `tests/test_aurora_mountains.py`, and `tests/test_check_frames.py` to stay compatible with expanded `STATES`; (7) render a species reference sheet (`docs/design-log/drift-species-sheet.png`) showing every kind from the side, from the front, and as a plain shadow at 30 px+, verify silhouette distinguishability across schooling kinds and hunters, verify turtle front-limb rowing and jellyfish rising at pulse, run mandatory one-shot Opus visual design check, update `design/SPEC.md` "Drift" table and `docs/design-log.md` without raising `LIMITS` (hardware WebGL vs SwiftShader re-measurement owned by `D01 T02 §14`), and add `tests/test_drift_life.py`.

**Build order:**

1. Change `makeFish` and `fish` in `design/screensavers.html`. Done when: each kind is there.
2. Write the frames again as `design/SPEC.md` "Changing the design" says. Done when: the checker passes and the table in the contract lists every kind.

- [x] Give body, fins, colours and way of swimming of a kind as one row of a table in `design/screensavers.html`. Done when: a new kind is a new row and no new shader. Cheaper substitute: a shader for each.
- [x] Add three schooling kinds that differ in form: a slim silver one, a deep flat one and the yellow-lined one of today. Done when: their outlines can be told apart as plain shadows at 30 pixels. Cheaper substitute: three colours of one body.
- [x] Add two hunters, a long barracuda and a heavy tuna, beside the jacks of today. Done when: each is told apart as a plain shadow. Cheaper substitute: larger copies.
- [x] Add slow ones: a turtle, and two or three jellyfish that pulse. Done when: a turtle rows with its front limbs and a jellyfish rises at its pulse. Cheaper substitute: drifting pictures.
- [x] Vary size, depth of body, colour and scars within a kind in `design/screensavers.html`. Done when: no two of a kind in a frame are equal, and lengths spread by 15 percent. Cheaper substitute: one size.
- [x] Choose the company by the minute in `design/screensavers.html`. Done when: three to five kinds are in view over any two minutes, and no frame holds all of them. Cheaper substitute: everything at once.
- [x] Add states to `STATES` in `design/check_preview.py` until every kind is in one. Done when: a test names each kind and the state that holds it. Cheaper substitute: three states.
- [x] Keep the sizes and distances of the schools in `design/SPEC.md` "Drift". Done when: the kinds of today are unchanged: "The size of the fish is not the problem". Cheaper substitute: larger fish.
- [x] Compare old and new side by side in `docs/design-log.md`. Done when: a sheet shows every kind from the side, from the front and as a shadow. Cheaper substitute: a sentence.
- [x] Commit: `design: more kinds of life`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with the new drift frames, and fails against the old ones.

> **Verified:** 2026-12-17 | §14 | 22ca9cbc6ef1d0d343d2e8e0938b993d63f93ad9
> **Review:** `docs/reviews/d01-t03-s14.json`

## 15. Schools that behave like real schools

The operator on 2026-12-17: "the schools need to behave like real schools of fish". Real schools change between a few known states, and can be measured. So is this one.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** no system call and no floating point; seeds are any bytes; a run lasts ten hours; the number of fish and the size of the sea are fixed at the start; steps come late and in bursts.

**Build order:**

1. Write `engine/school_states.c`. Done when: each state arises and passes.
2. Measure it in `tests/engine_tests.c`. Done when: every number is in its range.

- [ ] Let a school be loose when it feeds, aligned when it travels and turning in a ring when it rests, in `engine/school_states.c`. Done when: each state arises from the same rules by a change of mood and lasts 20 to 120 seconds. Cheaper substitute: three recorded paths.
- [ ] Measure the order of a school in `tests/engine_tests.c`. Done when: the mean of all headings is over 0.85 when it travels, under 0.4 when it feeds, and a ring turns one way. Cheaper substitute: a look.
- [ ] Keep real distances in `engine/school.c`. Done when: the nearest neighbour is at 0.5 to 1.5 body lengths, nearer under threat, with none straight behind another for long. Cheaper substitute: an even grid.
- [ ] Let the form of the school follow what it does in `engine/school_states.c`. Done when: it is longer than wide when it travels, a ball under threat, flat under the surface, and its edge is never a smooth egg. Cheaper substitute: an egg.
- [ ] Let fish answer late and unequally in `engine/school.c`. Done when: answers are spread over 60 to 250 ms, no step holds more than a quarter of a school's turns, and the turn reaches farther neighbours later. Cheaper substitute: all at once.
- [ ] Split round a hunter like a fountain and join behind it in `engine/school_states.c`. Done when: the hunter swims through water and the school is one again within 15 seconds in 100 seeds. Cheaper substitute: a hole.
- [ ] Give each kind its own numbers in `engine/kinds.c`. Done when: slim fish are fast, dense and nervous, deep ones slow and loose, hunters few and apart, the turtle alone. Cheaper substitute: one kind of school.
- [ ] Let kinds share the sea in `engine/school_states.c`. Done when: schools of two kinds pass and do not mix, and each keeps its own depth. Cheaper substitute: one school of all.
- [ ] Record ten minutes as a film in `tools/film_school.py`. Done when: the film and its numbers are named in `docs/design-log.md`. Cheaper substitute: a still picture.
- [ ] Commit: `engine: schools behave like schools`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

## 16. A slow glide through the fjord

Mountains are seen to be solid when the eye moves. Today the viewer stands still, and the land is a picture behind the water.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Draw the land as a surface in `src/gpu/fjord_surface.c`. Done when: it equals the traced land from the design's place.
2. Move the viewer. Done when: near slopes pass before far ones.

- [ ] Make the land a mesh that is finer near the viewer in `src/gpu/fjord_surface.c`. Done when: no edge is off by over a pixel and none pops while moving. Cheaper substitute: one mesh.
- [ ] Keep its shade and sky light in a map made once in `src/gpu/fjord_surface.c`. Done when: from the design's place the frame passes the aurora limits. Cheaper substitute: the plain surface.
- [ ] Glide along the fjord at walking pace in `engine/glide.c`. Done when: near and far ridges move against each other and the way does not repeat within an hour. Cheaper substitute: a zoom.
- [ ] Never come too near to land in `engine/glide.c`. Done when: the viewer is at least 300 metres from every shore for ten hours and 100 seeds. Cheaper substitute: a fixed track.
- [ ] Glide in the CPU painter by tracing a strip a frame in `engine/fjord.c`. Done when: no strip is older than two seconds and no seam shows. Cheaper substitute: a still land.
- [ ] Keep the design's place as a fixture in `tools/check_frames.py`. Done when: the three aurora states pass with the glide off. Cheaper substitute: new frames.
- [ ] Commit: `aurora: a glide through the fjord`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 17. Living Silk proved in the design page
> **Started:** 2026-12-21T19:34Z

**Corrected 2026-12-21:** The original checkpoint allowed a documented mockup mismatch and omitted failure cases. Apply Pixel acceptance to both browsers and verify publication and activation below.

The living Silk is in `design/screensavers.html` since 2026-12-20, behind `silkLive` (0 in the page, 1 with `#living` or the L key), and `design/SPEC.md` "The living Silk" is its contract. It was drawn and measured with the page's shader source on Mesa llvmpipe, never in a browser, and its pictures in `docs/design-log/silk-living/` are mockups, not reference frames. This section draws the page in Chromium, proves what the design log claims and writes the reference frames the painters are held to. It changes no look: a difference from the mockups is a finding, not a new design.

When Silk's painters first match this section's pictures, Silk goes through the detail and movement passes of §32 (`design/SPEC.md` "Enhancement passes"): at least three, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Silk", "The living Silk" and "Pixel acceptance", `design/frames/`, `docs/design-log/silk-living/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox, checked through headless Chromium's software renderer on Linux, WSL and Windows; concurrent or interrupted writes of reference frames; a page whose script fails must fail the check, never draw the approved picture in silence; `STATES` and its 22 frames are read by `tools/check_frames.py` and `tests/test_check_frames.py` and must not change here.

**Build order:**

1. Draw the page at both strengths in `design/check_preview.py`. Done when: strength 0 passes the approved frames and strength 1 draws without a WebGL error.
2. Write the living frames and their tests. Done when: `tests/test_silk_living.py` fails with the living code switched off.

- [x] Draw the approved states with the page as it is in `design/check_preview.py`. Done when: `python3 design/check_preview.py --savers silk` exits 0 with `LIMITS` unchanged and `gl.getError()` is 0. Compare strength zero with the shader at e644702 at 3, 38, 61.7 and 140 seconds at 960 x 540, Full HD and 4K under the Silk limits of Pixel acceptance. Cheaper substitute: the Mesa numbers of `docs/design-log.md`.
- [x] Add `LIVING`, a mapping apart from `STATES`, to `design/check_preview.py`: `silk-living-12`, `silk-living-38`, `silk-living-70` and `silk-living-140`, each `("silk", t, "silkLive=1")`, kept in `design/frames/living/` and chosen by `--living`. Done when: `STATES` still has 22 entries and `--living` reads and writes only the living set. Check every approved tuple and PNG against aff0fa4 and run tests.test_check_frames. Reject unsupported and mixed selections before drawing or writing. Cheaper substitute: four more entries in `STATES`.
- [x] Write the living frames with `python3 design/check_preview.py --living --write --savers silk`. Done when: four 960 x 540 PNGs are in `design/frames/living/`, written whole or not at all, and `python3 design/check_preview.py --living` passes with every planted difference caught. Reject --out to either reference directory including equivalent paths. Inject a page exception in comparison and write modes and verify unchanged files. Exercise transaction rollback, interruption recovery and concurrent reader locking with complete old or new sets only. Cheaper substitute: copying the mockups.
- [x] Compare each living frame with its mockup in `tests/test_silk_living.py`, using `compare("silk", ...)`. Done when: `silk-living-12`, `-38`, `-70` and `-140` are inside `LIMITS["silk"]` of `docs/design-log/silk-living/`. Record both pictures on failure in `docs/design-log.md` and refuse acceptance until corrected or a design change is approved. Cheaper substitute: a raised limit.
- [x] Compare the other screens with their mockups in `tests/test_silk_living.py`. Done when: the page at strength 1 and 38 seconds, drawn at 540 x 960, 720 x 720 and 1720 x 720, is inside `LIMITS["silk"]` of `silk-living-38-tall.png`, `-square.png` and `-wide.png`. Cheaper substitute: 16:9 alone.
- [x] Prove in `tests/test_silk_living.py` that strength 1 is not the approved picture. Done when: at 12, 38 and 70 seconds the worst-channel difference from strength 0 has a mean over 4 steps (Mesa measured 10.2, 8.1 and 8.0), and the test fails when `live` is forced to 0. Cheaper substitute: a test that cannot fail.
- [x] Prove the gusts' times in `tests/test_silk_living.py`. Done when: the half of the picture a gust is in differs more from strength 0 than the other half at 12 seconds (right, Mesa 13.2 against 7.2) and no slot before 0 is read at 0 seconds. Probe the gust alone for onset, expiry, both directions, carryover and empty slot 14 at 406 to 435 seconds. Cheaper substitute: one moment.
- [x] Prove the bounds in `tests/test_silk_living.py` over ten minutes of frames two seconds apart. Done when: the ten-minute mean of each of 16 x 9 tiles is within 12 steps of strength 0 (Mesa 5.05) and the blue channel is at 255 in under 1 percent of pixels on average (Mesa 0.45). Cheaper substitute: one frame.
- [x] Prove the flash rule in `tests/test_silk_living.py` over 40 seconds at 60 frames a second from 5 seconds. Done when: no quarter of the screen changes its mean by more than 1 step between two frames (Mesa 0.113). Cheaper substitute: the whole-frame mean.
- [x] Prove the L key and `#living` in `tests/test_silk_living.py`. Done when: each sets `silkLive` to 1, L pressed again sets it to 0, and the page then equals the approved frame again. Compare actual page repaints for both activation routes and reversal at 38 seconds. Cheaper substitute: reading the script.
- [x] Draw the living Silk in Firefox in `tests/test_silk_living.py`. Done when: all four states draw with zero WebGL errors. Compare every capture to the living references under unchanged Silk limits and reject the disabled effect. Cheaper substitute: Chromium alone.
- [x] Put the browser's numbers beside the Mesa ones in `docs/design-log.md`. Done when: the entry of 2026-12-20 names the browser, its renderer and each number above. Cheaper substitute: a sentence.
- [x] Commit: `design: living Silk proved in the page`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 design/check_preview.py --living` exits 0 with 4, and `python3 -m unittest tests.test_silk_living` passes and fails when `live` is forced to 0 in `design/screensavers.html`.

> **Verified:** 2026-12-23 | §17 | 02a519952a649c140e1c25898a26705e650ff262
> **Review:** `docs/reviews/d01-t03-s17.json`

## 18. Silk in its true shape on every screen

The page before 2026-12-20 laid Silk out in fractions of the screen, so a tall screen squeezed the folds and an ultrawide one stretched them flat (`docs/design-log/silk-living/silk-38-tall-before.png`, `silk-38-wide-before.png`). The contract now lays the cloth out in a 16:9 box (`design/SPEC.md` "The living Silk", "The box"), at every strength, and `engine/silk.c` still uses screen fractions. A 16:9 screen is unchanged, so the three approved frames and D01 T01 §2 hold.

The detail and movement passes of §32 on Silk belong to the last section that changes each painter's picture: §43 for the CPU painter and §44 for the GPU painter. This section is done when its own picture matches.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The living Silk" ("The box") and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape, where `K` runs from 1/8640 to 4320 and `bx` to 2160 box widths either way; seeds and settings are any bytes; one thread per saver.

**Build order:**

1. Work out the box in `geometry` of `engine/silk.c`. Done when: a 16:9 size gives the bytes it gave before.
2. Prove the other shapes against the page. Done when: `tools/check_silk.py` passes them.

- [ ] Compute `U`, `K`, `bx` and `by` in whole numbers in `engine/silk.c`, as `design/SPEC.md` "The box" gives them. Done when: 960 x 540, 1920 x 1080, 3840 x 2160 and 7680 x 4320 give `K` exactly 1 and the same bytes as before the change. Cheaper substitute: a floating-point ratio.
- [ ] Read `bx` for the column and `U` for the height in `geometry` of `engine/silk.c`. Done when: centre, width, curl and shine are those of the box at 540 x 960 and 1720 x 720. Cheaper substitute: scaling the finished picture.
- [ ] Read `by` for the row in `render` of `engine/silk.c`. Done when: the ribbons sit in the middle band of a tall screen with field above and below. Cheaper substitute: stretching the rows.
- [ ] Keep the field's gradient and glow in screen fractions in `gradient` and `render` of `engine/silk.c`. Done when: the top and bottom rows of a 540 x 960 frame have the colours of the same rows of the page. Cheaper substitute: the box's fractions.
- [ ] Give the probe the box in `shader` of `tools/check_silk.py` (`x` is `bx`, `H` is `U`, `y` is `by`). Done when: `columns` passes at 540 x 960, 720 x 720, 1720 x 720, 2560 x 1080 and 5120 x 1440 beside the sizes it has, with every error under 1/4096. Cheaper substitute: 16:9 sizes only.
- [ ] Compare frames at the new shapes in `frames` of `tools/check_silk.py`, the page drawn with `silkLive=0`. Done when: 540 x 960, 720 x 720 and 1720 x 720 at 3, 38 and 140 seconds are inside `LIMITS["silk"]`, and a frame from the code before the change fails. Cheaper substitute: a look.
- [ ] Draw the extreme shapes in `tests/silk_tests.c`. Done when: 1 x 1, 7 x 3, 1 x 4320 and 7680 x 1 paint whole frames with no overflow under the build's sanitizer and the guard bytes intact. Cheaper substitute: common sizes.
- [ ] Commit: `silk: its true shape on every screen`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0, `python3 tools/check_silk.py "$scratch/probe.so"` passes with the new shapes, and its 540 x 960 case fails when `geometry` reads screen fractions again.

## 19. Gusts of air through Silk on the CPU

The gusts of `design/SPEC.md` "The living Silk" ("Gusts", "The front", "What a gust does", "The field") in the CPU painter. As D01 T03 §11 did for Clock, the seekable picture stays the approved one: `im_engine_render`, `silk_render` and `silk_ops` draw strength 0, and a new `silk_live_ops` draws strength 1 with the same painter, chosen by the player. A gust is a formula of the saver's time, never a stepped state, so `step` stays idle. The shade and the light on the slopes are §20; until then the living painter is proved through the probe, column by column.

Assets, checked 2026-12-21: the living Silk needs none. It uses no picture, no texture and no new table; `engine/silk_tables.h` holds the approved profiles alone and `python3 tools/silk_tables.py` makes it again byte for byte.

The gusts of the design's seed, for the tests (from `h1(k, j)`, `j` 0 to 4 and 6 to 9):

| Slot | Gust | Strength | Delay, s | Dir | Speed | Shares of ribbons 0 to 3 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | yes | 0.7523 | 6.6534 | -1 | 0.1292 | 0.8904, 0.7054, 0.8374, 0.8882 |
| 1 | yes | 0.6371 | 3.9098 | -1 | 0.1682 | 0.7319, 0.7233, 0.5643, 0.9981 |
| 2 | yes | 0.7199 | 3.8397 | +1 | 0.1135 | 0.8993, 0.8906, 0.9460, 0.5898 |
| 3 | yes | 0.7129 | 1.9405 | -1 | 0.1398 | 0.6752, 0.6260, 0.7247, 0.7733 |
| 4 | yes | 0.6616 | 2.0860 | -1 | 0.1123 | 0.8143, 0.6676, 0.7907, 0.6026 |
| 5 | yes | 0.7851 | 5.3295 | -1 | 0.1530 | 0.7656, 0.7949, 0.7595, 0.5927 |
| 6 | yes | 0.5939 | 6.6963 | +1 | 0.1182 | 0.6000, 0.8431, 0.7829, 0.7689 |
| 13 | yes | 0.9177 | 4.0884 | +1 | 0.1294 | 0.5776, 0.5688, 0.9752, 0.6560 |
| 14 | no | (0.9394) | (5.0484) | (-1) | (0.1439) | none: `h1(14,0)` is 0.866991 |

The detail and movement passes of §32 on Silk belong to the last section that changes each painter's picture: §43 for the CPU painter and §44 for the GPU painter. This section is done when its own picture matches.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The living Silk" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape; seeds and settings are any bytes; saver time up to ten hours and more without overflow in the slot or the age; one thread per saver.

**Build order:**

1. Add `silk_live_ops` to `engine/silk.c` and choose it in `src/saver.c`. Done when: the player draws strength 1 and `im_engine_render` strength 0.
2. Work the gust out per column in `engine/silk.c`. Done when: the probe agrees with the page's `gust` and `ribbon`.

- [ ] Declare `silk_live_ops` in `engine/silk.h` and define it in `engine/silk.c`, sharing `init`, `idle` and the painter with `silk_ops`. Done when: `silk_ops` and `silk_render` give the bytes they gave before. Cheaper substitute: a flag in `im_saver_config`.
- [ ] Choose `&silk_live_ops` for Silk in `painters` of `src/saver.c`. Done when: `tests/host_tests.c` shows the player's Silk differing from `im_engine_render` at 12 seconds and equal to nothing stale after a resize. Cheaper substitute: the test painter alone.
- [ ] Find the slot and its gust in `engine/silk.c` with `h1` of `engine/random.h`, reading slots `k` and `k - 1` and none below 0, with `k + seed - IM_SAVER_DEFAULT_SEED` in place of `k` in the hash. Done when: `tests/silk_tests.c` gets the nine rows of the table above to four places for the design's seed, and other gusts for seed 1. Cheaper substitute: a table of the first slots.
- [ ] Work out `d`, `en`, the ripple and the sag for a column and a ribbon in `engine/silk.c`, with `shader_sin` and a whole-number `smoothstep`. Done when: the probe's values agree with the page's `gust` within 1/4096 at 200 columns, 3 sizes, 4 ribbons and 12, 17, 38, 50, 70 and 140 seconds. Cheaper substitute: a lookup by pixel.
- [ ] Hold the sum of `en` to 1 and read `min(hw, 1.5)` for the front's start in `engine/silk.c`. Done when: 5120 x 1440 and 7680 x 1 agree with the page as the item above does. Cheaper substitute: 16:9 alone.
- [ ] Lift and widen the ribbon by asking the approved equations about the row `y = ce + (by - ce + lift) / widening` in `engine/silk.c`. Done when: the probe's living upper edge and width agree with the page's `top` and `wide` within 1/4096, and strength 0 is untouched. Cheaper substitute: moving the finished rows.
- [ ] Multiply the ribbon's light by `1 + 0.10 * en + 0.20 * ripple` in `engine/silk.c`. Done when: the probe's light factor agrees with the page's within 1/1024. Cheaper substitute: a fixed gain.
- [ ] Move the glow's centre by `(0.05 * sin(0.021 * t), 0.03 * sin(0.017 * t + 1.3))` in `engine/silk.c` at strength 1. Done when: the field of a living frame at 140 seconds is inside `LIMITS["silk"]` of the page's above the ribbons. Cheaper substitute: the fixed centre.
- [ ] Expose the living values in `tests/silk_probe.c` (`gust_sample` for `en`, ripple and sag; `living_sample` for upper edge, width and light) and read the page's through a second probe in `tools/check_silk.py` built from the page's `gust`, `ribbon`, `wide` and `top`. Done when: `python3 tools/check_silk.py "$scratch/probe.so"` prints the largest errors and passes. Cheaper substitute: comparing pictures only.
- [ ] Prove in `tests/silk_tests.c` that time alone decides. Done when: a player taken to 70 seconds in one frame and one taken there in 4,200 frames paint the same bytes, and ten hours of saver time overflow nothing. Cheaper substitute: a stepped gust.
- [ ] Measure the cost with `tools/measure_silk.c`. Done when: a living 1920 x 1080 frame costs at most one and a half times an approved one on the same machine, both numbers recorded in the section. Cheaper substitute: any cost.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `silk: gusts of air on the CPU`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0, `python3 tools/check_silk.py "$scratch/probe.so"` passes its gust and living-edge comparisons, and both fail when the lift is set to zero in `engine/silk.c`.

## 20. Shade and slope light on the living Silk

The last of the living Silk on the CPU: `design/SPEC.md` "The living Silk" ("Shade", "Light on the slopes"). With it the CPU painter draws the whole living picture, so this section also holds it to the living reference frames of §17, makes the living Silk what the page shows, and keeps every check of the approved picture alive by setting strength 0 where it draws one.

The detail and movement passes of §32 on Silk belong to the last section that changes each painter's picture: §43 for the CPU painter and §44 for the GPU painter. This section is done when its own picture matches.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The living Silk" and "Pixel acceptance", `design/frames/` and `design/frames/living/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape; seeds and settings are any bytes; one thread per saver; `saver-frames` is run by hand and by scripts with any arguments; a check of the approved picture must not start drawing the living one unnoticed.

**Build order:**

1. Add the shade and the light on the slopes in `engine/silk.c`. Done when: the probe agrees with the page.
2. Hold the living painter to the living frames, then make the page show it. Done when: every check passes with `silkLive` 1 in the page.

- [ ] Darken ribbon `m` under each nearer ribbon `n` in `engine/silk.c` by `1 - 0.17 * smoothstep(0, 0.10, vs) * (1 - smoothstep(1.7, 2.3, vs))`, `vs = (by - 0.014 - top_n) / width_n`. Done when: the probe's shade agrees with the page's within 1/1024 at 100 rows of 200 columns. Cheaper substitute: one darkening for the whole ribbon.
- [ ] Work out the slope of the living upper edge between `bx + 0.004` and `bx - 0.004` in `engine/silk.c`. Done when: the probe's slope agrees with the page's within 1/1024, at 960 x 540 and at 3840 x 2160. Cheaper substitute: the neighbouring pixels, which change with the size.
- [ ] Multiply the ribbon's light by `1 - 0.22 * clamp(1.6 * slope, -1, 1)` in `engine/silk.c`. Done when: a column where the edge climbs to the right is lighter than the same column at strength 0. Cheaper substitute: a sine of the column.
- [ ] Draw living states with `saver-frames` through a `--living` option in `tools/saver_frames.c`, which paints with `silk_live_ops` at the given time. Done when: `saver-frames --saver silk --living --time 12` writes the living picture and refuses `--living` for a saver that has none. Cheaper substitute: a new field in `im_saver_config`.
- [ ] Hold the living CPU painter to `design/frames/living/` in `tools/check_frames.py` with `--living`. Done when: `python3 tools/check_frames.py --living silk` passes the four living states at 960 x 540 inside `LIMITS["silk"]`, and fails on the approved painter. Cheaper substitute: the tile measure.
- [ ] Hold it at 1920 x 1080, 3840 x 2160, 540 x 960 and 1720 x 720 in `tools/check_silk.py`, the page drawn with `silkLive=1`. Done when: each is inside `LIMITS["silk"]` at 12, 38, 70 and 140 seconds. Cheaper substitute: one size.
- [ ] Make `silkLive` 1 in `design/screensavers.html` unless the page is opened with `#approved`. Done when: the page shows the living Silk when opened and L still changes it. Cheaper substitute: leaving it at 0.
- [ ] Set `silkLive=0` for the three approved Silk states in `STATES` of `design/check_preview.py`, in `motion` of `tools/check_silk.py`, and wherever `tools/check_frames.py` and `tests/` draw the page's Silk. Done when: `python3 design/check_preview.py` and `python3 -m unittest discover tests` pass with the living page, and `state_to_native_args` gives the approved painter for those states. Cheaper substitute: new approved frames.
- [ ] Prove the flash rule on the living painter in `tests/silk_tests.c` with its `strobes` check over ten minutes of saver time. Done when: it finds none, and finds a planted one. Cheaper substitute: a minute.
- [ ] Prove the bounds in `tools/check_silk.py`. Done when: over ten minutes the mean of each of 16 x 9 tiles of the living painter is within 12 steps of the approved painter's. Cheaper substitute: one frame.
- [ ] Correct `design/SPEC.md` "The living Silk" and `README.md` to say the painters draw it. Done when: neither says the page's strength is 0 or that the living Silk is still to be built on the CPU. Cheaper substitute: leaving the note.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `silk: shade and light on the folds`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0, `python3 tools/check_frames.py silk` and `python3 tools/check_frames.py --living silk` pass, and the living check fails when the shade is set to zero in `engine/silk.c`.

## 21. Winter mountains proved in the design page

> **Started:** 2026-12-23T15:45Z

The operator said of Aurora on 2026-12-20: "the mountains are pixelated and look unrealistic". The winter land is in `design/screensavers.html` since then, behind `auroraLive` (0 in the page, 1 with `#living` or the L key), and `design/SPEC.md` "The winter land" is its contract. It was drawn and measured from the page's own script and shaders on Mesa llvmpipe, never in a browser, and its pictures in `docs/design-log/aurora-winter/` are mockups, not reference frames. This section draws the page in Chromium, proves what the design log claims and writes the reference frames the painters are held to. It changes no look: a difference from the mockups is a finding, not a new design. Known limits the operator was told before he said "Yes, bring it in": up close the snow's edge is still blotchy (§24), the near snow is a little soft at 3840 x 2160 (§24), and a tall screen shows the left mountain alone, as the approved picture does.

The detail and movement passes of §32 on Aurora belong to the last section that changes each painter's picture: §45 for the CPU painter and §46 for the GPU painter. This section is done when its own picture matches.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora", "The winter land" and "Pixel acceptance", `design/frames/`, `docs/design-log/aurora-winter/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox, checked through headless Chromium's software renderer on Linux, WSL and Windows; a browser without float render targets, where the maps are `RGBA8`; a lost and restored context; concurrent or interrupted writes of reference frames; a page whose script fails must fail the check, never draw the approved picture in silence; `STATES` and its 22 frames are read by `tools/check_frames.py` and `tests/test_check_frames.py` and must not change here; `tests/test_aurora_mountains.py` holds the approved land and must pass untouched.

**Corrected 2026-12-23:** The mockups were drawn on Mesa, and `D01 T05 §1` found that Chromium's software renderer and Mesa can give different pictures of one page. So all three states are measured in Chromium and in Firefox against their mockups before a frame is written, and the references are drawn in the browser that comes closest, named in `design/check_preview.py` as the dive's is. Only what the page itself causes is changed in the page. The other living states must not change. The plan review found ten gaps, and each is answered in the item it belongs to.

**Build order:**

1. Draw the page at both strengths in `design/check_preview.py`. Done when: strength 0 passes the approved frames and strength 1 draws without a WebGL error.
2. Write the winter frames and their tests. Done when: `tests/test_aurora_winter.py` fails with the winter code switched off.

- [x] Draw the approved states with the page as it is in `design/check_preview.py`. Done when: `python3 design/check_preview.py --savers aurora` exits 0 with `LIMITS` unchanged, `gl.getError()` is 0 and `python3 -m unittest tests.test_aurora_mountains` passes. Cheaper substitute: the Mesa numbers of `docs/design-log.md`.
- [x] Add `aurora-living-3`, `aurora-living-38` and `aurora-living-140` to `LIVING` in `design/check_preview.py`, each `("aurora", t, "auroraLive=1")`, kept in `design/frames/living/`. Done when: `STATES` still has 22 entries, `--living --savers aurora` reads and writes only these three, and `tests/test_silk_living.py` still sees Silk's four alone. Cheaper substitute: three more entries in `STATES`.
- [x] Refuse a winter land that did not run in `draw` of `design/check_preview.py`, through `RAN`. Done when: with `fine` not bound, or the strength ignored, `--living --write --savers aurora` exits with the state's name and every reference is byte for byte as before. Cheaper substitute: a look at the pictures.
- [x] Hold what `--write` has drawn to the approved picture before a file is staged, in `design/check_preview.py`. Done when: each living state with an approved picture in `docs/design-log/` is compared with it, a state outside `LIMITS` exits with its name and its numbers and leaves every reference as it was, and the only way past it is an entry in a table of held states that names what was measured and the entry of `docs/design-log.md` that judged it by the rule of `design/SPEC.md` "Pixel acceptance". Cheaper substitute: a comparison after the write.
- [x] Choose the browser by measurement in `design/check_preview.py`. Done when: all three states are drawn in Chromium and in Firefox at strength 1, the browser with the smaller worst mean against the mockups draws all three, the choice is one entry beside the dive's, both sets of numbers are in `docs/design-log.md`, and a test proves that a saver's states open the browser the table names. Cheaper substitute: the browser that is already there.
- [x] Write the winter frames with `python3 design/check_preview.py --living --write --savers aurora`. Done when: three 960 x 540 PNGs are in `design/frames/living/`, written whole or not at all, and `python3 design/check_preview.py --living --savers aurora` passes with every planted difference caught. Cheaper substitute: copying the mockups.
- [x] Compare each winter frame with its mockup in `tests/test_aurora_winter.py`, using `compare("aurora", ...)`. Done when: `aurora-living-3`, `-38` and `-140` are inside `LIMITS["aurora"]` of `docs/design-log/aurora-winter/aurora-winter-3.png`, `-38.png` and `-140.png`, or held by the table above with both pictures in `docs/design-log.md`. Cheaper substitute: a raised limit.
- [x] Prove in `tests/test_aurora_winter.py` that strength 1 is not the approved land. Done when: at 38 seconds the worst-channel difference from strength 0 over the land's pixels (alpha of `q.land_` over 0.5) has a mean over 4 steps (Mesa measured 15.2 at 960 x 540 over the pixels that differ above the waterline, 30 percent of them), and the test fails when `fine` is forced to 0 in all three programs. Cheaper substitute: a test that cannot fail.
- [x] Prove the near shore in `tests/test_aurora_winter.py`. Done when: read back at strength 1, no height of the first row of `peaks` (z = 1.4), decoded as `r * 2.50 - .30`, is above 0.03 (Mesa measured 0.014 at most, and 0.83 in the approved map, the wall the taper removes), and at strength 0 the approved map is unchanged. Cheaper substitute: looking at a picture.
- [x] Prove the water's thirteen slopes in `tests/test_aurora_winter.py`. Done when: at 1920 x 1080 and 38 seconds, in the reflection box of columns 950 to 1377 and rows 850 to 969, the mean step of the green channel between neighbours in a row is under 0.6 times the approved water's (Mesa measured 2.85 against 5.82), and the test fails with seven slopes. Cheaper substitute: looking at a picture.
- [x] Prove the cache at strength 1 in `tests/test_aurora_winter.py`. Done when: `peaks` builds once, `land` traces 16 `gl.drawArrays` passes once per size and 0 across the next 100 frames, the page opened with `#living` starts at strength 1, L gives the approved frame inside `LIMITS["aurora"]`, L again the winter frame, and each press builds and traces once. Cheaper substitute: reading the script.
- [x] Prove the cost at strength 1 in `tests/test_aurora_winter.py`, with `gl.readPixels` as the clock. Done when: the first picture at 960 x 540 takes at most 1.5 times the approved land's in the same session and a later frame at most 1.1 times (Mesa llvmpipe measured 21.4 s against 17.0 s at 3840 x 2160 and 0.95 s against 0.91 s for a later frame at 1920 x 1080), the same pairs at 1920 x 1080 and 3840 x 2160, with the height map already built for both strengths, are recorded beside Mesa's. Cheaper substitute: one size without the approved land beside it.
- [x] Draw strength 1 without float render targets in `tests/test_aurora_winter.py`. Done when: `HDR` is true on the first page and false on the second, whose targets are `RGBA8`, the three states draw there with zero WebGL errors, and over the land (alpha over 0.5, at least a tenth of the picture) the mean of the worst channel differs by under 9 steps and by less than the approved land's does. (Corrected 2026-12-23: 2 was never measured. Maps of 8 bits change the approved land by 8.5 to 8.9 steps in Firefox and the winter land by 7.4 to 7.7.) Cheaper substitute: the float path alone.
- [x] Lose and restore the context at strength 1 in `tests/test_aurora_winter.py`. Done when: after `WEBGL_lose_context` and its restore the 38 second state equals the one before inside `LIMITS["aurora"]`. Cheaper substitute: a reload.
- [x] Draw the winter land in Firefox in `tests/test_aurora_winter.py`. Done when: all three states draw in both browsers with zero WebGL errors, and each differs from strength 0 in the same browser as the item above asks. Cheaper substitute: Chromium alone.
- [x] Put the browser's numbers beside the Mesa ones in `docs/design-log.md`. Done when: the entry "Winter mountains for Aurora" names the browser, its renderer and each number above. Cheaper substitute: a sentence.
- [x] Say in `design/SPEC.md` "The winter land" and "Pixel acceptance" what the browsers measured, the three states, their browser and `--savers aurora`. Done when: neither passage calls the winter land unproved in a browser. Cheaper substitute: the script's help text.
- [x] Commit: `design: winter mountains proved in the page`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 design/check_preview.py --living` exits 0 with Aurora's three and every living state that was there before, `python3 -m unittest tests.test_aurora_mountains` passes untouched, `python3 -m unittest tests.test_silk_living` passes, and `python3 -m unittest tests.test_aurora_winter` passes and fails when `fine` is forced to 0 in `design/screensavers.html`.

> **Verified:** 2026-12-24 | §21 | 63ce6be1d472a1b9dcbadb5c7e6ef5d700b5c75d
> **Review:** `docs/reviews/d01-t03-s21.json`

## 22. Winter mountains baked for the CPU painter

The CPU painter draws Aurora's land from `engine/fjord_data.h`, a table of 2240 x 352 facets that `tools/bake_fjord.c` traces through the fixed-point copy of the page's `peaks` and `land` in `engine/fjord.c`. This section adds the winter land of `design/SPEC.md` "The winter land" to that copy and bakes a second table. The approved table stays: `im_engine_render`, `aurora_render` and `aurora_ops` keep drawing it, and a new `aurora_winter_ops`, chosen by the player, draws the winter one, as D01 T03 §19 does for Silk. The water's thirteen slopes are the last step, because they are the only part that costs time in every frame.

Assets, checked 2026-12-21: the winter land's one asset is `engine/fjord_winter_data.h`, and it is not in the repository yet, because only this section's `detail_winter` and `trace_winter` can bake it. Its input is the approved 192 field, taken from the page by `node tools/peaks.js`, so nothing else is missing. The approved bake was run again that day and gave `engine/fjord_data.h` byte for byte in under 10 seconds, so the winter bake is one command once the code is in: `node tools/peaks.js | "$scratch/bake" --winter "$scratch/heights" > engine/fjord_winter_data.h`.

Numbers the port must keep, all from the contract: the cubic B-spline weights and their slopes; the taper over 1.2 from z = 1.4; four sets of gullies at 2.5, 5, 10 and 20 cells a unit with weights 0.5, 0.25, 0.125 and 0.0625, slope strength 2 capped at 1.1 over the steepness, branch strength 2 and depth 0.10; crags 0.030, 0.013 and 0.006; the settle between `x - 0.014` and `x + 0.010` in six halvings; snow from 0.56 to 0.70 of the normal's height; lights `(-0.52, 0.72, 0.34)` and `(0.62, 0.64, 0.30)`, both made unit length; wrap 0.20; shadow floor 0.14 with a spread of 0.30; sky light 0.20; gain 1.05.

The detail and movement passes of §32 on Aurora belong to the last section that changes each painter's picture: §45 for the CPU painter and §46 for the GPU painter. This section is done when its own picture matches.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora", "The winter land" and "Pixel acceptance", `design/frames/` and the winter frames of §21.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape; seeds and settings are any bytes; the bake runs on the build machine alone and its output is checked in, so two machines must bake the same bytes; a facet's light is a `uint8_t` and the winter snow is brighter than 255 at the approved scale; the table adds about 3.2 MB to every program that holds it.

**Build order:**

1. Add the smooth reads and the winter `detail` to `engine/fjord.c` under `FJORD_BAKE`. Done when: `tools/check_peaks.py` agrees with the page's `peaks` at strength 1.
2. Add the winter `trace` and bake `engine/fjord_winter_data.h`. Done when: the CPU frame passes the winter frames of §21.
3. Draw the water with thirteen slopes. Done when: the frame time is recorded beside the approved painter's.

- [ ] Add `spline_base` to `engine/fjord.c`: the cubic B-spline of the contract over the 192 field with whole-number indices clamped to 0 to 191, returning height, flow, talus, sky light and the height's slope in world units, in Q16. Done when: at 1,000 seeded points it is within 4 of 65,536 of a double-precision copy in `tests/test_fjord_winter.py`. Cheaper substitute: the bilinear `eroded`.
- [ ] Add `gullies` to `engine/fjord.c` with `fx_cos`, `fx_sin` and `fx_exp`, hashing cell `c` as the page does, `h1(c + 0.5)` and `h1(c + (37.5, 17.5))` with whole parts taken toward zero. Done when: at 1,000 seeded points and four seeded directions its three outputs are within 64 of 65,536 of the double-precision copy. Cheaper substitute: the approved ribs.
- [ ] Add `detail_winter` to `engine/fjord.c`: taper, four sets of gullies, crags, ledges and boulders, with no spires. Done when: `python3 tools/check_peaks.py --winter` reads the page's `peaks` at `auroraLive = 1` and agrees with the bake's field inside the limit the approved check uses. Cheaper substitute: comparing with the approved map.
- [ ] Add `spline_peaks` to `engine/fjord.c`: the same spline over the 2048 map, a texel outside the map being height -0.2 with no flow, no talus and full sky light. Done when: it equals `height` to within 0.004 over the land and its slope is continuous across texel borders in `tests/test_fjord_winter.py`. Cheaper substitute: central differences of `height`.
- [ ] Add `trace_winter` to `engine/fjord.c`: the approved march and halving, then the settle on `spline_peaks`, rock, snow, forest, fine relief with the footprint `fp = t * 0.00104` (a screen 1,080 rows high), the two wide lights with `soft` shadows and the sky light. Done when: 2,000 seeded rays are within 3 of 255 of the page's `land` at strength 1 read back from `q.land_` at 1920 x 1080 for nine in ten rays, and the rest are listed. Cheaper substitute: a visual check.
- [ ] Store a winter facet's `west` and `east` at half scale (`times(alb, light) >> 8`) and double them where `engine/aurora.c` lights the land. Done when: no facet of the winter table is 255 and the approved table's bytes are unchanged. Cheaper substitute: clipping at 255.
- [ ] Give `tools/bake_fjord.c` a `--winter` argument that writes `engine/fjord_winter_data.h` through `detail_winter` and `trace_winter`. Done when: two bakes on two machines give the same bytes, and the approved bake still gives `engine/fjord_data.h` byte for byte. Cheaper substitute: one table.
- [ ] Add `fjord_winter` beside `fjord` in `engine/fjord.c` and `engine/fjord.h`, and `aurora_winter_ops` in `engine/aurora.c`, chosen by the player in `src/saver.c`. Done when: `im_engine_render` and `aurora_render` equal the approved frames byte for byte and the player draws the winter land. Cheaper substitute: replacing the approved table.
- [ ] Add the winter states to `tools/check_frames.py` as a living set beside Silk's. Done when: the CPU's `aurora-living-3`, `-38` and `-140` pass the frames of §21 inside the limits the approved Aurora states use, or each difference is recorded with both pictures in `docs/design-log.md`. Cheaper substitute: the approved states alone.
- [ ] Take thirteen slopes a pixel in `water` of `engine/aurora.c` for the winter painter, `j = (i - 6 + ign - 0.5) / 6`. Done when: in the reflection box of §21 the mean step between neighbours in a row is under 0.6 times the approved painter's, and the frame time at 1920 x 1080 is recorded beside the approved painter's. Cheaper substitute: seven slopes.
- [ ] Record the program's growth in `docs/design-log.md`. Done when: the entry "Winter mountains for Aurora" gives the size of each table and of the engine with and without the winter one. Cheaper substitute: a sentence.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `aurora: winter mountains in the CPU painter`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, `python3 tools/check_frames.py` passes the 22 approved states and the living set, and `tests/test_fjord_winter.py` fails when `detail_winter` or `trace_winter` falls back to the approved function.

## 23. Winter mountains on the GPU

The winter land of `design/SPEC.md` "The winter land" in the GPU painter: the `fine` branches of the page's `peaks`, `land` and `shore`, ported to `src/gpu/peaks.hlsl`, `src/gpu/land.hlsl` and `src/gpu/shore.hlsl`. Strength 0 is the approved picture. The page adds no program for it, so `tools/build_shaders.py` keeps its 32 entry points.

The detail and movement passes of §32 on Aurora belong to the last section that changes each painter's picture: §45 for the CPU painter and §46 for the GPU painter. This section is done when its own picture matches.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora", "The winter land" and "Pixel acceptance", `design/frames/` and the winter frames of §21.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; the pinned `vkd3d-compiler 2.2` unrolls constant loops unless told not to, and `land` now holds a 16-texel loop inside a six-step loop; a card's linear filter has 8 bits of weight, which is why the winter land reads whole texels.

**Build order:**

1. Port the three `fine` branches. Done when: `python3 tools/build_shaders.py --shader peaks land shore` compiles them.
2. Hold both pictures. Done when: strength 0 passes the approved frames and strength 1 the winter ones.

- [ ] Port `smoothBase` and `gullies` and the `fine` branch of `main` to `src/gpu/peaks.hlsl`, reading texels with `Load`. Done when: the shader compiles for `ps_5_0` and the map read back at strength 1 equals the page's within 0.002 of height at 1,000 seeded texels. Cheaper substitute: `SampleLevel`.
- [ ] Port `smoothMap`, `micro`, `soft` and the `fine` branch of `main` to `src/gpu/land.hlsl`. Done when: the land read back at 1920 x 1080 and strength 1 is within 2 of 255 of the page's for nine in ten pixels. Cheaper substitute: the approved normal with the winter materials.
- [ ] Port `ground2` and the thirteen slopes to `src/gpu/shore.hlsl`. Done when: the water of the 38 second state passes the winter frame inside the aurora limits. Cheaper substitute: seven slopes.
- [ ] Pass the strength as `fine` in the constants of all three and rebuild `peaks` and `land` when it changes, in the GPU painter of D01 T02 §9. Done when: switching strength builds each once and no later frame traces the land. Cheaper substitute: a restart.
- [ ] Keep the first picture inside its budget. Done when: at 1920 x 1080 on the slowest supported card no single draw of the trace is over 50 ms and the first picture is within the budget D01 T02 §9 sets, or the 16 passes are spread over frames with the approved land shown meanwhile. Cheaper substitute: a longer first frame.
- [ ] Prove both strengths in the GPU's frame check. Done when: the three approved Aurora states pass at strength 0 and the three winter states of §21 at strength 1. Cheaper substitute: strength 1 alone.
- [ ] Commit: `aurora: winter mountains on the GPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 24. Snow that holds up close

The winter land answers "pixelated": the grid lines, the stepped facets and the cone trees are gone. It does not yet answer "unrealistic" at every distance. The operator was told this before he accepted it on 2026-12-20: in the close-ups the edge between snow and rock is drawn in soft blots, and at 3840 x 2160 the near snow is a little soft. This section is design work in `design/screensavers.html` alone, behind `auroraLive`. It follows the routine of 2026-12-20: the operator sees a before and after video with the mountains up close, and only his yes changes the contract and the mockups. If §22 or §23 is stamped by then, it is reopened for the changed numbers.

What is known of the two faults, for whoever takes this up. The blots come from `rough`: its largest term, `0.16 * (fbm(13 * p) - 0.5)`, has a wavelength of about 0.08, which at 1920 x 1080 is 25 to 60 pixels on the near mountain, and nothing ties it to the land's own shape. Real snow leaves rock bare on ribs, crests and the steep sides of gullies, in streaks down the fall line. The softness comes from the 2048 map: one texel is 0.0098 wide, the B-spline rounds off anything under three texels, and the fine relief of `micro` changes the light alone, not the outline.

The detail and movement passes of §32 on Aurora belong to the last section that changes each painter's picture: §45 for the CPU painter and §46 for the GPU painter. This section is done when its own picture matches.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora", "The winter land" and "Pixel acceptance", `docs/design-log/aurora-winter/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00; the approved picture at strength 0 and the tests that hold it must not change; a change the operator has not seen must not reach the contract; the first picture's cost, because the land is traced once per size in 16 passes.

**Build order:**

1. Tie the snow's edge to the land's shape. Done when: a close-up shows streaks down the fall line and no blot wider than a gully.
2. Give the near land an outline finer than the map. Done when: a 3840 x 2160 close-up is as sharp as the 1920 x 1080 one.
3. Show the operator. Done when: his words are in `docs/design-log.md`.

- [ ] Read the land's curve from the B-spline in `smoothMap` of `design/screensavers.html`: the second slopes, from the weights' second derivatives `(1 - f, 3f - 2, 1 - 3f, f)`. Done when: `land` has the curve across the fall line at the crossing and a picture of it alone shows ribs light and gullies dark. Cheaper substitute: differences of two more reads.
- [ ] Bare the ribs and fill the gullies in the `fine` branch of `land`: add the curve across the fall line to `lie` and lower the weight of `fbm(13 * p)` from 0.16 until no rock patch is wider than the gully it lies in. Done when: in the near-left box of §21 at 1920 x 1080 the rock patches' mean width across the fall line is under half their length along it. Cheaper substitute: a higher `streak` weight alone.
- [ ] Add wind-packed relief to the snow in `micro` of `land`: ridged noise drawn out along `(0.80, -0.60)`, the approved wind, at 300 to 900 cycles a unit, fading under a pixel like the rest. Done when: at 3840 x 2160 the near snow shows a grain and at 960 x 540 no flicker between two sizes one pixel apart. Cheaper substitute: none.
- [ ] Move the crossing by the fine relief in the settle step of `land`: add `micro` to the smooth map's height inside the six halvings for crossings nearer than 3. Done when: the near skyline at 3840 x 2160 has detail under 4 pixels wide and the first picture costs at most 1.25 times the winter land's. Cheaper substitute: a 4096 map.
- [ ] Take the comb of dots out of the reflections, in the `fine` branch of the water in `design/screensavers.html`. The design check of §21 saw it at 960 x 540: at 3 seconds about x 340 to 400, y 485 to 495, and at 140 seconds about x 70 to 105, y 465 to 510, where `ign` moves the thirteen slopes of a pixel in a pattern that repeats. Done when: in both boxes the green channel's mean second difference along a row is under half of what `design/frames/living/aurora-living-3.png` and `-140.png` have, a frame costs at most 1.1 times as much, and nothing flickers from one frame to the next. Cheaper substitute: a blur over the water.
- [ ] Draw the before and after as mockups and a video with the mountains up close at 1920 x 1080 and 3840 x 2160. Done when: the files are in `docs/design-log/aurora-winter/` and the operator has seen the video. Cheaper substitute: stills alone.
- [ ] Write the operator's words and the changed numbers into `docs/design-log.md` and `design/SPEC.md` "The winter land". Done when: the contract's numbers equal the page's and his words are quoted with their date. Cheaper substitute: the page alone.
- [ ] Commit: `design: snow that holds up close`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 -m unittest tests.test_aurora_mountains` passes untouched, and the operator's words on the new close-up are in `docs/design-log.md`.

## 25. Living sea life proved in the design page

The operator asked of Drift on 2026-12-20 for "every fish, movement, and realism". The living sea life is in `design/screensavers.html` since 2026-12-21, behind `driftLive` (0 in the page, 1 with `#living` or the L key), and `design/SPEC.md` "The living sea life" is its contract. It was drawn and measured from the page's own script and shaders on Mesa llvmpipe, never in a browser, and its pictures in `docs/design-log/drift-living/` are mockups, not reference frames. This section draws the page in Chromium, proves what the design log claims and writes the reference frames the painters are held to. It changes no look: a difference from the mockups is a finding, not a new design. Known limits the operator was told before he said "Bring it in" on 2026-12-21: the animals still look drawn; the manta is little changed from the first pass and the turtle only a little better (§31); the pilchard's tail shows no rays at its size (§28); the bannerfish's and the yellowfin's scales are fainter than the approved fish's (§29); two hunters can still overlap now and then (§2).

When Drift's painters first match this section's frames, Drift goes through the detail and movement passes of §32 (`design/SPEC.md` "Enhancement passes"): at least three, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift", "The living sea life" and "Pixel acceptance", `design/frames/`, `docs/design-log/drift-living/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox, checked through headless Chromium's software renderer on Linux, WSL and Windows; `variant` compiles a second source under an existing program name, so a failed living source must fail the check and never draw the approved fish in silence; instanced draws of up to 140 fish with `SAMPLE_ALPHA_TO_COVERAGE`, which a renderer without multisampling ignores; a lost and restored context, after which `liveFish` and `liveSlow` are rebuilt; concurrent or interrupted writes of reference frames; `STATES` and its 22 frames are read by `tools/check_frames.py` and `tests/test_check_frames.py` and must not change here; `tests/test_drift_life.py` holds the approved sea life and must pass untouched; `tests/test_shaders.py` holds the page to 24 program names.

**Build order:**

1. Draw the page at both strengths in `design/check_preview.py`. Done when: strength 0 passes the approved frames and strength 1 draws without a WebGL error.
2. Write the living frames and their tests. Done when: `tests/test_drift_living.py` fails with the living code switched off.

- [ ] Draw the approved states with the page as it is in `design/check_preview.py`. Done when: `python3 design/check_preview.py --savers drift` exits 0 with `LIMITS` unchanged, `gl.getError()` is 0 and `python3 -m unittest tests.test_drift_life` passes. Cheaper substitute: the Mesa numbers of `docs/design-log.md`.
- [ ] Add `drift-living-38`, `drift-living-215`, `drift-living-290` and `drift-living-390` to `LIVING` in `design/check_preview.py`, each `("drift", t, "driftLive=1")`, kept in `design/frames/living/`. Done when: `STATES` still has 22 entries and `--living --savers drift` reads and writes only these four. Cheaper substitute: four more entries in `STATES`.
- [ ] Write the living frames with `python3 design/check_preview.py --living --write --savers drift`. Done when: four 960 x 540 PNGs are in `design/frames/living/`, written whole or not at all, and `python3 design/check_preview.py --living` passes with every planted difference caught. Cheaper substitute: copying the mockups.
- [ ] Compare each living frame with its mockup in `tests/test_drift_living.py`, using `compare("drift", ...)`. Done when: `drift-living-38`, `-215`, `-290` and `-390` are inside `LIMITS["drift"]` of the pictures of the same names in `docs/design-log/drift-living/`, or the difference is recorded in `docs/design-log.md` with both pictures. Cheaper substitute: a raised limit.
- [ ] Prove in `tests/test_drift_living.py` that strength 1 is not the approved sea life. Done when: at 38, 215, 290 and 390 seconds between 2 and 12 percent of the pixels differ from strength 0 by more than 2 steps (Mesa measured 7.57, 3.44, 4.27 and 5.77 at 960 x 540), and the test fails when `drawLiveFish` and `drawLiveSlow` are not called. Cheaper substitute: a test that cannot fail.
- [ ] Prove in `tests/test_drift_living.py` that a failed living source is loud. Done when: with one living fragment source made invalid, the page reports the compile error and the check fails, and the approved `fish` program is not drawn in its place. Cheaper substitute: reading `variant`.
- [ ] Prove the page's program names in `tests/test_shaders.py`. Done when: the page still has 24 names in `program('` and the test names `variant` as the one way a second source is compiled. Cheaper substitute: a count by hand.
- [ ] Prove the one-fish close-ups in `tests/test_drift_living.py`. Done when: with `KINDS[k].schools` replaced by one fish on a straight path, as `docs/design-log.md` describes, each of the six fish drawn at 3840 x 2160 at 510, 30, 150, 270, 330 and 450 seconds is inside `LIMITS["drift"]` of its close-up in `docs/design-log/drift-living/` over the same box. Cheaper substitute: the four whole frames alone.
- [ ] Prove giving way in `tests/test_drift_living.py`. Done when: with a reach of radius 2 placed on a school's path, no fish centre read back from the vertex stage's `place` is inside the reach at 100 seeded times, and with the reach's radius 0 the school is as before. Cheaper substitute: looking at a picture.
- [ ] Prove the pitch limit in `tests/test_drift_living.py`. Done when: over 600 seconds sampled every half second no barracuda, trevally or yellowfin has a heading steeper than 0.26 of its level speed, and the test fails with the clamp removed. Cheaper substitute: one picture of a turn.
- [ ] Prove the cost at strength 1 in `tests/test_drift_living.py`, with `gl.readPixels` as the clock. Done when: a frame at 1920 x 1080 at 38, 215 and 390 seconds takes at most 1.4 times the approved sea life's in the same session (Mesa llvmpipe measured 651 ms against 521 ms, 413 against 381 and 360 against 358), and each pair is recorded. Cheaper substitute: one time without the approved frame beside it.
- [ ] Lose and restore the context at strength 1 in `tests/test_drift_living.py`. Done when: after `WEBGL_lose_context` and its restore the 38 second state equals the one before inside `LIMITS["drift"]`. Cheaper substitute: a reload.
- [ ] Draw the living sea life in Firefox in `tests/test_drift_living.py`. Done when: all four states draw with zero WebGL errors. Cheaper substitute: Chromium alone.
- [ ] Put the browser's numbers beside the Mesa ones in `docs/design-log.md`. Done when: the entry "Living sea life for Drift" names the browser, its renderer and each number above. Cheaper substitute: a sentence.
- [ ] Commit: `design: living sea life proved in the page`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 design/check_preview.py --living` exits 0 with Silk's four, Aurora's three and Drift's four, `python3 -m unittest tests.test_drift_life tests.test_shaders` passes, and `python3 -m unittest tests.test_drift_living` passes and fails when `driftLive` is forced to 0 in `design/screensavers.html`.

> **Withdrawn:** 2026-12-22 | the operator on 2026-12-22, of the dive that takes the place of the living sea life: "I approve." The work goes on in D01 T05, and what he asked of the older fish is checked there in §4 to §7.

## 26. Living sea life in the CPU painter

The CPU painter draws Drift's fish from the reduced meshes of `engine/fish_mesh.c` in `engine/fish.c`, and the manta, the turtle and the jellyfish in `engine/drift.c`. This section draws the living kinds of `design/SPEC.md` "The living sea life" from `engine/living_mesh.c`, the asset `node tools/living_mesh.mjs` builds from the page's own builders: for each of the nine kinds a full mesh and a reduced one with the face across each edge (65535 for an open edge), in Q8.24, and a row of `living_kinds` with the kind's colours, eye, `swim`, depth and room in Q16. The asset is in the repository and no painter reads it yet. The approved picture stays: `im_engine_render`, `drift_render` and `drift_ops` keep drawing it byte for byte, and a new `drift_living_ops`, chosen by the player, draws the living one, as §19 does for Silk and §22 for Aurora.

What the reduced meshes are, so that nobody rebuilds them by hand: a fish's body is 6 rings of 6, its tail 2 by 4 cells (2 by 3 for the bannerfish, which is why a schooling kind stays under 360 points), each midline fin 3 cells that keep the fin's peak, each paired fin 2 cells; the manta's wing surfaces are 12 by 3 each; the turtle's shell 6 by 6, its flippers 4 and 2 cells on each skin; the jellyfish's bells 5 by 8 each, its arms 6 cells and its tentacles 4. A change to any of them is a change to the `grids` of `tools/living_mesh.mjs`, never to the C file.

When Drift's CPU picture first matches the frames of §25, Drift goes through the detail and movement passes of §32 (`design/SPEC.md` "Enhancement passes"): at least three, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift", "The living sea life" and "Pixel acceptance", `design/frames/` and the living frames of §25.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape; seeds and settings are any bytes; `engine/living_mesh.c` is generated and about 2.2 MB of source, so it must be built by the tool alone and two machines must build the same bytes; the reduced meshes are closed where the page's are, and a silhouette edge found through `adjacent` must not read past the table; up to 390 fish in a frame, so a fish's cost is bounded by its 122 faces at most (154 for the yellowfin).

**Build order:**

1. Prove the asset against the page. Done when: a test rebuilds it and compares bytes.
2. Place and pose a living fish in fixed point. Done when: its place and heading agree with the page's vertex stage.
3. Paint the six fish, then the three slow swimmers. Done when: the CPU frame passes the living frames of §25.

- [ ] Rebuild the asset in `tests/test_engine.py` with `node tools/living_mesh.mjs` into a scratch file. Done when: the bytes equal `engine/living_mesh.c`, and `node tools/fish_mesh.mjs` still gives `engine/fish_mesh.c` byte for byte. Cheaper substitute: trusting the checked-in file.
- [ ] Add `engine/living_mesh.c` to the engine's sources in the build. Done when: `python3 ../SDK/tools/prove.py .` builds it with no warning and `living_kinds` has `SPECIES` rows. Cheaper substitute: none.
- [ ] Check every reduced mesh in `tests/drift_tests.c`. Done when: each index is under its mesh's `count`, each `adjacent` entry is 65535 or under `faces`, adjacency is mutual, and each schooling kind's reduced mesh has at most 120 faces, the 360 points the approved meshes keep to. Cheaper substitute: a visual check.
- [ ] Add `living_place` to `engine/fish.c`: the page's `place` in Q16, path plus milling, wander and surge from `living_kinds[k].swim`, then the four `dodge` reaches. Done when: at 1,000 seeded fish and times it is within 0.004 of a double-precision copy of the page's `place` in `tests/drift_tests.c`. Cheaper substitute: the approved place.
- [ ] Add `living_reaches` to `engine/drift.c`: the manta's, the turtle's and each jellyfish's sphere from `mantaPose`, `turtlePose` and `jellyPose` in Q16. Done when: at 1,000 seeded times each centre is within 0.004 and each radius exact against the double-precision copy. Cheaper substitute: no giving way.
- [ ] Add `living_pose` to `engine/fish.c`: heading with `0.10 * size` of the path's direction, pitch held to 0.26 of the level speed, bank, bend, `gait`, the fins' ripple, the tail lobes' trail and the pectorals' spread, per part. Done when: at 1,000 seeded fish the posed points of the reduced mesh are within 0.002 of the double-precision copy. Cheaper substitute: the approved pose.
- [ ] Paint a living fish's body in `engine/fish.c` with the contract's light: `lit`, the fill that faces the eye, the scales by `fine_` and `strong`, the species' marks by kind, the dark underside. Done when: the one-fish close-ups of §25 drawn by the CPU at 1920 x 1080 are inside the limits the approved Drift states use, for all six kinds. Cheaper substitute: one tone a fish.
- [ ] Paint a living fish's fins in `engine/fish.c`: rays that fade before they are finer than a pixel, the solid leading edge, clear skin between rays as coverage, spines for the trevally, the barracuda and the yellowfin. Done when: in the close-ups each fin's coverage is within 6 percent of the page's and no fin is an opaque flat shape. Cheaper substitute: opaque fins.
- [ ] Paint the living manta in `engine/drift.c` from the manta's row of `living_kinds`, its reduced mesh shaped by a fixed-point copy of `MANTA_VS`'s `body`. Done when: the 38 second state's manta box is inside the Drift limits of the frame of §25. Cheaper substitute: the approved manta.
- [ ] Paint the living turtle in `engine/drift.c`, its flippers from parts 3 and 4 with the upper and lower skin, the stroke of `turtlePose` and the sun's dapple. Done when: the 390 second state's turtle box is inside the Drift limits of the frame of §25. Cheaper substitute: the approved turtle.
- [ ] Paint the living jellyfish in `engine/drift.c`: two bell skins, four frilled arms, 24 tentacles, the squeeze every 3.9 s. Done when: the 215 second state's jellyfish boxes are inside the Drift limits of the frame of §25. Cheaper substitute: the approved jellyfish.
- [ ] Add `drift_living_ops` in `engine/drift.c` and `engine/drift.h`, chosen by the player in `src/saver.c`. Done when: `im_engine_render`, `drift_render` and `drift_ops` equal the approved frames byte for byte and the player draws the living sea life. Cheaper substitute: replacing the approved painter.
- [ ] Draw the simulated school of §1 with the living kinds in `drift_live_ops` of `engine/drift.c`. Done when: `drift_live_ops` poses each simulated fish with `living_pose` from its own velocity and `tools/soak.py --engine drift` still reports no overlap. Cheaper substitute: the approved fish on simulated paths.
- [ ] Add the living states to `tools/check_frames.py` as a living set beside Silk's and Aurora's. Done when: the CPU's `drift-living-38`, `-215`, `-290` and `-390` pass the frames of §25 inside the limits the approved Drift states use, or each difference is recorded with both pictures in `docs/design-log.md`. Cheaper substitute: the approved states alone.
- [ ] Record the cost in `docs/design-log.md` with `tools/measure_drift.c`. Done when: the entry "Living sea life for Drift" gives the frame time at 1920 x 1080 beside the approved painter's at 38, 215 and 390 seconds, and the program's size with and without `engine/living_mesh.c`. Cheaper substitute: a sentence.
- [ ] Commit: `drift: living sea life in the CPU painter`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, `python3 tools/check_frames.py` passes the 22 approved states and the living set, and the new tests in `tests/drift_tests.c` fail when `living_place`, `living_pose` or a painter falls back to the approved function.

> **Withdrawn:** 2026-12-22 | the operator on 2026-12-22, of the dive that takes the place of the living sea life: "I approve." The work goes on in D01 T05, and what he asked of the older fish is checked there in §4 to §7.

## 27. Living sea life on the GPU

The living sea life of `design/SPEC.md` "The living sea life" in the GPU painter: the page's `LIVEFISH_VS` and `LIVEFISH_FS`, `MANTA_VS` and `MANTA_FS`, `TURTLE_VS` and `TURTLE_FS`, `JELLY_VS` and `JELLY_FS`, ported to `src/gpu/fish.hlsl`, `src/gpu/manta.hlsl`, `src/gpu/turtle.hlsl` and `src/gpu/jelly.hlsl` as a branch on the strength. Strength 0 is the approved picture. The page adds no program for it, so `tools/build_shaders.py` keeps its entry points. The vertex buffers are the full meshes of `engine/living_mesh.c`.

When Drift's GPU picture first matches the frames of §25, Drift goes through the detail and movement passes of §32 (`design/SPEC.md` "Enhancement passes"): at least three, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift", "The living sea life" and "Pixel acceptance", `design/frames/` and the living frames of §25.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; the living fish's fins use alpha to coverage, which needs a multisampled target or an ordered blend; the fins' rays use screen derivatives, which differ between cards at a fin's edge; the largest full mesh has 5,682 points and 8,832 triangles, and 140 pilchards are 370,720 triangles in one instanced draw.

**Build order:**

1. Port the four living sources. Done when: `python3 tools/build_shaders.py --shader fish manta turtle jelly` compiles them.
2. Hold both pictures. Done when: strength 0 passes the approved frames and strength 1 the living ones.

- [ ] Upload the full meshes of `engine/living_mesh.c` in the GPU painter of D01 T02 §13, with position, normal, part and sheet place as the page's four attributes. Done when: the buffers' point and triangle counts equal `living_kinds[k].full` for all nine kinds. Cheaper substitute: the approved meshes.
- [ ] Port `LIVEFISH_VS` to the living branch of `src/gpu/fish.hlsl`: `place`, `dodge`, heading, pitch limit, bank, bend, `gait`, the fins' motion by part and `lit`. Done when: the shader compiles for `vs_5_0` and the clip positions of 1,000 seeded points agree with the page's to within a quarter of a pixel at 1920 x 1080. Cheaper substitute: the approved vertex stage with the living mesh.
- [ ] Port `LIVEFISH_FS` to the living branch of `src/gpu/fish.hlsl`: the light, the scales, the nine `mark` branches and the fins' rays, spines, clear skin and scalloped edge. Done when: the one-fish close-ups of §25 are inside the Drift limits for all six kinds. Cheaper substitute: the approved fragment stage.
- [ ] Port `MANTA_VS` and `MANTA_FS` to the living branch of `src/gpu/manta.hlsl`. Done when: the 38 second state's manta box is inside the Drift limits of the frame of §25. Cheaper substitute: the approved manta.
- [ ] Port `TURTLE_VS` and `TURTLE_FS` to the living branch of `src/gpu/turtle.hlsl`. Done when: the 390 second state's turtle box is inside the Drift limits of the frame of §25. Cheaper substitute: the approved turtle.
- [ ] Port `JELLY_VS` and `JELLY_FS` to the living branch of `src/gpu/jelly.hlsl`. Done when: the 215 second state's jellyfish boxes are inside the Drift limits of the frame of §25. Cheaper substitute: the approved jellyfish.
- [ ] Pass the strength and the four reaches in the constants of the fish draw, in the GPU painter of D01 T02 §13 and §14. Done when: switching strength changes no buffer but the mesh bound, and `shy0` to `shy3` equal `living_reaches` of §26 at 100 seeded times. Cheaper substitute: a restart.
- [ ] Give the fins a multisampled target or an ordered blend in the GPU painter. Done when: at 1920 x 1080 no fin's edge shows a step wider than a pixel in the close-ups and no fish behind a fin is hidden by it. Cheaper substitute: alpha test.
- [ ] Prove both strengths in the GPU's frame check. Done when: the approved Drift states pass at strength 0 and the four living states of §25 at strength 1. Cheaper substitute: strength 1 alone.
- [ ] Commit: `drift: living sea life on the GPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

> **Withdrawn:** 2026-12-22 | the operator on 2026-12-22, of the dive that takes the place of the living sea life: "I approve." The work goes on in D01 T05, and what he asked of the older fish is checked there in §4 to §7.

## 28. Fins that are right on every fish

The first of the operator's four points of 2026-12-21, said of the first living pass: "the fin rendering is still incorrect". The second pass, which he accepted with its gaps named, gave every fin rays, a solid leading edge and clear skin between rays, spines to the three fish that have them, and the right fin colours. It is a starting point, not the target. This section is design work in `design/screensavers.html` behind `driftLive`, and because it carries his words it changes the page without asking again (`design/SPEC.md` "Changing the design"): he sees the result in `docs/design-log.md`. If §26 or §27 is stamped by then, it is reopened for the changed numbers.

What each fish's fins are in the animal, to build from. Check each count against the species' published description before building; where one here is wrong the published one wins and the difference is recorded.

- Yellowtail amberjack: a first back fin of about 7 short spines that often lies folded; a long second back fin of about 34 soft rays and an anal fin of about 21, each with a low lobe at the front; a deeply forked yellow tail; short pectorals.
- Giant trevally: a triangular first back fin of 8 spines; a second back fin of about 20 soft rays and an anal fin of about 16, each with a tall sickle lobe at the front; a long sickle pectoral; a strongly forked tail; a row of about 30 scutes along the rear of the lateral line.
- Pilchard: one small back fin of about 18 soft rays at mid body and no spines; pelvics under it; a small anal fin far back; a forked tail.
- Great barracuda: a first back fin of 5 spines above the pelvics; a second back fin of about 10 soft rays far behind it, above the anal fin; a forked tail, dark with pale tips.
- Schooling bannerfish: one back fin whose fourth spine is drawn out into the long white pennant; a yellow soft back fin and yellow tail; dark pelvic fins; a clear pectoral.
- Yellowfin tuna: a first back fin of about 13 spines that folds into a groove; a second back fin and an anal fin drawn out into long yellow sickles; 8 to 10 yellow finlets with dark edges behind each; a long pectoral; a stiff crescent tail with a keel either side of its root.

What is wrong in the page today, seen in the close-ups of `docs/design-log/drift-living/`:

- The pilchard's tail shows no rays: at its size they fade under a pixel, and the tail is one flat tone.
- Every fin is a sheet with no thickness and no base: it meets the body in a line, where the animal has a fleshy root.
- Rays are straight evenly spaced lines. Soft rays branch towards the edge, and a spine is thicker than a soft ray.
- No fin folds. The trevally's and the yellowfin's first back fins stand up always, and the amberjack has none.
- The bannerfish's pelvic fins are not dark, and the barracuda's tail has no pale tips.
- The yellowfin's yellow fins are one bright tone from root to tip.

When Drift's painters first match the frames of §25, Drift goes through the detail and movement passes of §32 (`design/SPEC.md` "Enhancement passes"): at least three, each leaving it visibly better. This section's changes may be the work of one of them, and it is still not a review pass.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift", "The living sea life" and "Pixel acceptance", `docs/design-log/drift-living/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00; the approved picture at strength 0 and the tests that hold it must not change; rays finer than a pixel flicker as a fish moves, so every ray fades by its footprint; a schooling kind's reduced mesh stays under 360 points when `LIVE` gains a fin; a change to `LIVE` or to a builder changes `engine/living_mesh.c`, which is rebuilt by its tool in the same commit; the frame's cost with 390 fish.

**Build order:**

1. Give each fish the fins the animal has. Done when: the list above holds for all six in the close-ups.
2. Make a fin a thing with a root, rays and an edge. Done when: no fin reads as a flat sheet at 3840 x 2160.
3. Record the result. Done when: before and after close-ups and the changed contract are in the repository.

- [ ] Add the amberjack's folded first back fin and the fold of the trevally's and the yellowfin's to `LIVE` and `LIVEFISH_VS` in `design/screensavers.html`: a spiny fin lies back while the fish cruises and stands in a turn. Done when: in a 10 second clip of each of the three the fin is down for most of a straight run and up within half a second of a turn. Cheaper substitute: fins always up.
- [ ] Give every midline and paired fin a root in `makeFishLive` of `design/screensavers.html`: the fin's first cells follow the body's surface and its thickness falls from the body to nothing over the first tenth of its height. Done when: at 3840 x 2160 no fin meets the body in a hard line in the six close-ups. Cheaper substitute: a darker line at the root.
- [ ] Branch the soft rays and thicken the spines in `LIVEFISH_FS` of `design/screensavers.html`. Done when: counted across the middle of each soft fin in the close-ups, the rays number within 2 of the animal's count above, each splits in two over its outer third, and a spine is at least twice a soft ray's width. Cheaper substitute: more straight lines.
- [ ] Keep the pilchard's and the amberjack's tail rays visible at their size in `LIVEFISH_FS`. Done when: at 3840 x 2160 each tail lobe shows at least 8 rays in the close-up, at 1920 x 1080 the lobe is not one flat tone (its brightness varies by at least 6 steps across it), and a clip of the school shows no flicker in the tails. Cheaper substitute: a darker edge alone.
- [ ] Correct the fin colours in `LIVEFISH_FS`: dark pelvic fins on the bannerfish, pale tips on the barracuda's tail, the yellowfin's sickles deepening from pale yellow at the root to gold at the tip. Done when: each is seen in its close-up. Cheaper substitute: none.
- [ ] Rebuild `engine/living_mesh.c` with `node tools/living_mesh.mjs` and correct its `grids`. Done when: the tool runs without its "grids no longer match" error, each schooling kind's reduced mesh is under 360 points and the file compiles with `-Wall -Wextra`. Cheaper substitute: none.
- [ ] Draw each fish's fins before and after as close-ups in `docs/design-log/drift-living/` and write the entry in `docs/design-log.md`. Done when: six pairs at 3840 x 2160 are in the folder and the entry names what changed. Cheaper substitute: one sheet.
- [ ] Correct `design/SPEC.md` "The living sea life", "Fins as parts" and "Fin skin". Done when: the contract's numbers equal the page's and §26 and §27 are named as reopened if they were stamped. Cheaper substitute: the page alone.
- [ ] Commit: `design: fins that are right on every fish`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 -m unittest tests.test_drift_life tests.test_shaders` passes untouched, the pinned reviewer, shown each fish's fins before and after without captions, calls the after better for all six (§32), and the six pairs are in `docs/design-log.md`.

> **Withdrawn:** 2026-12-22 | the operator on 2026-12-22, of the dive that takes the place of the living sea life: "I approve." The work goes on in D01 T05, and what he asked of the older fish is checked there in §4 to §7.

## 29. Fish skin as rich as the approved fish's

The second of the operator's four points of 2026-12-21: "it looks like some fish got a texture downgrade". He was right: the first living pass dropped the approved fish's light that faces the eye and its scales' glint. The second pass put both back and added each species' marks. Measured on the close-ups of `docs/design-log/drift-living/` at 3840 x 2160, the fine detail at mid flank (the mean step between neighbouring pixels in an 80 by 48 box at the middle of the fish, a little below its centre line) is, for the approved fish, the first pass and the second: amberjack 3.09, 1.33, 2.41; trevally 1.78, 1.09, 2.58; pilchard 3.19, 1.22, 3.03; barracuda 2.01, 1.07, 2.38; bannerfish 6.05, 1.34, 1.42; yellowfin 1.85, 0.67, 1.42. So the trevally and the barracuda now pass the approved fish, the pilchard is level, and the amberjack, the bannerfish and the yellowfin are still under it. The bannerfish's approved number is raised by a band's edge inside its box, so its box is moved onto one band before it is used as a floor. This section is design work in `design/screensavers.html` behind `driftLive`, and because it carries his words it changes the page without asking again; if §26 or §27 is stamped by then, it is reopened.

What each fish's skin is in the animal:

- Yellowtail amberjack: blue green back, silver white belly, a brassy yellow stripe along the side; small smooth scales.
- Giant trevally: silver grey, darker in large fish, with scattered small black dots; small scales, larger along the lateral line's scutes.
- Pilchard: blue green back, bright silver flank with one to three rows of dark spots; large loose scales; fine bony rays on the gill cover.
- Great barracuda: grey green back, silver sides with about 20 faint slanting bars above the lateral line, and scattered inky blotches low on the rear flank.
- Schooling bannerfish: white with two broad black bands, a dark bar through the eye, yellow on the soft back fin and tail; small scales.
- Yellowfin tuna: metallic dark blue back, a golden band along the side, silver belly crossed by about 20 broken, nearly upright pale lines; tiny scales, larger in the corselet behind the head.

What is wrong in the page today:

- The amberjack's, the bannerfish's and the yellowfin's scales are finer and fainter than the approved fish's, by the numbers above.
- A silver fish is a mirror. The page mirrors the water around the fish but the flank does not flash as the fish rolls or turns.
- Scales are one size from shoulder to tail, where the animal's shrink towards the tail and differ along the lateral line.
- Every fish of a kind carries the same marks in the same places; only tint, length and scars differ.
- Marks are flat tone on the skin: the barracuda's blotches and the pilchard's spots have hard even edges.

When Drift's painters first match the frames of §25, Drift goes through the detail and movement passes of §32 (`design/SPEC.md` "Enhancement passes"): at least three, each leaving it visibly better. This section's changes may be the work of one of them, and it is still not a review pass.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift", "The living sea life" and "Pixel acceptance", `docs/design-log/drift-living/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00; the approved picture at strength 0 and the tests that hold it must not change; scales finer than a pixel shimmer on a moving school, so they fade by their footprint as the fins' rays do; "Light belongs to a place" holds, so a richer skin may not make every fish equally bright; a flash is a brightness change and must keep "No strobing"; the fragment stage runs for up to 390 fish.

**Build order:**

1. Write the measure as a test. Done when: it gives the numbers above for the three versions.
2. Raise the three fish that are under the approved one. Done when: all six are at or over it.
3. Add what the animal has and the page lacks. Done when: the close-ups show it and the school does not shimmer.

- [ ] Add `flank_detail(picture, box)` to `tests/test_drift_living.py`: the mean absolute step between neighbouring pixels of the luminance, across and down, in an 80 by 48 box at 3840 x 2160. Done when: on the close-ups of `docs/design-log/drift-living/` it gives each approved and living number above to within 0.05, with the bannerfish's box moved onto its white band and that number recorded. Cheaper substitute: judging by eye.
- [ ] Raise the scales of the amberjack, the bannerfish and the yellowfin in `LIVEFISH_FS` of `design/screensavers.html` (`fine_`, `strong`, and the weight `0.16` on `sc.y`). Done when: `flank_detail` of each living fish is at least the approved fish's, for all six kinds, and a clip of each school at 1920 x 1080 shows no shimmer. Cheaper substitute: a lower floor.
- [ ] Shrink the scales towards the tail and enlarge them along the lateral line in `LIVEFISH_FS`. Done when: in each close-up the scale width at 0.75 of the length is between 0.5 and 0.7 of that at 0.35, and the lateral line's row is visibly larger. Cheaper substitute: one size.
- [ ] Make the flank flash in `LIVEFISH_FS`: the mirror's weight follows the angle between the flank and the eye, so a turning fish brightens for a moment. Done when: in a 10 second clip of the pilchard school single fish brighten and dim as they turn, no more than a tenth of the school at once, and no area over a quarter of the screen changes brightness more than three times a second. Cheaper substitute: a steady glint.
- [ ] Vary the marks between fish of a kind in `LIVEFISH_FS` from the instance's seed: the place and number of the pilchard's spots, the barracuda's blotches and the trevally's dots. Done when: in a close-up of five neighbours no two carry the same marks. Cheaper substitute: tint alone.
- [ ] Soften the marks' edges by noise in `LIVEFISH_FS` and draw the barracuda's slanting bars and the yellowfin's pale belly lines so that they are seen at 1920 x 1080. Done when: each is seen in its close-up scaled to half size. Cheaper substitute: none.
- [ ] Draw each fish's skin before and after as close-ups in `docs/design-log/drift-living/` and write the entry in `docs/design-log.md` with the six `flank_detail` numbers. Done when: six pairs and the table are in the repository. Cheaper substitute: one sheet.
- [ ] Correct `design/SPEC.md` "The living sea life", "Skin". Done when: the contract's numbers equal the page's and §26 and §27 are named as reopened if they were stamped. Cheaper substitute: the page alone.
- [ ] Commit: `design: fish skin as rich as the approved fish's`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 -m unittest tests.test_drift_life tests.test_shaders` passes untouched, `tests/test_drift_living.py` holds every living fish's `flank_detail` at or over the approved fish's and fails when the scales' weight is halved, and the pinned reviewer, shown each fish's skin before and after without captions, calls the after better for all six (§32).

> **Withdrawn:** 2026-12-22 | the operator on 2026-12-22, of the dive that takes the place of the living sea life: "I approve." The work goes on in D01 T05, and what he asked of the older fish is checked there in §4 to §7.

## 30. Every animal true to its species

The third of the operator's four points of 2026-12-21: "it should look like the real fish it is imitating". The second pass named a species for each kind and gave it that animal's outline, fin places and marks (`design/SPEC.md` "The living sea life", the table). It is a starting point, not the target: they are recognisable drawings, and the operator was told that everything still looks drawn. This section is design work in `design/screensavers.html` behind `driftLive`, and because it carries his words it changes the page without asking again; if §26 or §27 is stamped by then, it is reopened.

The body each kind has in the page, as its greatest depth over its length from `LIVE` (`top` plus `bot`), beside the animal's:

| Kind | Animal | Page | Animal, about |
| --- | --- | --- | --- |
| `yellowline` | Yellowtail amberjack | 0.23 | 0.22 to 0.25 |
| `jack` | Giant trevally | 0.31 | 0.33 to 0.38 |
| `sardine` | Pilchard | 0.16 | 0.18 to 0.20 |
| `barracuda` | Great barracuda | 0.11 | 0.12 to 0.14 |
| `bannerfish` | Schooling bannerfish | 0.54 | 0.60 to 0.70 |
| `tuna` | Yellowfin tuna | 0.27 | 0.25 to 0.27 |

Check each range against the species' published description before building; where one here is wrong the published one wins and the difference is recorded. The operator's words "The size of the fish is not the problem" hold: lengths and distances stay.

What is wrong in the page today:

- The trevally, the pilchard, the barracuda and above all the bannerfish are shallower than the animal.
- Heads are simple: the trevally's steep forehead, the barracuda's long lower jaw with its teeth, the bannerfish's small pointed snout below a hollow forehead and the yellowfin's large eye are only hinted at.
- A mouth is a line and a gill cover an arc. Neither moves, and a fish's gill covers pump as it swims.
- Colour: the water's light takes nearly all of the yellow and gold out, so the amberjack's stripe and the yellowfin's band are weak at 1920 x 1080.
- Every fish of a kind is the same individual scaled: no fish is thinner, older or deeper in the chest than its neighbour beyond the approved spread.
- The jellyfish is named a sea nettle here for the first time. Its bell is plain: a sea nettle's has a pattern of dark rays from the top.

When Drift's painters first match the frames of §25, Drift goes through the detail and movement passes of §32 (`design/SPEC.md` "Enhancement passes"): at least three, each leaving it visibly better. This section's changes may be the work of one of them, and it is still not a review pass.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift", "The living sea life" and "Pixel acceptance", `docs/design-log/drift-living/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00; the approved picture at strength 0 and the tests that hold it must not change; "Our own art" holds, so no photograph and no generated picture is used as a texture or traced, and a species' description is read, never copied; lengths, counts, paths and distances are the operator's and stay; a deeper body changes how fish overlap in a school, so `crowd` is checked again; a change to `LIVE` changes `engine/living_mesh.c`, rebuilt by its tool in the same commit.

**Build order:**

1. Correct the outlines. Done when: each kind's depth is inside the animal's range.
2. Draw the heads. Done when: each fish is told from its nearest relative by its head alone.
3. Prove likeness without captions. Done when: the species test below passes.

- [ ] Correct `top`, `bot` and `wid` in `LIVE` of `design/screensavers.html` for the trevally, the pilchard, the barracuda and the bannerfish. Done when: each kind's greatest depth over its length is inside the animal's range above and `tests/test_drift_living.py` holds all six inside theirs. Cheaper substitute: the bannerfish alone.
- [ ] Draw each head in `makeFishLive` and `LIVEFISH_FS`: the trevally's steep forehead, the barracuda's longer lower jaw and teeth, the bannerfish's snout and hollow forehead, the yellowfin's large eye, the pilchard's lower jaw meeting the upper at the snout's tip. Done when: in head close-ups at 3840 x 2160 each is seen, and the eye's width over the head's length is within a fifth of the animal's. Cheaper substitute: marks painted on the approved head.
- [ ] Pump the gill covers and part the jaws a little in `LIVEFISH_VS`, in step with the fish's own beat. Done when: in a close-up clip the gill cover's rear edge moves by at least a pixel at 1920 x 1080, about once a second, and never on two neighbours in step. Cheaper substitute: none.
- [ ] Keep the species' colours through the water in `LIVEFISH_FS`: let a mark's own colour survive the water's light near the eye and fade with distance. Done when: at 1920 x 1080 the amberjack's stripe and the yellowfin's band are seen on a fish nearer than 8 and are gone by 20, and "Light belongs to a place" still holds a school's bright and dark fish. Cheaper substitute: brighter albedo everywhere.
- [ ] Vary build between fish of a kind in `LIVEFISH_VS` from the instance's seed: depth by up to 8 percent and the chest's fullness, beside the approved length spread. Done when: in a close-up of five neighbours no two outlines are equal and no fish is outside the animal's range. Cheaper substitute: the approved spread alone.
- [ ] Give the sea nettle's bell its dark rays in `JELLY_FS`. Done when: the 215 second close-up shows 16 rays from the top of each bell, faint enough that the bell stays translucent. Cheaper substitute: none.
- [ ] Add the species test to `tests/test_drift_living.py` and `docs/enhancement-pass-prompt.md` of §32: the pinned reviewer is shown one close-up at a time without a caption and a list of twelve species that holds the right one and its nearest relatives, and names the one drawn. Done when: it names all nine animals rightly, and the reply is quoted in `docs/design-log.md`. Cheaper substitute: the writer's own opinion.
- [ ] Rebuild `engine/living_mesh.c` with `node tools/living_mesh.mjs`, draw the nine animals before and after in `docs/design-log/drift-living/` and write the entry in `docs/design-log.md`. Done when: the tool runs clean, nine pairs are in the folder and the entry names what changed. Cheaper substitute: one sheet.
- [ ] Correct `design/SPEC.md` "The living sea life". Done when: the contract's numbers equal the page's and §26 and §27 are named as reopened if they were stamped. Cheaper substitute: the page alone.
- [ ] Commit: `design: every animal true to its species`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 -m unittest tests.test_drift_life tests.test_shaders` passes untouched, `tests/test_drift_living.py` holds each kind's depth inside its animal's range, and the species test names all nine animals rightly.

> **Withdrawn:** 2026-12-22 | the operator on 2026-12-22, of the dive that takes the place of the living sea life: "I approve." The work goes on in D01 T05, and what he asked of the older fish is checked there in §4 to §7.

## 31. A manta and a turtle much improved

The fourth of the operator's four points of 2026-12-21: "The Mantar and Turtle still can be much improved." This is the point the second pass answered least, and he was told so before he said "Bring it in": the manta looks almost the same as the first pass, and the turtle only a little better. Their mockups in `docs/design-log/drift-living/` (`drift-living-manta.png`, `drift-living-turtle.png`) are a starting point and plainly not the target. This section is design work in `design/screensavers.html` behind `driftLive`, and because it carries his words it changes the page without asking again; if §26 or §27 is stamped by then, it is reopened.

The reef manta ray, *Mobula alfredi*, in the animal: a flat body about 2.2 times as wide as it is long; a wide mouth at the very front between two head fins that are rolled into forward horns when it cruises and opened into paddles when it feeds; five gill slits a side on the belly; a white belly with dark spots gathered between the gill slits and across the rear, and dark shading along the wings' rear edges; a black back with a pale patch on each shoulder; a whip tail about as long as the body, with no spine; often a remora or two riding under it.

The green turtle, *Chelonia mydas*, in the animal: a smooth teardrop shell with five plates down the middle, four a side and about twelve edge plates a side, olive to brown with rays and blotches; one pair of scales between the eyes; a small blunt head with a horn beak whose lower edge is notched; dark head and flipper scales edged with pale skin; long front flippers with one claw, large scales along the leading edge and a scalloped rear edge; short rounded hind flippers; a cream yellow underside; it rows with both front flippers at once and glides between strokes.

What is wrong in the page today:

- Manta: the belly is lit nearly flat, so the body has no volume, the gill region no bulge and the mouth no depth.
- Manta: the head fins are two curved horns of one shape. They do not roll, open or move with its turn.
- Manta: the spots are scattered evenly over a field, where the animal's gather between the gills and across the rear.
- Manta: the tail is a stiff needle, and the wings' leading edge has no thickness.
- Manta: it is far off, about 11 from the eye, and the water takes most of its contrast.
- Turtle: the head's and flippers' scale lines read as a net drawn on the skin, not as plates with pale skin between them.
- Turtle: the hind flippers are flat pale wedges and the tail a plain cone. (The second look of 2026-12-22 joins all four flippers to the body and stops their glow, in `limb`; this section starts from it, and §42 holds it.)
- Turtle: the head is a smooth lump: no beak edge, no pair of scales between the eyes, no neck folds worth the name.
- Turtle: the shell is smooth between its grooves and its rim is plain. In the animal the edge plates are distinct and the rear rim is a little scalloped.
- Turtle: its colours are one blue green, where the animal's shell, skin and underside differ.

When Drift's painters first match the frames of §25, Drift goes through the detail and movement passes of §32 (`design/SPEC.md` "Enhancement passes"): at least three, each leaving it visibly better. This section's changes may be the work of one of them, and it is still not a review pass.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift", "The living sea life" and "Pixel acceptance", `docs/design-log/drift-living/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00; the approved picture at strength 0 and the tests that hold it must not change; "Our own art" holds, so no photograph and no generated picture is used or traced; the manta's pass and the turtle's crossing are timed by `mantaPose` and `turtlePose`, which the fish's reaches read, so a moved path moves the reaches with it; a nearer manta covers more of the screen and must keep "Nothing rests" and "No strobing"; a change to a builder changes `engine/living_mesh.c`, rebuilt by its tool in the same commit.

**Build order:**

1. Give the manta volume, a head and the animal's belly. Done when: its close-up is told from the first pass at a glance.
2. Give the turtle plates, a head and flippers that are limbs. Done when: its close-up is told from the first pass at a glance.
3. Prove both. Done when: the checks below pass and the pairs are in the design log.

- [ ] Light the manta's belly by its shape in `MANTA_FS` of `design/screensavers.html`: shade the hollows where the wings meet the body and behind the gills, and let the body's bulge catch the water's light. Done when: in the 38 second close-up the brightness across the body at the gills varies by at least 25 steps where the first pass's varied by under 10, and the body reads as round. Cheaper substitute: a painted gradient.
- [ ] Roll and open the manta's head fins in `MANTA_VS`: rolled forward horns while it cruises, opening to paddles through part of its pass. Done when: a clip of the pass shows both states and the change takes at least 2 seconds. Cheaper substitute: one shape.
- [ ] Give the manta a mouth with depth and the animal's spots in `MANTA_FS`: a dark open mouth between the head fins with a pale lower lip, spots gathered between the gill slits and across the rear belly, dark shading along the wings' rear edges. Done when: the close-up shows each, and no spot lies on the outer half of a wing. Cheaper substitute: the scattered field.
- [ ] Give the manta's wing a rounded leading edge and its tail a whip's sway in `MANTA_VS`. Done when: the leading edge shows a lit rim at 3840 x 2160 and the tail's tip trails the body's turn by at least a tenth of its length. Cheaper substitute: none.
- [ ] Bring the manta's pass nearer in `mantaPose`, from about 11 to about 8 from the eye at its nearest, with its reach moved with it. Done when: its belly's contrast in the 38 second close-up rises by at least a third, no fish is drawn inside its reach, and the 38 second frame keeps "Nothing rests". Cheaper substitute: less haze on the manta alone.
- [ ] Draw the turtle's head and flipper scales as plates in `TURTLE_FS`: each plate a little raised by its own normal, darker at its edge, with pale skin of uneven width between plates, never a line of one width. Done when: at 3840 x 2160 the gaps' width varies by at least a factor of two along a flipper and no gap is brighter than the plates' own highlights. Cheaper substitute: thinner lines.
- [ ] Shape the turtle's head in `makeTurtleLive` and `TURTLE_FS`: a horn beak with a notched lower edge, the pair of scales between the eyes, a brow over the eye, and folds of skin where the neck meets the shell. Done when: the head's close-up at 3840 x 2160 shows each. Cheaper substitute: marks painted on the lump.
- [ ] Make the turtle's hind flippers and tail limbs in `TURTLE_VS` and `TURTLE_FS`: rounded paddles with scales and a thick root, a scalloped rear edge and one claw on each front flipper. Done when: in the 390 second close-up the hind flippers are told from wedges and show at least five scales each. Cheaper substitute: none.
- [ ] Give the turtle's shell distinct edge plates, a slightly scalloped rear rim and its own colours in `makeTurtleLive` and `TURTLE_FS`: olive brown shell, darker scales on paler skin, cream yellow underside, each still seen through the water's light. Done when: in the close-up the shell, the skin and the underside are three tones at least 15 steps apart. Cheaper substitute: one tone.
- [ ] Check the turtle's stroke in `TURTLE_VS` against the animal's: both front flippers together, down and back with the leading edge turned down, forward feathered, a glide after each stroke. Done when: an 8 frame strip of one stroke in `docs/design-log/drift-living/` shows it and the body rises a little on each stroke. Cheaper substitute: the stroke as it is.
- [ ] Rebuild `engine/living_mesh.c` with `node tools/living_mesh.mjs`, draw the manta and the turtle before and after in `docs/design-log/drift-living/` and write the entry in `docs/design-log.md`. Done when: the tool runs clean, the pairs and the strip are in the folder and the entry names what changed. Cheaper substitute: one picture.
- [ ] Correct `design/SPEC.md` "The living sea life", "Manta" and "Turtle". Done when: the contract's numbers equal the page's and §26 and §27 are named as reopened if they were stamped. Cheaper substitute: the page alone.
- [ ] Commit: `design: a manta and a turtle much improved`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 -m unittest tests.test_drift_life tests.test_shaders` passes untouched, the pinned reviewer, shown the manta and the turtle before and after without captions, calls each after "much better" and not only "better" (§32), and the species test of §30 still names both.

> **Withdrawn:** 2026-12-22 | the operator on 2026-12-22, of the dive that takes the place of the living sea life: "I approve." The work goes on in D01 T05, and what he asked of the older fish is checked there in §4 to §7.

## 32. Detail and movement passes on every saver
> **Started:** 2026-12-23T17:40Z

**Corrected 2026-12-23:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-23T16:35Z; its review chain is kept as `docs/reviews/01-savers/D01-T03-s32-chain1.md`.

**Corrected 2026-12-23:** The item on the pairs asked for any PNG and for its same pixels without metadata, which set two demands against each other: every kind of PNG taken in is one more way to show the reviewer something else than the file. A picture is now what this project's tools write, 8 bit RGB with nothing in the file but head, pixels and end (all 170 pictures of the repository are that), it goes to the reviewer byte for byte, and anything else is refused with how to save it plainly.

**Corrected 2026-12-23:** The plan review of the new chain found that spent passes could let a painter be stamped without the three improvements that `design/SPEC.md` asks for, that a pass on movement could count on stills, that a further question could tell the reviewer the answer, and that a comparison could be used twice. So: one of the first three passes is never spent, a pass on movement needs a strip, a further question is asked in a second run after the verdict, a change and its pictures count once, and a record is worked out again from its reply each time it is read.

The operator's rule of 2026-12-21 for building all six savers, in his words: "during implementation, all the savers should go through several detail and movement-enhancement passes." "The passes should leave it looking better." "I'm thinking 3 passes." For clear gaps after the third he approved "until resolved, capped at 5 more" with "Yes, write it that way", and then said: "Not bring me; it is an unattended runner, so it should be filed. And please note that this is separate from the normal review passes, but still runs on the pinned reviewer." `design/SPEC.md` "Enhancement passes" is the rule. This section builds what runs the passes and keeps their record, and then every saver's sections use it: Silk (§7, §18 to §20), Aurora (§22, §23), Drift (`TODO-05-drift-dive.md` §29 to §33), Starfield (§34 to §36, and its approved painters in `TODO-01-screensavers.md` and `TODO-02-gpu-scenes.md`), and Glyphfall and Clock in the painter sections of those two files.

What exists and what does not, read in this repository on 2026-12-21. The pinned reviewer is defined: `.conclave/reviewers.toml` routes each writer to one reviewer (`[routes]`), `scripts/review_pin.py --check` checks the pin, and `scripts/review-dispatch.py` runs it. Filing is defined: the `add-todo` skill adds a section, and `review-todo-section` records it with a `- Filed:` line. What does not exist is a way to run the pinned reviewer on a pass that is not a review pass: `scripts/review-dispatch.py --kind` takes only `round`, `completion`, `plan` and `reconciliation`, and each of those is counted in a section's findings file. So this section adds a small runner of its own beside the dispatcher, and changes neither the dispatcher nor the pin.

The pass, as the runner does it:

1. Name the saver, the painter and the pass's subject (detail, movement or both), and the gaps it means to close. The suggested order, which is not the operator's, is detail, then movement, then the whole picture on a real screen.
2. Save close-ups before: the same boxes at the same saver times as the saver's mockups in `docs/design-log/`, and for movement a strip of 8 frames. A file is named for its place and its saver time in seconds, `reef-660s.png`, and a frame of a strip `turtle-346s-1.png` to `turtle-346s-8.png`, so the two folders say for themselves that they show the same thing.
3. Make the change in its own commits.
4. Save the same close-ups after, under the same names.
5. Ask the pinned reviewer, read only, in a scratch folder that holds the prompt and the pictures alone, which of each pair is better, where each open gap is still seen, and what clear gaps it sees. The pictures are plain, so they say nothing of themselves, they are named `pair-1-a.png` and so on, and it is not told which is which. It gives no verdict on the pass, because it cannot: the script knows the order and works the verdict out.
6. Record the try. `better` is at least one pair better after and none worse; `worse` is any pair worse after; else `equal`. Only `better` counts, and in an extra pass only when the gaps it names are seen no more after it: a better picture that leaves its gap stays, and the pass is tried again. After any other verdict the change is mended or taken out again in new commits, since nothing may get worse, and the pass is tried again. The first three passes are owed: after every third judged try of one that did not count the script exits 3, the section is parked, and it comes back to the same pass with another idea, however often. An extra pass is spent after three judged tries that do not count, and its gaps stay open.
7. After three counted passes, stop if no clear gap is open. Otherwise go on, each extra pass naming the gaps it closes, for at most five more. A gap stays open until a counted try shows it no longer seen after; a later reply that does not mention it closes nothing.
8. File each gap still open after the eighth pass through `add-todo`, with the saver, the gap, the close-ups and what was tried. The saver is not called done and the runner goes on to its next work without waiting for the operator.

A reviewer that gives no verdict three times in a row, or a pass that is owed and fails three times, stops the pass, not the run: the script exits 3 and says so, the section is parked on it as `docs/unattended-prompt.md` says, and the runner takes other work.

One section owns the passes of each painter, the last open one that changes its picture, so no approved painter is left without its passes and no section waits on a later one. An earlier painter section is done when it matches its frames.

| Saver | CPU painter | GPU painter |
| ----- | ----------- | ----------- |
| Silk | §43 | §44 |
| Aurora | §45 | §46 |
| Drift | D01 T05 §33 | D01 T05 §32 (its first three are D01 T05 §29 to §31) |
| Starfield | §49 | §50 |
| Glyphfall | §38 | §39 |
| Clock | §51 | none, it has one painter |

The plan review added to the threats named below: a reviewer may hang, leave children behind or give half an answer, which is no verdict either; the pictures carry no metadata; pictures may be missing, empty, of another size or of another moment; and the text of a reviewer is data, written down and never run. The second plan review added: the writer's own question can tell the reviewer which side is new, so it is never in the run that gives the verdict; a runner may show an old comparison again or name a commit that reaches back into a pass that counts; a record may be damaged or cut while its file names stay; and a full disk or a file held by another process may stop a filing half way, which leaves the filing that was there, no lock and nothing to clean up.

**Phase:** 4
**Needs:** none
**Surface:** no
**Threat model:** the runner is unattended on Linux and WSL, so nothing here may wait for a person; the reviewer is another model's CLI that may be missing, fail, time out or return nothing, which is no verdict and never "better"; a reviewer shown labelled pictures favours the label, so the pairs are unlabelled and their order is drawn from a seed kept in the record; the scratch folder holds pictures and the prompt only, never the code or the writer's notes; records are written whole or not at all; two runs on one saver must not interleave a record; the review schedule's findings files and `pass_cap` must not be touched.

**Build order:**

1. Write the prompt and the record's form. Done when: a pass can be recorded by hand.
2. Write the runner. Done when: it runs a pass end to end against a planted pair.
3. Wire the rule into the workflow. Done when: the runner's instructions name it and each saver's sections point to it.

- [x] Write `docs/enhancement-pass-prompt.md`: the reviewer answers one line a pair, `PAIR <n>: a better`, `b better`, `a much better`, `b much better` or `equal`; one line for each open gap it is given, `GAP <n>: seen in a`, `b`, `both` or `neither`; then `NEW GAPS:` with one line a clear gap, `pair <n> <a|b|both>: <what>`, or `none`; and last `END`. Done when: the file states that format, says the reviewer judges the pictures alone and that a folder holds nothing else, and that a further question, `--ask <file>`, is asked in a second run about the pictures after the change alone, once the verdict stands; a test shows that no word of the question is in the first prompt, and that its reply, recorded whole, changes no verdict (D01 T05 §29 asks whether a place could be a photograph, §30 which animal each is). Cheaper substitute: free prose.
- [x] Write the pairs in `scripts/enhancement-pass.py`. Done when: a name in one folder only, a name of another form, a strip without exactly its 8 frames, a file that is not a whole 8 bit RGB PNG with nothing else in it, two sizes in a pair, a link, an empty folder and a pass on `movement` or `both` without a strip are each refused with exit 2 before a reviewer starts, and a test reads the pictures the reviewer was given and finds them byte for byte under neutral names. Cheaper substitute: trusting the folders.
- [x] Run the reviewer in `scripts/enhancement-pass.py` through `run` of `scripts/review-dispatch.py`, which bounds its time and output and ends its whole tree, with that scratch folder as its working folder, read only, with the pin's CLI, model and effort of the `--writer`. Done when: `python3 scripts/enhancement-pass.py --writer claude --saver drift --painter cpu --pass 1 --subject detail --from <commit> --before <dir> --after <dir>` runs a try and exits 0 when it counts and 1 when it does not, a broken pin exits 2 with the pin's own words, a reviewer whose CLI cannot take pictures is refused, and a reviewer that hangs with a child leaves no process; a `--from` that `HEAD` does not build on, one that reaches back into a pass that counts, and pictures that were judged before, known by their pixels under any name, are each refused, and so is a pass whose pictures all look the same before and after. Cheaper substitute: a hand-run command.
- [x] Work out the verdict in `scripts/enhancement-pass.py`. Done when: tests give both orders, mixed preferences, all equal, and one pair worse among better ones, and a pair whose pixels are the same is equal whatever is said of it, and get `better`, `better`, `equal` and `worse`; and a failing exit, an empty reply, a missing pair, a pair twice, a gap unanswered, a missing `NEW GAPS:` or `END` and an unknown word are each `unavailable`. Cheaper substitute: the reviewer's own word.
- [x] Write the record in `scripts/enhancement-pass.py`: `docs/enhancements/<saver>/<painter>-pass-<n>-try-<k>/` with `record.json` (writer, subject, gaps it means to close, the commits between `--from` and `HEAD`, seed, order, reviewer, model, effort, reply whole, verdict) and the pictures. Done when: the folder is written beside its place and renamed as one, a leftover of a stopped run is taken away by the next, a second run on the same saver is refused while the first or its reviewer lives, whatever temporary folder it uses, and `--status` works each record out again from its reply, seed and pictures, and refuses one that is cut, changed, or has a picture missing or damaged (each picture has its SHA-256 in the record). Cheaper substitute: the commit message alone.
- [x] Count in `scripts/enhancement-pass.py --status [--saver <s>] [--painter <p>]`. Done when: for each painter asked for it prints the counted passes, the tries that did not count, each open gap with its number, and one of `needs 3`, `clean`, `extra <k> of 5`, `file` or `filed`, and exits 0 only when all are `clean` or `filed`; tests show that a gap a later reply does not mention stays open, that a counted pass cannot be run again, that pass 5 is refused before pass 4, that a ninth pass is refused, that a ninth failed try of pass 1 still leaves `needs 3` and pass 1 to run, that every third such try exits 3 and the painter can still be finished, that an extra pass is spent after three, and that three without a verdict exit 3. Cheaper substitute: counting files by hand.
- [x] File what is left: when `--status` prints `file`, the runner adds one section a gap through the `add-todo` skill, whose title ends in the gap's name `(<saver> <painter> gap <n>)`, and names it with `--filed <n> "D01 T03 §<m>"`. Done when: the script accepts only a section that the graph resolves and whose title ends so, writes it to `docs/enhancements/<saver>/<painter>-filed.json`, looks at each such section again at every `--status` and opens the gap when it is gone, withdrawn or renamed, keeps the filing that was there when writing the new one fails, and takes the same command again after it, prints for each unfiled gap the section that already bears its name if there is one, and prints `filed` only when every open gap has its section. `filed` lets the painter's section be stamped; the saver is called done only when those sections are stamped too, which `--status` says in words. Cheaper substitute: a note in `todo/findings.md`.
- [x] Test the script in `tests/scripts/test_enhancement_pass.py` with a stand-in reviewer started as a real process. Done when: every "Done when" above that names a test has one, each fails when its branch is removed, and after ten tries no file under the receipts folder of `todo/plan.json` has changed and `.conclave/reviewers.toml` is byte for byte the same. Cheaper substitute: one happy path.
- [x] Name the passes in `docs/unattended-prompt.md` and `docs/todo-workflow.md`. Done when: both say that the section that owns a painter's passes is not done until `python3 scripts/enhancement-pass.py --status` prints `clean` or `filed` for that saver and painter, that the passes are not review passes, and that the runner never waits for the operator on them. Cheaper substitute: this section alone.
- [x] Add the same sentence to the `process-todo-section` skill in `.claude/skills/`, `.agents/skills/` and `.codex/skills/`, all three together. Done when: the three files are equal where they were equal before and `sh scripts/hooks/pre-commit` accepts them. Cheaper substitute: one copy.
- [x] Put the table of owners in `scripts/enhancement-pass.py` and one item in each owning section of the table above that has none. Done when: a test resolves each owner in the TODO graph and finds the script's command in its text, and fails when an owner is stamped while its painter is neither `clean` nor `filed`, shown with a planted one, no stamped section is edited, and every open section of this file that spoke of the passes names their owner. Cheaper substitute: this section's table alone.
- [x] Run one pass for real and keep it: on the dive's page, whose frames exist, as `--saver drift --painter gpu --pass 1 --trial`, which writes to `docs/enhancements/trial/` and counts for no painter. Done when: its record holds a reply of the pinned reviewer to pairs of today's frames against a small improvement or a planted harm, the verdict the script works out is the one the pictures were made to give, and `--status` still prints `needs 3` for Drift. Cheaper substitute: the stand-in alone.
- [x] Commit: `workflow: detail and movement passes on every saver`

**Test checkpoint:** `python3 -m unittest tests/scripts/test_enhancement_pass.py` passes and each test fails when its branch is removed, `python3 scripts/review_pin.py --check` is unchanged, `python3 scripts/todo-graph.py validate` passes, and the real trial's record, read again by the script, gives the verdict it holds.

> **Verified:** 2026-12-23 | §32 | 33d5c5c73553dd39c93742147372a514f1d266e8
> **Review:** `docs/reviews/d01-t03-s32.json`

## 33. Living star clouds proved in the design page

> **Started:** 2026-12-24T02:09Z

The operator asked of Starfield on 2026-12-20, after §12, for "realistic clouds that don't look like cotton". The living star clouds are in `design/screensavers.html` since 2026-12-21, behind `starLive` (0 in the page, 1 with `#living` or the L key), and `design/SPEC.md` "The living star clouds" is their contract. They were drawn and measured from the page's own script and shaders on Mesa llvmpipe, never in a browser, and their pictures in `docs/design-log/starfield-living/` are mockups, not reference frames. This section draws the page in Chromium, proves what the design log claims and writes the reference frames the painters are held to. §12 stays as it is: its clouds are the approved picture at strength 0.

The detail and movement passes of §32 on Starfield belong to the last section that changes each painter's picture: §49 for the CPU painter and §50 for the GPU painter. This section is done when its own picture matches.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Starfield", "The living star clouds" and "Pixel acceptance", `design/frames/`, `docs/design-log/starfield-living/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox, checked through headless Chromium's software renderer on Linux, WSL and Windows; `variant` compiles a second source under the approved names `cloudnoise`, `clouds`, `cloudmix` and `star`, so a failed living source must fail the check and never draw the approved clouds in silence; a 128 x 128 x 128 RGBA8 volume with eight mip levels made by `generateMipmap`, whose filter a renderer may choose; local arrays indexed by a variable and a `continue` inside the march loop, which strict compilers must take; a lost and restored context, after which `nebulaNoise` is rebuilt; concurrent or interrupted writes of reference frames; `STATES` and its 22 frames are not touched.

**Added by the plan review of 2026-12-24** to the threats: a browser without float render targets, where the cloud layer and the composition are `RGBA8` and clip what is brighter than 1; the levels of `nebulaNoise`, which are rebuilt with it after a lost context.

**Corrected 2026-12-24:** `D01 T03 §21` found that one page can give two pictures in Chromium's software renderer and in Mesa. So all four states are measured in Chromium and in Firefox against their mockups before a frame is written, and the references are drawn in the browser that comes closest, named in `IN_FIREFOX` of `design/check_preview.py` when that is Firefox. `--write` refuses a picture that is not the approved one and a page that did not draw the living clouds. Only what the page itself causes is changed in the page, and the other living states must not change. The rule for a state that stays outside `LIMITS` is that of `design/SPEC.md` "Pixel acceptance", which names Drift and Aurora today: Starfield joins it in words and in `HELD` only if a state needs it, after the reviewer saw both pictures without names and called neither worse. The checkpoint counted four states of Drift, which has sixteen.

**Corrected 2026-12-24:** the bounds of the item on the clouds that hold still, 1.5 steps and 6, are kept and asked of the page where the volume's filter is exact, which is Chromium at 3, 688 and 3300 seconds. Mesa's software renderer takes values between the volume's points in coarse steps, which adds a flicker that is not the page's: 7.4 at the 99th percentile in Firefox at 3300 seconds, and 3.1, equal to Chromium, with the same page's filter written out in the shader. A test proves that and holds Firefox to one and a half times what was measured. Whether 8 bits of a real card's filter are enough belongs to §50, which draws on one.

**Build order:**

1. Draw the page at both strengths in `design/check_preview.py`. Done when: strength 0 passes the approved frames and strength 1 draws without a WebGL error.
2. Write the living frames and their tests. Done when: `tests/test_starfield_living.py` fails with the living code switched off.

- [x] Draw the approved states with the page as it is in `design/check_preview.py`. Done when: `python3 design/check_preview.py --savers starfield` exits 0 with `LIMITS` unchanged, `gl.getError()` is 0 and `python3 -m unittest tests.test_starfield_clouds` passes. Cheaper substitute: the Mesa numbers of `docs/design-log.md`.
- [x] Add `starfield-living-3`, `starfield-living-38`, `starfield-living-140` and `starfield-living-3300` to `LIVING` in `design/check_preview.py`, each `("starfield", t, "starLive=1")`, kept in `design/frames/living/`. Done when: `STATES` still has 22 entries and `--living --savers starfield` reads and writes only these four. Cheaper substitute: four more entries in `STATES`.
- [x] Refuse a page that did not draw the living clouds in `draw` of `design/check_preview.py`, through `RAN`. Done when: with `starLive` left at 0, or with `starfieldLive` not called, `--living --write --savers starfield` exits with the state's name and every reference is byte for byte as before, and at strength 1 the four programs `cloudnoise`, `clouds`, `cloudmix` and `star` have run in their living source. Cheaper substitute: a look at the pictures.
- [x] Hold what `--write` has drawn to the mockups of `docs/design-log/starfield-living/`, through `APPROVED` in `design/check_preview.py`. Done when: a state outside its own bound, which is `LIMITS["starfield"]` or one and a half times what `HELD` says was measured, exits with its name and its numbers and leaves every reference as it was; a test with a planted `HELD` entry writes a frame inside that bound and refuses one beyond it; and another moment is refused in both cases. Cheaper substitute: a comparison after the write.
- [x] Choose the browser by measurement in `design/check_preview.py`. Done when: all four states are drawn in Chromium and in Firefox at strength 1, the browser with the smaller worst mean against the mockups draws all four, both sets of numbers are in `docs/design-log.md`, and `tests/test_starfield_living.py` proves that Starfield's states open the browser the table names. Cheaper substitute: the browser that is already there.
- [x] Write the living frames with `python3 design/check_preview.py --living --write --savers starfield`. Done when: four 960 x 540 PNGs are in `design/frames/living/`, written whole or not at all, and `python3 design/check_preview.py --living` passes with every planted difference caught. Cheaper substitute: copying the mockups.
- [x] Compare each living frame with its mockup in `tests/test_starfield_living.py`, using `compare("starfield", ...)`. Done when: the four frames are inside `LIMITS["starfield"]` of the pictures of the same names in `docs/design-log/starfield-living/`, or held by `HELD` with what was measured and both pictures in `docs/design-log.md`. Cheaper substitute: a raised limit.
- [x] Prove in `tests/test_starfield_living.py` that strength 1 is not the approved Starfield. Done when: at 3, 38 and 140 seconds at least 90 percent of the pixels differ from strength 0 by more than 2 steps (Mesa measured 99.3, 98.9 and 98.1 at 960 x 540), and the test fails when `starfieldLive` is not called. Cheaper substitute: a test that cannot fail.
- [x] Prove in `tests/test_starfield_living.py` that a failed living source is loud. Done when: with each of the living `cloudnoise`, `clouds`, `cloudmix` and `star` made invalid in turn, and the living star's vertex stage too, the page reports the compile error, `--write` exits and leaves every reference as it was, and no approved program is drawn in its place. Cheaper substitute: reading `variant`.
- [x] Prove the four living programs in `tests/test_starfield_living.py`. Done when: after a living frame `programs` holds exactly `cloudnoise~live`, `clouds~live`, `cloudmix~live` and `star~live` as variants, each with a source unlike the approved one's, and a page that lost one of them is refused. (`tests/test_shaders.py` counts the 24 names already.) Cheaper substitute: that count.
- [x] Prove the volume in `tests/test_starfield_living.py`. Done when: each of the 128 layers the page draws, read back, is within one step of `volume()` of `tools/nebula_volume.py` on every value, `python3 tools/nebula_volume.py` prints the SHA-256 it records, and each face of the volume continues its opposite face (the mean step across the seam is at most 1.5 times the mean step between neighbouring layers inside). Each of the levels 1 to 7 is there: read back, its mean is within 2 steps of the base's and its spread falls from level to level, and the texture is read trilinearly and repeats on all three axes. The same holds after a lost and restored context. No bytes are asked of the levels, which a renderer may make in its own way. Cheaper substitute: one layer.
- [x] Prove in `tests/test_starfield_living.py` that the stars lead. Done when: in 60 frames a minute apart (0 to 3540 seconds, 480 x 270) the share of the cloud layer with alpha over 0.90 is at least 0.50 in every frame (Mesa measured 0.68 at the least, at 3300 seconds, and 0.86 on average), and with the stars inside the clouds removed from a copy of `NEBULA_FS` the brightest pixel of the layer is under the brightest star's in every frame. Cheaper substitute: three pictures.
- [x] Prove in `tests/test_starfield_living.py` that the clouds hold still. Done when: on the cloud layer alone at 1920 x 1080, over three frames 1/60 second apart at 3, 688 and 3300 seconds, the mean second difference is at most 1.5 steps and its 99th percentile at most 6 (Mesa measured 0.8, 0.8, 1.0 and 3.3, 3.0, 4.3), and the test fails when `lod` returns 0. Cheaper substitute: watching it.
- [x] Prove in `tests/test_starfield_living.py` that the stars inside the clouds are round. Done when: at 480 x 270, 960 x 540 and 1920 x 1080 at 140 seconds the brightest star of the cloud layer has second moments across and down within a fifth of each other, and the test fails when `w` is `t * .0022` alone. Cheaper substitute: the larger size alone.
- [x] Prove the cost at strength 1 in `tests/test_starfield_living.py`, with `gl.readPixels` as the clock. Done when: a frame at 1920 x 1080 at 3, 38 and 140 seconds takes at most 3.3 times the approved Starfield's in the same session (Mesa llvmpipe measured 716 ms against 240 ms, 761 against 267 and 673 against 269), and each pair is recorded. Cheaper substitute: one time without the approved frame beside it.
- [x] Lose and restore the context at strength 1 in `tests/test_starfield_living.py`. Done when: after `WEBGL_lose_context` and its restore the 38 second state equals the one before inside `LIMITS["starfield"]`. Cheaper substitute: a reload.
- [x] Prove the ways in and back in `tests/test_starfield_living.py`. Done when: the page opened plainly draws `starfield-38` inside `LIMITS["starfield"]`, the page opened with `#living` draws `starfield-living-38`, and there L gives the approved frame, L again the living one, and L on the plain page the living one, each compared with its reference. Cheaper substitute: setting `starLive` by hand.
- [x] Draw strength 1 without float render targets in `tests/test_starfield_living.py`. Done when: `HDR` is true on the first page and false on the second, whose cloud layer is `RGBA8`, the four states draw there with zero WebGL errors, and each stays nearer to the float picture than to the approved Starfield; the loss is recorded in `docs/design-log.md` beside the approved clouds' own. Cheaper substitute: the float path alone.
- [x] Draw the living star clouds in Firefox in `tests/test_starfield_living.py`. Done when: all four states draw in both browsers with zero WebGL errors, each differs from strength 0 in the same browser as the item above asks, and in the browser that does not draw the references too each is inside `LIMITS["starfield"]` of its mockup or inside one and a half times what is written down in the test as measured there, and such a wider bound is written down only after the cause was looked for and the reviewer, shown both pictures without names, found nothing missing, misplaced or worse; the same test shows that the bound refuses another moment and the picture at strength 0. Cheaper substitute: one browser alone.
- [x] Put the browser's numbers beside the Mesa ones in `docs/design-log.md`. Done when: the entry "Living star clouds for Starfield" names the browser, its renderer and each number above. Cheaper substitute: a sentence.
- [x] Say in `design/SPEC.md` "The living star clouds" and "Pixel acceptance" what the browsers measured, the four states, their browser and `--savers starfield`. Done when: neither passage calls the living clouds unproved in a browser. Cheaper substitute: the script's help text.
- [x] Commit: `design: living star clouds proved in the page`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 design/check_preview.py --living` exits 0 with Starfield's four and every living state that was there before, `python3 -m unittest tests.test_starfield_clouds tests.test_shaders` passes, and `python3 -m unittest tests.test_starfield_living` passes and fails when `starLive` is forced to 0 in `design/screensavers.html`.

> **Verified:** 2026-12-24 | §33 | 537a78afb9d42e97fd720aadfd73cfaded409c46
> **Review:** `docs/reviews/d01-t03-s33.json`

## 34. Living star clouds in the CPU painter

The CPU painter marches the approved clouds in `engine/clouds.c` from `engine/cloud_volume.h`, the table `tools/starfield_tables.py` bakes for its sampler. This section draws the living clouds of `design/SPEC.md` "The living star clouds" beside them: the clouds placed by `lamp`, their shape, strands, torn edge and lanes, the light of the star inside, the stars inside themselves, the far sky and the reddening of far stars. The volume comes from `tools/nebula_volume.py`, which bakes the page's own 128 x 128 x 128 volume without a graphics card and checks it against the SHA-256 it records. The table the painter reads from it is not made yet, on purpose: its size, its levels and its packing belong to the fixed-point sampler written here, as the approved table's 32 cubed projection, gradients and occupancy bytes belong to the approved one. The approved painter and its table stay as they are.

What the contract does not let the painter change: where the clouds are (`hk`, `lamp`, the sizes and kinds), the colours, and the rule that a lookup is never finer than its step. What it may change, because the CPU painter of Starfield is held to tiles and not to pixels (`design/SPEC.md` "Pixel acceptance"): the number of steps, the size of the table, and the size of the layer.

The detail and movement passes of §32 on Starfield belong to the last section that changes each painter's picture: §49 for the CPU painter and §50 for the GPU painter. This section is done when its own picture matches.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Starfield", "The living star clouds" and "Pixel acceptance", `design/frames/` and the living frames of §33.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape; seeds and settings are any bytes; the flight runs for days, so `k` grows without bound and `hk` must wrap as 32 bits without sign exactly as the page's does; the generated table is megabytes of source, so it is built by its tool alone and two machines must build the same bytes; a march of up to 128 steps with three more towards the star at each lit step, on every pixel of the layer, on one thread.

**Build order:**

1. Prove the volume and bake the painter's table from it. Done when: a test rebuilds both and compares bytes.
2. Place the clouds and march one ray in fixed point. Done when: it agrees with a double-precision copy of `NEBULA_FS`.
3. Paint the frame. Done when: the CPU frame passes the living frames of §33 in tile mode.

- [ ] Rebuild the volume in `tests/test_engine.py` with `python3 tools/nebula_volume.py`. Done when: it prints `b85b3a348c1aef96254be1517628c9051d31e77ccc1695519e53d2e7cf6e9f55` and exits 0. Cheaper substitute: trusting the recorded number.
- [ ] Write `tools/nebula_tables.py`, which bakes `engine/nebula_volume.h` from `volume()` of `tools/nebula_volume.py`, with the levels the sampler reads and a first line that says how to regenerate it. Done when: two runs give the same bytes, and at 10,000 seeded points and levels 0 to 4 the fixed-point sampler in `tests/starfield_tests.c` is within 3 steps of 255 of a double-precision trilinear lookup of the box-filtered volume. Cheaper substitute: the approved table.
- [ ] Add `nebula_hash` and `nebula_lamp` to `engine/clouds.c`: `hk` in 32 bits without sign and `lamp(k)` in Q16, with the cloud's size, kind and hue. Done when: for `k` from 0 to 9,999 and at 100 seeded values up to 2^31 the hash equals the page's exactly, the kind is exact, and place, strength, size and hue are within 0.002 of a double-precision copy in `tests/starfield_tests.c`. Cheaper substitute: none.
- [ ] Add `nebula_body` to `engine/clouds.c`: the warp, `room`, `bank`, `env` and `base` of the contract's "Shape", read at the level of its step. Done when: at 5,000 seeded points it is within 0.02 of the double-precision copy and is 0 wherever the copy is. Cheaper substitute: the approved `base`.
- [ ] Add `nebula_ray` to `engine/clouds.c`, returning a `haze` as `cloud_ray` does: the march, the stride through empty space, the strands, the torn edge, the lanes, the three steps towards the star and the two kinds of cloud. Done when: for 2,000 seeded rays at 3, 38, 140 and 3300 seconds the light is within 8 percent, or 0.004 where it is dimmer, and the alpha within 0.03 of the double-precision copy of `NEBULA_FS` in `tests/starfield_probe.c`. Cheaper substitute: a third of the steps without the measure.
- [ ] Add the stars inside the clouds to `nebula_ray` in `engine/clouds.c`: the star and its three young stars, never narrower than a pixel of the layer, dimmed by the gas in front. Done when: at 140 seconds the four lights of the scattering cloud are within 2 pixels and 15 percent of the page's at 1920 x 1080, and round at 480 x 270 by the measure of §33. Cheaper substitute: no stars inside.
- [ ] Paint the far sky in `engine/starfield.c`: the darker sky, the band, the rift, the knots and the grain of the contract's "The far sky", with the layer read through the 3 x 3 tent. Done when: at 216 seconds each of the 16 x 9 tiles whose layer alpha is over 0.99 throughout is within 2 steps of the living page's. Cheaper substitute: the approved sky.
- [ ] Redden far stars behind the layer in `engine/starfield.c`. Done when: a star drawn through alpha 0.5 has 0.5, 0.43 and 0.3625 of its red, green and blue, within 2 percent. Cheaper substitute: an even dimming.
- [ ] Add `starfield_living_ops` in `engine/starfield.c` and `engine/starfield.h`, chosen by the player in `src/saver.c`. Done when: `im_engine_render`, `starfield_render` and `starfield_ops` equal the approved frames byte for byte and the player draws the living clouds. Cheaper substitute: replacing the approved painter.
- [ ] Add the living states to `tools/check_frames.py` as a living set beside Silk's, Aurora's and Drift's. Done when: the CPU's `starfield-living-3`, `-38`, `-140` and `-3300` pass the frames of §33 in tile mode, 16 x 9 tiles within 12 steps, or each difference is recorded with both pictures in `docs/design-log.md`. Cheaper substitute: the approved states alone.
- [ ] Measure the open sky of the CPU painter in `tests/starfield_tests.c`. Done when: in 60 frames a minute apart at 480 x 270 at least half the layer has alpha over 0.90. Cheaper substitute: three pictures.
- [ ] Record the cost in `docs/design-log.md` with `tools/measure_starfield.c`. Done when: the entry "Living star clouds for Starfield" gives the frame time at 1920 x 1080 beside the approved painter's at 3, 38 and 140 seconds, and the program's size with and without `engine/nebula_volume.h`. Cheaper substitute: a sentence.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `starfield: living star clouds in the CPU painter`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, `python3 tools/check_frames.py` passes the 22 approved states and the living set, and the new tests in `tests/starfield_tests.c` fail when `nebula_lamp`, `nebula_body` or `nebula_ray` falls back to the approved function.

## 35. Living star clouds on the GPU

The living star clouds of `design/SPEC.md` "The living star clouds" in the GPU painter: the second sources of the page's `cloudnoise`, `clouds`, `cloudmix` and `star` (`makeNebulaNoise`, `NEBULA_FS`, `NEBMIX_FS`, `LIVESTAR_FS`), ported to `src/gpu/cloudnoise.hlsl`, `src/gpu/clouds.hlsl`, `src/gpu/cloudmix.hlsl` and the star shader of D01 T02 §6 as a branch on the strength. Strength 0 is the approved picture. The page adds no program for it, so `tools/build_shaders.py` keeps its entry points. §9's item "Let a near star light the cloud it passes" is met by the stars inside these clouds; §9 builds its route on them and does not add a second light.

The cost is the open question, and it is required work here, not a note. In software the living frame took 2.5 to 3.0 times the approved one (`docs/design-log.md`), and nobody has timed it on a graphics card. The budget below is the planner's, not the operator's: the saver has to hold 60 frames a second on his RTX 2060 with room to spare. Where it does not, the march is tuned before anything else is touched: a longer stride through empty space, then fewer and longer steps (which the rule that a lookup is never finer than its step keeps free of shimmer), never the clouds' places, colours or light.

The detail and movement passes of §32 on Starfield belong to the last section that changes each painter's picture: §49 for the CPU painter and §50 for the GPU painter. This section is done when its own picture matches.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Starfield", "The living star clouds" and "Pixel acceptance", `design/frames/` and the living frames of §33.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call, after which the volume and its mip levels are made again; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; a 128 x 128 x 128 volume with mip levels needs `GenerateMips` on a 3D texture, which a 10_0 level card may refuse, so the levels are then drawn layer by layer; a loop of 128 steps with a nested loop of three and dynamic indexing of small arrays, which the compiler must not unroll into a shader too long to load; cards far slower than the operator's.

**Build order:**

1. Make the volume on the card. Done when: each layer equals the tool's.
2. Port the three living sources. Done when: `python3 tools/build_shaders.py --shader cloudnoise clouds cloudmix` compiles them.
3. Hold both pictures and the frame time. Done when: strength 0 passes the approved frames, strength 1 the living ones, and the budget is met or the tuning recorded.

- [ ] Make the 128 x 128 x 128 volume with its mip levels on the card in `src/gpu/clouds.c`, by the living branch of `src/gpu/cloudnoise.hlsl`. Done when: each of the 128 layers read back is within one step of `volume()` of `tools/nebula_volume.py`, and level 1 is within 2 steps of its 2 x 2 x 2 box filter. Cheaper substitute: the approved volume.
- [ ] Port `NEBULA_FS` to the living branch of `src/gpu/clouds.hlsl`: `hk` in `uint`, `lamp`, `bank`, `lod`, `body`, the march and the stars inside. Done when: it compiles for `ps_5_0` and, for 2,000 seeded pixels at 3, 38, 140 and 3300 seconds, the layer is within 4 percent of the light and 0.02 of the alpha of the page's. Cheaper substitute: the approved fragment stage on the new volume.
- [ ] Port `NEBMIX_FS` to the living branch of `src/gpu/cloudmix.hlsl` and `LIVESTAR_FS` to the star shader of D01 T02 §6. Done when: the 216 second state is inside `LIMITS["starfield"]` of the living page's, and a star behind alpha 0.5 is dimmed and reddened as §34 says. Cheaper substitute: the approved sky and stars.
- [ ] Pass the strength and the layer's height in the constants of the cloud draw in `src/gpu/clouds.c`. Done when: switching strength changes no buffer and the stars inside the clouds are round at 960 x 540 by the measure of §33. Cheaper substitute: a restart.
- [ ] Time the living frame on the operator's RTX 2060 in `tests/test_windows.py`, with a timestamp query around the cloud pass and around the frame, over 600 frames from 3, 688 and 3300 seconds. Done when: at 1920 x 1080 and at 3840 x 2160 the frame's 99th percentile is at most 11 ms, each number is recorded in `docs/design-log.md` beside the approved Starfield's on the same card, and `design/SPEC.md` "The living star clouds" no longer says the cost is not timed. Cheaper substitute: a frame counter.
- [ ] Tune the march in `src/gpu/clouds.hlsl` and in `design/screensavers.html` together if the budget is missed: first the stride through empty space, then the step count and `ds`. Done when: the budget is met, the tests of §33 for steadiness, open sky and the four living frames still pass with the page and the shader changed alike, and the change is in `design/SPEC.md` "The march". Cheaper substitute: half the frame rate.
- [ ] Prove both strengths in the GPU's frame check. Done when: `starfield-3`, `-38` and `-140` pass at strength 0 and the four living states of §33 at strength 1. Cheaper substitute: strength 1 alone.
- [ ] Measure the open sky over an hour at strength 1 in `tests/test_windows.py`. Done when: in one frame a second at least half the layer has alpha over 0.90. Cheaper substitute: three pictures.
- [ ] Commit: `starfield: living star clouds on the GPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, `python3 tools/check_frames.py --gpu starfield` passes both strengths on frames drawn by the built program, and the new tests fail when their production change is reverted.

## 36. Star clouds that hold up when they pass near

The operator accepted the living star clouds on 2026-12-21 with this said to him beside the video: "a cloud that passes very close still looks smooth". He was asked whether to bring them in with the near clouds as open work or to do another pass first, and chose "Bring it in". So this section is required, not optional polish, and because it carries his words ("realistic clouds that don't look like cotton") it changes the page without asking again; if §34 or §35 is stamped by then, it is reopened.

What is wrong in the page today, with the picture `docs/design-log/starfield-living/starfield-living-688-near-cloud.png`:

- Nothing in the gas is finer than the step that reads it, so the strands of a cloud nearer than about 8 units are many pixels wide at 1920 x 1080. A far cloud has strands and a torn edge; the same cloud near is broad smooth folds. Measured as the mean step between neighbouring pixels of the luminance over the mean luminance, in a 320 x 240 box, with every pixel within 4 of one brighter than 120 left out: 0.0168 in the near cloud (box at (100, 240) of that picture) against 0.0249 in the far scattering cloud (box at (300, 200) of `starfield-living-140-blue-cloud.png`) and 0.0200 in the glowing one (box at (560, 300) of `starfield-living-3-glowing-cloud.png`). The measure compares a living cloud near with a living cloud far and nothing else: the approved lumps score 0.0375 on it only because they are dark.
- A near scattering cloud is the brightest and flattest thing in the frame: its blue is one tone across hundreds of pixels.
- The stars inside the clouds are drawn in the half-size layer, so at 1920 x 1080 their discs are about twice as wide as the other stars' and softer.
- A cloud fades in from nothing between 24 and 15 units ahead, in the middle of the view, where a real cloud would be seen from far off as a small dim patch that grows.
- A cloud that the camera passes fades out between 9.5 and 3.6 units instead of sweeping past the edge of the view.

The detail and movement passes of §32 on Starfield belong to the last section that changes each painter's picture: §49 for the CPU painter and §50 for the GPU painter. This section is done when its own picture matches. This section's changes may be the work of one of them, and it is still not a review pass.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Starfield", "The living star clouds" and "Pixel acceptance", `docs/design-log/starfield-living/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00; the approved picture at strength 0 and the tests that hold it must not change; finer strands are read by finer steps or they shimmer, so the steadiness measure of §33 holds after every change; the cost limit of §33 holds, and §35's budget on the card once it is measured; "The clouds are too much and overwhelming" holds, so a cloud seen from farther off or kept in sight longer may not take the open sky under a half or outshine the stars.

**Build order:**

1. Write the measure as a test. Done when: it gives the numbers above.
2. Give the near gas finer structure. Done when: the near cloud scores as the far one does and holds still.
3. Mend how a cloud arrives, passes and carries its stars. Done when: the pictures show it and the sky is still open.

- [ ] Add `near_detail(picture, box)` to `tests/test_starfield_living.py`: the mean absolute step between neighbouring pixels of the luminance, across and down, over the mean luminance, leaving out every pixel within 4 of one brighter than 120. Done when: on the three boxes above it gives 0.0168, 0.0249 and 0.0200 to within 0.001. Cheaper substitute: judging by eye.
- [ ] Give gas nearer than 9 units finer structure in `NEBULA_FS` of `design/screensavers.html`: shorter steps there and one or two finer sizes of strand read by them, with `lod` as it is. Done when: `near_detail` of the near cloud at 688 seconds is at least 0.025, the steadiness and cost tests of §33 pass, and a clip of the pass from 680 to 695 seconds at 1920 x 1080 shows no shimmer. Cheaper substitute: a lower floor.
- [ ] Give a near scattering cloud depth of tone in `NEBULA_FS`: its own shadow and its lanes read across it, not one blue. Done when: in the near box at 688 seconds the darkest tenth of the cloud's pixels is under half the light of the brightest tenth. Cheaper substitute: dimming it.
- [ ] Keep the heart of a glowing cloud from burning out in `NEBULA_FS`: the red cloud of `starfield-living-3300` washes out to a broad pale patch at about (890, 185), where the design check of §33 could hardly tell its own star. Done when: in the box from (840, 140) to (950, 230) of that state no pixel outside a star is within 24 steps of the star's brightest, the patch keeps its hue (its red is at least 1.3 times its green on average), and `near_detail` of the box is no lower than before. Cheaper substitute: dimming the whole cloud.
- [ ] Draw the stars inside the clouds at the frame's own size in `design/screensavers.html`: the cloud layer carries what a star needs to be dimmed by the gas in front of it, and the lights are added where the frame is put together. Done when: at 1920 x 1080 a star inside a cloud is no wider than a star of the `star` program of the same light, by their second moments, and the roundness test of §33 passes. Cheaper substitute: the half-size discs.
- [ ] Let a cloud be seen from far off in `NEBULA_FS`: in sight from 40 units as a small dim patch, with the march's reach and the `lamp` window grown to match. Done when: over an hour no cloud's light rises by more than 2 steps of 255 in a second at its first sight, the open sky test of §33 passes, and the cost limit holds. Cheaper substitute: the fade from 24 units.
- [ ] Let a passed cloud sweep out of the view in `NEBULA_FS`, fading only where the eye would be inside it. Done when: in a clip from 684 to 692 seconds the near cloud leaves by the frame's edge with its strands still seen, and nothing is cut by a visible plane. Cheaper substitute: the fade from 9.5 units.
- [ ] Draw the near cloud before and after as close-ups in `docs/design-log/starfield-living/` and write the entry in `docs/design-log.md` with the `near_detail` numbers. Done when: the pairs and the numbers are in the repository. Cheaper substitute: one picture.
- [ ] Correct `design/SPEC.md` "The living star clouds". Done when: the contract's numbers equal the page's, "Known limits" no longer lists what this section mended, and §34 and §35 are named as reopened if they were stamped. Cheaper substitute: the page alone.
- [ ] Commit: `design: star clouds that hold up near`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 -m unittest tests.test_starfield_clouds tests.test_shaders` passes untouched, `tests/test_starfield_living.py` holds `near_detail` of the near cloud at or over 0.025 and fails when the finer strands are removed, and the pinned reviewer, shown the near cloud before and after without captions, calls the after better (§32).

## 37. Living rain proved in the design page

> **Started:** 2026-12-24T03:00Z

The operator approved Glyphfall as it is and named nothing wrong with it. On 2026-12-20 he asked for the planner's "own enhancements, fixes, and improvements" on every saver, saw the living rain beside the approved one as a video on 2026-12-21 and said "Bring it in". It is in `design/screensavers.html` since then, behind `glyphLive` (0 in the page, 1 with `#living` or the L key), and `design/SPEC.md` "The living rain" is its contract. It was drawn and measured from the page's own script and shader on Mesa llvmpipe, never in a browser, with the sign atlas taken from `engine/signs.h` because that replay cannot draw text, and its pictures in `docs/design-log/glyphfall-living/` are mockups, not reference frames. This section draws the page in Chromium, proves what the design log claims and writes the reference frames the painters are held to.

The detail and movement passes of §32 on Glyphfall belong to the last section that changes each painter's picture: §38 for the CPU painter and §39 for the GPU painter. This section is done when its own picture matches.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Glyphfall", "The living rain" and "Pixel acceptance", `design/frames/`, `docs/design-log/glyphfall-living/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox, checked through headless Chromium's software renderer on Linux, WSL and Windows; `variant` compiles a second source under the approved name `rain`, so a failed living source must fail the check and never draw the approved rain in silence; the atlas is a canvas drawn with two embedded faces, and a frame written before both have loaded holds another face's signs; the halo reads mip level 3.7, made by `generateMipmap`, whose filter a renderer may choose; `colour` stays set between states drawn by one page, so a blue state drawn after the green one is green unless the colour is set back (the Mesa replay made this mistake once); a saver time of days, where a 32-bit `t` steps and `tip` turns coarse, as in the approved rain; a browser without float render targets, where the rain is drawn into `RGBA8` and clips what is brighter than 1; a lost and restored context, after which `glyphs` is drawn again; concurrent or interrupted writes of reference frames.

**Added by the plan review of 2026-12-24** to the threats: a colour that the browser kept and that is refused, missing or no colour at all.

**Corrected 2026-12-24:** `D01 T03 §21` found that one page can give two pictures in Chromium's software renderer and in Mesa, and the plan reviews of §21 and §33 named what a proof of a living look has to hold. So all six states are measured in both browsers against their mockups before a frame is written, `--write` refuses a picture that is not the approved one and a page that did not draw the living rain, and the ways in and back, a page without float targets, a broken vertex and pixel stage and a second bound for the browser that does not draw the references are items below. The rule for a state that stays outside `LIMITS` is that of `design/SPEC.md` "Pixel acceptance", which names Drift and Aurora today: this saver joins it in words and in `HELD` only if a state needs it, after the reviewer saw both pictures without names and called neither worse. The other living states must not change, and only what the page itself causes is changed in the page.

**Corrected 2026-12-24, two measures:** In the whole picture a gap whose light is not multiplied loses at most 0.69 of it in one step in the browser, because the sheets behind and the glow of its neighbours stay. So the measure of the item on switching off is shown to work by the approved rain, and the gaps are asked once more by themselves, on the front sheet alone, where a light that is not multiplied does switch off. The limit of 2.6 times in the item on the cost was made from Mesa's numbers and holds for Mesa, which is Firefox here; Chromium's are recorded beside it.

**Build order:**

1. Draw the page at both strengths in `design/check_preview.py`. Done when: strength 0 passes the approved frames and strength 1 draws without a WebGL error.
2. Write the living frames and their tests. Done when: `tests/test_glyphfall_living.py` fails with the living code switched off.

- [x] Draw the approved states with the page as it is in `design/check_preview.py`. Done when: `python3 design/check_preview.py --savers glyphfall` exits 0 with `LIMITS` unchanged and `gl.getError()` is 0. Cheaper substitute: the Mesa numbers of `docs/design-log.md`.
- [x] Add six states to `LIVING` in `design/check_preview.py`, kept in `design/frames/living/`: `glyphfall-living-3`, `-38`, `-140`, `-430-thin` and `-507-heavy`, each `("glyphfall", t, "glyphLive=1;colour='#248cff'")`, and `glyphfall-living-38-green` with `"glyphLive=1;colour='#3ddc84'"`. Done when: `STATES` still has 22 entries, `--living --savers glyphfall` reads and writes only these six, and each blue state is blue whatever state was drawn before it. Cheaper substitute: six more entries in `STATES`.
- [x] Refuse a page that did not draw the living rain in `draw` of `design/check_preview.py`, through `RAN`. Done when: with `glyphLive` left at 0, or with `glyphfallLive` not called, `--living --write --savers glyphfall` exits with the state's name and every reference is byte for byte as before. Cheaper substitute: a look at the pictures.
- [x] Hold what `--write` has drawn to the mockups of `docs/design-log/glyphfall-living/`, through `APPROVED` in `design/check_preview.py`, which names each picture by its state. Done when: a state outside its own bound, which is `LIMITS["glyphfall"]` or one and a half times what `HELD` says was measured, exits with its name and its numbers and leaves every reference as it was; a test with a planted `HELD` entry writes a frame inside that bound and refuses one beyond it; and another moment is refused in both cases. Cheaper substitute: a comparison after the write.
- [x] Choose the browser by measurement in `design/check_preview.py`. Done when: all six states are drawn in Chromium and in Firefox at strength 1, the browser with the smaller worst mean against the mockups draws all six, both sets of numbers are in `docs/design-log.md`, and a test proves that the saver's states open the browser the table names. Cheaper substitute: the browser that is already there.
- [x] Write the living frames with `python3 design/check_preview.py --living --write --savers glyphfall`. Done when: six 960 x 540 PNGs are in `design/frames/living/`, written whole or not at all and only after `document.fonts.load` has given a loaded face for `32px Rain` and for `bold 32px RainMono` with the characters each draws; a late face is waited for, and a missing or a failed one exits and leaves every reference as it was, and `python3 design/check_preview.py --living` passes with every planted difference caught. Cheaper substitute: copying the mockups.
- [x] Compare each living frame with its mockup in `tests/test_glyphfall_living.py`, using `compare("glyphfall", ...)`. Done when: the six frames are inside `LIMITS["glyphfall"]` of the pictures of the same names in `docs/design-log/glyphfall-living/`, or held by `HELD` with what was measured and both pictures in `docs/design-log.md` (the Mesa replay of the approved rain is inside those limits of the approved frames: 1.2 percent over 2 steps and none over 8). Cheaper substitute: a raised limit.
- [x] Prove in `tests/test_glyphfall_living.py` that strength 1 is not the approved rain. Done when: at 3, 38 and 140 seconds at least 55 percent of the pixels differ from strength 0 by more than 2 steps (Mesa measured 70.1, 78.8 and 67.7 at 960 x 540), and the test fails when `glyphfallLive` is not called. Cheaper substitute: a test that cannot fail.
- [x] Prove in `tests/test_glyphfall_living.py` that a failed living source is loud. Done when: with `RAIN_FS` made invalid, with the living vertex source made invalid, and with an input that the vertex stage does not write, each in turn, the page reports the compile error, `--write` exits and leaves every reference as it was, and the approved `rain` program is not drawn in its place; and after a good living frame `programs` holds `rain~live` with a source unlike the approved one's. Cheaper substitute: reading `variant`.
- [x] Prove the showers in `tests/test_glyphfall_living.py`. Done when: over 100 moments 7 seconds apart (3 to 696 seconds, 960 x 540) the share of pixels brighter than 70 of 255 is between 0.75 and 1.25 of the same page with `shower` returning 1 at the same moment and between 0.95 and 1.10 on average (Mesa measured 0.82 to 1.18 and 1.02), the share is under 0.95 and over 1.05 at ten moments or more each, and the test fails when `shower` returns 0.6 and when it returns 1. Cheaper substitute: the two shower pictures.
- [x] Prove in `tests/test_glyphfall_living.py` that no sign switches off. Done when: over 120 frames 1/30 second apart from 124 seconds at 1920 x 1080, at most 3 cells of the front grid whose mean is over 25 of 255 lose more than three quarters of it in one step (Mesa measured 1, largest loss 0.79, where the approved rain has 23), the approved rain fails it, and on the front sheet's gaps alone it fails when a gap's light is not multiplied by `1 - smoothstep(1.5, 4.5, x)`. Cheaper substitute: watching it.
- [x] Prove in `tests/test_glyphfall_living.py` that a head tries three signs and settles. Done when: in 60 frames 1/240 second apart the newest lit cell of one chosen column shows three trial signs in their order and then the settled one from 0.54 of the step on, which is the sign strength 0 shows in that cell, the test fails with `trial` held at 0, and `design/SPEC.md` "The living rain" says 0.54 too. Cheaper substitute: the slow part of the video.
- [x] Prove a run of days in `tests/test_glyphfall_living.py`. Done when: at 1, 3 and 10 days of saver time frames 1/30 second apart still change, the heads go down and never up, and the picture has as much light as at 38 seconds within the range of the showers; or the time from which the 32 bit seconds are too coarse is recorded in `docs/design-log.md` beside the approved rain's own and filed for both painters with `add-todo`. Cheaper substitute: ten minutes.
- [x] Prove in `tests/test_glyphfall_living.py` that the rain keeps the person's colour. Done when: green and then blue are drawn on one page through the picker itself, the shown value, a reload and Reset follow, a store that refuses to keep and a stored colour that is no colour leave the page drawing blue without an error, and in `glyphfall-living-38-green` the mean of the pixels brighter than 70 of 255 has more green than red or blue, and the mean of the darkest tenth of the frame has too. Cheaper substitute: the green mockup.
- [x] Prove the cost at strength 1 in `tests/test_glyphfall_living.py`, with `gl.readPixels` as the clock. Done when: a frame at 1920 x 1080 at 3, 38 and 140 seconds takes at most 2.6 times the approved rain's in the same session in Firefox on Mesa (Mesa llvmpipe measured 0.15 to 0.16 seconds against 0.07 to 0.08), and each pair is recorded. Cheaper substitute: one time without the approved frame beside it.
- [x] Lose and restore the context at strength 1 in `tests/test_glyphfall_living.py`. Done when: after `WEBGL_lose_context` and its restore the 38 second state equals the one before inside `LIMITS["glyphfall"]`. Cheaper substitute: a reload.
- [x] Prove the ways in and back in `tests/test_glyphfall_living.py`. Done when: the page opened plainly draws `glyphfall-38` inside `LIMITS["glyphfall"]`, the page opened with `#living` draws `glyphfall-living-38`, and there L gives the approved frame, L again the living one, and L on the plain page the living one, `#second` and the S key give the same living rain, which has no second look, and L leads back from there, each compared with its reference. Cheaper substitute: setting `glyphLive` by hand.
- [x] Draw strength 1 without float render targets in `tests/test_glyphfall_living.py`. Done when: `HDR` is true on the first page and false on the second, whose rain is drawn into `RGBA8`, the six states draw there with zero WebGL errors, and each stays nearer to the float picture than to the approved rain; the loss is recorded in `docs/design-log.md` beside the approved rain's own. Cheaper substitute: the float path alone.
- [x] Draw the living rain in Firefox in `tests/test_glyphfall_living.py`. Done when: all six states draw in both browsers with zero WebGL errors, and in the browser that does not draw the references too each is inside `LIMITS["glyphfall"]` of its mockup or inside one and a half times what is written down in the test as measured there, and such a wider bound is written down only after the cause was looked for and the reviewer, shown both pictures without names, found nothing missing, misplaced or worse; the same test shows that the bound refuses another moment and the picture at strength 0. Cheaper substitute: one browser alone.
- [x] Put the browser's numbers beside the Mesa ones in `docs/design-log.md`. Done when: the entry "Living rain for Glyphfall" names the browser, its renderer and each number above. Cheaper substitute: a sentence.
- [x] Say in `design/SPEC.md` "The living rain" and "Pixel acceptance" what the browsers measured, the six states, their browser and `--savers glyphfall`. Done when: neither passage calls the living look unproved in a browser. Cheaper substitute: the script's help text.
- [x] Commit: `design: living rain proved in the page`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 design/check_preview.py --living` exits 0 with Glyphfall's six and every living state that was there before, `python3 -m unittest tests.test_shaders tests.test_signs` passes, and `python3 -m unittest tests.test_glyphfall_living` passes and fails when `glyphLive` is forced to 0 in `design/screensavers.html`.

> **Verified:** 2026-12-24 | §37 | 29fd611e00abaa80bcf9c556cbd2d38e0a8de96b
> **Review:** `docs/reviews/d01-t03-s37.json`

## 38. Living rain in the CPU painter

The CPU painter draws the approved rain in `engine/glyphfall.c`: `rain_layer` sets up each of its two sheets, `evaluate` gives a cell as a `rain_cell`, `coverage` reads the sign atlas of `engine/signs.h`, `shade` lights a pixel, and its tables come from `tools/rain_tables.py`. This section draws the living rain of `design/SPEC.md` "The living rain" beside it: three sheets and their drift, the showers, the head that tries signs and cools, the flare, the gaps that cool away, the afterimage, the halo, the shafts and the tinted dark.

The CPU painter of Glyphfall is held to `LIMITS`, pixel by pixel (`design/SPEC.md` "Pixel acceptance"), so nothing of the contract may be left out or made coarser. What the painter may choose is how `exp`, `smoothstep`, `sin` and the shower's noise are computed in fixed point, as long as each stays inside the bounds below. The showers live in `engine/shower.c`, the file §10 already names, so that §10 adds its shared run to the same code.

This section owns the detail and movement passes of Glyphfall's CPU painter (§32, `design/SPEC.md` "Enhancement passes"): once its picture matches the frames, at least three passes, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Glyphfall", "The living rain" and "Pixel acceptance", `design/frames/` and the living frames of §37.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape, where a far cell can be under 4 pixels high; seeds and settings are any bytes and the colour any 24 bits, black included, where `deep` divides by its floor of 0.001; the saver runs for days, so `head`, `cyc` and the shower's moment grow without bound and must stay exact as `head` and `turn` already are in 64 bits; `h4` of a negative number wraps as 32 bits without sign exactly as the page's does; the drift moves a sheet by fractions of a pixel a frame, which shows as shimmer unless the atlas is read with the sheet's `soft`; three sheets and three shaft columns at every pixel must not cost more than the budget below.

**Build order:**

1. Write the showers and the tables. Done when: each agrees with a double-precision copy.
2. Give every cell its living values. Done when: heads and settled signs equal the approved painter's.
3. Paint the frame. Done when: the CPU frames pass the living frames of §37 inside the limits.

- [ ] Write `shower_wave` and `shower_wet(x, at)` in `engine/shower.c` and `engine/shower.h`, in fixed point, with the painter's own `h4`. Done when: at 10,000 seeded places and moments up to 30 days `shower_wet` is within 0.002 of a double-precision copy of `shower` in `tests/glyphfall_tests.c` and never under 0.6 or over 1.2. Cheaper substitute: one strength.
- [ ] Bake the living rain's tables with `tools/rain_tables.py` into `engine/rain_tables.h`: `exp(-0.9 x)`, `exp(-0.5 x)`, `exp(-7 since)` and `exp(rem / 8)` over the ranges the contract uses, each with its step and length in a comment. Done when: two runs give the same bytes, the header still says how to regenerate it, and each table read with its lookup in `tests/glyphfall_tests.c` is within 0.0005 of the function at 10,000 seeded points. Cheaper substitute: straight lines.
- [ ] Make `rain_layer` in `engine/glyphfall.c` take a sheet number in place of `rear`: 0 the front sheet, 1 the back one, 2 the far one with size 0.40, salt 13, speed 0.45, offset `1.7 unit`, and for sheets 1 and 2 the drift `0.42 sway` and `0.70 sway`. Done when: sheets 0 and 1 with no drift give the `rain` they give today, field for field, and `sway` is within 1/64 pixel of a double-precision copy at 1,000 seeded moments up to 30 days at 1920 x 1080. Cheaper substitute: two sheets that stand still.
- [ ] Read each sheet's atlas at its `soft` in `rain_layer` and `coverage` in `engine/glyphfall.c`: 1, 1.1 and 1.3 pixels wide, with the place in the cell held as the contract's "Ink and halo" says. Done when: the level and its fraction for each sheet are within 0.001 of `log2(128 soft / un)` held at 0 from below, and sheet 0 reads what it reads today. Cheaper substitute: every sheet at 1.
- [ ] Give `evaluate` in `engine/glyphfall.c` the living values of a cell, in a struct beside `rain_cell`: `wet`, whether the run is drawn, `span`, `x`, `rem`, the gap, `since`, `trial` and the sign. Done when: for every cell of sheets 0 and 1 at 1920 x 1080 at 3, 38, 140, 430 and 507 seconds `head`, `tip` and `age` equal the approved `glyphfall_cell`'s, the sign equals it wherever `trial` is 0, the run is absent exactly where `grp.x > wet`, a run's `wet` is the same at every row and frame of its fall, and `span`, `since` and `trial` equal a double-precision copy of `RAIN_FS` in `tests/glyphfall_probe.c`. Cheaper substitute: the approved cell.
- [ ] Read the halo in `coverage` in `engine/glyphfall.c`: 0.3 of level 3 and 0.7 of level 4 of `engine/signs.h`, with the place in the cell held between 0.07 and 0.93. Done when: at 5,000 seeded places it is within 2 of 255 of a double-precision trilinear read of the two levels. Cheaper substitute: no halo.
- [ ] Light a cell in `shade` in `engine/glyphfall.c` as the contract's "Light", "Gaps" and "Afterimage" say: `deep`, `level`, `hot`, `flare`, the colour and its white, the gap's fade and the afterimage, with `white` 1, 0.5 and 0.35 and `pale` in sheet 0 alone. Done when: for 20,000 seeded pixels of each sheet at the five moments the linear light is within 1.5 percent, or 0.0005 where it is dimmer, of the double-precision copy. Cheaper substitute: the approved light with the longer cooling alone.
- [ ] Add the shafts and the tinted dark to `shade` in `engine/glyphfall.c`: `shaft` at the columns `col - 1`, `col` and `col + 1` of sheet 0 and `0.0012 rgb + (0.0002, 0.0003, 0.0006)`. Done when: for 5,000 seeded pixels the two together are within 2 percent, or 0.0002 where dimmer, of the double-precision copy, and a black colour gives no division by zero. Cheaper substitute: the approved dark.
- [ ] Add `glyphfall_living_ops` in `engine/glyphfall.c` and `engine/glyphfall.h`, chosen by the player in `src/saver.c`. Done when: `glyphfall_render` and `glyphfall_ops` equal the approved frames byte for byte as today, `glyphfall_bytes` covers three sheets, and the player draws the living rain. Cheaper substitute: replacing the approved painter.
- [ ] Add the living states to `tools/check_frames.py` as a living set beside the other savers'. Done when: the CPU's six living states pass the frames of §37 inside `LIMITS["glyphfall"]`, or each difference is recorded with both pictures in `docs/design-log.md`. Cheaper substitute: the approved states alone.
- [ ] Prove in `tests/glyphfall_tests.c` that no sign switches off and that the showers hold their bounds, by the two measures of §37 on the CPU's frames. Done when: both pass, and each fails when its production change is reverted. Cheaper substitute: three pictures.
- [ ] Prove in `tests/glyphfall_tests.c` that the rain runs on after days. Done when: at 10 and at 30 days of saver time no two of 30 frames 1/30 second apart are the same, and each head stands or falls one cell and never rises. The design page's 32 bit seconds repeat 14 of 30 frames after ten days (§37), and the painter's own seconds are finer. Cheaper substitute: the first hour alone.
- [ ] Record the cost in `docs/design-log.md` with `tools/measure_glyphfall.c`. Done when: the entry "Living rain for Glyphfall" gives the living frame time at 1920 x 1080 beside the approved painter's at 3, 38 and 140 seconds, and it is at most 3 times the approved one or the reason is recorded. Cheaper substitute: a sentence.
- [ ] Run the passes with `python3 scripts/enhancement-pass.py --saver glyphfall --painter cpu`, each with its close-ups before and after, carry every change to the page, the painters and the frames, and file what is still open after the eighth. Done when: `python3 scripts/enhancement-pass.py --status --saver glyphfall --painter cpu` prints `clean` or `filed`, and every state still passes on the new frames with `LIMITS` untouched. Cheaper substitute: three commits called better by their writer.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `glyphfall: living rain in the CPU painter`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, `python3 tools/check_frames.py` passes the 22 approved states and the living set, `tools/check_glyphfall.py`, run as its first lines say, still passes on the approved painter, and the new tests in `tests/glyphfall_tests.c` fail when the living cell falls back to the approved one.

## 39. Living rain on the GPU

The living rain of `design/SPEC.md` "The living rain" in the GPU painter: the page's `RAIN_FS`, the second source of `rain`, ported to `src/gpu/rain.hlsl` as a branch on the strength, drawn by `src/gpu/glyphfall.c` of D01 T02 §5. Strength 0 is the approved picture. Nothing new is uploaded: the halo reads levels 3 and 4 of the sign sheet that D01 T02 §5 already uploads with its smaller levels.

The page's shader is the source to port, line for line: `wave`, `shower`, `rain` with its six arguments, `shaft` and the three sheets of `main`. `h4` is the approved one, in `uint`.

This section owns the detail and movement passes of Glyphfall's GPU painter (§32, `design/SPEC.md` "Enhancement passes"): once its picture matches the frames, at least three passes, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Glyphfall", "The living rain" and "Pixel acceptance", `design/frames/` and the living frames of §37.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call, after which the sign sheet and its levels are uploaded again; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; a float `t` of days, so the head, its step and each run's shower moment are computed on the CPU side or in `uint` where the page's float would step; `SampleLevel` at 3.7 and `SampleGrad` must read the uploaded levels, not levels the card makes; the colour can change while it runs and the dark must follow it in the next frame.

**Build order:**

1. Port `RAIN_FS`. Done when: `python3 tools/build_shaders.py --shader rain` compiles both branches.
2. Hold both pictures. Done when: strength 0 passes the approved frames and strength 1 the living ones.

- [ ] Port `RAIN_FS` to the living branch of `src/gpu/rain.hlsl`: `wave`, `shower`, `rain`, `shaft` and the three sheets, with `SampleGrad` for the ink and `SampleLevel` at 3.7 for the halo. Done when: it compiles for `ps_5_0` and, for 5,000 seeded pixels at 3, 38, 140, 430 and 507 seconds, the linear light is within 1.5 percent, or 0.0005 where dimmer, of the page's. Cheaper substitute: the approved fragment stage with the longer cooling alone.
- [ ] Pass the strength in the constants of the rain draw in `src/gpu/glyphfall.c`. Done when: switching strength changes no buffer and no texture, and the next frame is the other picture. Cheaper substitute: a restart.
- [ ] Prove both strengths in the GPU's frame check. Done when: `glyphfall-3`, `-38`, `-140` and `-38-green` pass at strength 0 and the six living states of §37 at strength 1 inside `LIMITS["glyphfall"]`. Cheaper substitute: strength 1 alone.
- [ ] Compare sign by sign with the CPU painter of §38 in `tests/test_windows.py`, at strength 1. Done when: at the five moments every cell of the three sheets has the same sign, the same run drawn or not, and the same `span` in both. Cheaper substitute: a look.
- [ ] Hold the rain steady after days in `tests/test_windows.py`. Done when: at 30 days of saver time a head's cooling still moves in steps no coarser than 1/64 of a cell and the two sheets behind still drift, each measured on two frames 1/60 second apart, and no two of 30 such frames are the same (the design page repeats 14 of 30 after ten days, §37). Cheaper substitute: the first hour alone.
- [ ] Time the living frame on the operator's RTX 2060 in `tests/test_windows.py`, with a timestamp query around the rain draw, over 600 frames from 38 seconds. Done when: at 1920 x 1080 and at 3840 x 2160 the frame's 99th percentile is recorded in `docs/design-log.md` beside the approved rain's on the same card, and it is at most 4 ms or the reason is recorded (the budget is the planner's, not the operator's; nobody has timed it on a card). Cheaper substitute: the software number.
- [ ] Run the passes with `python3 scripts/enhancement-pass.py --saver glyphfall --painter gpu`, each with its close-ups before and after, carry every change to the page, the painters and the frames, and file what is still open after the eighth. Done when: `python3 scripts/enhancement-pass.py --status --saver glyphfall --painter gpu` prints `clean` or `filed`, and every state still passes on the new frames with `LIMITS` untouched. Cheaper substitute: three commits called better by their writer.
- [ ] Commit: `glyphfall: living rain on the GPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, `python3 tools/check_frames.py --gpu glyphfall` passes both strengths on frames drawn by the built program, and the new tests fail when their production change is reverted.

## 40. Living clock proved in the design page

> **Started:** 2026-12-24T07:15Z

**Corrected 2026-12-24:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-24T05:19Z; its review chain, which ended reconciled with nothing open, is kept as `docs/reviews/01-savers/D01-T03-s40-chain2.md`. That chain's plan review had seen the commit after the one the build began at, which `stamp` refuses. The item on the ways in and back also names Windows now, which GitHub's run 51516572108 brought up. Nothing else is changed.

**Corrected 2026-12-24:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-24T02:20Z; its review chain is kept as `docs/reviews/01-savers/D01-T03-s40-chain1.md`. The item on the ways in and back asked one page for both references inside `LIMITS`. The two were drawn by two renderers, the approved one by Chromium and the living one by Chromium with its canvas on the CPU, and those differ from each other by 6 to 7 percent of the pixels over 2 steps on one and the same clock, against a limit of 2.3. No page can give both, so three reviews in a row were right that the item was not met and no test could meet it. It now names the renderer of each comparison. No limit is changed.

The operator approved Clock as it is and named nothing wrong with it. On 2026-12-20 he asked for the planner's "own enhancements, fixes, and improvements" on every saver, saw the living clock beside the approved one as a video on 2026-12-21 and said "Bring it in". It is in `design/screensavers.html` since then, behind `clockLive` (0 in the page, 1 with `#living` or the L key), and `design/SPEC.md` "The living clock" is its contract. Clock is drawn with the page's 2D canvas, which the Mesa replay of the other savers cannot draw, and no canvas library could be installed where it was designed, so it was drawn and measured with the planner's own stand-in: the page's script run in Node with recording 2D contexts and the calls replayed in Python with the page's embedded faces. That stand-in draws thin lines more smoothly than a browser and does not kern, and its pictures in `docs/design-log/clock-living/` are mockups, not reference frames. This section proves the page in a browser and writes the reference frames.

One thing is open and comes first. In the approved frames of `design/frames/`, written by a browser, the rim's edges are rough and the fine ring at 0.79 radii breaks into dots. The cause is not established: it may be the strokes thinner than a pixel, or the dial kept in a canvas and laid down at parts of a pixel, or the renderer. The living clock removes the first two, and whether that cures it is not proved.

The detail and movement passes of §32 on Clock belong to the last section that changes each painter's picture: §51. This section is done when its own picture matches.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Clock", "The living clock" and "Pixel acceptance", `design/frames/`, `docs/design-log/clock-living/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the 2D canvas of current Chromium and Firefox, checked through headless Chromium's software renderer on Linux, WSL and Windows; the text is drawn with two embedded faces of Selenium, and a frame written before both have loaded holds another face's figures; `createConicGradient` is newer than the rest and its absence must fail the check, never draw a plain rim in silence; shadows are blurred by the renderer, whose blur may differ between browsers; the rays' canvas is rebuilt when the size changes and must not grow without bound over many resizes; the checker pins `now`, so a state at night must set `now` after the checker has; `clockLive` and `now` stay set between states drawn by one page, so each state sets both; the light's turn and the night are read from different clocks (`t` and the wall), and neither may be taken for the other.

**Added by the plan review of 2026-12-24** to the threats: the checker sets `now` before a state's own setting, so that the night state may ask for another time; each state is a fresh page there, and a test that draws several on one page sets `clockLive`, `now` and the hours each time; a write that meets a full disk, a file held open on Windows or an end in the middle.

**Corrected 2026-12-24:** `D01 T03 §21` found that one page can give two pictures in two browsers, and the plan reviews of §21 and §33 named what a proof of a living look has to hold. So all six states are measured in both browsers against their mockups before a frame is written, `--write` refuses a picture that is not the approved one and a page that did not draw the living clock, and the ways in and back and a second bound for the browser that does not draw the references are items below. The mockups come from a stand-in and not from a renderer, so a state may well need `HELD`. The rule for a state that stays outside `LIMITS` is that of `design/SPEC.md` "Pixel acceptance", which names Drift and Aurora today: this saver joins it in words and in `HELD` only if a state needs it, after the reviewer saw both pictures without names and called neither worse. The other living states must not change, and only what the page itself causes is changed in the page.

**Corrected 2026-12-24:** on Windows the same three browsers write the figures with another font renderer (GitHub run 51516572108), so there they are other renderers than those that drew the stored pictures. By the rule of `design/SPEC.md` "Pixel acceptance" each is held there to one and a half times what was measured on Windows, in the item on the ways in and back and in the one that draws the living clock in Firefox, and still refuses the other clock. The numbers are in `docs/design-log.md`. On Linux nothing changes.

**Build order:**

1. Find the cause of the rough rim in a browser. Done when: it is recorded with pictures.
2. Draw the page at both strengths in `design/check_preview.py`. Done when: strength 0 passes the approved frames and strength 1 draws without an error.
3. Write the living frames and their tests. Done when: `tests/test_clock_living.py` fails with the living code switched off.

- [x] Find why the approved dial's edges are rough, in `tests/test_clock_living.py`, with the measures of `docs/design-log.md` "Living clock": the rim edge's step and the fine ring's step over its median, on 720 rays at 960 x 540. Done when: the approved page is drawn in the browser four ways (as it is; with the dial laid at whole pixels; with every stroke at least a pixel wide; with both), each way's two measures at 3, 38 and 140 seconds are recorded beside the stand-in's (browser's approved frames 0.14 to 0.18 pixels and 0.25 to 0.26, stand-in's approved 0.11 to 0.14 and 0.14 to 0.19), and the entry names the cause or says that none of the three accounts for it. Cheaper substitute: the guess above.
- [x] Draw the approved states with the page as it is in `design/check_preview.py`. Done when: `python3 design/check_preview.py --savers clock` exits 0 with `LIMITS` unchanged and the page reports no script error. Cheaper substitute: the stand-in's numbers of `docs/design-log.md`.
- [x] Add six states to `LIVING` in `design/check_preview.py`, kept in `design/frames/living/`: `clock-living-3`, `-38` and `-140`, each `("clock", t, "clockLive=1")`, `clock-living-38-12h` with `"clockLive=1;document.querySelector('#hour').checked=false"`, `clock-living-3600` (the light half way round) and `clock-living-38-night` with `"clockLive=1;now=new Date(2026,11,17,22,30,10)"`. Done when: `STATES` still has 22 entries, `--living --savers clock` reads and writes only these six, the night state's `now` is set after the checker's own, and a state drawn after the night state is not dimmed. Cheaper substitute: six more entries in `STATES`.
- [x] Refuse a page that did not draw the living clock in `draw` of `design/check_preview.py`, through `RAN`. Done when: with `clockLive` left at 0, with `clockLiveDraw` not called, or without `createConicGradient`, `--living --write --savers clock` exits with the state's name and every reference is byte for byte as before. Cheaper substitute: a look at the pictures.
- [x] Hold what `--write` has drawn to the mockups of `docs/design-log/clock-living/`, through `APPROVED` in `design/check_preview.py`, which names each picture by its state. Done when: a state outside its own bound, which is `LIMITS["clock"]` or one and a half times what `HELD` says was measured, exits with its name and its numbers and leaves every reference as it was; a test with a planted `HELD` entry writes a frame inside that bound and refuses one beyond it; and another moment is refused in both cases. Cheaper substitute: a comparison after the write.
- [x] Choose the browser by measurement in `design/check_preview.py`. Done when: all six states are drawn in Chromium and in Firefox at strength 1, the browser with the smaller worst mean against the mockups draws all six, both sets of numbers are in `docs/design-log.md`, and a test proves that the saver's states open the browser the table names. Cheaper substitute: the browser that is already there.
- [x] Prove the 12 and the 24 hours in `tests/test_clock_living.py`. Done when: at 10:08, 00:08, 12:08 and 15:08 the page writes `10:08` with AM, `12:08` with AM, `12:08` with PM and `03:08` with PM or `10:08`, `00:08`, `12:08` and `15:08` without either, the toggle itself is pressed in both directions, the place of AM and PM alone differs between the two states by more than `LIMITS["clock"]`, and the 24 hour picture in place of `clock-living-38-12h` fails there. Cheaper substitute: the comparison of the whole picture, which accepts it.
- [x] Prove the tall layout in `tests/test_clock_living.py`. Done when: at 540 x 960, 700 x 720 and 540 x 540 with 12 hours the text stands under the dial, neither is cut at the lowest and the widest place of their way, and the 540 x 960 picture has the composition of `docs/design-log/clock-living/clock-living-38-tall.png`. Cheaper substitute: the wide window alone.
- [x] Write the living frames with `python3 design/check_preview.py --living --write --savers clock`. Done when: six 960 x 540 PNGs are in `design/frames/living/`, written whole or not at all and only after `document.fonts.load` has given a loaded face for `300 32px Selenium` and for `600 32px Selenium`; a missing or a failed face exits and leaves every reference as it was; and all six go through the one transaction of `atomic_save_png_set`, whose tests of a full disk, a refused replace and an interrupted write pass, and `python3 design/check_preview.py --living` passes with every planted difference caught. Cheaper substitute: copying the mockups.
- [x] Compare each living frame with its mockup in `tests/test_clock_living.py`, using `compare("clock", ...)`. Done when: each of the six is inside `LIMITS["clock"]` of the picture of the same name in `docs/design-log/clock-living/`, or held by `HELD` with what was measured and both pictures and the cause in `docs/design-log.md` (the stand-in's approved clock is just outside those limits of the browser's approved frames, at 2.3 to 2.4 percent over 2 steps and 1.4 to 1.5 over 8, from thin lines and from text that it does not kern, so a difference of that kind is expected and is recorded, not hidden). Cheaper substitute: a raised limit.
- [x] Prove in `tests/test_clock_living.py` that the rim and the fine ring are whole at strength 1. Done when: in the browser's living frames at 3, 38 and 140 seconds the rim edge's step is at most 0.12 pixels and the fine ring's step at most 0.17 of its median (the stand-in's living clock measured 0.11 and 0.15 to 0.16), and the same holds at 480 x 270, where every fine line is under a pixel; or the remaining roughness is recorded with pictures and a section is filed for its cure. Cheaper substitute: looking at it.
- [x] Prove in `tests/test_clock_living.py` that strength 1 is not the approved clock. Done when: at 3, 38 and 140 seconds at least 9 percent of the pixels differ from strength 0 by more than 2 steps (the stand-in measured 13.8, 13.6 and 13.4 against the approved frames at 960 x 540), and the test fails when `clockLiveDraw` is not called. Cheaper substitute: a test that cannot fail.
- [x] Prove in `tests/test_clock_living.py` that one light moves everything. Done when: at 0, 1800, 3600 and 5400 seconds, in 72 sectors round the dial at 960 x 540, the rim's brightest sector (0.96 to 1.0 radii) is within 10 degrees of `lam`, the wall's darkest sector against strength 0 (1.03 to 1.12 radii) is within 15 degrees of `lam + π`, and the centre of the face's brightest twentieth (0.2 to 0.7 radii) is within 30 degrees of `lam` (the stand-in measured 0, at most 5 and at most 23), and the test fails when `lam` is held at its start. Cheaper substitute: four pictures.
- [x] Prove in `tests/test_clock_living.py` that the hands stay readable through the glass. Done when: over 12 places of the minute hand at each of four places of the light the contrast of each hand against the face beside it falls by under 10 percent with the glass (the stand-in measured 6.8 at worst), each hand stands at the angle of its time with at least 25 steps over the face beside it, and the glass alters at least a quarter of the dial's pixels by 2 steps or more (measured 36 percent). Cheaper substitute: the close-up.
- [x] Prove the night in `tests/test_clock_living.py`. Done when: a block of the field away from dial and text has between 0.49 and 0.53 of its 12:30 light at 22:30 and at 03:00, between 0.70 and 0.80 at 21:55 and at 06:05, and between 0.98 and 1.02 at 21:49 and at 06:11 (the stand-in measured 0.515, 0.515, 0.737, 0.770, 1.006 and 0.988), the dial, a hand and the figures fall by the same share as the field against the same picture without the cover, also half way through dusk and dawn, and the test fails when `night` reads `t` in place of the wall clock. Cheaper substitute: the night picture.
- [x] Prove the new minute in `tests/test_clock_living.py`. Done when: at 0, 0.25, 0.5 and 30 seconds into a minute the figures' brightest pixel is 0.75, 0.875, 1 and 1 of its full light within 0.03, the figures read the new minute at each, the date and AM or PM keep full light, and in the page's own loop, paused, a wall clock that jumps by a whole hour with the same second shows the new time and its night at the next frame. Cheaper substitute: the video.
- [x] Prove in `tests/test_clock_living.py` that the rays' canvas is rebuilt only on a change of size. Done when: over 300 frames at one size it is drawn once, after 50 changes of size the page holds one rays canvas, and a frame after a change equals a frame of a fresh page at that size inside `LIMITS["clock"]`. Cheaper substitute: reading the code.
- [x] Prove the cost at strength 1 in `tests/test_clock_living.py`. Done when: a frame at 1920 x 1080 and at 3840 x 2160 at 38 seconds is timed over 120 frames beside the approved clock's in the same session and both pairs are recorded in `docs/design-log.md`, and the living frame takes at most 4 milliseconds more than the approved one at 1920 x 1080 or the reason is recorded (the dial is no longer cached, which was never timed). Cheaper substitute: one time without the approved frame beside it.
- [x] Prove the ways in and back in `tests/test_clock_living.py`. Done when: in Chromium, in Chromium with its canvas on the CPU and in Firefox one page opened plainly draws the approved clock at 38 seconds, L the living one and L the approved one again, and one opened with `#living` the living one, L the approved one and L the living one again. Each step is inside `LIMITS["clock"]` of that renderer's stored picture and outside it for the other clock; on Windows, whose font renderer writes the figures another way, inside one and a half times what was measured there, and the other clock is refused by that bound too. For the renderer that drew a reference the stored picture is the reference itself: `clock-38` for Chromium, `clock-living-38` for Chromium with its canvas on the CPU. The other four pictures are in `docs/design-log/clock-living/`, each held to one and a half times what was measured between it and its reference, and all four numbers are in `docs/design-log.md`. Cheaper substitute: setting `clockLive` by hand, or a fresh picture to compare with.
- [x] Draw the living clock in Firefox in `tests/test_clock_living.py`. Done when: all six states draw in both browsers with no script error, and in the browser that does not draw the references too each is inside `LIMITS["clock"]` of its mockup or inside one and a half times what is written down in the test as measured there, and such a wider bound is written down only after the cause was looked for and the reviewer, shown both pictures without names, found nothing missing, misplaced or worse; the same test shows that the bound refuses another moment and the picture at strength 0. Cheaper substitute: one browser alone.
- [x] Put the browser's numbers beside the stand-in's in `docs/design-log.md`. Done when: the entry "Living clock" names the browser, its renderer and each number above. Cheaper substitute: a sentence.
- [x] Say in `design/SPEC.md` "The living clock" and "Pixel acceptance" what the browsers measured, the six states, their browser and `--savers clock`. Done when: "Pixel acceptance" names the six states, the browser, the command and each held state, and "The living clock" has the numbers of the browsers in place of the sentence that calls them unproved. Cheaper substitute: the script's help text.
- [x] Take out of `clockLiveDraw` in `design/screensavers.html` what a browser drew worse than the picture he saw. Done when: the text has no coloured fringe, the fans tint nothing blue, a paused page shows the time after a jump of whole hours, the test of the paused page fails without that, and the reviewer, shown the frame and the picture without labels, calls neither worse. Cheaper substitute: a wider bound.
- [x] Commit: `design: living clock proved in the page`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 design/check_preview.py --living` exits 0 with Clock's six and every living state that was there before, and `python3 -m unittest tests.test_clock_living` passes and fails when `clockLive` is forced to 0 in `design/screensavers.html`.

> **Verified:** 2026-12-24 | §40 | 3f96c69ea2dbaedd8b5af6c84c1532e2b481a61b
> **Review:** `docs/reviews/d01-t03-s40.json`

## 41. The made clock in the CPU painter

Clock has the CPU painter alone. `engine/clock.c` draws the approved clock through `clock_ops`, and since §11 a living one through `clock_live_ops`: `clock_light` in `engine/clock_light.c` gives the light's turn, the night's `exposure`, the new minute's `figures` and the glass's `reflection`, `dial` shades the approved dial by where the light is, `glass` lays a reflection over it, and `draw` puts AM or PM at 0.463 with size 0.133. That was built before there was a picture of it. This section makes the living painter draw `design/SPEC.md` "The living clock": the same light, with the dial as a made thing under it. Where §11's painter differs from the contract (the glass's shape and strength, AM or PM's place and size, the cap), the contract holds, because it is what the operator saw and accepted.

The fixture stays: `clock_ops`, `clock_render` and the four approved states are not touched and stay byte for byte. The date's language stays with §11, which is parked on the SDK; nothing here waits for it.

The detail and movement passes of §32 on Clock belong to the last section that changes each painter's picture: §51. This section is done when its own picture matches.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Clock", "The living clock" and "Pixel acceptance", `design/frames/` and the living frames of §40.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape, where the dial's radius can be under 4 pixels and every line under a pixel; seeds and settings are any bytes, and the wall clock any hour, minute, second and millisecond, valid or not; the saver runs for days, so the light's phase is taken from `time_ms % 7200000` as today and never from a growing sum; shadows are blurs, which a painter without floating point computes from a table and must bound in radius at 4K and above; the dial's cache is keyed by radius and by the light's direction, so a cache keyed by radius alone would freeze the light; two instances of the saver interleave on one thread each and must not share a cache.

**Build order:**

1. Check the light, night and minute that §11 landed against the contract. Done when: each agrees with a double-precision copy.
2. Draw the dial's parts in the contract's order. Done when: each part agrees with a double-precision copy of the page.
3. Paint the frame. Done when: the CPU's frames pass the living frames of §40 inside the limits.

- [ ] Check `clock_light` in `engine/clock_light.c` against the contract's "One light", "Night" and "Text", in `tests/clock_tests.c`. Done when: at 1,000 seeded moments up to 30 days its direction is within 1/1024 of `(cos lam, sin lam)`, at every minute of a day and every 10 seconds of both ramps its `exposure` is within 1/512 of `1 - 0.5 night`, and at every 10 milliseconds of a minute's first second its `figures` is within 1/512 of `0.75 + 0.25 min(1, sec / 0.5)`. Cheaper substitute: the four pictures.
- [ ] Apply the pixel rule in `stroke` and `rect` in `engine/clock.c`, for the living painter alone. Done when: at radii of 20, 70, 141, 283 and 566 pixels every line of the contract narrower than a pixel has the coverage of a line one pixel wide times its width, within 2 of 255, and the fixture's coverage is as today. Cheaper substitute: thin lines as they fall.
- [ ] Draw the wall shadow in `place` in `engine/clock.c`: the disc of 1.004 and its shadow, blur 0.16, offset `-0.07 (lx, ly)`. Done when: at 5,000 seeded pixels round the dial at 1920 x 1080, at four places of the light, the light is within 3 of 255 of a double-precision copy of the page's in `tests/clock_probe.c`, and the blur's reach is bounded at 7680 x 4320. Cheaper substitute: no shadow.
- [ ] Draw the face, the fans, the minute track and the fine ring in `dial` in `engine/clock.c` as the contract's "Face", "Fans" and "Minute track" say. Done when: at 10,000 seeded pixels inside 0.952 radii, at four places of the light, each is within 2 of 255 of the double-precision copy before the rays are laid on. Cheaper substitute: the approved face under a moving shine.
- [ ] Draw the rays in `dial` in `engine/clock.c` under the pixel rule, with the dark ray first. Done when: at radii of 141 and 566 pixels the mean light along each of 490 rays is within 2 of 255 of the double-precision copy and no ray is broken along its length. Cheaper substitute: the approved hairlines.
- [ ] Draw the rim's shade, then the minute marks and the raised hour marks with their shadows and lit edges, in `dial` in `engine/clock.c`. Done when: at 5,000 seeded pixels between 0.75 and 0.955 radii, at four places of the light, the light is within 3 of 255 of the double-precision copy, and each mark's shadow lies on the side away from the light. Cheaper substitute: printed marks.
- [ ] Draw the rim, its two chamfers and the groove in `dial` in `engine/clock.c` from the contract's "Rim". Done when: at 5,000 seeded pixels between 0.945 and 1.012 radii, at four places of the light, the light is within 3 of 255 of the double-precision copy, and the rim's brightest sector is within 10 degrees of the light at 100 moments of two hours. Cheaper substitute: the approved band.
- [ ] Measure the rim and the fine ring of the painter's dial in `tests/test_clock_living.py`, with `roughness`. Done when: at 3, 38 and 140 seconds at 960 x 540 the rim edge's step is at most 0.12 pixels and the ring's at most 0.17 of its median, where the page's own frames have 0.110 to 0.120 and 0.173 to 0.193 because a browser lays a line of one pixel between pixels. Cheaper substitute: the page's numbers.
- [ ] Key the dial's cache in `engine/clock.c` by radius and by the light's direction as the page draws it, and say in a comment how far the light may move before the dial is drawn again. Done when: cached and uncached frames are equal at 100 moments of two hours, the rim's brightest sector never lags the light by more than 2 degrees, and two interleaved instances of different sizes each keep their own. Cheaper substitute: no cache.
- [ ] Draw the hands in `hand` in `engine/clock.c` from the contract's "Hands": the shadow by `lift`, the two lit halves and the ridge, and the second hand's shadow. Done when: at 5,000 seeded pixels round each hand, at 12 places of the hand and four of the light, the light is within 3 of 255 of the double-precision copy, and the minute hand's shadow lies farther from it than the hour hand's. Cheaper substitute: the approved shadow.
- [ ] Draw the cap and its recess in `draw` in `engine/clock.c` from the contract's "Cap". Done when: at 2,000 seeded pixels inside 0.08 radii, at four places of the light, the light is within 3 of 255 of the double-precision copy. Cheaper substitute: the approved discs.
- [ ] Draw the glass in `glass` in `engine/clock.c` from the contract's "Glass", in place of §11's arc. Done when: at 5,000 seeded pixels inside 0.95 radii the light added is within 2 of 255 of the double-precision copy, the hands' contrast falls by under 10 percent by the measure of §40, and at least a quarter of the dial's pixels change by 2 steps or more. Cheaper substitute: §11's reflection.
- [ ] Put AM or PM at 0.450 with size 0.105 in the living layout in `draw` and `layout` in `engine/clock.c`, and reserve 0.505 radii below the figures' centre in place of 0.59 for the living painter. Done when: in the stacked 12-hour display at 1080 x 1920, 1000 x 1100 and 320 x 480 AM and PM are whole at the lowest point of the path, the travel is reduced only where the page's path leaves less than 0.505, and the fixture keeps 0.535 and 0.59. Cheaper substitute: §11's 0.463.
- [ ] Add Clock's living states to `tools/check_frames.py` as a living set beside the other savers'. Done when: the CPU's six living states pass the frames of §40 inside `LIMITS["clock"]`, or each difference is recorded with both pictures in `docs/design-log.md`, and the four approved states pass byte for byte as today. Cheaper substitute: the approved states alone.
- [ ] Prove in `tests/clock_tests.c` that no line is broken and that one light moves everything, by the measures of §40 on the CPU's frames. Done when: both pass, and each fails when its production change is reverted. Cheaper substitute: three pictures.
- [ ] Record the cost in `docs/design-log.md` with a new `tools/measure_clock.c` beside the other savers' measures. Done when: the entry "Living clock" gives the living frame time at 1920 x 1080 and 3840 x 2160 beside the fixture's, with the dial cached and at a moment when the cache is rebuilt, and the living frame is at most 3 times the fixture's or the reason is recorded. Cheaper substitute: a sentence.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `clock: the made clock under the living light`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, `python3 tools/check_frames.py` passes the 22 approved states and the living set, `tools/check_clock.py` and `tools/check_clock_light.py`, run as their first lines say, still pass, and the new tests in `tests/clock_tests.c` fail when the living dial falls back to the approved one.

## 42. The second look proved in the design page

The operator asked on 2026-12-22 to be shown each saver improved over the plan, saw all six beside the living ones, and accepted the second look of Silk, Aurora, Starfield and Clock with these corrections: "do not add the shapes" (Glyphfall, which has no second look) and "what does the moon show and why does it never change". Drift's second look was accepted too and then replaced by the dive (D01 T05), which holds what he said of its turtle and its fish in §5 and §6. It is in `design/screensavers.html` behind `secondLook`, and `design/SPEC.md` "The second look" is its contract. This section writes its reference frames and the checks that hold the corrections.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "The second look" and "Pixel acceptance", `design/frames/`, `docs/design-log/second-look/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the software renderer of headless Chromium on Linux, WSL and Windows; `secondLook` draws only with the living strengths at 1, and both stay set between states drawn by one page, so each state sets both; Clock reads the wall clock for the hour, the moon and the glow and the time zone for which way up the moon is, so its states pin all of them; derivatives in Silk's folds differ between renderers; frames are written whole or not at all.

**Build order:**

1. Draw the page at `secondLook` 0 and 1 in `design/check_preview.py`. Done when: 0 changes nothing and 1 draws without an error.
2. Write the second frames. Done when: the check passes and catches every planted difference.
3. Hold the operator's corrections in tests. Done when: each test fails with its cause put back.

- [ ] Prove in `tests/test_second_look.py` that `secondLook` 0 changes nothing, against pictures that do not come from the page under test. Done when: `python3 design/check_preview.py --living` passes, with `secondLook` 0, the living frames of the five savers that §17, §21, §33, §37 and §40 committed, a changed living colour in any one of the five fails it, the page of the commit that brought the second look equals the page of `ea2d477` with no channel different in one 640 x 360 frame of each saver, both read from git, and `python3 design/check_preview.py` passes its 22 states with `LIMITS` unchanged. Cheaper substitute: the approved states alone.
- [ ] Add a `SECOND` set beside `LIVING` in `design/check_preview.py`, read with `--second` and kept in `design/frames/second/`: Silk, Aurora and Starfield at 3, 38 and 140 seconds, and Clock at 38 seconds at 10:08, 18:40 and 22:30. Done when: `--second --write` writes these twelve and no other file, `STATES` and `LIVING` are unchanged, and `--second` passes with every planted difference caught. Cheaper substitute: more entries in `LIVING`.
- [ ] Read the `SECOND` set in `tools/check_frames.py` beside `STATES`, for each painter that has a second look. Done when: the standard run names each second state as passed or as having no painter yet, a painter section of §43 to §51 that is stamped cannot have a second state without a painter, and a planted wrong second frame fails the run. Cheaper substitute: the savers' own scripts alone.
- [ ] Pin the date and the time zone of Clock's states in `design/check_preview.py`. Done when: the three Clock states are equal on machines set to Johannesburg, London and Auckland. Cheaper substitute: whatever the machine has.
- [ ] Prove in `tests/test_second_look.py` that Clock's moon changes and is right. Done when: on 30 following days no two days have the same moon, the lit share is under 3 percent on the new moon and over 97 percent on the full moon of January 2027, it grows between them, and in every zone of the tz database's `zone.tab` the moon is turned half round exactly where the zone's latitude is south. Cheaper substitute: one picture.
- [ ] Prove in `tests/test_second_look.py` that Clock's glow never jumps and lies on its parts. Done when: over a day in steps of ten seconds, with the hands held still, no pixel changes by more than 2 of 255 between steps, and the glow of the second hand's dot is centred on the dot within a pixel. Cheaper substitute: one night picture.
- [ ] Record the frame's cost in `docs/design-log.md`, for each saver at 1920 x 1080 beside its living frame in the same session. Done when: the four pairs are in the entry "The second look" with the browser and its renderer named. Cheaper substitute: the numbers at 640 x 360.
- [ ] Commit: `design: the second look proved in the page`

**Test checkpoint:** `python3 design/check_preview.py`, `--living` and `--second` exit 0, and `python3 -m unittest tests.test_second_look` passes and fails when `secondLook` is forced to 0.

## 43. Folds and one light on Silk on the CPU

The living Silk of §18 to §20 is smooth cloth. `design/SPEC.md` "The second look", "Silk" gives it folds that crowd together where a ribbon narrows, one light that crosses in front of it and soft edges on the ribbons behind. The approved and the living painter stay as they are, and a strength chooses between them.

This section owns the detail and movement passes of Silk's CPU painter (§32, `design/SPEC.md` "Enhancement passes"): once its picture matches the frames, at least three passes, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Silk", "The living Silk", "The second look" and "Pixel acceptance", `design/frames/` and the second frames of §42.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape; seeds and settings are any bytes; a run lasts for days, so every phase is taken from the time modulo its period and never from a growing sum; folds finer than a pixel shimmer, and there are no screen derivatives here, so the painter computes each fold's width in pixels itself; the light's line is narrow and must not band.

**Build order:**

1. Compute the lean of the cloth. Done when: it agrees with a double-precision copy.
2. Light it. Done when: the frames of §42 pass.

- [ ] Compute the folds' `lean` in `engine/silk.c` from `tight`, the three sizes of fold and the depth. Done when: at 10,000 seeded points it is within 1/256 of a double-precision copy of the page in `tests/silk_probe.c`. Cheaper substitute: one size of fold.
- [ ] Fade each size of fold by its width in pixels in `engine/silk.c`. Done when: at 320 x 180 and 3840 x 2160 no fold narrower than two pixels is drawn, and following frames a sixtieth of a second apart differ by at most 6 of 255 at any pixel. Cheaper substitute: a fixed number of folds.
- [ ] Draw the crossing light, the sheen, the pool and the valleys in `engine/silk.c`. Done when: the brightest place follows `0.5 + 0.46 sin(0.052 t)` within a twentieth of the width at 20 moments, and a slow ramp shows no band wider than the living painter's. Cheaper substitute: a second gradient.
- [ ] Soften the upper edge of the three ribbons behind in `engine/silk.c`. Done when: their edge spreads over 0.16 of the breadth as the page's, and the front ribbon's edge is unchanged. Cheaper substitute: a blur of the whole picture.
- [ ] Hold the second frames in `tools/check_frames.py`, with `tools/check_silk.py` where it needs the page's state. Done when: the CPU's states pass §42's frames inside `LIMITS["silk"]`, and the approved and the living states still pass. Cheaper substitute: the second states alone.
- [ ] Run the passes with `python3 scripts/enhancement-pass.py --saver silk --painter cpu`, each with its close-ups before and after, carry every change to the page, the painters and the frames, and file what is still open after the eighth. Done when: `python3 scripts/enhancement-pass.py --status --saver silk --painter cpu` prints `clean` or `filed`, and every state still passes on the new frames with `LIMITS` untouched. Cheaper substitute: three commits called better by their writer.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `silk: folds and one light on the CPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, and the new tests in `tests/silk_tests.c` fail when the folds are switched off.

## 44. Folds and one light on Silk on the GPU

The same folds and light as §43, ported from the page's `secondLook` branch to `src/gpu/silk.hlsl`, on top of the living Silk of §7.

This section owns the detail and movement passes of Silk's GPU painter (§32, `design/SPEC.md` "Enhancement passes"): once its picture matches the frames, at least three passes, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Silk", "The living Silk", "The second look" and "Pixel acceptance", `design/frames/` and the second frames of §42.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; the folds' fade reads screen derivatives inside a loop over the ribbons, which differ between cards at a ribbon's edge.

**Build order:**

1. Port the branch. Done when: `python3 tools/build_shaders.py --shader silk` compiles it.
2. Hold the three pictures. Done when: approved, living and second frames pass.

- [ ] Port the folds, the light and the soft edges to `src/gpu/silk.hlsl` behind the strength. Done when: it compiles for `ps_5_0` and no derivative is taken inside a branch that depends on the pixel. Cheaper substitute: the living shader.
- [ ] Pass the strength in the constants of the Silk draw in `src/gpu/silk.hlsl`. Done when: changing it changes no buffer, texture or program. Cheaper substitute: a second program.
- [ ] Hold the second frames in `tools/check_frames.py` for the GPU, with `tools/check_silk.py` where it needs the page's state. Done when: the GPU's states pass §42's frames inside `LIMITS["silk"]`, and the approved and the living states still pass. Cheaper substitute: the second states alone.
- [ ] Time the frame on the operator's card and record it in `docs/design-log.md`. Done when: the living and the second frame at 1920 x 1080 and 3840 x 2160 stand side by side, and the second holds 60 frames a second at both. Cheaper substitute: the software renderer.
- [ ] Run the passes with `python3 scripts/enhancement-pass.py --saver silk --painter gpu`, each with its close-ups before and after, carry every change to the page, the painters and the frames, and file what is still open after the eighth. Done when: `python3 scripts/enhancement-pass.py --status --saver silk --painter gpu` prints `clean` or `filed`, and every state still passes on the new frames with `LIMITS` untouched. Cheaper substitute: three commits called better by their writer.
- [ ] Commit: `silk: folds and one light on the GPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, and the new check fails when the strength is held at 0.

## 45. Aurora's rays, mist and boat on the CPU

`design/SPEC.md` "The second look", "Aurora": rays in bundles with red above and violet at the foot, land that takes a little more of the sky's light, mist at the foot of the far ranges and one rowing boat with a lantern. It is drawn on the winter land of §22 in `engine/aurora.c`. §8 owns the course of the night; this section owns what a ray and the shore look like.

This section owns the detail and movement passes of Aurora's CPU painter (§32, `design/SPEC.md` "Enhancement passes"): once its picture matches the frames, at least three passes, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora", "The winter land", "The second look" and "Pixel acceptance", `design/frames/` and the second frames of §42.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape; seeds and settings are any bytes; a run lasts for days, so every phase is taken from the time modulo its period and never from a growing sum; the boat is 0.027 of the picture's height long and falls under a pixel at small sizes, where it must fade and never flicker; the lantern is the one warm light and its flicker stays under the flash rule of D01 T04 §3; the mist reads the land's depth, which the baked table must hold.

**Build order:**

1. Draw the rays. Done when: they agree with a double-precision copy.
2. Draw mist and boat over the winter land and in the water. Done when: the frames of §42 pass.

- [ ] Bundle the rays and colour them by height in `engine/aurora.c`. Done when: at 5,000 seeded points the light is within 3 of 255 of a double-precision copy of the page in `tests/aurora_probe.c`, and red is found only above the green. Cheaper substitute: a tint over the picture.
- [ ] Light the land by 1.75 and 1.65 times the sky's light in `engine/aurora.c`. Done when: the land's mean light stays under a quarter of the sky's in every second frame. Cheaper substitute: a brighter table.
- [ ] Lay the mist at the foot of the ranges in `engine/aurora.c` from the land's depth. Done when: at 5,000 seeded points it is within 3 of 255 of the copy, it is thicker on far land than on near, and none lies below the waterline. Cheaper substitute: one flat strip.
- [ ] Draw the boat, its rower, its lantern and the broken reflection in `engine/aurora.c`. Done when: it crosses once in 420 seconds, never touches the land, moves by less than a pixel between frames, and fades out where its hull is thinner than half a pixel. Cheaper substitute: a dot of light.
- [ ] Hold the second frames in `tools/check_frames.py`, with `tools/check_aurora.py` where it needs the page's state. Done when: the CPU's states pass §42's frames by composition and by tiles of 16 x 9 within 12 steps, as "Pixel acceptance" says for this painter, and the approved and the winter states still pass. Cheaper substitute: the second states alone.
- [ ] Record the cost with `tools/measure_aurora.c` in `docs/design-log.md`. Done when: the frame is at most 1.4 times the winter one at 1920 x 1080 or the reason is recorded. Cheaper substitute: a sentence.
- [ ] Run the passes with `python3 scripts/enhancement-pass.py --saver aurora --painter cpu`, each with its close-ups before and after, carry every change to the page, the painters and the frames, and file what is still open after the eighth. Done when: `python3 scripts/enhancement-pass.py --status --saver aurora --painter cpu` prints `clean` or `filed`, and every state still passes on the new frames with `LIMITS` untouched. Cheaper substitute: three commits called better by their writer.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `aurora: bundled rays, mist and a boat on the CPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, and the new tests in `tests/aurora_tests.c` fail when mist and boat are switched off.

## 46. Aurora's rays, mist and boat on the GPU

The same as §45, ported from the page's `curtains` and `shore` to `src/gpu/curtains.hlsl` and `src/gpu/shore.hlsl`, on top of the winter land of §23.

This section owns the detail and movement passes of Aurora's GPU painter (§32, `design/SPEC.md` "Enhancement passes"): once its picture matches the frames, at least three passes, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora", "The winter land", "The second look" and "Pixel acceptance", `design/frames/` and the second frames of §42.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; the mist and the boat are drawn again for each of the water's slopes, so their cost is multiplied; the lantern's light is far above white and must not spill into the blur as a block.

**Build order:**

1. Port both sources. Done when: `python3 tools/build_shaders.py --shader curtains shore` compiles them.
2. Hold the three pictures. Done when: approved, winter and second frames pass.

- [ ] Port the bundles, the red and the violet to `src/gpu/curtains.hlsl` behind the strength. Done when: it compiles, and strength 0 gives the living curtains with no channel different. Cheaper substitute: a tint in the grade.
- [ ] Port `mist` and `boat` to `src/gpu/shore.hlsl` behind the strength. Done when: the boat's and the mist's boxes of the 38 second state are inside `LIMITS["aurora"]` of §42's frame. Cheaper substitute: the winter shore.
- [ ] Hold the second frames in `tools/check_frames.py` for the GPU, with `tools/check_aurora.py` where it needs the page's state. Done when: the GPU's states pass §42's frames, and the approved and the winter states still pass. Cheaper substitute: the second states alone.
- [ ] Time the frame on the operator's card and record it in `docs/design-log.md`. Done when: the winter and the second frame at 1920 x 1080 and 3840 x 2160 stand side by side, and the second holds 60 frames a second at both. Cheaper substitute: the software renderer.
- [ ] Run the passes with `python3 scripts/enhancement-pass.py --saver aurora --painter gpu`, each with its close-ups before and after, carry every change to the page, the painters and the frames, and file what is still open after the eighth. Done when: `python3 scripts/enhancement-pass.py --status --saver aurora --painter gpu` prints `clean` or `filed`, and every state still passes on the new frames with `LIMITS` untouched. Cheaper substitute: three commits called better by their writer.
- [ ] Commit: `aurora: bundled rays, mist and a boat on the GPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, and the new check fails when the strength is held at 0.

## 47. Drift's eye, flippers and swim on the CPU

The operator on 2026-12-22: "The movement of the fish in drift are not realistic and the turtle's flippers seems detached and moving throug hthe turtle", and of the light on them, "the glowing tips of the back flippers". `design/SPEC.md` "The second look" answers it in the page. The simulation of §1 to §4 gives the fish their places here, so this section does not port the page's course: it ports the gear between beat and distance, the arrival out of the distance, the turtle's limbs and the eye. There is no reef.

When Drift's CPU picture first matches the frames of §42, Drift goes through the detail and movement passes of §32 (`design/SPEC.md` "Enhancement passes"): at least three, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift", "The living sea life", "The second look" and "Pixel acceptance", `design/frames/` and the second frames of §42.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape; seeds and settings are any bytes; a run lasts for days, so every phase is taken from the time modulo its period and never from a growing sum; the turtle's limb is followed in 12 steps for every point of the mesh, in every frame; the eye reads where the animals are, so a late step must not make it jump; a school that arrives must be in the simulation before it is seen, and its fish must not be created in view.

**Build order:**

1. Join the turtle's flippers. Done when: they pass the measures of §42.
2. Gear the fish to the water. Done when: the measures of §42 hold in the simulation.
3. Move the eye. Done when: it is as calm as the page's.

- [ ] Follow the turtle's four limbs in `engine/fish.c` as `limb` does, with the skin's direction read on the blade. Done when: at 24 stages of the stroke each point is within 1/512 of its place in a double-precision copy, and no flipper enters the shell by §42's measure. Cheaper substitute: the living flippers turned down.
- [ ] Shade the turtle's flippers in `engine/fish.c` with dark scales, dull seams, shade at the root and no gloss. Done when: no pixel of the outer third of a hind flipper is brighter than 110 of 255 at any of the 24 stages. Cheaper substitute: a darker colour alone.
- [ ] Gear the tail's beat to the distance swum in `engine/swim.c`. Done when: over ten minutes eight in ten fish of every kind swim 0.5 to 0.9 of their length in one beat, the beat's phase never jumps, and the ratio of beat, swing and speed stays in the range of §3. Cheaper substitute: a beat by the clock.
- [ ] Bring schools out of the distance and back into it in `engine/school_events.c`. Done when: over an hour no school rises from below or appears in view, each takes 30 seconds to come near and 30 to go, within 3, and no two fish overlap by the check of §2. Cheaper substitute: a fade.
- [ ] Turn and drift the eye in `engine/drift.c` towards the manta, the turtle or the jellyfish. Done when: over an hour it turns by at most 4 degrees a second and moves by at most 0.7 of a unit a second, and the same time always gives the same eye. Cheaper substitute: a fixed eye.
- [ ] Draw the near specks in `engine/drift.c`. Done when: a few soft specks lie within 4.2 of the glass in every frame, none brighter than 20 of 255 above the water behind it. Cheaper substitute: more far specks.
- [ ] Hold the second frames in `tools/check_frames.py`, with `tools/check_drift.py` where it needs the page's state, with the places of the fish taken from the page. Done when: the CPU's four states pass §42's frames by composition and by tiles of 16 x 9 within 12 steps, as "Pixel acceptance" says for this painter, and the approved and the living states still pass. Cheaper substitute: the turtle's state alone.
- [ ] Commit: `drift: the eye, joined flippers and geared fish on the CPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, and the new tests in `tests/drift_tests.c` and `tests/school_tests.c` fail when the living flippers or the clocked beat are put back.

> **Withdrawn:** 2026-12-23 | the operator on 2026-12-23, of the dive that takes the place of the second look of Drift: "Almost perfect. But I think the runner can handle the rest." The work goes on in D01 T05, and what he said of the turtle and the fish is checked there in §5 and §6.

## 48. Drift's eye, flippers and swim on the GPU

The same as §47 on top of the living sea life of §27: the turtle's limbs and shading in `src/gpu/turtle.hlsl`, the beat in `src/gpu/fish.hlsl`, the specks in `src/gpu/snow.hlsl`. Places, beats and the eye come from the engine, so both painters show one sea.

When Drift's GPU picture first matches the frames of §42, Drift goes through the detail and movement passes of §32 (`design/SPEC.md` "Enhancement passes"): at least three, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift", "The living sea life", "The second look" and "Pixel acceptance", `design/frames/` and the second frames of §42.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; the turtle's points are each followed five times over to read the skin's direction, 12 steps each time; beat and place come from the engine and may be a step old.

**Build order:**

1. Port the turtle. Done when: `python3 tools/build_shaders.py --shader turtle fish snow` compiles all three.
2. Hold the three pictures. Done when: approved, living and second frames pass.

- [ ] Port `limb` and the flippers' shading to `src/gpu/turtle.hlsl`. Done when: the turtle's box of the 385 second state is inside `LIMITS["drift"]` of §42's frame, and no hind flipper's tip is brighter than 110 of 255 at 24 stages. Cheaper substitute: the living turtle.
- [ ] Take each fish's beat and push from the engine in `src/gpu/fish.hlsl`. Done when: at 100 moments the tail's phase of every fish equals the engine's within a hundredth of a turn. Cheaper substitute: a beat in the shader.
- [ ] Port the near specks to `src/gpu/snow.hlsl`. Done when: the specks of the 38 second state are at the CPU painter's places within a pixel. Cheaper substitute: the far specks.
- [ ] Hold the second frames in `tools/check_frames.py` for the GPU, with `tools/check_drift.py` where it needs the page's state. Done when: the GPU's four states pass §42's frames, and the approved and the living states still pass. Cheaper substitute: the turtle's state alone.
- [ ] Time the frame on the operator's card and record it in `docs/design-log.md`. Done when: the living and the second frame at 1920 x 1080 and 3840 x 2160 stand side by side, and the second holds 60 frames a second at both. Cheaper substitute: the software renderer.
- [ ] Commit: `drift: the eye, joined flippers and geared fish on the GPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, and the new check fails when the strength is held at 0.

> **Withdrawn:** 2026-12-23 | the operator on 2026-12-23, of the dive that takes the place of the second look of Drift: "Almost perfect. But I think the runner can handle the rest." The work goes on in D01 T05, and what he said of the turtle and the fish is checked there in §5 and §6.

## 49. Star points and a Milky Way on the CPU

`design/SPEC.md` "The second look", "Starfield": stars are points until warp, the far band is made of small stars with dark lanes, and the clouds run from deep colour to a pale heart. It is drawn on the living star clouds of §34 in `engine/starfield.c` and `engine/clouds.c`. Stars lead: no cloud grows, comes nearer or is added.

This section owns the detail and movement passes of Starfield's CPU painter (§32, `design/SPEC.md` "Enhancement passes"): once its picture matches the frames, at least three passes, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Starfield", "The living star clouds", "The second look" and "Pixel acceptance", `design/frames/` and the second frames of §42.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape; seeds and settings are any bytes; a run lasts for days, so every phase is taken from the time modulo its period and never from a growing sum; a star smaller than a pixel twinkles as it moves, so its light is spread and its sum kept; the band has three grids of small stars at every pixel of the sky, in every frame.

**Build order:**

1. Draw points and streaks. Done when: they agree with a double-precision copy.
2. Draw the band and grade the clouds. Done when: the frames of §42 pass.

- [ ] Scale the streaks by speed in `engine/starfield.c`. Done when: at cruise no star moves by more than its own breadth in one exposure, those that pass near included, in warp the exposure is 1.35 times the living one, and the change over a start of warp shows no jump. Cheaper substitute: shorter streaks everywhere.
- [ ] Draw the band's three grids of stars and its dark lanes in `engine/starfield.c`. Done when: at 5,000 seeded points the light is within 3 of 255 of a double-precision copy, and the band's stars hold still against the sky between frames. Cheaper substitute: a picture of a band.
- [ ] Grade the clouds from deep to pale in `engine/clouds.c`. Done when: at 5,000 seeded points the colour is within 3 of 255 of the copy, and the share of sky under a cloud is that of the living frame within 1 percent. Cheaper substitute: a filter over the frame.
- [ ] Hold the second frames in `tools/check_frames.py`, with `tools/check_starfield.py` where it needs the page's state, in tile mode. Done when: the CPU's states pass §42's frames, and the approved and the living states still pass. Cheaper substitute: the second states alone.
- [ ] Record the cost with `tools/measure_starfield.c` in `docs/design-log.md`. Done when: the frame is at most 1.5 times the living one at 1920 x 1080 or the reason is recorded. Cheaper substitute: a sentence.
- [ ] Run the passes with `python3 scripts/enhancement-pass.py --saver starfield --painter cpu`, each with its close-ups before and after, carry every change to the page, the painters and the frames, and file what is still open after the eighth. Done when: `python3 scripts/enhancement-pass.py --status --saver starfield --painter cpu` prints `clean` or `filed`, and every state still passes on the new frames with `LIMITS` untouched. Cheaper substitute: three commits called better by their writer.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `starfield: points and a Milky Way on the CPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, and the new tests in `tests/starfield_tests.c` fail when the band is switched off.

## 50. Star points and a Milky Way on the GPU

The same as §49, ported from the page's second `cloudmix` and `star` sources to `src/gpu/cloudmix.hlsl` and `src/gpu/star.hlsl`, on top of the living star clouds of §35. In software the frame took 1.44 times the living one, which is itself the heaviest saver, so its cost on the operator's card is required work here.

This section owns the detail and movement passes of Starfield's GPU painter (§32, `design/SPEC.md` "Enhancement passes"): once its picture matches the frames, at least three passes, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Starfield", "The living star clouds", "The second look" and "Pixel acceptance", `design/frames/` and the second frames of §42.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320 and every shape from 1 x 4320 to 7680 x 1; no shader compiler on the machine; the band adds twelve lookups of a star to every pixel of the sky; cards differ in how a hash of large numbers rounds, which would move stars.

**Build order:**

1. Port both sources. Done when: `python3 tools/build_shaders.py --shader cloudmix star` compiles them.
2. Hold the picture and the time. Done when: frames and cost pass.

- [ ] Port the points and streaks to `src/gpu/star.hlsl`. Done when: it compiles, and strength 0 gives the living stars with no channel different. Cheaper substitute: shorter streaks everywhere.
- [ ] Port the band and the grade to `src/gpu/cloudmix.hlsl`. Done when: the band's stars stand at the CPU painter's places within a pixel on the operator's card and on the software renderer. Cheaper substitute: a picture of a band.
- [ ] Hold the second frames in `tools/check_frames.py` for the GPU, with `tools/check_starfield.py` where it needs the page's state. Done when: the GPU's states pass §42's frames, and the approved and the living states still pass. Cheaper substitute: the second states alone.
- [ ] Time the frame on the operator's card and record it in `docs/design-log.md`. Done when: the living and the second frame at 1920 x 1080 and 3840 x 2160 stand side by side, and the second holds 60 frames a second at both, tuned by skipping the grids where the band has no star and under opaque cloud before anything else, never by dropping one of the three grids. Cheaper substitute: the software renderer.
- [ ] Run the passes with `python3 scripts/enhancement-pass.py --saver starfield --painter gpu`, each with its close-ups before and after, carry every change to the page, the painters and the frames, and file what is still open after the eighth. Done when: `python3 scripts/enhancement-pass.py --status --saver starfield --painter gpu` prints `clean` or `filed`, and every state still passes on the new frames with `LIMITS` untouched. Cheaper substitute: three commits called better by their writer.
- [ ] Commit: `starfield: points and a Milky Way on the GPU`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, and the new check fails when the strength is held at 0.

## 51. Clock's hour, moon and night glow

The operator on 2026-12-22: "what does the moon show and why does it never change", and then to keep it. `design/SPEC.md` "The second look", "Clock": the dial and the wall take their colour from the hour, a small window shows tonight's moon, and the marks and hands glow after dusk. It is drawn on the made clock of §41 in `engine/clock.c`, which is Clock's only painter.

This section owns the detail and movement passes of Clock's CPU painter (§32, `design/SPEC.md` "Enhancement passes"): once its picture matches the frames, at least three passes, each leaving it visibly better, and none of them a review pass of this section.

**Phase:** 4
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Clock", "The living clock", "The second look" and "Pixel acceptance", `design/frames/` and the second frames of §42.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320 in every shape; seeds and settings are any bytes; a run lasts for days, so every phase is taken from the time modulo its period and never from a growing sum; the wall clock's date, hour and time zone are any values, valid or not, and may jump at any moment; the moon needs a day count without floating point and without a year limit under 2100; the engine cannot ask where it is, so the host gives the hemisphere from the time zone and north is the answer when it cannot; the glow is a blur and is kept for each size, so a cache keyed by nothing but size must not hold its strength.

**Build order:**

1. Count the hour and the moon. Done when: both agree with a double-precision copy.
2. Paint them. Done when: the frames of §42 pass.
3. Tell the engine the hemisphere. Done when: the window turns over in a southern time zone.

- [ ] Compute the hour's colours in `engine/clock_light.c` from the nine times of `HOURS`. Done when: at every minute of a day each channel is within 1 of 255 of a double-precision copy, and no minute changes any channel by more than 3. Cheaper substitute: four fixed dials.
- [ ] Give the engine the wall clock's offset from UTC in minutes in `engine/engine.h`, filled by the host in `src/saver.c`, and read by `engine/clock_light.c` for the moon alone. Done when: the same instant gives the same moon's age in Auckland, London and Honolulu, across a change to summer time and at both ends of a day, and an offset outside 14 hours either way counts as 0. Cheaper substitute: the local time taken as UTC.
- [ ] Compute the moon's age in `engine/clock_light.c` from the date, the time and the offset from UTC. Done when: it is within a hundredth of a month of the page's on every day from 2026 to 2100, and within a day of 24 published new and full moons named with their source in `tests/clock_tests.c`. Cheaper substitute: a table of one year.
- [ ] Draw the moon's window in `engine/clock.c`: rim, sky, disc, lit part and seas. Done when: at 2,000 seeded pixels inside it at eight ages the light is within 3 of 255 of the copy, and 30 following days give 30 different pictures. Cheaper substitute: eight fixed pictures.
- [ ] Give the engine the hemisphere from the host in `src/saver.c` and `engine/saver.h`. Done when: Johannesburg, Sydney and Santiago turn the moon over, London and New York do not, an unknown zone counts as north, and no setting is added. Cheaper substitute: north everywhere.
- [ ] Draw the glow of marks, hands and second dot in `engine/clock.c`. Done when: it is 0 from 07:00 to 18:12, brightest at 20:24, never under 0.62 of that until 05:12, lies on the second hand's own dot, laid over the night's cover and not halved by it, and moves no step a frame that the eye can see. Cheaper substitute: brighter marks.
- [ ] Hold the second frames in `tools/check_frames.py`, with `tools/check_clock.py` where it needs the page's state. Done when: the painter's three states pass §42's frames inside `LIMITS["clock"]`, the four approved states pass byte for byte and the six living ones still pass. Cheaper substitute: the second states alone.
- [ ] Run the passes with `python3 scripts/enhancement-pass.py --saver clock --painter cpu`, each with its close-ups before and after, carry every change to the page, the painters and the frames, and file what is still open after the eighth. Done when: `python3 scripts/enhancement-pass.py --status --saver clock --painter cpu` prints `clean` or `filed`, and every state still passes on the new frames with `LIMITS` untouched. Cheaper substitute: three commits called better by their writer.
- [ ] Let the website follow in the same push: it draws with this painter, so its running saver and `stills/` change with it, and so do the README's pictures. Done when: `python3 -m unittest tests.test_site` passes with its flash test, and after the push `python3 tools/drift.py --built build/site` names nothing old. Cheaper substitute: a later push.
- [ ] Commit: `clock: the hour, tonight's moon and a night glow`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, and the new tests in `tests/clock_tests.c` fail when the date is held still.

## Verification

- `python3 tools/soak.py --engine drift` runs ten hours with no overlap.
- Every state of `design/frames/` still passes.
- Every living state of `design/frames/living/` passes on both Silk painters.
- Aurora's three winter states of `design/frames/living/` pass on both Aurora painters, and its three approved states still pass at strength 0.
- Drift's living picture is the dive, verified by `TODO-05-drift-dive.md`; its approved states still pass here at strength 0.
- Starfield's four living states of `design/frames/living/` pass on both Starfield painters, in tile mode on the CPU, and its approved states still pass at strength 0.
- `python3 tools/nebula_volume.py` prints the SHA-256 it records and exits 0.
- The living Starfield's frame on the operator's RTX 2060 is timed and recorded in `docs/design-log.md` (§35).
- Glyphfall's six living states of `design/frames/living/` pass on both Glyphfall painters inside `LIMITS["glyphfall"]`, and its approved states still pass at strength 0.
- At strength 1 every cell has the same sign, the same run and the same length in both Glyphfall painters (§39).
- Clock's six living states of `design/frames/living/` pass on the Clock painter inside `LIMITS["clock"]`, and its four approved states still pass byte for byte on `clock_ops`.
- The cause of the rough rim in the browser's approved Clock frames is recorded in `docs/design-log.md` (§40).
- The second states of `design/frames/second/` pass on every painter of Silk, Aurora, Starfield and Clock, and the living and approved states still pass (§42 to §46, §49 to §51).
- `python3 scripts/enhancement-pass.py --status` prints `clean` or `filed` for every saver and painter.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
