---
schema_version: 1
id: gpu-scenes
domain: 01-savers
status: active
title: "TODO-02 -- GPU scenes, equal to the design"
---

# TODO-02 -- GPU scenes, equal to the design

> **Goal:** With a graphics card each saver draws the design's own picture at any size, within the limits two correct cards differ by.

> **Current state:** Measured 2026-12-17. No GPU code exists here. Impossible SDK at `629f15f` opens a Direct3D 11 device (`include/impossible/gpu.h`) and compiles shaders (`tools/shaders.py`), and has no drawing call yet: its D09 T03 §6 to §12 are open, and its method list lacks what these scenes use. `tools/sdk_needs.json` lists that, the SDK has the request, and `python3 tools/sdk_ready.py gpu` is the probe behind the Need `sdk-gpu`: the rows become ready by themselves when the SDK ships it.

## Inputs

- `design/SPEC.md`: "Glossary of the page" names each pass; "Pixel acceptance" is the measure.
- `design/screensavers.html`: the shaders to port, number by number.
- `tools/sdk_needs.json` and `tools/sdk_ready.py`: what is needed of the SDK's GPU tier, and whether it is there.
- -> XREF: D01 T01 §13 -- the state these painters draw
- -> XREF: D01 T03 §5 -- the light that builds on them
- -> XREF: D01 T04 §2 -- the long run that tests them
- -> XREF: D01 T05 §19 -- the dive in the GPU painter of §14

## Outcome

- The states of Silk, Aurora, Drift, Starfield and Glyphfall pass `tools/check_frames.py --gpu` at 960 x 540, and the uncommitted references pass at 1080p and 4K. Clock is flat drawing and has the CPU painter alone (D01 T01 §7).
- A missing, lost or slow card never shows a black or stuttering screen.

**Adjacency:** all=not-applicable (painters keep no record and have no setting; those belong to D01 T01 §5 and §11)

**Adjacency rationale:** The GPU painters read the engine's state and the choices and store nothing.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Every shader through the pinned compiler | T03 §12, T03 §13, T03 §14 | [x] |
| 2 | §2 | GPU canvas and render targets | §1, T01 §4 | [ ] |
| 3 | §3 | Bloom, film curve and dither | §2 | [ ] |
| 4 | §4 | Silk on the GPU | §2 | [ ] |
| 5 | §5 | Glyphfall on the GPU | §3 | [ ] |
| 6 | §6 | Star streaks on the GPU | §3, T01 §13 | [ ] |
| 7 | §7 | Cloud volume on the GPU | §6 | [ ] |
| 8 | §8 | The shared sea map | §2, T01 §13 | [ ] |
| 9 | §9 | Aurora's land and stars | §3, §8 | [ ] |
| 10 | §10 | Curtains of light | §9 | [ ] |
| 11 | §11 | The fjord's water | §10 | [ ] |
| 12 | §12 | Drift's water and shafts | §3, §8 | [ ] |
| 13 | §13 | Fish on the GPU | §12, T01 §16 | [ ] |
| 14 | §14 | Manta, slow swimmers and specks | §13 | [ ] |
| 15 | §15 | Falling back and keeping pace | §4, §5, §7, §11, §14 | [ ] |

## 1. Every shader through the pinned compiler

> **Started:** 2026-12-17T05:21Z

**Corrected 2026-12-17:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-17T05:22Z; its review chain is kept as `docs/reviews/01-savers/D01-T02-s1-chain1.md`.

Nobody has yet put shaders of this size through the SDK's compiler. This finds out first, and it needs no graphics card.

**Phase:** 0
**Needs:** none
**Surface:** no
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine; build-host failures (missing pinned SDK commit in `sdk.json`, unavailable compiler cache, broken `#include "common.hlsl"`, full or locked output directory, or interrupted multi-shader rebuilds) must resolve the pinned SDK without silent fallback, fail nonzero with actionable diagnostics naming the exact failing shader or host fault, never publish partial or mixed-generation shader sets into `--out`, and recover cleanly on retry (distinguishing build-host errors from compiler refusals recorded in `docs/shaders.md`).

