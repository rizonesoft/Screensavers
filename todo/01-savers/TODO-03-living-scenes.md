---
schema_version: 1
id: living-scenes
domain: 01-savers
status: active
title: "TODO-03 -- Living scenes"
---

# TODO-03 -- Living scenes

> **Goal:** Each saver moves because something causes it: fish that see and avoid each other, cloth in moving air, a night with a course.

> **Current state:** Measured 2026-12-17. In the design every motion is a formula of time. Drift's fish follow set paths and can pass through one another. The operator asked on 2026-12-17 for collision detection, proper physics, realistic light and movement in Drift, and for improvements of this kind to all six; then for clouds less like cotton, more kinds of fish, schools that behave like real ones, and realistic mountains. §12 to §14 change the design page before anything is ported, so each picture is built once. On 2026-12-20 the operator began a round of fixes and improvements, one saver at a time, each shown as a video before it is imported: the living Silk is in the page behind `silkLive` and in `design/SPEC.md`, drawn so far only by Mesa llvmpipe, and §17 to §20 and §7 prove and build it. He said of Aurora that "the mountains are pixelated and look unrealistic": the winter land is in the page behind `auroraLive` and in `design/SPEC.md`, drawn so far only by Mesa llvmpipe, §21 to §23 prove and build it, and §24 is its snow up close.

## Inputs

- `design/SPEC.md`: "What is decided" holds the operator's words, and "Changing the design" the rule that the reference state stays drawable.
- `engine/drift_state.c` from D01 T01 §13: the fixture that proves the painter after the motion changes.
- -> XREF: D01 T01 §13 -- the state that the simulation replaces
- -> XREF: D01 T02 §13 -- the painter that draws the simulated fish
- -> XREF: D01 T04 §3 -- the flash rule that every event here must keep

## Outcome

- No two fish overlap in an hour of simulated time, and each swims by its own tail.
- An hour of any saver never repeats, and its approved frames can still be drawn and still pass.

**Adjacency:** all=not-applicable (motion and light keep no record and add no setting)

**Adjacency rationale:** No section here adds a setting: the improvements are the saver, not an option of it.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | A simulated school | T01 §13 | [x] |
| 2 | §2 | Fish that never pass through each other | §1, T01 §16 | [ ] |
| 3 | §3 | Swimming as a fish swims | §2 | [ ] |
| 4 | §4 | A school that answers | §3 | [ ] |
| 5 | §5 | Light on moving fish | §3, T02 §13 | [ ] |
| 6 | §6 | Water that feels the fish | §3, T02 §14, T01 §16 | [ ] |
| 7 | §7 | Living Silk on the GPU | §20, T02 §4 | [ ] |
| 8 | §8 | A night of northern lights | T02 §11 | [ ] |
| 9 | §9 | Places to fly through | T02 §7 | [ ] |
| 10 | §10 | Rain that comes in showers | T01 §3, T02 §5 | [ ] |
| 11 | §11 | A clock in living light | T01 §7 | [ ] |
| 12 | §12 | Star clouds that look like clouds | -- | [x] |
| 13 | §13 | Real mountains for Aurora | -- | [x] |
| 14 | §14 | More kinds of life in Drift | -- | [x] |
| 15 | §15 | Schools that behave like real schools | §4, §14 | [ ] |
| 16 | §16 | A slow glide through the fjord | T02 §11 | [ ] |
| 17 | §17 | Living Silk proved in the design page | -- | [ ] |
| 18 | §18 | Silk in its true shape on every screen | §17, T01 §2 | [ ] |
| 19 | §19 | Gusts of air through Silk on the CPU | §18 | [ ] |
| 20 | §20 | Shade and slope light on the living Silk | §17, §19 | [ ] |
| 21 | §21 | Winter mountains proved in the design page | §17 | [ ] |
| 22 | §22 | Winter mountains baked for the CPU painter | §21, T01 §15 | [ ] |
| 23 | §23 | Winter mountains on the GPU | §21, T02 §9, T02 §11 | [ ] |
| 24 | §24 | Snow that holds up close | §21 | [ ] |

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
- [ ] Commit: `engine: fish never overlap`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted. Link `tools/check_contacts.c` against the freestanding engine objects. Run it with `0 100` for the hourly seeds and `12345 12346 10` for the ten-hour swept soak. Also run the §1 native and Windows hour comparison, warmed timing, `tools/check_school.py` and all 15 Drift reference captures.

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
- [ ] Let two neighbouring columns now and then share a run of signs in `engine/shower.c`. Done when: it happens 5 to 15 times a minute and reads as no word. Cheaper substitute: a message.
- [ ] Draw the showers alike in both painters in `engine/shower.c`. Done when: every cell has the same sign in both. Cheaper substitute: the GPU only.
- [ ] Keep strength zero as the approved picture in `tools/check_frames.py`. Done when: the four glyphfall states pass with it. Cheaper substitute: new frames.
- [ ] Commit: `glyphfall: showers`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 11. A clock in living light
> **Started:** 2026-12-20T18:19Z

