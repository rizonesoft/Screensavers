---
schema_version: 1
id: screensavers
domain: 01-savers
status: active
title: "TODO-01 -- Engine, CPU painters and Windows programs"
---

# TODO-01 -- Engine, CPU painters and Windows programs

> **Goal:** Six original screensavers run as Windows screensavers from one engine that needs no graphics card and that Impossible OS can take.

> **Current state:** Measured 2026-12-17 at `bc677cd`. `engine/engine.c`, `src/main.c` and `tests/engine_tests.c` are the template program and draw nothing. The approved design is in `design/`: the page, its contract, 20 reference frames and their checker. Nothing here waits for Impossible OS.

## Inputs

- `design/SPEC.md`: the design contract; every painter section names its part.
- `design/screensavers.html`: the numbers behind the picture. `design/frames/` and `design/check_preview.py`: the proof.
- Impossible SDK `docs/specs/2026-11-23-interface-and-apps-design.md`: where a feature belongs. `sdk.json`: its commit.
- -> XREF: D01 T02 §1 -- the GPU painters of the same scenes
- -> XREF: D01 T03 §1 -- what makes the scenes live
- -> XREF: D01 T04 §1 -- what Impossible OS and a release need
- -> XREF: D01 T05 §24 -- the dive in the CPU painter of §16

## Outcome

- Silk, Starfield, Aurora, Glyphfall, Drift and Clock run from one engine as `.scr` programs, on every monitor.
- Silk, Glyphfall and Clock equal the approved frames without a graphics card; the other three keep state, composition and light.
- Glyphfall's colour and Clock's format are set in a window and kept.
- Each settles at the screen's own rate and uses under a fifth of one core at 1080p, or draws at the size that does.