**Corrected 2026-12-17:** Verified all shaders in `design/screensavers.html` (24 `program(...)` calls after `D01 T03 §12..§14`) and pinned SDK `a5ddf3e5de0a97b91c9dbed7552184d213d7b8f1` (`tools/shaders.py` with cached `vkd3d-compiler-2.2`, `abi/tiers.json`), and folded all 4 plan-review findings from `D01-T02-s1-chain1.md`: (1) port every shader in `design/screensavers.html` to `src/gpu/*.hlsl`, giving 25 HLSL files / 32 compiled entrypoints (`fullscreen` VS + 17 fullscreen PS `silk`, `rain`, `clouds`, `cloudmix`, `waves`, `shafts`, `blur`, `water`, `peaks`, `land`, `curtains`, `skyback`, `shore`, `down`, `up`, `grade`, `cloudnoise` + 7 paired VS/PS `star`, `fish`, `manta`, `turtle`, `jelly`, `snow`, `stars`), preserving exact reference wave-sampling stages and explicit LODs (`fish` VS `SampleLevel` LOD `3.2`, `snow` VS `SampleLevel` LOD `1.0`, `manta`/`turtle`/`jelly` PS `sunlight` `SampleLevel` LOD `0.8`, zero unneeded VS wave reads in `manta`/`turtle`/`jelly`); (2) keep one single definition of `h1`, `h3`, `h4`, `vn`, `fbm`, and `ign` (plus shared constants/helpers) in `src/gpu/common.hlsl`, verified by a comment-stripping definition-aware recursive scan of `src/gpu/` requiring exactly 1 definition of each helper in `common.hlsl` and 0 elsewhere (plus negative tests for duplicate and missing definitions and a real compilation through `#include "common.hlsl"`); (3) write `tools/build_shaders.py` to resolve the pinned SDK strictly from `sdk.json` via `app_build.sdk_at` (no fallback to floating `../SDK`), compile all 32 targets into a staging directory inside `--out`, parse each emitted C byte array back to raw DXBC bytes verifying its declared length, validate each raw DXBC buffer with `shaders.py check-bytecode --profile <profile> --tiers <pinned_sdk/abi/tiers.json>`, atomically publish the complete 32-file set with backup/rollback so failed builds never leave partial or mixed outputs, and print exact shader file/profile/entry diagnostics on any failure; (4) document every `vkd3d-compiler` refusal, quirk, or HLSL translation detail in `docs/shaders.md` with file:line, root cause, and resolution (either HLSL fix or SDK `contribute.py` commit), distinguishing compiler refusals from build-host failures; (5) add `tests/test_shaders.py` verifying exact 32-target stage/profile/entry coverage matching `design/screensavers.html`, wave-sampling stage/LOD assertions, deterministic byte-for-byte reproducibility across two fresh output directories, broken-shader and broken-include failure diagnostics + output-set preservation on failed rebuild, corrupted-bytecode and mismatched-profile rejection by `check-bytecode`, and single-definition invariants.

**Build order:**

1. Port the page's shaders to `src/gpu/*.hlsl`. Done when: each compiles to DXBC 5.0.
2. Write down what did not. Done when: every refusal has an owner.

- [x] Port `silk`, `rain`, `star` and `clouds` from `design/screensavers.html` to `src/gpu/`. Done when: `../SDK/tools/shaders.py compile` gives bytecode for each with profile vs_5_0 or ps_5_0. Cheaper substitute: a compiler of Windows.
- [x] Port `waves`, `shafts`, `blur`, `water`, `fish`, `manta` and `snow` to `src/gpu/`. Done when: each compiles, the waves are read in the vertex shader too. Cheaper substitute: leaving the hard one.
- [x] Port `peaks`, `land`, `curtains`, `skyback`, `stars` and `shore` to `src/gpu/`. Done when: each compiles with its loops. Cheaper substitute: unrolling by hand.
- [x] Port `down`, `up`, `grade` and `cloudnoise` to `src/gpu/`. Done when: each compiles. Cheaper substitute: a float target of 8 bits.
- [x] Keep one copy of the hashes and noise in `src/gpu/common.hlsl`. Done when: a test finds no second definition of `h1`, `h3`, `h4`, `vn` or `fbm`. Cheaper substitute: a copy in each file.
- [x] Write `tools/build_shaders.py` that compiles every shader of `src/gpu/` with the pinned SDK. Done when: a second run gives the same bytes and a broken shader is named. Cheaper substitute: a command typed by hand.
- [x] Answer each refusal of the compiler in `docs/shaders.md`. Done when: each has the line, the cause and either a way round it in the shader or a commit in the SDK with `contribute.py`. Cheaper substitute: a list for later.
- [x] Commit: `gpu: the shaders compile`