The approved clock under a light that moves, as on a wall through a day.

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

The living Silk is in `design/screensavers.html` since 2026-12-20, behind `silkLive` (0 in the page, 1 with `#living` or the L key), and `design/SPEC.md` "The living Silk" is its contract. It was drawn and measured with the page's shader source on Mesa llvmpipe, never in a browser, and its pictures in `docs/design-log/silk-living/` are mockups, not reference frames. This section draws the page in Chromium, proves what the design log claims and writes the reference frames the painters are held to. It changes no look: a difference from the mockups is a finding, not a new design.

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

- [ ] Draw the approved states with the page as it is in `design/check_preview.py`. Done when: `python3 design/check_preview.py --savers silk` exits 0 with `LIMITS` unchanged and `gl.getError()` is 0. Cheaper substitute: the Mesa numbers of `docs/design-log.md`.
- [ ] Add `LIVING`, a mapping apart from `STATES`, to `design/check_preview.py`: `silk-living-12`, `silk-living-38`, `silk-living-70` and `silk-living-140`, each `("silk", t, "silkLive=1")`, kept in `design/frames/living/` and chosen by `--living`. Done when: `STATES` still has 22 entries and `--living` reads and writes only the living set. Cheaper substitute: four more entries in `STATES`.
- [ ] Write the living frames with `python3 design/check_preview.py --living --write --savers silk`. Done when: four 960 x 540 PNGs are in `design/frames/living/`, written whole or not at all, and `python3 design/check_preview.py --living` passes with every planted difference caught. Cheaper substitute: copying the mockups.
- [ ] Compare each living frame with its mockup in `tests/test_silk_living.py`, using `compare("silk", ...)`. Done when: `silk-living-12`, `-38`, `-70` and `-140` are inside `LIMITS["silk"]` of `docs/design-log/silk-living/`, or the difference is recorded in `docs/design-log.md` with both pictures. Cheaper substitute: a raised limit.
- [ ] Compare the other screens with their mockups in `tests/test_silk_living.py`. Done when: the page at strength 1 and 38 seconds, drawn at 540 x 960, 720 x 720 and 1720 x 720, is inside `LIMITS["silk"]` of `silk-living-38-tall.png`, `-square.png` and `-wide.png`. Cheaper substitute: 16:9 alone.
- [ ] Prove in `tests/test_silk_living.py` that strength 1 is not the approved picture. Done when: at 12, 38 and 70 seconds the worst-channel difference from strength 0 has a mean over 4 steps (Mesa measured 10.2, 8.1 and 8.0), and the test fails when `live` is forced to 0. Cheaper substitute: a test that cannot fail.
- [ ] Prove the gusts' times in `tests/test_silk_living.py`. Done when: the half of the picture a gust is in differs more from strength 0 than the other half at 12 seconds (right, Mesa 13.2 against 7.2) and no slot before 0 is read at 0 seconds. Cheaper substitute: one moment.
- [ ] Prove the bounds in `tests/test_silk_living.py` over ten minutes of frames two seconds apart. Done when: the ten-minute mean of each of 16 x 9 tiles is within 12 steps of strength 0 (Mesa 5.05) and the blue channel is at 255 in under 1 percent of pixels on average (Mesa 0.45). Cheaper substitute: one frame.
- [ ] Prove the flash rule in `tests/test_silk_living.py` over 40 seconds at 60 frames a second from 5 seconds. Done when: no quarter of the screen changes its mean by more than 1 step between two frames (Mesa 0.113). Cheaper substitute: the whole-frame mean.
- [ ] Prove the L key and `#living` in `tests/test_silk_living.py`. Done when: each sets `silkLive` to 1, L pressed again sets it to 0, and the page then equals the approved frame again. Cheaper substitute: reading the script.
- [ ] Draw the living Silk in Firefox in `tests/test_silk_living.py`. Done when: all four states draw with zero WebGL errors. Cheaper substitute: Chromium alone.
- [ ] Put the browser's numbers beside the Mesa ones in `docs/design-log.md`. Done when: the entry of 2026-12-20 names the browser, its renderer and each number above. Cheaper substitute: a sentence.
- [ ] Commit: `design: living Silk proved in the page`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 design/check_preview.py --living` exits 0 with 4, and `python3 -m unittest tests.test_silk_living` passes and fails when `live` is forced to 0 in `design/screensavers.html`.

## 18. Silk in its true shape on every screen

The page before 2026-12-20 laid Silk out in fractions of the screen, so a tall screen squeezed the folds and an ultrawide one stretched them flat (`docs/design-log/silk-living/silk-38-tall-before.png`, `silk-38-wide-before.png`). The contract now lays the cloth out in a 16:9 box (`design/SPEC.md` "The living Silk", "The box"), at every strength, and `engine/silk.c` still uses screen fractions. A 16:9 screen is unchanged, so the three approved frames and D01 T01 §2 hold.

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
- [ ] Commit: `silk: gusts of air on the CPU`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0, `python3 tools/check_silk.py "$scratch/probe.so"` passes its gust and living-edge comparisons, and both fail when the lift is set to zero in `engine/silk.c`.

## 20. Shade and slope light on the living Silk

The last of the living Silk on the CPU: `design/SPEC.md` "The living Silk" ("Shade", "Light on the slopes"). With it the CPU painter draws the whole living picture, so this section also holds it to the living reference frames of §17, makes the living Silk what the page shows, and keeps every check of the approved picture alive by setting strength 0 where it draws one.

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
- [ ] Commit: `silk: shade and light on the folds`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0, `python3 tools/check_frames.py silk` and `python3 tools/check_frames.py --living silk` pass, and the living check fails when the shade is set to zero in `engine/silk.c`.

## 21. Winter mountains proved in the design page

The operator said of Aurora on 2026-12-20: "the mountains are pixelated and look unrealistic". The winter land is in `design/screensavers.html` since then, behind `auroraLive` (0 in the page, 1 with `#living` or the L key), and `design/SPEC.md` "The winter land" is its contract. It was drawn and measured from the page's own script and shaders on Mesa llvmpipe, never in a browser, and its pictures in `docs/design-log/aurora-winter/` are mockups, not reference frames. This section draws the page in Chromium, proves what the design log claims and writes the reference frames the painters are held to. It changes no look: a difference from the mockups is a finding, not a new design. Known limits the operator was told before he said "Yes, bring it in": up close the snow's edge is still blotchy (§24), the near snow is a little soft at 3840 x 2160 (§24), and a tall screen shows the left mountain alone, as the approved picture does.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora", "The winter land" and "Pixel acceptance", `design/frames/`, `docs/design-log/aurora-winter/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** strict WebGL 2 and GLSL ES 3.00 in current Chromium and Firefox, checked through headless Chromium's software renderer on Linux, WSL and Windows; a browser without float render targets, where the maps are `RGBA8`; a lost and restored context; concurrent or interrupted writes of reference frames; a page whose script fails must fail the check, never draw the approved picture in silence; `STATES` and its 22 frames are read by `tools/check_frames.py` and `tests/test_check_frames.py` and must not change here; `tests/test_aurora_mountains.py` holds the approved land and must pass untouched.

