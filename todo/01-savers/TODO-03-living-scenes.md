---
schema_version: 1
id: living-scenes
domain: 01-savers
status: active
title: "TODO-03 -- Living scenes"
---

# TODO-03 -- Living scenes

> **Goal:** Each saver moves because something causes it: fish that see and avoid each other, cloth in moving air, a night with a course.

> **Current state:** Measured 2026-12-17. In the design every motion is a formula of time. Drift's fish follow set paths and can pass through one another. The operator asked on 2026-12-17 for collision detection, proper physics, realistic light and movement in Drift, and for improvements of this kind to all six; then for clouds less like cotton, more kinds of fish, schools that behave like real ones, and realistic mountains. §12 to §14 change the design page before anything is ported, so each picture is built once.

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
| 7 | §7 | Silk that hangs and catches air | T01 §2, T02 §4 | [ ] |
| 8 | §8 | A night of northern lights | T02 §11 | [ ] |
| 9 | §9 | Places to fly through | T02 §7 | [ ] |
| 10 | §10 | Rain that comes in showers | T01 §3, T02 §5 | [ ] |
| 11 | §11 | A clock in living light | T01 §7 | [ ] |
| 12 | §12 | Star clouds that look like clouds | -- | [x] |
| 13 | §13 | Real mountains for Aurora | -- | [x] |
| 14 | §14 | More kinds of life in Drift | -- | [x] |
| 15 | §15 | Schools that behave like real schools | §4, §14 | [ ] |
| 16 | §16 | A slow glide through the fjord | T02 §11 | [ ] |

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

## 7. Silk that hangs and catches air

The approved folds, moved by something. At rest the picture is the approved one.

**Phase:** 4
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Silk" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `engine/cloth.c`. Done when: a breath of air runs through a ribbon.
2. Set it to zero. Done when: the approved frames pass.

- [ ] Send slow gusts along the ribbons in `engine/cloth.c`. Done when: a gust enters at one side, runs through and fades. Cheaper substitute: a faster sine.
- [ ] Let the front ribbon shade those behind it in both Silk painters. Done when: where they cross the far one is darker by 5 to 20 percent. Cheaper substitute: nothing.
- [ ] Keep the ribbons' size and colours within the design in `engine/cloth.c`. Done when: the mean of each of 16 x 9 tiles over ten minutes is within 12 steps of the approved design's. Cheaper substitute: a new look.
- [ ] Keep strength zero as the approved picture in `tools/check_frames.py`. Done when: the three silk states pass with it. Cheaper substitute: new frames.
- [ ] Commit: `silk: gusts and shade`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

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

## Verification

- `python3 tools/soak.py --engine drift` runs ten hours with no overlap.
- Every state of `design/frames/` still passes.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