**Test checkpoint:** `python3 tools/build_shaders.py` exits 0 twice with the same bytes, and fails when one shader is broken.

> **Verified:** 2026-12-17 | §1 | e3d8e993b6d1cf0d1a186b1994a6ec5ca145b8bc
> **Review:** `docs/reviews/d01-t02-s1.json`

## 2. GPU canvas and render targets

The frame on the card: half-float targets, a four-sample target with depth, and a swap chain in the saver's window.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Glossary of the page" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/canvas.c`. Done when: a test shader fills the screen.
2. Resize it 1,000 times. Done when: nothing leaks.

- [ ] Pin the SDK commit that passes `python3 tools/sdk_ready.py gpu` in `sdk.json`, in a commit of its own. Done when: the build passes on it and the Need is met. Cheaper substitute: an unpinned SDK.
- [ ] Open the card and the swap chain for each saver window in `src/gpu/canvas.c`. Done when: the window presents at the screen's rate and its colour reads back. Cheaper substitute: a copy through the processor.
- [ ] Make the targets of the page's `pool` per size in `src/gpu/canvas.c`. Done when: each size has its own and two windows never share a pixel. Cheaper substitute: one set.
- [ ] Read a frame back for the checker in `src/gpu/read_back.c`. Done when: `saver-frames --gpu` writes the same bytes twice. Cheaper substitute: a screen capture.
- [ ] Raise the program to tier 6 in `app.json` and `CMakeLists.txt`. Done when: the measured tier equals the declared one. Cheaper substitute: a higher one early.
- [ ] Commit: `gpu: canvas and render targets`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 3. Bloom, film curve and dither

The last step of five savers. An error here is an error in all of them.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Rules for all six" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/finish.c`. Done when: a known picture gives the page's result.
2. Turn each part off. Done when: each has its own test.

- [ ] Halve and blur six times with the page's `down` in `src/gpu/finish.c`. Done when: a single bright pixel spreads as in the page within 2 steps. Cheaper substitute: one blur.
- [ ] Add the levels back with `up` in `src/gpu/finish.c`. Done when: no square shows round a bright point. Cheaper substitute: the nearest pixel.
- [ ] Apply curve, vignette, gamma and dither with `grade` in `src/gpu/finish.c`. Done when: a ramp of 1,024 values equals the page's within 1 step. Cheaper substitute: a clamp.
- [ ] Take strength and exposure per saver from `engine/scene.h`. Done when: the values are those of the calls to `finish` in the page. Cheaper substitute: one value.
- [ ] Commit: `gpu: bloom, curve and dither`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 4. Silk on the GPU

The approved picture at any size.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Silk" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/silk.c`. Done when: three states pass.
2. Compare with the CPU painter. Done when: both pass.

- [ ] Draw `silk.hlsl` with time and size in `src/gpu/silk.c`. Done when: `silk-3`, `-38` and `-140` pass the limits. Cheaper substitute: the CPU frame uploaded.
- [ ] Compare at 1920 x 1080 and 3840 x 2160 with references made by `--size` and `--out` and read by `--frames`. Done when: all pass the same limits. Cheaper substitute: one size.
- [ ] Choose the GPU painter when there is a card in `src/painter.c`. Done when: the frame time at 4K is under 4 ms on the reference card. Cheaper substitute: always the CPU.
- [ ] Commit: `gpu: silk`

**Test checkpoint:** `python3 tools/check_frames.py --gpu silk` exits 0 on frames drawn by the built program, and fails when the painter is changed by one pixel.

## 5. Glyphfall on the GPU