**Build order:**

1. Draw the page at both strengths in `design/check_preview.py`. Done when: strength 0 passes the approved frames and strength 1 draws without a WebGL error.
2. Write the winter frames and their tests. Done when: `tests/test_aurora_winter.py` fails with the winter code switched off.

- [ ] Draw the approved states with the page as it is in `design/check_preview.py`. Done when: `python3 design/check_preview.py --savers aurora` exits 0 with `LIMITS` unchanged, `gl.getError()` is 0 and `python3 -m unittest tests.test_aurora_mountains` passes. Cheaper substitute: the Mesa numbers of `docs/design-log.md`.
- [ ] Add `aurora-living-3`, `aurora-living-38` and `aurora-living-140` to `LIVING` in `design/check_preview.py`, each `("aurora", t, "auroraLive=1")`, kept in `design/frames/living/`. Done when: `STATES` still has 22 entries and `--living --savers aurora` reads and writes only these three. Cheaper substitute: three more entries in `STATES`.
- [ ] Write the winter frames with `python3 design/check_preview.py --living --write --savers aurora`. Done when: three 960 x 540 PNGs are in `design/frames/living/`, written whole or not at all, and `python3 design/check_preview.py --living` passes with every planted difference caught. Cheaper substitute: copying the mockups.
- [ ] Compare each winter frame with its mockup in `tests/test_aurora_winter.py`, using `compare("aurora", ...)`. Done when: `aurora-living-3`, `-38` and `-140` are inside `LIMITS["aurora"]` of `docs/design-log/aurora-winter/aurora-winter-3.png`, `-38.png` and `-140.png`, or the difference is recorded in `docs/design-log.md` with both pictures. Cheaper substitute: a raised limit.
- [ ] Prove in `tests/test_aurora_winter.py` that strength 1 is not the approved land. Done when: at 38 seconds the worst-channel difference from strength 0 over the land's pixels (alpha of `q.land_` over 0.5) has a mean over 4 steps (Mesa measured 15.2 at 960 x 540 over the pixels that differ above the waterline, 30 percent of them), and the test fails when `fine` is forced to 0 in all three programs. Cheaper substitute: a test that cannot fail.
- [ ] Prove the near shore in `tests/test_aurora_winter.py`. Done when: read back at strength 1, no texel of the first row of `peaks` (z = 1.4) is above 0.03 (Mesa measured 0.014 at most, and 0.83 in the approved map, the wall the taper removes), and at strength 0 the approved map is unchanged. Cheaper substitute: looking at a picture.
- [ ] Prove the water's thirteen slopes in `tests/test_aurora_winter.py`. Done when: at 1920 x 1080 and 38 seconds, in the reflection box of columns 950 to 1377 and rows 850 to 969, the mean step of the green channel between neighbours in a row is under 0.6 times the approved water's (Mesa measured 2.85 against 5.82), and the test fails with seven slopes. Cheaper substitute: looking at a picture.
- [ ] Prove the cache at strength 1 in `tests/test_aurora_winter.py`. Done when: `peaks` builds once, `land` traces 16 `gl.drawArrays` passes once per size and 0 across the next 100 frames, pressing L builds and traces once more, and pressing L again gives the approved frame inside `LIMITS["aurora"]`. Cheaper substitute: reading the script.
- [ ] Prove the cost at strength 1 in `tests/test_aurora_winter.py`, with `gl.readPixels` as the clock. Done when: the first picture at 960 x 540 takes at most 1.5 times the approved land's in the same session and a later frame at most 1.1 times (Mesa llvmpipe measured 21.4 s against 17.0 s at 3840 x 2160 and 0.95 s against 0.91 s for a later frame at 1920 x 1080), and both pairs are recorded. Cheaper substitute: one size without the approved land beside it.
- [ ] Draw strength 1 without float render targets in `tests/test_aurora_winter.py`. Done when: with `HDR` forced false the three states draw with zero WebGL errors and the land's mean differs from the float path by under 2 steps. Cheaper substitute: the float path alone.
- [ ] Lose and restore the context at strength 1 in `tests/test_aurora_winter.py`. Done when: after `WEBGL_lose_context` and its restore the 38 second state equals the one before inside `LIMITS["aurora"]`. Cheaper substitute: a reload.
- [ ] Draw the winter land in Firefox in `tests/test_aurora_winter.py`. Done when: all three states draw with zero WebGL errors. Cheaper substitute: Chromium alone.
- [ ] Put the browser's numbers beside the Mesa ones in `docs/design-log.md`. Done when: the entry "Winter mountains for Aurora" names the browser, its renderer and each number above. Cheaper substitute: a sentence.
- [ ] Commit: `design: winter mountains proved in the page`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 design/check_preview.py --living` exits 0 with Silk's four and Aurora's three, `python3 -m unittest tests.test_aurora_mountains` passes untouched, and `python3 -m unittest tests.test_aurora_winter` passes and fails when `fine` is forced to 0 in `design/screensavers.html`.

## 22. Winter mountains baked for the CPU painter

The CPU painter draws Aurora's land from `engine/fjord_data.h`, a table of 2240 x 352 facets that `tools/bake_fjord.c` traces through the fixed-point copy of the page's `peaks` and `land` in `engine/fjord.c`. This section adds the winter land of `design/SPEC.md` "The winter land" to that copy and bakes a second table. The approved table stays: `im_engine_render`, `aurora_render` and `aurora_ops` keep drawing it, and a new `aurora_winter_ops`, chosen by the player, draws the winter one, as D01 T03 §19 does for Silk. The water's thirteen slopes are the last step, because they are the only part that costs time in every frame.

Numbers the port must keep, all from the contract: the cubic B-spline weights and their slopes; the taper over 1.2 from z = 1.4; four sets of gullies at 2.5, 5, 10 and 20 cells a unit with weights 0.5, 0.25, 0.125 and 0.0625, slope strength 2 capped at 1.1 over the steepness, branch strength 2 and depth 0.10; crags 0.030, 0.013 and 0.006; the settle between `x - 0.014` and `x + 0.010` in six halvings; snow from 0.56 to 0.70 of the normal's height; lights `(-0.52, 0.72, 0.34)` and `(0.62, 0.64, 0.30)`, both made unit length; wrap 0.20; shadow floor 0.14 with a spread of 0.30; sky light 0.20; gain 1.05.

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
- [ ] Commit: `aurora: winter mountains in the CPU painter`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit, `python3 tools/check_frames.py` passes the 22 approved states and the living set, and `tests/test_fjord_winter.py` fails when `detail_winter` or `trace_winter` falls back to the approved function.

## 23. Winter mountains on the GPU

The winter land of `design/SPEC.md` "The winter land" in the GPU painter: the `fine` branches of the page's `peaks`, `land` and `shore`, ported to `src/gpu/peaks.hlsl`, `src/gpu/land.hlsl` and `src/gpu/shore.hlsl`. Strength 0 is the approved picture. The page adds no program for it, so `tools/build_shaders.py` keeps its 32 entry points.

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
- [ ] Draw the before and after as mockups and a video with the mountains up close at 1920 x 1080 and 3840 x 2160. Done when: the files are in `docs/design-log/aurora-winter/` and the operator has seen the video. Cheaper substitute: stills alone.
- [ ] Write the operator's words and the changed numbers into `docs/design-log.md` and `design/SPEC.md` "The winter land". Done when: the contract's numbers equal the page's and his words are quoted with their date. Cheaper substitute: the page alone.
- [ ] Commit: `design: snow that holds up close`

**Test checkpoint:** `python3 design/check_preview.py` exits 0 with its 22 states, `python3 -m unittest tests.test_aurora_mountains` passes untouched, and the operator's words on the new close-up are in `docs/design-log.md`.

## Verification

- `python3 tools/soak.py --engine drift` runs ten hours with no overlap.
- Every state of `design/frames/` still passes.
- Every living state of `design/frames/living/` passes on both Silk painters.
- Aurora's three winter states of `design/frames/living/` pass on both Aurora painters, and its three approved states still pass at strength 0.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