**Adjacency:** list=applicable @ D01 T04 §1; document=not-applicable (a saver makes no document); settings=applicable @ D01 T01 §5; reporting=not-applicable (nothing is counted for a person); notifications=not-applicable (a saver never interrupts); permissions=not-applicable (it reads and writes only its own file in the user's folder); audit=not-applicable (no shared record exists); exchange=not-applicable (two choices need no export); reverse=applicable @ D01 T01 §5

**Adjacency rationale:** Settings are the only record. Cancel and Reset are their reverse, and the catalogue for Impossible OS is the list of savers.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Fixed-point maths, random numbers and noise | §8 | [x] |
| 2 | §2 | Silk on the CPU | §6, §8 | [x] |
| 3 | §3 | Glyphfall on the CPU | §6, §8 | [x] |
| 4 | §4 | Windows screensaver contract | §2, §3, §7 | [ ] |
| 5 | §5 | Settings windows | §4, §11, §14, §15, §16 | [ ] |
| 6 | §6 | Frame loop, paint and pace | §1 | [x] |
| 7 | §7 | Clock on the CPU | §6, §8 | [x] |
| 8 | §8 | Reference frames and their comparison | -- | [x] |
| 9 | §9 | Six screensaver programs from one source | §4, §5 | [ ] |
| 10 | §10 | Every monitor at its own size | §4 | [ ] |
| 11 | §11 | Choices kept between runs | §4 | [ ] |
| 12 | §12 | Dark screens, battery and sleep | §9, §10 | [ ] |
| 13 | §13 | Scene state of stars, sky and sea | §1, T03 §12, T03 §13, T03 §14 | [x] |
| 14 | §14 | Starfield on the CPU | §6, §8, §13 | [x] |
| 15 | §15 | Aurora on the CPU | §6, §8, §13 | [x] |
| 16 | §16 | Drift on the CPU | §6, §8, §13 | [x] |
| 17 | §17 | Native symlink and junction refusal in saver-frames | §8 | [ ] |
| 18 | §18 | Align 22-state wording in frame checker tests | §8 | [x] |

## 1. Fixed-point maths, random numbers and noise
> **Started:** 2026-12-20T00:11Z

Every saver needs the same sums on every machine. The random numbers are those of the design, or no star or fish lands where the frames have it.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320; seeds and settings are any bytes; one thread per saver. Windows and Impossible OS consume untrusted numeric inputs. Offline Python 3 on WSL reads trusted checkout files only and emits tables to stdout without shared files, path arguments or concurrent state.

**Corrected 2026-12-20:** Section 8 shipped configuration in `engine/engine.h` instead of the proposed `engine/saver.h`. Test the actual validation and parsing boundaries. The design now has 22 reference states. Specify the numeric precision before implementation.

Use signed Q16.16 inputs and outputs with absolute error at most 4 units for sine and cosine (one turn per unit), square root (nonnegative), exponential (from -10 to 10) and power (base 0 to 1 with positive exponent through 12, or base at least 1/4 with negative exponent down to -2). Test endpoints and at least 1,000 samples per function against Python math. Document behavior outside these intervals. Compare hashes as exact high 24 bits per channel, including negative cells and positive wrap periods for h3. Compare noise on signed Q16.16 coordinates covering the full signed range including lattice boundaries, Silk near 690 and wider intermediate octave coordinates against double precision evaluation of the page formulas. Keep all engine arithmetic defined for every bit pattern.

**Corrected 2026-12-20:** Plan review added independent streams, full noise coverage, endpoint readback, host checks, output failure handling and the missing module declarations.

Run `cc -Iengine -fsanitize=undefined -fno-sanitize-recover=all -Dim_main=main tests/engine_tests.c engine/*.c -o "$scratch/check" && "$scratch/check"` on Linux, including extreme words, invalid periods and out-of-domain calls. Inspect freestanding objects with `nm -u` and `objdump -d` for system dependencies and floating point. Both are forbidden.

**Build order:**

1. Generate independent test vectors from the formulas in `design/screensavers.html` and Python math, then write `engine/maths.c`. Done when: every function is inside its stated error.
2. Write `engine/random.c`. Done when: the first 2,800 rows equal the page's `particles`.
3. Write `engine/noise.c` and public declarations in `engine/maths.h`, `engine/random.h` and `engine/noise.h`. Done when: all three modules compile against their own declarations.
4. Link all three modules through `CMakeLists.txt` and exercise them in `tests/engine_tests.c`. Done when: Windows and host sanitizer runs pass and one deliberate production mutation per function fails its corresponding check.

- [x] Generate committed test vectors with `tools/make_tables.py` using the page formulas above. Done when: regeneration matches byte for byte and missing or changed source formulas fail with a diagnostic and nonzero exit before output. Output failures including flush errors exit nonzero. Generate in scratch and compare only after success before replacing vectors. Cheaper substitute: using engine results as expectations.
- [x] Write sine, cosine, square root, power and exponential in fixed point in `engine/maths.c`. Done when: each is within its error in `engine/maths.h` of a table made by `tools/make_tables.py`. Cheaper substitute: floating point.
- [x] Write `rand_next` with the seed 12345 and multiplier of `rand` in `design/screensavers.html`, in `engine/random.c`. Done when: the first 16,800 numbers equal those the page gives, from a committed table. Interleave caller-owned streams from 0 and UINT32_MAX and verify exact unsigned words independently. Cheaper substitute: a generator of our own.
- [x] Write the hashes `h1`, `h3` and `h4` of the page in `engine/random.c`. Done when: 10,000 inputs each equal a table read from the page. Cheaper substitute: a float hash.
- [x] Write value noise and five-octave noise in `engine/noise.c`. Done when: each differs from the page's `vn` and `fbm` by under 1 in 4,096 over 10,000 points. Cheaper substitute: one octave.
- [x] Test the existing size, time and seed refusals in `engine/engine.c` and `tools/saver_frames.c` as defined by §8. Preserve all uint32 seeds and uint64 millisecond values in the engine. Test CLI seconds 0 to 86400000, seeds 0 to 4294967295 and both size limits including just outside, expecting exit 1 and no frame on invalid input. Done when: the edge table passes, valid endpoint frames match independent expected pixels, equal low words with different high words including UINT64_MAX produce distinct test patterns and no input overflows under the undefined-behaviour sanitizer. Cheaper substitute: clamping in silence.
- [x] Exercise each new numeric function with an independent check in `tests/engine_tests.c` and temporarily fault each production function in scratch. Done when: each planted fault makes its own test fail. Cheaper substitute: one test for all.
- [x] Commit: `engine: maths, random numbers and noise`

**Test checkpoint:** The host sanitizer and object inspection above pass, `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

> **Verified:** 2026-12-20 | §1 | 4baebbf7da3e0f4d0448e623d680aa666f6fab28
> **Review:** `docs/reviews/d01-t01-s1.json`

## 2. Silk on the CPU
> **Started:** 2026-12-20T05:26Z

Silk is approved. Compute ribbon geometry once per column. Curl, coverage and thread filtering vary by pixel.

**Phase:** 1
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Silk" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320; seeds and settings are any bytes; one thread per saver.

**Corrected 2026-12-20:** The page defines curl relative to u, filters with both derivatives and dithers in bottom-up coordinates. Horizontal equal runs can exceed 24 even in the approved page. A one-pixel fault means translating the image, as in the design checker. Prove the following on the CPU without changing design limits.

- Register Silk in ENGINE, stateless dispatch and live saver_ops. Compare both paths against the same three approved states. Preserve explicit test patterns. Exercise consecutive frames, 30 and 60 Hz, skips, independent instances, resize and sleep. Compare intermediate motion with the page and verify continuous changes without flashes.
- Check 200 uniformly spaced pixel centres at 3, 17, 38, 71 and 140 seconds across all four ribbons including the front, at multiple sizes. Use independent page equations for normalized centre and width, curl offset, pixel curl at sampled rows and shine. Require absolute error below 1/4096.
- Compare each thread contribution to independent samples with both quad derivatives through 4320p, including full suppression. Measure the strongest non-DC Fourier bin pair over total AC energy of the isolated mesh across a two-dimensional ribbon patch. Verify bottom-up sub-step dither against page values across dark gradients and check vertical RGB runs at 4K.
- Guard renders at 1 x 1, both extreme aspects, reduced sizes and maximum dimensions through UINT64_MAX with varied seeds and unrelated settings. Check UBSan and freestanding code. Plant separate faults including each band, fade, missing and excessive dither, geometry, blend, dispatch and motion.
- Measure single-thread CPU time outside the engine on the i5-11600K with optimized code. Report median warm 1080p cost at the actual live scale including enlargement after feeding frame costs back to §6. The 12 ms frame target is separate from §12's sustained one-fifth-core native measurement.

**Build order:**

1. Write `engine/silk.c`. Done when: its frames pass the GPU limits of `design/check_preview.py`.
2. Cover it in tests registered from `tests/engine_tests.c`. Done when: the checks fail on a planted fault.

- [x] Work out centre, width, curl and shine of the four ribbons per column in `engine/silk.c` (`design/SPEC.md` "Silk"). Done when: each equals the page's value within 1 in 4,096 at 200 columns and 5 times. Cheaper substitute: a looped picture.
- [x] Blend field, glow and ribbons per pixel in the page's order in `engine/silk.c`. Done when: the three silk states pass `python3 design/check_preview.py --candidate DIR --savers silk` at 960 x 540 and with independent `--size` and `--out` page references via `--frames` at 1080p and 4K at its own limits. Cheaper substitute: a gradient.
- [x] Draw the thread noise at 46, 128 and 300 cycles with its fade in `engine/silk.c`. Done when: no ring pattern: the strongest single frequency in a ribbon holds under 5 percent of its energy. Cheaper substitute: evenly spaced lines.
- [x] Dither below one step in `engine/silk.c`. Done when: no vertical run of equal RGB values longer than 24 pixels crosses the top field at 3840 x 2160. Cheaper substitute: no dither.
- [x] Measure the live frame in a host benchmark. Done when: a 1920 x 1080 frame takes under 12 ms on one core of the reference machine, or the painter draws at the size that does. Cheaper substitute: an unmeasured claim.
- [x] Commit: `engine: silk`

**Test checkpoint:** `python3 tools/check_frames.py silk` exits 0 on frames drawn by the built program, and fails when the painter is translated by one pixel.

> **Verified:** 2026-12-20 | §2 | e0bcdca176694edb218c0961f10522e08d297e71
> **Review:** `docs/reviews/d01-t01-s2.json`

## 3. Glyphfall on the CPU
> **Started:** 2026-12-20T06:33Z

Glyphfall is approved with its blue. It is a grid of cells, so the CPU painter draws the same picture as the GPU.

**Phase:** 1
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Glyphfall" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320; seeds and settings are any bytes; one thread per saver.

**Corrected 2026-12-20:** Generate the sheet before the painter. The page samples two animated layers through mipmaps and adds a six-level bloom before grading. A one-pixel fault means a translation of the picture. Apply these checks to all items below.

- Use the page's embedded fonts with no system substitutes. Verify the generated coverage against the page, including order and mirrored katakana. Check both complete notices against the source and require failures on either missing, empty or altered notice.
- Register the fixed-point painter in ENGINE, both live saver_ops and stateless dispatch. Retain test patterns. Expose the shared cell evaluator in an engine header. Check both layers against page-derived cell data at the three times and around transitions including fractional cooling, gaps, sign turnover and different rates.
- Compare both paths at matching times including seeks and skipped presentations. Apply the existing strict limits to all four states at 960 x 540, 1920 x 1080 and 3840 x 2160 with independent page references from `--size` and `--out`, compared with `--frames`. Check glow, grading and sub-step dither, moving heads and brightness reversals over rolling seconds.
- Compare chosen RGB against independent head and tail light values for black, white, primaries and 100 seeded random choices. Exercise live changes and restoration of blue. Check isolated instances, invalid settings without writes, arbitrary seeds, maximum time, both singleton axes and maximum guarded dimensions with UBSan and freestanding builds.
- Keep a bounded per-instance cache of sign coverage. Invalidate on resize and recompute light whenever colour or age changes. Always fill the borrowed destination including both layers and neighbouring bloom. Alternate prefilled buffers. Require exact full-frame agreement over 1000 advancing frames including transitions. Measure the same workload on one i5-11600K core with optimized host code and report both costs. Separately feed live 1080p frame costs including enlargement to the frame loop and verify the median fits the actual refresh budget after scaling. D01 T01 §12 owns sustained native CPU usage.

**Build order:**

1. Make the sheet and notices. Done when: the 64 signs and both licences are verified.
2. Write `engine/glyphfall.c` and register the native tests. Done when: its four states and the independent tests pass.

- [x] Rasterise the 64 signs of the page into a coverage sheet with `tools/make_signs.py` from its two embedded fonts. Done when: the sheet is byte-identical across two runs and each sign equals the page's atlas within 8 of 255. Cheaper substitute: a font of the system.
- [x] Keep both fonts' notices in `licenses/`. Done when: `tools/check_notices.py` fails when either is missing. Cheaper substitute: a link.
- [x] Work out head, age, span, gaps and changing signs per cell in `engine/glyphfall.c` (`design/SPEC.md` "Glyphfall"). Done when: each cell of three reference times has the page's sign and age. Cheaper substitute: random letters.
- [x] Draw both layers, the cooling cell and the head glow in `engine/glyphfall.c`. Done when: `glyphfall-3`, `-38`, `-140` pass the limits. Cheaper substitute: one layer.
- [x] Take the colour from the settings in `engine/glyphfall.c`. Done when: `glyphfall-38-green` passes, and black, white and 100 random colours keep the head lighter than its tail. Cheaper substitute: a fixed blue.
- [x] Redraw only cells that changed in `engine/glyphfall.c`. Done when: the frame equals a full redraw for 1,000 frames and takes under a third of its time. Cheaper substitute: drawing everything.
- [x] Commit: `engine: glyphfall`

**Test checkpoint:** `python3 tools/check_frames.py glyphfall` exits 0 on frames drawn by the built program, and fails for a one-pixel translation. Run `python3 tools/check_notices.py`, `python3 tools/make_signs.py --check`, the host comparisons in `tools/check_glyphfall.py` and `python3 ../SDK/tools/app_build.py .`. Prove the checks detect planted faults.

> **Verified:** 2026-12-20 | §3 | 00e18e4b5aa412ebf4de30e55f7d1ed78b392e59
> **Review:** `docs/reviews/d01-t01-s3.json`

## 4. Windows screensaver contract
> **Started:** 2026-12-20T14:55Z

Windows starts a saver with `/s`, `/p <window>` or `/c`, and expects it to leave at once.

**Requests that end with this section:** `1797993870857196-6b1efd`, `1798011020098154-532192` and `1798015428843695-71ee26` (the SDK contribution and its adoption).

**Phase:** 2
**Needs:** windows-host, display-session
**Requested-by:** impossible/apps 1797807405279666-5fda2b

**SDK delivered 2026-12-21:** Pin d492abe in 8c4ca80 answers 1797778456328014-c069fd. SDK build 50679954776 passed all seven jobs. The parser, input policy and six-painter player are in src/ and tests/host_tests.c. Resume at dispatch in src/main.c and run the desktop tests before review. Use im_command_line, im_local_time, im_instance_acquire and im_instance_release from impossible/base.h. Use im_window_monitor (primary index 0), im_window_open_fullscreen, im_window_open_child, im_window_open_owned, im_window_hide_cursor and im_window_pointer_position from impossible/window.h. Follow the SDK guide docs/guide/first-window.md for lifetime, events and coordinates. Keep parsing, rendering and exit policy in the app.

**State 2026-12-24:** `sdk.json` names SDK 1e8480b5, which holds this section's contribution. The work of the steps below is on the branch `waiting/saver-contract` on GitHub (`40998c9`): the contract itself, and `limits` in `app.json` as SDK 8a4589b7 asks. Resume there: take `main` in, read its Build, then review.

**Surface:** yes
**Fidelity:** `design/SPEC.md` "Rules for all six" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** Windows 11 on x64, more than one monitor, mixed DPI; Windows and other programs start, stop and kill the saver at any moment; command lines are any text.

**Corrected 2026-12-20:** The executable must run a moving saver. Use the public SDK Windows layer for raw arguments and window modes. This section owns settings mode selection and forwarding the optional owner handle. §5 supplies the actual settings window and verifies it opens through every configuration route. §11 supplies saved choices for both preview and fullscreen and verifies a nondefault colour and clock format after relaunch. §9 adds individual program names. §10 extends primary screen coverage to every monitor.

**Corrected 2026-12-23:** `src/saver.c` stays the player, free of windows. `src/stage.c` is the window that shows it, used by `src/fullscreen.c` and `src/preview.c`. A private desktop never has the keyboard and refuses a fullscreen window, so the physical input, pointer, coverage and one-saver checks are `tests/fullscreen_input.py`, a step of the Windows job in `.github/workflows/build.yml` that refuses to run anywhere but on a hosted runner.

**Build order:**

1. Parse the argument tail, select the painter and define exit policy. Done when: deterministic command and physical input tables pass on Windows, including malformed input and extreme coordinates.
2. Register every source in CMake and dispatch from `src/main.c` through `src/dispatch.c` into `src/fullscreen.c`, `src/preview.c` or the settings entry point. Done when: the production executable selects the requested saver (Silk by default), forwards the owner, and both drawing modes use the live frame loop, current local Clock time, refresh scheduling, monotonic elapsed time and measured cost. Compare captures at controlled times with the CPU painter. Bound startup failures, external close and session termination, release all resources and permit immediate relaunch after buffer, init, paint, presentation and window failures.
3. Walk it on a real desktop. Done when: the walks in `tests/test_windows.py` (private desktop) and `tests/fullscreen_input.py` (hosted runner) pass.

- [x] Read `/s`, `/p <handle>`, `/c`, `/c:<handle>` and no argument, in either case, in `src/arguments.c`. Done when: at least 40 cases select the right saver and mode. Accept an optional saver name before the switch. Unknown text selects settings. Refuse malformed preview or owner operands (missing, zero, signed, nondecimal, overflow or trailing text) without starting a window. Preserve pointer width. Cheaper substitute: `/s` only.
- [ ] Open a borderless top window over the screen in `src/fullscreen.c`. Done when: the first frame is drawn before show, the focused topmost window covers the primary monitor without chrome or white erase, and exposure and resize repaint correctly. Cheaper substitute: a maximised window.
- [ ] Draw inside the window given with `/p` in `src/preview.c`. Done when: the visible child fits the parent client on first frame, resize and repaint without activating, hiding the cursor or capturing input. Refuse non-window handles. End within 200 ms of parent destruction even during startup or painting. Cheaper substitute: a window of its own.
- [ ] Leave at a key, a click, a touch or 8 pixels of real pointer movement in `src/leave.c`. Done when: the event table and desktop checks pass. Measure Euclidean displacement from the launch pointer in physical pixels. Ignore the first stray move and returns to origin. Exit within 200 ms at eight pixels or on any key, mouse button or touch. Cheaper substitute: any event.
- [ ] Hide the pointer while running and give it back in `src/fullscreen.c`. Done when: it stays hidden through cursor updates over fullscreen only and returns on normal exit, painter failure and process death. Cheaper substitute: hiding for good.
- [ ] Run one saver at a time in `src/fullscreen.c`. Done when: simultaneous fullscreen starts across saver names in one session leave one running and every duplicate exits promptly with code 0. Preview and settings are independent. Killing the survivor permits a fresh start. Cheaper substitute: two on top of each other.
- [ ] Raise the program from tier 0 to tier 1 in `app.json` and `CMakeLists.txt` with the first window call. Done when: the build's measured tier equals the declared one (the SDK refuses more than is used). Cheaper substitute: the highest tier.
- [ ] Take in the program's pages as SDK 8a4589b7 asks: `page` in `app.json`, and the parts of `README.md` that `tools/program_pages.py readme` of the SDK writes between their marks. Done when: `app_build.py` checks both, the README keeps the family's banner and the link to the website, and `tools/website.py` stays the one maker of the website. Cheaper substitute: the README's own words alone.
- [ ] Commit: `savers: the Windows contract`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and discovers tests/test_windows.py against the committed production binary. Check actual window geometry, frame contents, messages and lifecycle on the private desktop. Verify physical input and cursor visibility on an input desktop. No required case may skip. Independently remove each behaviour and verify its test fails.

## 5. Settings windows

Each saver opens its own window, on Windows through the Settings button and in Impossible OS from its selector.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Settings"; WinUI's controls and spacing through Impossible UI.
**Job:** change one thing, see it, and leave.
**Treatment:** WinUI's controls through Impossible UI and nothing drawn here but the saver's picture.
**Chrome:** the SDK's Windows 11 window and title bar.
**Threat model:** Windows 11 on x64, more than one monitor, mixed DPI; Windows and other programs start, stop and kill the saver at any moment; command lines are any text.

**Build order:**

1. Write `src/settings_window.c`. Done when: every setting in the contract works.
2. Walk it by keyboard alone. Done when: the walk in `tests/test_windows.py` passes.

- [ ] Open the SDK's Windows 11 window with its title bar in `src/settings_window.c` (`design/SPEC.md` "Settings"). Done when: its frames equal the SDK's reference window at 100, 150 and 200 percent. Cheaper substitute: a window drawn here.
- [ ] Show the saver live at 16 to 9 above the controls in `src/settings_window.c`. Done when: a changed setting is in the next frame drawn. Cheaper substitute: a still picture.
- [ ] Add the colour picker and Reset for Glyphfall in `src/settings_window.c`. Done when: a chosen colour is in the next frame and Reset gives `#248CFF`. Cheaper substitute: a list of five colours.
- [ ] Add the 24-hour toggle for Clock in `src/settings_window.c`. Done when: a first run follows the system's format and `clock-38-12h` passes with it off. Cheaper substitute: always 24 hours.
- [ ] Say that there is nothing to set for Silk, Aurora, Drift and Starfield in `src/settings_window.c`. Done when: each opens with its picture, one sentence and a Close button. Verify every configuration route from §4 and the owner window. Cheaper substitute: no window.
- [ ] Keep on OK and bring back on Cancel and Escape in `src/settings_window.c`. Done when: the file is unchanged byte for byte after Cancel. Cheaper substitute: saving at each change.
- [ ] Say in the window when a choice could not be kept, in `src/settings_window.c`. Done when: with a folder that cannot be written the message is there, named for assistive technology, and the window stays open. Cheaper substitute: silence.
- [ ] Walk all windows by keyboard and read their names in `tests/test_windows.py`. Done when: every control is reached, worked and named, in light, dark and high contrast. Cheaper substitute: a look.
- [ ] Commit: `savers: settings windows`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 6. Frame loop, paint and pace
> **Started:** 2026-12-20T02:00Z

One loop for all savers. The time decides the picture; a late frame costs size, never speed.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320; seeds and settings are any bytes; one thread per saver.

**Corrected 2026-12-20:** The original steps omitted timing inputs, allocation failures, independent pixels and executable wiring. Use the following definitions for the checks below.

- In `engine/saver.h` keep §8's `im_saver_config` and stateless `im_engine_render` for single-frame requests. A live instance uses the same configuration and RGBA layout. The host supplies aligned private state, a full output and separate reduced buffer with explicit byte capacities. Reject invalid sizes, insufficient or overlapping buffers and backwards timestamps before callbacks or state changes. Call end once including cleanup after a failed init. Test failed init and resize, retry, interleaved guarded instances against isolated output, callback order and independent shutdown. Pass current calendar fields at paint time, including after sleep.
- At start use a zero-based simulation and monotonic microseconds. At each display callback accumulate elapsed microseconds times 60 with remainder modulo 1000000. Exclude the whole gap above 133000 microseconds, retaining the remainder. Require 3600 steps after 60 seconds at each input rate. Exercise 132999, 133000, 133001, 10 seconds, maximum carry and immediate resumption. Never step more than eight times per callback.
- Present first at start, then at the first refresh reaching each absolute deadline at min(refresh Hz, 60). Skip missed presentations. Using ceiling-rounded refresh times assert exact deadlines and 1440, 3600 and 3600 paints after start in 60 seconds at 24, 60 and 144 Hz. Use completed paint cost against that budget, separate from callback gaps. Three consecutive overruns lower scale through 100, 85, 70, 55 and 50 percent. Thirty consecutive costs below half budget raise one level. Otherwise reset the respective streak. Round dimensions up. Verify full recovery, alternating-load stability, odd sizes and identical steps.
- In `engine/paint.h` and `engine/paint.c` use tightly packed opaque RGBA destinations. Clip before access. Saturating additive integer lines include both endpoints. Radial coverage is max(0, 1 - squared distance / squared radius), squared again for glows. Use nearest rounding for coverage and channel operations. Blend straight-alpha sprites over RGB and fade toward black. Test hand-computed pixel tables in guarded storage before implementation, including saturation, overlap, transparency, each edge, corners and fully clipped shapes. Enlarge by bilinear interpolation aligning endpoints, singleton axes sampling the first pixel. Test high contrast ramps, odd noninteger scaling, endpoints and singleton axes.
- Register both sources in `CMakeLists.txt` and run from `tests/engine_tests.c`. Repeat §1 host sanitizer, freestanding dependency and instruction checks. Individually break lifecycle, stepping, stall handling, scheduling, recovery, brush operations and interpolation in scratch and confirm each fails.

**Build order:**

1. Write `engine/saver.h` and `engine/frame.c`. Done when: a test saver runs through them.
2. Write `engine/paint.c`. Done when: its shapes match their tables.

- [x] Write the saver interface `init`, `step`, `paint`, `end` in `engine/saver.h`. Done when: a test saver with guarded memory runs 10,000 frames and gives everything back. Cheaper substitute: globals.
- [x] Advance in steps of 1/60 second in `engine/frame.c`. Done when: the state after a minute is the same at 24, 60 and 144 frames a second. Cheaper substitute: a step per frame.
- [x] Run at most 8 steps for a late frame in `engine/frame.c`. Done when: up to 133 ms late is caught up exactly; a longer stop pauses the saver's own time, and the state after a 10 second stall equals an unbroken run at the same saver time. Cheaper substitute: catching up for seconds.
- [x] Lower the render size by 15 percent when frames are late and raise it when there is time, in `engine/frame.c`. Done when: a test clock that runs slow lowers it within 10 frames, never below half, and it does not swing back and forth. Cheaper substitute: dropping to half at once.
- [x] Draw additive lines, soft discs, glows, sprites and fades in `engine/paint.c`. Done when: each equals its reference table, clipped at all four edges. Cheaper substitute: one brush.
- [x] Enlarge a smaller render to the screen in `engine/paint.c`. Done when: a ramp stays a ramp within 1 step and no edge pixel is lost. Cheaper substitute: nearest pixel.
- [x] Commit: `engine: frames, paint and pace`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

> **Verified:** 2026-12-20 | §6 | efaaa69b807a2ab7b3c997b56ffef4d26a289066
> **Review:** `docs/reviews/d01-t01-s6.json`

## 7. Clock on the CPU
> **Started:** 2026-12-20T07:48Z

Clock is approved. It is flat drawing, so this painter is the only one and gives the design's picture.

**Phase:** 1
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Clock" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320; seeds and settings are any bytes; one thread per saver.

**Corrected 2026-12-20:** Use the approved page equations, unchanged pixel limits and the following checks for every item.

- Register stateless and live Clock in the engine, CMake and native tests. Preserve patterns. Validate milliseconds from 0 through 999 in the supplied wall time separately from animation time. Preserve existing whole-second inputs. Test smooth sweep across second boundaries, pause and edits.
- Compare the actual labels and their placement with an independent calendar for all 1440 minutes in both formats. Include noon, midnight, year changes, leap dates, both daylight saving adjustments and resume. Use the page's embedded Selenium faces with the pinned SDK's portable text and font routines at generation time. Ship their notice.
- Give each live instance bounded dial storage. Test construction counts across frames, scale and resize, interleaved instances, insufficient capacity, teardown and reinitialization. Guard output and state from singleton axes to maximum dimensions with arbitrary seeds and invalid settings.
- Compare radius, combined motion, figure offsets and clipping with the page in both orientations and at the 1.25 breakpoint. Sample each second of an hour in landscape and portrait. Measure bright highlights at 90 percent luminance against the tenth-hour limit, and half-light against the separate third-hour limit in D01 T04 §2.
- Check deterministic sub-step grain in the dark gradients and the 24-pixel band limit on active 4K ramps. A constant field outside both glows has no bands. Verify faults for translation, time, movement and dither. Measure warm playback with enlargement.

**Build order:**

1. Write `engine/clock.c`. Done when: its four states pass.
2. Draw a whole day. Done when: no minute is wrong.

- [x] Draw rim, dial, rays and marks once per size in `engine/clock.c` (`design/SPEC.md` "Clock"). Done when: a second frame at one size draws no dial again. Cheaper substitute: a picture file.
- [x] Draw the faceted hands with their shadows in `engine/clock.c`. Done when: `clock-3`, `-38`, `-140` pass the limits. Cheaper substitute: flat hands.
- [x] Set date and time in Selenium UI Light and Semibold with the SDK's text in `engine/clock.c`. Done when: all 1,440 minutes draw inside their box in 12 and 24 hours. Cheaper substitute: a system font.
- [x] Move dial and figures together in `engine/clock.c`, wide and tall. Done when: over an hour no pixel is bright for more than a tenth of it. Cheaper substitute: a bounce.
- [x] Read the time anew for every frame from the value given to `paint`. Done when: a change of clock, sleep, the turn of the year and both summer-time changes show the right time in the next frame. Cheaper substitute: counting seconds.
- [x] Dither the dark field in `engine/clock.c`. Done when: no visible step: neighbouring bands are never wider than 24 pixels at 3840 x 2160. Cheaper substitute: no dither.
- [x] Commit: `engine: clock`

**Test checkpoint:** Run `python3 tools/check_frames.py clock` on the built program and require all four states to pass and a one-pixel translation to fail. Compare 1080p, 4K and portrait native frames with independent page references via `design/check_preview.py` using `--size`, `--out`, `--frames` and `--candidate`. Run the host comparisons in `tools/check_clock.py`, UBSan, freestanding checks and `python3 ../SDK/tools/app_build.py .`.

> **Verified:** 2026-12-20 | §7 | 7593690c48c6139f9cf9312d24876359fe5cf626
> **Review:** `docs/reviews/d01-t01-s7.json`

## 8. Reference frames and their comparison

> **Started:** 2026-12-17T00:45Z

**Corrected 2026-12-17:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-17T00:21Z; its review chain is kept as `docs/reviews/01-savers/D01-T01-s8-chain2.md`.

**Corrected 2026-12-17:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-17T00:22Z; its review chain is kept as `docs/reviews/01-savers/D01-T01-s8-chain1.md`.

The design is in `design/`. This section makes a built program answer to it, before the first painter is written.

**Phase:** 0
**Needs:** none
**Surface:** no
**Threat model:** runs on Linux/WSL and Windows with Python 3.10+ and the pinned Impossible SDK C toolchain; Chromium and its software renderer can vary by version; concurrent runs isolate output in per-run unique temp and scratch directories and write files atomically (`im_write` with unique temporary names / `os.replace`) so existing complete files are preserved on full disk, interrupted writes, or Windows sharing violations (`IM_SHARING_VIOLATION` / `IM_ACCESS_DENIED`) with temporary cleanup and non-zero diagnostics; output and candidate paths reject symlinks, Windows junctions, path traversal, and candidate directories resolving to the reference directory; inputs come from local `saver-frames`, `design/frames/`, and CLI arguments, with malformed arguments, invalid setting combinations, oversized dimensions (`> 7680x4320`), missing files, or corrupt images refused with a non-zero exit code and diagnostic.

**Corrected 2026-12-17:** Addressed all 11 plan-review findings from `D01-T01-s8.md` (and prior chains): (1) `tools/saver_frames.c` rejects `..` traversal and Win32 device prefixes, `design/check_preview.py` and `tools/check_frames.py` enforce full ancestor symlink/junction refusal on all paths (tested on a real Windows junction preserving target), and Tier 0 `im_is_link` is requested from `impossible/apps` (`helio 1797470908345213-25843d`) after `contribute.py finish` timed out at 1800s during SDK `test_apps.Pin`; (2) reserved `design/frames/` for `--write` only, refusing `--out design/frames` and mutually exclusive flag combos (`--write`/`--out`/`--candidate`) before any write; (3) upgraded `compare_tiles` to per-channel R/G/B tile means (`<= 12.0` steps across all 144 tiles) plus RGB/BGR channel-swap and grayscale negative controls; (4) added real read-only destination preservation, temp cleanup, and concurrent native writer tests for `saver-frames.exe`; (5) aligned with Impossible SDK `im_write`'s documented contract (`IM_FAILED` on sharing/access-denied after its 2s wait, preserving existing files); (6) enforced strict zero-lag superiority over all four 1-pixel shifted correlations and zero-mean MSEs (rejecting ties and `< 0.70` correlation) across both axes; (7) separated renderer size (`1..7680` x `1..4320`), strict comparison size (`2..7680` x `1..4320`), and tile comparison size (`16..7680` x `9..4320`); (8) wrote `<state>-diff.json` with `"side": "reference"` for missing/corrupt/wrong-size references; (9) added `--test-pattern` (`im_saver_config.use_test_pattern`) for stable harness tests alongside production painter dispatch; (10) verified real alternate-resolution `--size 1920x1080 --out` export and offline read-back; (11) verified all 20 native states end-to-end with exact pixel-for-pixel lossless BMP-to-PNG equality.

**Build order:**

1. Define `im_engine_render` in `engine/engine.h` and `engine/engine.c` and add `saver-frames` in `CMakeLists.txt`. Done when: `python3 ../SDK/tools/app_build.py .` builds `saver-frames.exe` and decoded BMP pixels match independent expectations.
2. Enforce `--size` in `design/check_preview.py` and write `tools/check_frames.py` with strict pixel mode, `--tiles` mode, and scratch diagnostics. Done when: `python3 -m unittest tests.test_check_frames` passes all positive, negative, tile, diagnostic, and refusal tests.
3. Update `AGENTS.md` and run the design check. Done when: `python3 design/check_preview.py` reports 20 states match and every planted difference is caught.

- [x] Run `python3 design/check_preview.py` from a clean checkout and enforce `--size` on both `--frames` and `--candidate` in `design/check_preview.py`. Done when: `design/check_preview.py` prints `20 states match, and every planted difference is caught` and refuses mismatched `--size` on `--candidate` or `--frames`. Cheaper substitute: one screenshot or ignoring `--size`.
- [x] Define `im_engine_render` in `engine/engine.h` and `engine/engine.c` and add `saver-frames` (`CONSOLE TIER 0`) to `CMakeLists.txt` accepting `--saver`, `--time`, `--width`, `--height`, `--seed`, `--now`, `--setting`, `--out` and writing 24-bpp BMP atomically via `im_bmp_encode` and `im_write`. Done when: `saver-frames.exe` builds cleanly, two runs produce identical BMP bytes, decoded pixels match independent expectations for all arguments/settings/wall-clock, and invalid args or write failures exit non-zero without clobbering existing files. Cheaper substitute: a blank image or screen capture.
- [x] Write `tools/check_frames.py <saver...>` with executable discovery (`--exe`, `IMPOSSIBLE_BUILD`, `build/`), WSL path conversion, `--candidate`, `--frames`, `--size`, `--scratch`, and full 20-state mapping calling `design/check_preview.py --candidate --savers --size`. Done when: a known-good candidate passes, a mutated state, missing state, wrong size, 1-pixel shift, corrupt image, symlink/traversal, and candidate==reference each fail by name, and alternate sizes (`--size` + `--frames`) pass and refuse mismatches. Cheaper substitute: comparing with its own last frame or testing only failures.
- [x] Write failure diagnostics (`<state>-diff.json` and `<state>-diff.png`) to a per-run unique scratch directory in `tools/check_frames.py` for every failure class (`missing`, `corrupt`, `size_mismatch`, `pixel_limit`, `tile_limit`). Done when: stdout/stderr names the scratch path and all four metrics (`% > 2`, `% > 8`, `% > 24`, `mean`) or failing tiles, and tests reopen the PNG and JSON and verify exact values against a known difference. Cheaper substitute: a plain no or unverified numbers.
- [x] Implement `--tiles` in `tools/check_frames.py` for `aurora`, `drift`, and `starfield` (16 x 9 = 144 tiles, mean RGB brightness within 12.0 steps of 255) while refusing `--tiles` for `silk`, `glyphfall`, and `clock`. Done when: tests prove a pixel-noisy approximation passes `--tiles` while failing strict mode, exact 12.0 passes, isolated single-tile >12.0 fails naming the tile, wrong moment and two-thirds-bright frames fail, and `--tiles` on `silk`/`glyphfall`/`clock` exits non-zero. Cheaper substitute: a mean over the whole frame or allowing `--tiles` on all savers.
- [x] Document `tools/check_frames.py`, both strict and `--tiles` modes, how to invoke them, and the rule never to raise a limit to pass in `AGENTS.md`. Done when: `AGENTS.md` names `tools/check_frames.py`, explains both modes and invocation, and states never to raise a limit to pass. Cheaper substitute: keeping only the existing `design/check_preview.py` line.
- [x] Commit: `tools: native frames against the design`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` succeeds, `python3 design/check_preview.py` prints `20 states match, and every planted difference is caught`, and `python3 -m unittest tests.test_check_frames` passes (including native `saver-frames.exe` BMP verification on Windows/WSL). **Corrected 2026-12-17:** `D01 T03 §14` (`22ca9cb`) subsequently expanded `design/SPEC.md` and `design/check_preview.py` from 20 to 22 states (adding `drift-345` and `drift-490`), so `design/check_preview.py` now prints `22 states match, and every planted difference is caught` (a strict superset of the original 20 states).

> **Verified:** 2026-12-17 | §8 | afa8f0ba824d9d7320867d34a4383d0b7afdd734
> **Review:** `docs/reviews/d01-t01-s8.json`

## 9. Six screensaver programs from one source

Windows lists files that end in `.scr` and shows each file's own name, so the six are six small programs over one engine.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Rules for all six" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** Windows 11 on x64, more than one monitor, mixed DPI; Windows and other programs start, stop and kill the saver at any moment; command lines are any text.

**Build order:**

1. Build six programs in `CMakeLists.txt`. Done when: each carries its own name.
2. Install and choose each. Done when: Windows lists all six.

- [ ] Build `Silk`, `Aurora`, `Drift`, `Starfield`, `Glyphfall` and `Clock` from `src/` with one definition each in `CMakeLists.txt`. Done when: each holds only its own saver and no painter of another. Cheaper substitute: six copies of the source.
- [ ] Give each its description, version and icon from `identity/` in its resources. Done when: Windows' list shows the saver's name and not a file name; where the SDK cannot carry it, the change goes there with `contribute.py`. Cheaper substitute: one name for all.
- [ ] Write each as `<Name>.scr` beside the program in `tools/package.py`. Done when: the two files are the same bytes and the import check passes on both. Cheaper substitute: a renamed copy by hand.
- [ ] Choose and start each in the system's own dialog in `tests/test_windows.py`. Done when: all six preview, open their settings and run. Cheaper substitute: starting the file.
- [ ] Keep the program `Screensavers` that Impossible OS imports, taking the saver as an argument, in `src/main.c`. Done when: `Screensavers drift /s` and `Drift.scr /s` draw the same frame. Cheaper substitute: dropping it.
- [ ] Commit: `savers: six programs`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 10. Every monitor at its own size

Each screen gets its own picture at its own size, and one that appears or goes is handled.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Rules for all six" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** Windows 11 on x64, more than one monitor, mixed DPI; Windows and other programs start, stop and kill the saver at any moment; command lines are any text.

**Build order:**

1. Write `src/monitors.c`. Done when: two screens are filled.
2. Change the screens while it runs. Done when: no strip stays uncovered.

- [ ] Open one window for each monitor in physical pixels in `src/monitors.c`. Done when: two monitors at 100 and 150 percent are covered to the last pixel. Cheaper substitute: the first monitor.
- [ ] Give each monitor its own seed in `src/monitors.c`. Done when: two screens never show the same frame and one screen alone shows the design's seed. Cheaper substitute: a mirror.
- [ ] Answer a monitor added, removed, turned or resized in `src/monitors.c`. Done when: 100 random changes leave no bare strip and no memory behind. Cheaper substitute: a restart.
- [ ] Share one set of tables and sheets between the screens in `src/monitors.c`. Done when: a second screen adds under a quarter of the first one's fixed memory. Cheaper substitute: a copy each.
- [ ] Leave all screens at one event in `src/leave.c`. Done when: a key on any screen ends every window within 100 ms. Cheaper substitute: one window at a time.
- [ ] Commit: `savers: every monitor`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 11. Choices kept between runs

A small file in the user's folder, which nothing can make the savers fail over.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** no
**Threat model:** the file can be missing, cut short, damaged, read-only or written by a newer version; two savers can run at once; the program can be killed during a write.

**Build order:**

1. Write `engine/choices.c` for the format. Done when: every broken file is survived.
2. Write `src/choices_file.c` for the disk. Done when: a kill leaves the old or the new file. Relaunch fullscreen and preview after saving a nondefault Glyphfall colour and Clock format and verify both choices in the rendered output.

- [ ] Write the format with version and checksum in `engine/choices.c`. Done when: every value read back equals what was written. Cheaper substitute: plain text with no check.
- [ ] Read any bytes in `engine/choices.c`. Done when: each cut-off prefix and 100,000 random files give the defaults or the choices and never a crash. Cheaper substitute: trusting the file.
- [ ] Keep what a newer version wrote and this one does not know in `engine/choices.c`. Done when: an unknown setting is still there after a save. Cheaper substitute: dropping it.
- [ ] Replace the file in one step in `src/choices_file.c`. Done when: killing the program at 200 random moments leaves the old or the new file. Cheaper substitute: writing in place.
- [ ] Set a damaged file aside as `.damaged` in `src/choices_file.c`. Done when: the saver starts with its defaults and the old bytes are kept. Cheaper substitute: deleting it.
- [ ] Return why a choice was not kept from `src/choices_file.c`. Done when: with a folder that cannot be written the saver runs and the caller gets the reason. Cheaper substitute: silence.
- [ ] Commit: `savers: choices are kept`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 12. Dark screens, battery and sleep

A saver that nobody sees must cost nothing.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Rules for all six" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** Windows 11 on x64, more than one monitor, mixed DPI; Windows and other programs start, stop and kill the saver at any moment; command lines are any text.

**Build order:**

1. Write `src/power.c`. Done when: a dark screen draws nothing.
2. Measure it. Done when: the numbers are in `docs/performance.md`.

- [ ] Stop drawing while a screen is off, the session is locked or the window is covered, in `src/power.c`. Done when: a test sees no frame and under 0.1 percent of a core; a call the tier lacks goes to the SDK with `contribute.py`. Cheaper substitute: drawing on.
- [ ] Draw 30 frames a second on battery saver in `src/power.c`. Done when: the rate changes within a second both ways and the motion keeps its speed. Cheaper substitute: a setting.
- [ ] Go on after sleep in `src/power.c`. Done when: Clock is right and no state has jumped in the first frame. Cheaper substitute: a restart.
- [ ] Respect the system's animation setting in `src/power.c`. Done when: with animation off the picture changes once a second and Clock is right. Cheaper substitute: ignoring it.
- [ ] Record processor, memory and frame time of all six at 1080p and 4K in `docs/performance.md`. Done when: `tools/measure.py` makes the table and fails when a saver takes over a fifth of a core at 1080p. Cheaper substitute: a guess.
- [ ] Commit: `savers: dark screens, battery and sleep`

**Test checkpoint:** `python3 ../SDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 13. Scene state of stars, sky and sea
> **Started:** 2026-12-20T03:44Z

Both painters read the same numbers from here: where each star, wave, curtain, fish and camera is.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320; seeds and settings are any bytes; one thread per saver.

**Corrected 2026-12-20:** The original list predates the nine-kind cast and tests seed counts without checking layer membership. It leaves phase, pole rotation, time range and independent fixtures unspecified. Apply these checks to all items below.

- Expose caller-owned state in `engine/scene.h` to both painters. Initialize immutable seed words in page order (particles, grain, sky, yellowline, snow, stars) and independent species streams. Match every canonical stored binary32 seed by integer rounding. Compare exact prefix membership, far distances, gains and counts for 11700 instances. Actual draws are verified by D01 T01 §14 and D01 T02 §6.
- Evaluate from absolute milliseconds, dimensions and initialized seed without accumulating integration error. Test repeated initialization, different and interleaved seeds, seeks, skips and regular playback against direct evaluation. Cover sizes from 1 by 1 to 7680 by 4320 including extreme aspect ratios. Use wide fixed point for distance, phases and products. Compare at 20 or more instants through 36000 seconds, with wrap boundaries, full-run sanitizer sweeps and no narrower intermediate conversions.
- Use independent page-derived fixtures. Require exact integer identities, counts and seed values, and absolute errors below 1/4096 for continuous coordinates, unit vectors, angles (modulo a turn), speeds, gains, distances, amplitude and focus. Include each normalized wave and its wrapped phase at both time scales (Drift 1, Aurora 0.8), full camera bases and lenses, both sun vectors, all 2600 rotated sky stars at multiple times, the pole and all three Aurora folds at 100 or more space-time samples each.
- Compare Drift company slots and ages across minute and cycle boundaries, all instances at 3, 38, 140, 345 and 490 seconds plus times covering all nine kinds. Check positions, directions, sizes, beats, school variation, offscreen entry and exit, manta pass, turtle rowing and jelly pulses.
- Add the four sources to `ENGINE` in `CMakeLists.txt` and register comparisons in the native test executable. Run host UBSan and the Windows test, check freestanding objects, and deliberately alter each production family to show the independent comparison fails.
- Include the per-saver finish settings from the page, all 700 snow seeds and an arbitrary-coordinate curtain evaluator.

**Build order:**

1. Write `engine/scene.h`. Done when: both painters can read every value.
2. Compare with the page. Done when: the tables match.

- [x] Work out flight distance, speed, roll and heading of Starfield in `engine/starfield_state.c`. Done when: each equals the page's within 1 in 4,096 at 20 times over ten hours. Cheaper substitute: a counter.
- [x] Make the 7,000 star seeds once and use the first 7,000, 3,000 and 1,700 for the three depths, as the page does, in `engine/starfield_state.c`. Done when: every seed equals the page's, and 11,700 stars are drawn from them. Cheaper substitute: 11,700 seeds.
- [x] Make the 46 waves and their phases in `engine/sea_state.c`. Done when: direction, height and speed of each equal `spectrum` in the page. Cheaper substitute: one sine.
- [x] Work out camera, sun and refracted sun of Drift in `engine/drift_state.c`. Done when: each vector equals the page's within 1 in 4,096. Cheaper substitute: a fixed camera.
- [x] Place fish and manta by the page's paths in `engine/drift_state.c`. Done when: position, direction, kind and beat of each equal the page's at 5 times; this table stays as the painter's fixture when the school is simulated. Cheaper substitute: any place.
- [x] Work out the three curtains' folds and the star pole of Aurora in `engine/aurora_state.c`. Done when: each equals the page's at 100 points. Cheaper substitute: noise.
- [x] Hold the state for ten hours in `tests/engine_tests.c`. Done when: no value overflows or loses more than 1 in 4,096 at 36,000 seconds. Cheaper substitute: a minute.
- [x] Commit: `engine: scene state`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

> **Verified:** 2026-12-20 | §13 | 1ff52c388114da493caa0f59d184c4979dcf07fa
> **Review:** `docs/reviews/d01-t01-s13.json`

## 14. Starfield on the CPU
> **Started:** 2026-12-20T09:36Z

The same stars in the same places, with clouds at a size the processor can carry.

**Phase:** 1
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Starfield" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320; seeds and settings are any bytes; one thread per saver.

**Corrected 2026-12-20:** The approved shader dims streaks by peak intensity as their tapered footprint grows. Its integrated light varies. Measure its actual attenuation and add independent checks because tile means alone admit missing stars.

- Register both sources in CMake, replace the Starfield fallback, preserve explicit patterns and test stateless and live saver operations including resize, scale, isolation, teardown and capacity. Update the existing host probe commands.
- Use §13 seeds and flight. Check positions, depths, fades, tint and both endpoints independently across the 46 second cycle, skips and seeks. Require contributions at all three depths and bright star coverage against the page. Reject removed highlights.
- Preserve the four periodic noise fields with filtering for the smaller volume, the winding passage, 3.2 through 24 distance envelope, veils and cores, wisps, rose rims, blue scattering and dust lanes. Check coverage, colour and directional contrast against absent or flat clouds. Verify the three shadow steps toward the light.
- Include the sky band, exposure, bloom, vignette and sub-step dither. Check dark gradients, moving highlights and quarter-screen flashing on successive frames around warp transitions.
- Compare the native painter at 960 x 540, 1080p and 4K with independent page frames using the unchanged tile and composition limits. Exercise singleton axes, odd and maximum sizes, extreme times and settings, guarded deterministic renders, bounded storage, sanitizer and freestanding checks.
- Measure 1080p live playback at 60 Hz after 60 warm frames over 120 frames including enlargement. Report settled scale and CPU cost. Aim for median at most 16.67 ms, reject slower steady playback, slow motion and scaling below half. The sustained native resource table belongs to §12.

**Build order:**

1. Integrate `engine/starfield.c` and `engine/clouds.c`. Done when: the images and motion pass the checks above.
2. Measure the live frame loop with adaptive scaling. Done when: it passes the playback test above.

- [x] Draw each star in `engine/starfield.c` with round caps, tapered coverage and the page's peak attenuation by 1 + 0.055 times length over radius. Done when: short and long streaks pass independent profile checks. Cheaper substitute: lines of equal light.
- [x] March the clouds at an eighth of the size with a noise volume of 32 in `engine/clouds.c`. Done when: the open sky is at least half of each reference state. Cheaper substitute: flat haze.
- [x] Hide far stars behind clouds in `engine/starfield.c`. Done when: controlled near stars keep their light and far ones follow transmission through clear sky, a veil and an opaque core. Cheaper substitute: all stars on top.
- [x] Light the clouds from one side with three shadow steps in `engine/clouds.c`. Done when: the lit side is at least twice as bright as the far side. Cheaper substitute: one tone.
- [x] Pass the tile check in `tools/check_frames.py --tiles starfield`. Done when: all three states are within 12 steps in every tile. Cheaper substitute: a look.
- [x] Commit: `engine: starfield on the CPU`

**Test checkpoint:** `python3 tools/check_frames.py --tiles starfield` exits 0, and fails on a frame of another moment.

> **Verified:** 2026-12-20 | §14 | f4759da38f36edbc7701bd23c8efb22501fad43d
> **Review:** `docs/reviews/d01-t01-s14.json`

## 15. Aurora on the CPU
> **Started:** 2026-12-20T11:08Z

The land is traced once. The curtains are worked out per azimuth column, where their folds are.

**Phase:** 1
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Aurora" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320; seeds and settings are any bytes; one thread per saver.

**Corrected 2026-12-20:** The pitched camera changes azimuth down a column. Share crossings by horizontal direction. Trace static terrain into a bounded angular cache independent of resolution so even a single frame has complete land. Include both production paths, shared scene state, isolated feature checks, timing and safety.

**Build order:**

1. Implement and verify terrain, lighting, curtains, stars, water and finish. Done when: independent probes and feature removal controls distinguish each contribution.
2. Register sources and engine tests in CMake, update host probes and wire engine dispatch and live saver_ops. Done when: native and live frames match at the same time and explicit test patterns still work.
3. Check frames and playback. Done when: the checkpoint passes and the 1080p frame loop settles within the refresh budget.

- [x] Make the height field in `engine/fjord.c`. Done when: all four eroded channels agree with the page and detailed signed heights agree within 1 percent of the 2.50 span at 10,000 independent points. Cheaper substitute: a drawn outline.
- [x] Trace the land once and reuse across sizes. Done when: the complete first 1080p frame takes at most 100 ms from init, including the whole land within 2 seconds at 30 and 60 Hz, with independent instances, resize, scaling and failed capacity retry covered. Check silhouettes, wet rock, snow, trees, ridge shadows, sky occlusion and three haze ranges. Cheaper substitute: a wait.
- [x] Find all three curtain sheets' crossings by azimuth in `engine/aurora.c`. Done when: independent probes verify five halvings, overlapping folds, green body, magenta foot, violet top, edge gain and fade and subpixel continuity. Cheaper substitute: filled curves.
- [x] Use §13 camera, sheets, sky stars and sea. Done when: 2,600 stars rotate and dim towards the horizon behind land, and water mirrors land, sky and curtains under their sources through seven wave-dependent slopes, checked against independent positions and motion. Cheaper substitute: a flipped picture.
- [x] Light dark stationary land with broad sky patches. Done when: no narrow streak or black shore wedge appears, the Aurora bloom, exposure and sub-step dither are present and successive frames including startup pass flash checks. Cheaper substitute: the pixel above.
- [x] Pass the tile and composition checks in `tools/check_frames.py --tiles aurora`. Done when: all three states at 960 x 540, 1080p and 4K stay within 12 steps in every tile, a wrong moment fails and 120 live 1080p frames after 60 warm at 60 Hz have median cost including enlargement at most 16.67 ms at scale >= 50 percent with elapsed motion preserved. Sustained resource accounting stays in §12. Cheaper substitute: a look.
- [x] Commit: `engine: aurora on the CPU`

**Test checkpoint:** `python3 tools/check_frames.py --tiles aurora` exits 0 and fails on a different moment. Check the larger independent references, feature controls and timings above. Run guarded live and stateless determinism at singleton, odd, extreme aspect and maximum dimensions with varied seeds, settings and extreme times, bounded work and storage, UBSan, freestanding dependency and instruction checks and `python3 ../SDK/tools/app_build.py .`.

> **Verified:** 2026-12-20 | §15 | 9a5adaa65d6b6e0142450e8928f2e662ec317799
> **Review:** `docs/reviews/d01-t01-s15.json`

## 16. Drift on the CPU
> **Started:** 2026-12-20T12:21Z

The same sea and the same fish, with fewer shafts and simpler bodies.

**Phase:** 1
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md` "Drift" and "Pixel acceptance", `design/frames/`.
**Job:** rest the eyes, and go away at a touch.
**Treatment:** the saver is its own picture, drawn by its painter and by nothing else.
**Chrome:** none while running.
**Threat model:** the engine runs in a program and in a kernel: no system call, no floating point, no unbounded loop; sizes from 1 x 1 to 7680 x 4320; seeds and settings are any bytes; one thread per saver.

**Corrected 2026-12-20:** Connect both entry points, check the smaller meshes as well as the full geometry and verify sparse features separately. Apply the CPU two-pixel speck limit at 960 x 540 even though the page allows larger points. Check anatomy against each kind's own design. Measure the school's linear light before fog and display grading.

**Build order:**

1. Implement sea, mesh, fish and Drift composition. Done when: the independent feature checks below pass using §13 camera, waves, company, swimmer and seed data.
2. Register sources and native tests in CMake, wire stateless dispatch and live saver_ops and update standalone probes. Done when: both paths agree at equal state, explicit test patterns work, scale preserves the display lens and seeks, skips, resizing and interleaved playback preserve motion.
3. Verify startup and playback with caller-owned bounded buffers for seeds, reduced surfaces, meshes and ordering. Done when: guarded tests cover singleton, extreme, odd and maximum sizes, arbitrary seeds, settings and times, clipping, alignment, capacity, overlap, failed init, resize retry and shutdown under UBSan and the freestanding engine has no system calls or floating point.

- [x] Draw the surface with refraction and mirrored water at quarter dimensions in `engine/sea.c`. Done when: independent slope, refraction, reflection and motion checks distinguish a moving window with a smooth transition from a static or missing surface. Cheaper substitute: a picture.
- [x] March the shafts at eighth dimensions with 12 steps in `engine/sea.c`. Done when: independent samples verify focused sunlight, all steps, convergence on the sun, motion and filtering without a visible grid, and omitting shafts fails. Cheaper substitute: painted rays.
- [x] Build full and reduced geometry for the six bony kinds, manta, turtle and jellyfish in `engine/fish_mesh.c`. Done when: full positions, directions and part data match independent page fixtures (parametric coordinates for manta), CPU meshes have at most 120 faces each and preserve the body and appendages. Cheaper substitute: a flat shape.
- [x] Draw all nine kinds nearest last in `engine/fish.c`. Done when: compare isolated 40-pixel silhouettes and characteristic markings, bony backs, sides, bellies and eyes, rowing turtle, beating manta and translucent pulsing jellyfish. Verify order, counts, positions, orientation, beats, length, depth, tint, scars and entry and exit across minute boundaries. Cheaper substitute: the schooling fish only.
- [x] Give each fish its own light in `engine/fish.c`. Done when: at 3 seconds the mean linear lit factor of the brightest tenth of visible yellowlines is at least four times that of the darkest tenth. Independently check beam, cover, tone, dark undersides, distance haze and backlighting across multiple moments. Cheaper substitute: one light for all.
- [x] Compose manta and specks in `engine/drift.c`. Done when: the manta crosses at 38 seconds and is absent outside the crossing, all 700 seeded specks move and contribute when visible with diameter at most two pixels at 960 x 540. Verify bloom, exposure, film, gamma, vignette and sub-step dither independently and check successive frames for flashes and stationary bright edges. No logo. Cheaper substitute: leaving them out.
- [x] Pass the tile and composition checks in `tools/check_frames.py --tiles drift`. Done when: all five states at 960 x 540, 1080p and 4K pass the unchanged 12-step limits against independent page captures and a wrong moment fails. Measure 120 live 1080p frames at 60 Hz after 60 warm, median including enlargement at most 16.67 ms, scale at least 50 percent and motion following elapsed time. Sustained CPU accounting stays in §12. Cheaper substitute: a look.
- [x] Commit: `engine: drift on the CPU`

**Test checkpoint:** `python3 tools/check_frames.py --tiles drift` exits 0 and fails on a different moment. Run the larger comparisons with `--size` and `--frames`, independent feature checks, playback timing, safety checks above and `python3 ../SDK/tools/app_build.py .`.

> **Verified:** 2026-12-20 | §16 | c5f05aaecaa1947e692a5dab8f999c9161282a4b
> **Review:** `docs/reviews/d01-t01-s16.json`

## 17. Native symlink and junction refusal in saver-frames

Once Impossible SDK exposes `bool im_is_link(const char *path)` in Tier 0 `<impossible/file.h>` (`helio 1797470908345213-25843d`), adopt the new SDK pin and reject symlink/junction destinations and ancestors natively inside `tools/saver_frames.c` (removing the `WORKAROUND` comment from §8).

**Phase:** 1
**Needs:** third-party
**Surface:** no
**Threat model:** Windows and WSL callers invoking `saver-frames.exe --out <path>` directly with a symlink or NTFS directory junction anywhere in the destination or ancestor chain; existing targets behind the link must never be created or overwritten.

**Build order:**

1. Bump `sdk.json` to the Impossible SDK commit that ships Tier 0 `im_is_link` in `<impossible/file.h>`. Done when: `python3 ../SDK/tools/app_build.py .` compiles against the new pin.
2. Add `has_link_ancestor` using `im_is_link` to `tools/saver_frames.c` and test on a real Windows junction. Done when: `saver-frames.exe` exits 1 and preserves the linked target.

- [ ] Adopt the Impossible SDK commit shipping Tier 0 `im_is_link` in `sdk.json` (`helio 1797470908345213-25843d`). Done when: `python3 ../SDK/tools/app_build.py .` builds cleanly with `<impossible/file.h>` declaring `im_is_link`. Cheaper substitute: bypassing Tier 0 imports.
- [ ] Add `has_link_ancestor` calling `im_is_link` to `tools/saver_frames.c` and remove the §8 `WORKAROUND` comment. Done when: `saver-frames.exe --out <junction>\victim.bmp` exits 1 with a clear diagnostic and leaves `victim.bmp` untouched. Cheaper substitute: path-string check only.
- [ ] Add a real Windows NTFS junction preservation test for `saver-frames.exe` in `tests/test_check_frames.py`. Done when: `python3 -m unittest tests.test_check_frames` verifies both the refusal exit code and byte-exact preservation of the target behind the junction. Cheaper substitute: testing only Python `check_preview.py`.
- [ ] Commit: `tools: native junction refusal in saver-frames`

**Test checkpoint:** `python3 ../SDK/tools/app_build.py .` succeeds and `python3 -m unittest tests.test_check_frames` passes including native `saver-frames.exe` Windows junction refusal.

## 18. Align 22-state wording in frame checker tests
> **Started:** 2026-12-20T01:20Z

`D01 T03 §14` (`bb698b7`) expanded `design/SPEC.md` and `design/check_preview.py` from 20 to 22 states (adding `drift-345` and `drift-490`). Align remaining "20 states" labels in `tests/test_check_frames.py` (such as `test_all_20_states_mapping`) and verify the 22-state checkpoint wording.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** local Python test suite and documentation; no runtime or security boundary changes.

**Corrected 2026-12-20:** The original citation `22ca9cb` changed wording only. Check the renamed method and stale labels directly since discovery also passes under the old name.

**Build order:**

1. Rename remaining "20 states" test labels/comments in `tests/test_check_frames.py` to match the 22-state contract in `design/SPEC.md` and `design/check_preview.py`. Done when: `python3 -m unittest tests.test_check_frames.CheckFramesTests.test_all_22_states_mapping` passes, `git grep -niE "20[ _-]states?" tests/test_check_frames.py` returns 1, `python3 -m unittest tests.test_check_frames` passes and `python3 design/check_preview.py` prints `22 states match, and every planted difference is caught`.

- [x] Rename `test_all_20_states_mapping` and remaining "20 states" comments in `tests/test_check_frames.py` to 22 states matching `design/SPEC.md:145`. Done when: `python3 -m unittest tests.test_check_frames.CheckFramesTests.test_all_22_states_mapping` passes, `git grep -niE "20[ _-]states?" tests/test_check_frames.py` returns 1, `python3 -m unittest tests.test_check_frames` passes and `python3 design/check_preview.py` prints `22 states match, and every planted difference is caught`. Cheaper substitute: leaving stale 20-state labels in tests.
- [x] Commit: `tests: align 22-state wording in test_check_frames`

**Test checkpoint:** `python3 -m unittest tests.test_check_frames.CheckFramesTests.test_all_22_states_mapping` passes, `git grep -niE "20[ _-]states?" tests/test_check_frames.py` returns 1, `python3 -m unittest tests.test_check_frames` passes and `python3 design/check_preview.py` prints `22 states match, and every planted difference is caught`.

> **Verified:** 2026-12-20 | §18 | 16c2777fd963c7398701afbeb009ec7ae522e29a
> **Review:** `docs/reviews/d01-t01-s18.json`

## Verification

- All six run for ten minutes on Windows without growing in memory.
- `python3 tools/check_frames.py silk glyphfall clock` and `python3 tools/check_frames.py --tiles aurora drift starfield` pass.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