The approved rain at any size and colour.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Glyphfall" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/glyphfall.c`. Done when: four states pass.
2. Change the colour while it runs. Done when: the next frame has it.

- [ ] Upload the sign sheet of T01 §3 with its smaller levels in `src/gpu/glyphfall.c`. Done when: a sign at 8 pixels does not flicker over 100 frames. Cheaper substitute: one level.
- [ ] Draw `rain.hlsl` with both layers in `src/gpu/glyphfall.c`. Done when: `glyphfall-3`, `-38`, `-140` and `-38-green` pass the limits. Cheaper substitute: one layer.
- [ ] Compare sign by sign with the CPU painter in `tests/test_windows.py`. Done when: every cell has the same sign in both. Cheaper substitute: a look.
- [ ] Commit: `gpu: glyphfall`

**Test checkpoint:** `python3 tools/check_frames.py --gpu glyphfall` exits 0 on frames drawn by the built program, and fails when the painter is changed by one pixel.

## 6. Star streaks on the GPU

Stars at three depths, drawn as round-ended streaks of constant light.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Starfield" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/starfield.c`. Done when: the stars equal the page without clouds.
2. Count them. Done when: none is missing.

- [ ] Draw 11,700 stars from one buffer in three calls in `src/gpu/starfield.c`. Done when: a frame without clouds equals the page's without clouds. Cheaper substitute: fewer stars.
- [ ] Draw the streak of `star.hlsl` with its round ends in `src/gpu/starfield.c`. Done when: an enlarged near star has no corner. Cheaper substitute: a box.
- [ ] Keep cloud light for the next section behind one switch in `src/gpu/starfield.c`. Done when: with the switch off no cloud target is made. Cheaper substitute: a stub picture.
- [ ] Commit: `gpu: star streaks`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 7. Cloud volume on the GPU

Distant banks behind the stars, never the subject: "The clouds are too much and overwhelming" was the operator's word on the version before.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Starfield" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/clouds.c`. Done when: three states pass.
2. Fly for an hour. Done when: the open sky never falls below half.

- [ ] Make the 96 x 96 x 96 noise on the card in `src/gpu/clouds.c`. Done when: each layer equals the page's and opposite sides join. Cheaper substitute: a flat picture.
- [ ] March `clouds.hlsl` at half size in `src/gpu/clouds.c`. Done when: no dither pattern shows after the blur. Cheaper substitute: a third of the steps.
- [ ] Hide far stars by the clouds in `src/gpu/starfield.c`. Done when: `starfield-3`, `-38` and `-140` pass the limits. Cheaper substitute: stars on top.
- [ ] Measure the open sky over an hour in `tests/test_windows.py`. Done when: in one frame a second at least half the pixels are free of cloud. Cheaper substitute: three pictures.
- [ ] Re-measure hardware-versus-software pixel error of the updated Starfield clouds against `LIMITS` in `design/check_preview.py` and record the measured figures in `docs/design-log.md`. Done when: `design/SPEC.md` "Changing the design" hardware re-measurement for `D01 T03 §12` is recorded with measured numbers and `LIMITS` are never raised to pass. Cheaper substitute: assuming software numbers match hardware.
- [ ] Commit: `gpu: star clouds`

**Test checkpoint:** `python3 tools/check_frames.py --gpu starfield` exits 0 on frames drawn by the built program, and fails when the painter is changed by one pixel.

## 8. The shared sea map

Slope, focus and height of 46 waves in one tiling target, for Drift and for the fjord.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Glossary of the page" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/sea.c`. Done when: the map equals the page's.
2. Use it twice. Done when: each saver makes it once a frame.

- [ ] Draw `waves.hlsl` from the waves of `engine/sea_state.c` in `src/gpu/sea.c`. Done when: slope, focus and height equal the page's at 10,000 points. Cheaper substitute: a noise picture.
- [ ] Make its smaller levels each frame in `src/gpu/sea.c`. Done when: distant water does not shimmer. Cheaper substitute: one level.
- [ ] Join the tile at its edges in `src/gpu/sea.c`. Done when: the difference across each edge is no larger than inside. Cheaper substitute: a seam.
- [ ] Commit: `gpu: the sea map`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 9. Aurora's land and stars

Mountains traced once and lit anew each frame, under a slowly turning sky.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/fjord.c`. Done when: land and stars equal the page without curtains.
2. Start it. Done when: the first frame does not wait.

- [ ] Make the 2048 x 2048 height field once in `src/gpu/fjord.c`. Done when: it equals the page's `peaks`. Cheaper substitute: a smaller one.
- [ ] Trace the land in 16 separate passes in `src/gpu/fjord.c`. Done when: no single call takes over 50 ms on the slowest test card, so Windows never resets it. Cheaper substitute: one long pass.
- [ ] Trace again only when the size changes in `src/gpu/fjord.c`. Done when: 100 frames trace it once. Cheaper substitute: every frame.
- [ ] Draw 2,600 stars round the pole in `src/gpu/fjord.c`. Done when: they go behind the land and fade at the horizon. Cheaper substitute: a still sky.
- [ ] Re-measure hardware WebGL versus SwiftShader pixel error on all 3 complete Aurora states at 1080p and 4K and measure hardware per-draw and first-picture timing of the updated Aurora mountains, recording passing figures in `docs/design-log.md` and `design/SPEC.md` (native full-composition acceptance remains in `D01 T02 §11`). Done when: all 3 complete Aurora states pass unchanged `LIMITS` in `design/check_preview.py` at both 1080p and 4K, hardware per-draw max is `<= 50 ms` and first picture is `<= 100 ms`, and `LIMITS` are never raised to pass. Cheaper substitute: recording failing numbers without fixing them.
- [ ] Commit: `gpu: the fjord's land and stars`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 10. Curtains of light

Folded sheets that a ray crosses, with no steps and no hard end.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/curtains.c`. Done when: the sky equals the page's.
2. Watch steep folds. Done when: no rung shows.

- [ ] Draw `curtains.hlsl` at half size in `src/gpu/curtains.c`. Done when: the sky above the land passes the limits in all three states. Cheaper substitute: filled shapes.
- [ ] Make its smaller levels for the light on the land in `src/gpu/curtains.c`. Done when: no bright line runs down the land. Cheaper substitute: the pixel above.
- [ ] Test steep folds at 200 times in `tests/test_windows.py`. Done when: no row of equal steps along a ray is found. Cheaper substitute: three pictures.
- [ ] Commit: `gpu: the curtains`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 11. The fjord's water

The mirror that makes the picture whole.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/shore.c`. Done when: three states pass.
2. Compare at 4K. Done when: they pass there too.

- [ ] Draw `shore.hlsl` with seven slopes a pixel in `src/gpu/shore.c`. Done when: `aurora-3`, `-38` and `-140` pass the limits. Cheaper substitute: a flipped picture.
- [ ] Blend land, haze and water at the waterline in `src/gpu/shore.c`. Done when: no bright or dark line runs along it. Cheaper substitute: a hard edge.
- [ ] Compare at 1920 x 1080 and 3840 x 2160 with references made by `--size` and `--out` and read by `--frames`. Done when: all pass the same limits. Cheaper substitute: one size.
- [ ] Commit: `gpu: the fjord's water`

**Test checkpoint:** `python3 tools/check_frames.py --gpu aurora` exits 0 on frames drawn by the built program, and fails when the painter is changed by one pixel.

## 12. Drift's water and shafts

The surface from below, and the light it lets through.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/drift.c`. Done when: the sea equals the page without fish.
2. Look for patterns. Done when: none is left.

- [ ] Draw `shafts.hlsl` at a third of the size and blur it in `src/gpu/drift.c`. Done when: no grid shows when the frame is enlarged and its contrast raised. Cheaper substitute: no blur.
- [ ] Draw `water.hlsl` into the four-sample target in `src/gpu/drift.c`. Done when: a frame without fish equals the page's without fish. Cheaper substitute: a picture.
- [ ] Move the camera by `engine/drift_state.c`. Done when: the sun is never in one place for more than ten seconds. Cheaper substitute: a fixed view.
- [ ] Commit: `gpu: drift's water and shafts`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 13. Fish on the GPU

Every kind of the page with the light of its place.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/fish.c`. Done when: every drift state passes but for manta, turtle, jellyfish and specks.
2. Read the light of each fish. Done when: the school has depth.

- [ ] Upload the full mesh of every schooling and hunting kind from `engine/fish_mesh.c` in `src/gpu/fish.c`. Done when: each kind of the page's table is drawn and equals the page's. Cheaper substitute: one kind.
- [ ] Take place, direction, beat and light of each fish from a buffer in `src/gpu/fish.c`. Done when: with the fixture of T01 §13 each fish is where the page has it, so that a simulated school can use the same painter. Cheaper substitute: paths in the shader.
- [ ] Draw `fish.hlsl` with scales, gill, jaw, eye and see-through fins in `src/gpu/fish.c`. Done when: an enlarged larger fish equals the page's. Cheaper substitute: one colour.
- [ ] Keep the lengths and distances of the contract in `engine/drift_state.c`. Done when: a test fails when one changes: "The size of the fish is not the problem". Cheaper substitute: larger fish.
- [ ] Keep bright and dark fish in one school in `tests/test_windows.py`. Done when: in every reference state the brightest tenth is at least four times as bright as the darkest. Cheaper substitute: one light.
- [ ] Commit: `gpu: fish`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 14. Manta, slow swimmers and specks

What completes the picture. Drift has no logo (operator, 2026-12-17).

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/gpu/manta.c`. Done when: every drift state passes.
2. Compare at 4K. Done when: they pass there too.

- [ ] Draw `manta.hlsl` in `src/gpu/manta.c`. Done when: its crossing begins and ends off the screen. Cheaper substitute: a flat shape.
- [ ] Draw turtle and jellyfish with their own ways of moving in `src/gpu/slow.c`. Done when: each equals the page at five moments of its stroke or pulse. Cheaper substitute: the fish's bend.
- [ ] Draw 700 specks in the light in `src/gpu/manta.c`. Done when: they brighten in a shaft. Cheaper substitute: white dots.
- [ ] Compare at 1920 x 1080 and 3840 x 2160 with references made by `--size` and `--out` and read by `--frames`, and re-measure hardware WebGL versus SwiftShader pixel error on all Drift states against unchanged `LIMITS` in `design/check_preview.py`, recording passing numbers in `docs/design-log.md` and `design/SPEC.md`. Done when: all Drift states pass unchanged `LIMITS` at 1080p and 4K and `LIMITS` are never raised to pass. Cheaper substitute: one size or unmeasured hardware.
- [ ] Commit: `gpu: manta, slow swimmers and specks`

**Test checkpoint:** `python3 tools/check_frames.py --gpu drift` exits 0 on frames drawn by the built program, and fails when the painter is changed by one pixel.

## 15. Falling back and keeping pace

No card, a lost card or a slow one must never end in a black or a stuttering screen.

**Phase:** 3
**Needs:** windows-host, display-session, sdk-gpu
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Rules for all six" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** any Direct3D 11.0 card or none; the device can be lost at any call; sizes up to 7680 x 4320; no shader compiler on the machine.

**Build order:**

1. Write `src/painter.c`. Done when: each failure draws on.
2. Measure all six. Done when: the table is filled.

- [ ] Use the CPU painter for each status that means no card in `src/painter.c`. Done when: with `d3d11.dll` refused all six run. Cheaper substitute: a message.
- [ ] Open the card again after a loss in `src/painter.c`. Done when: a removed device at any of 100 random calls gives a frame within a second. Cheaper substitute: leaving.
- [ ] Go over to the CPU after three losses in a minute in `src/painter.c`. Done when: the fourth loss opens no card. Cheaper substitute: trying for ever.
- [ ] Set the render size by the card's own frame time in `src/painter.c`. Done when: a card made ten times slower settles within two seconds and does not swing. Cheaper substitute: the processor's time.
- [ ] Add the GPU's numbers to `docs/performance.md` with `tools/measure.py`. Done when: all six are there at 1080p and 4K with card and commit. Cheaper substitute: a guess.
- [ ] Commit: `gpu: fall back and keep pace`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## Verification

- `python3 tools/check_frames.py --gpu silk aurora drift starfield glyphfall` passes.
- With `d3d11.dll` refused all six run.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
