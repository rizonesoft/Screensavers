# Design log

Visual and measured comparisons for approved design changes (`design/SPEC.md`, "Changing the design").

## 2026-12-17: Starfield clouds (`D01 T03 §12`)

Operator words (2026-12-17): "The clouds are too much and overwhelming" and "make it look less like cotton and more like clouds".

Replaced isotropic Worley cotton lumps in `makeCloudNoise` and `clouds` (`design/screensavers.html`) with a domain-warped 96 x 96 x 96 four-channel nebula volume (large filamentary body, sheared medium flow warp, fine wispy ridges, crisp dust lanes), anisotropic flow shear, steep outer-veil-to-opaque-core density profiles, directional ionized rose H-alpha rims meeting cool blue reflection inside each bank, and crisp dark dust lanes. Also replaced undefined reversed `smoothstep` calls and negative-base `pow` across the Starfield shaders for strict GLSL ES 3.00 portability. Downstream sections using the updated clouds: `D01 T01 §13`, `D01 T01 §14`, `D01 T02 §1`, `D01 T02 §7` (none stamped, so none reopened).

| State | Old (`d378b77`) | New (`D01 T03 §12`) |
| --- | --- | --- |
| `starfield-3` | ![Old](design-log/starfield-old/starfield-3.png) | ![New](../design/frames/starfield-3.png) |
| `starfield-38` | ![Old](design-log/starfield-old/starfield-38.png) | ![New](../design/frames/starfield-38.png) |
| `starfield-140` | ![Old](design-log/starfield-old/starfield-140.png) | ![New](../design/frames/starfield-140.png) |

Measured in headless Chromium SwiftShader (`tests/test_starfield_clouds.py` and `design/check_preview.py`):
- Reference check (`design/check_preview.py --write --savers starfield`): `3 states match, and every planted difference is caught`; full 20-state `design/check_preview.py` passes with `LIMITS` unchanged.
- Archived baseline rejection (`design/check_preview.py --frames docs/design-log/starfield-old --savers starfield`, exit 1): `starfield-3` (`>2: 54.305%`, `>8: 42.423%`, `>24: 19.032%`, `mean: 12.285`), `starfield-38` (`>2: 59.417%`, `>8: 40.730%`, `>24: 16.132%`, `mean: 11.622`), `starfield-140` (`>2: 66.548%`, `>8: 51.804%`, `>24: 27.276%`, `mean: 16.956`).
- Open sky share (`T > 0.90`): `>= 50%` and isolated star peak (post-star minus pre-star linear HDR buffer) `> 2x` pre-star cloud/sky peak across `t = 3, 38, 140` and all 60 minute-spaced frames (`t = 0..3540`).
- Cloud morphology, lighting, depth, and colour (`tests/test_starfield_clouds.py`): higher structure-tensor wisp anisotropy and edge-sharpness spread than `d378b77` cotton baseline; every qualifying cloud bank (`>= 2000` half-res pixels, ~1.5% of frame, 9 banks across `t = 3, 38, 140`) has brightest-tenth / darkest-tenth `>= 8.0`, light-facing rim along `L` brighter than shadow rim, both rose (`R > B * 1.15`, `>= 5%`) and blue (`B > R * 1.15`, `>= 5%`) inside the same bank, and dark dust lanes (`1 - T > 0.35`, `>= 20` pixels) crossing lit gas; direct `star` shader depth tests confirm `deep == 1` stars attenuate linearly with `T` (`0.02` opaque core, `0.50` translucent veil) while `deep == 0` foreground stars pass unattenuated.
- 1920 x 1080 median completed frame time (`quality = 1`, synchronized via `gl.readPixels()`): `<= 1.33x` `d378b77` baseline in the same Chromium session.
- All 17 non-Starfield reference frames: byte-exact unchanged against `d378b77`; `LIMITS` in `design/check_preview.py` unchanged (GPU hardware-vs-software re-measurement tracked in `D01 T02 §7`).

## 2026-12-17: Aurora mountains (`D01 T03 §13`)

Operator words (2026-12-17): "can the mountains be realistic 3D mountains?".

Replaced the smooth ridged-noise height field in `peaks` and `land` (`design/screensavers.html`) with a 192 x 192 exact-topological D8 hydraulically and thermally eroded multi-range alpine fjord terrain (0 late D8 contributions, 55.7 ms warm CPU build cached across context restore, dendritic tributary valleys, sharp ridges, 30 to 40 degree talus aprons, steep U-shaped glacier fjord walls with coves, hanging side valleys ending above the waterline, and 8-direction horizon sky-AO) upsampled to 2048 x 2048 with downhill ribs, cliff buttresses, tilted faulted rock strata, shoreline boulders, and 3D spruce spires on lower slopes. Normalized signed heights into `[0, 1]` so `RGBA8` fallback works without float extensions, fixed undefined reversed `smoothstep` and negative-base `pow` in `curtains` (matching baseline within `1e-4`), and upgraded `land` and `shore` with slope/height/wind snow (bare cliffs over 50 degrees, lee and gully snow, broken snowline), stratified wet-shore rock, ridge self-shadowing, valley sky-AO, and 3-range pale-blue aerial perspective. Downstream sections using the updated mountains: `D01 T02 §1`, `D01 T02 §9`, `D01 T02 §10`, `D01 T02 §11`, `D01 T01 §11`, `D01 T01 §12` (none stamped, so none reopened).

| State | Old (`77f77e1`) | New (`D01 T03 §13`) |
| --- | --- | --- |
| `aurora-3` | ![Old](design-log/aurora-old/aurora-3.png) | ![New](../design/frames/aurora-3.png) |
| `aurora-38` | ![Old](design-log/aurora-old/aurora-38.png) | ![New](../design/frames/aurora-38.png) |
| `aurora-140` | ![Old](design-log/aurora-old/aurora-140.png) | ![New](../design/frames/aurora-140.png) |

Measured in headless Chromium SwiftShader and Firefox (`tests/test_aurora_mountains.py` and `design/check_preview.py`):
- Reference check (`design/check_preview.py --write --savers aurora`): `3 states match, and every planted difference is caught`; full 20-state `design/check_preview.py` passes with `LIMITS` unchanged.
- Archived baseline rejection (`design/check_preview.py --frames docs/design-log/aurora-old --savers aurora`, exit 1): `aurora-3`, `aurora-38`, and `aurora-140` all exceed `LIMITS` by >10 steps mean error, and all 6 mixed old/new subsets fail.
- Geomorphology on final 2048 x 2048 `peaks` (`dx = 20/2048`, `dz = 14/2048`, all 4,186,116 interior texels, D8 receivers computed across elevated-flow cells): `270,968` true D8 steepest-descent tributary confluences (`0` late D8 contributions in Kahn's topological sort), nonempty 30 to 40 degree talus slopes and >50 degree bare rock cliffs, steep U-shaped fjord walls with submerged floor (`y < -0.05`), and hanging side valleys ending above waterline (`y in [0.14, 0.38]` dropping to `< 0.02`).
- Shading, shadows, aerial perspective, and sky brightness (`tests/test_aurora_mountains.py`): live shader ablations prove ridge self-shadowing (`real < no_shadow`), rendered lower-slope conifers thinning with height (`low_tree_delta > high_tree_delta`), geological strata contrast (`real_cliff_std > flat_rock_std`), and controlled `sky_ao = 1.0` darkening (`< 0.90x`); bare steep cliff is darker than snowy mid-slope, wet shoreline is darker than mid-slope, all 3 depth ranges are progressively paler (rock-floor p25 `near < middle < far`) and bluer (`B/R` `near < middle < far`), and sky luminance strictly exceeds land luminance across `aurora-3`, `aurora-38`, and `aurora-140`.
- Cache, fallback, browsers, and SwiftShader timings (`gl.readPixels` sync): `peaks` builds once per context, `land` traces 16 `gl.drawArrays` passes once per size and 0 across 100 frames, `RGBA8` fallback and real `WEBGL_lose_context`/`webglcontextrestored` pass cleanly, `curtains` matches `77f77e1` within `1e-4`, Firefox renders Aurora with zero WebGL errors; Chromium SwiftShader software timings: cold-start 960x540 `9901.6 ms` (CPU `makePeaks()` `55.7 ms` warm), max single software draw `892.2 ms`, 320x180 resize `972.9 ms`, steady-state warm `470.9 ms`/frame.
- All 17 non-Aurora reference frames: byte-exact unchanged against `77f77e1`; `LIMITS` in `design/check_preview.py` unchanged (hardware 1080p/4K pixel-error and <= 50 ms per draw / <= 100 ms first-picture re-measurement tracked in `D01 T02 §9`; Edge browser check tracked in `D01 T04 §5`).

## 2026-12-17: Drift sea life (`D01 T03 §14`)

Operator words (2026-12-17): "Drift needs more variety" and "The size of the fish is not the problem". Drift has no logo (operator, 2026-12-17).

Replaced the hardcoded Drift fish draw rows in `design/screensavers.html` with a unified 9-row `KINDS` table (3 schooling kinds: `yellowline`, slim silver `sardine`, deep flat `bannerfish`; 3 hunters: `jack`, long narrow `barracuda`, heavy torpedo `tuna`; 3 slow swimmers: rowing `turtle`, pulsing rising `jellyfish`, existing `manta`), all 6 bony-fish kinds built by one parametric `makeFish(kind)` and drawn by one `fish` shader (adding a new fish kind requires only a new row and zero new shaders). Per-kind deterministic `kindSeeds(n, seed)` and cached canonical seed arrays isolate Drift from global `rand()`, per-instance variation spreads lengths by `28%` (`0.86..1.14`, `>= 15%`), varies body depth (`0.91..1.09`), tint, and flank scars so no two individuals in a frame are equal, and sliding-window `chooseCompany(t)` schedules 3 kinds per minute (yielding 3 to 5 visible kinds over any rolling two-minute window, never all 9 in one frame) while keeping `yellowline` (0.80 m) and `jack` (1.55 m) at their approved sizes and distances. Fixed all reversed `smoothstep` and negative-base `pow` calls across Drift shaders and added `drift-345` and `drift-490` to `STATES` in `design/check_preview.py` so every kind visibly appears in at least one reference state. Downstream sections using the updated Drift cast: `D01 T02 §1`, `D01 T02 §12`, `D01 T02 §13`, `D01 T02 §14`, `D01 T01 §12` (none stamped, so none reopened).

![Drift 9-kind species sheet (side, front, plain shadow)](design-log/drift-species-sheet.png)

| State | Old (`35e2f17`) | New (`D01 T03 §14`) |
| --- | --- | --- |
| `drift-3` | ![Old](design-log/drift-old/drift-3.png) | ![New](../design/frames/drift-3.png) |
| `drift-38` | ![Old](design-log/drift-old/drift-38.png) | ![New](../design/frames/drift-38.png) |
| `drift-140` | ![Old](design-log/drift-old/drift-140.png) | ![New](../design/frames/drift-140.png) |
| `drift-345` | New state (`barracuda`, `bannerfish`, `turtle`) | ![New](../design/frames/drift-345.png) |
| `drift-490` | New state (`tuna`, `yellowline`, `jack`) | ![New](../design/frames/drift-490.png) |

Measured in headless Chromium SwiftShader and Firefox (`tests/test_drift_life.py` and `design/check_preview.py`):
- Reference check (`design/check_preview.py --write --savers drift`): `5 states match, and every planted difference is caught`; full 22-state `design/check_preview.py` passes with `LIMITS` unchanged.
- Archived baseline rejection: `drift-3`, `drift-38`, and `drift-140` all fail `LIMITS` individually against their replacements and in full mixed candidate sets.
- Silhouettes, motion, and variation (`tests/test_drift_life.py`): production WebGL meshes rendered at 30 px confirm 3 schooling kinds (IoU `< 0.72`) and 3 hunters (IoU `< 0.75`) are pairwise distinguishable as plain shadows, live rendered frames prove turtle front flippers row across stroke phases and jellyfish bells contract and rise on pulse, schools and manta enter off-screen (`0` visible pixels at `age = 0`), per-instance lengths spread `>= 15%` with 250 unique yellowline individuals across both schools, and rolling 2-minute windows show 3 to 5 visible kinds (never all 9 in one frame).
- Isolation, fallback, and browsers: cached canonical seed arrays (`skySeeds`, `yellowlineSeeds`, `snowSeeds`, `starSeeds`) and per-kind `kindSeeds` keep Drift and Starfield bit-exact across navigation order and real `WEBGL_lose_context`/`webglcontextrestored`; `design/check_preview.py` readers serialize under `_DirLock` and recover interrupted transactions; Firefox renders Drift with zero WebGL errors; Edge verification tracked in `D01 T04 §5`; hardware 1080p/4K re-measurement tracked in `D01 T02 §14`.
- One-shot Opus visual design check (2026-12-17): ran on the initial Drift frames and returned `DESIGN: findings` (minute-boundary jumps, weak turtle silhouette, tuna/jack similarity, bannerfish clumping, thin jellyfish tentacles, barracuda gill ring); every finding was resolved in the final `design/screensavers.html` build, verified on the 5 final reference frames (`drift-{3,38,140,345,490}.png`) and the production-mesh species sheet (`drift-species-sheet.png`).

## 2026-12-20: Living Silk (`D01 T03 §17`)

Operator words (2026-12-20): "Let's fix and enhance each screensaver, one by one." He was shown the living Silk as a before and after video and said: "Yes, bring it in".

Added to the `silk` program in `design/screensavers.html`, behind the strength `silkLive` (uniform `live`): gusts of air that enter at one side, lift and widen the ribbons, run ripples along them and let them sag and settle; shade from nearer ribbons on farther ones; light on the slopes; a slow drift of the field's glow. Fixed at every strength: the cloth is laid out in a 16:9 box, so a tall, square or ultrawide screen shows it in its own proportions, where the page before squeezed or stretched it with the screen. The approved equations between `float fm=` and `float pearl=` are byte for byte what they were, because `tools/check_silk.py` reads them: the air changes only the row they are asked about and the light after them. The numbers are in `design/SPEC.md` "The living Silk". `silkLive` is 0 in the page until the painters draw the living Silk, so every check that draws the page still sees the approved picture; open the page with `#living` or press L to see it.

These pictures are mockups to build towards and to compare with, not reference frames: they were drawn from the page's own shader by Mesa llvmpipe (OpenGL 4.5 core, `#version 300 es`), because no browser was to hand. `D01 T03 §17` draws the page in Chromium, checks them and writes the reference frames.

| State | Picture |
| --- | --- |
| 12 s, a gust from the right, living | ![Living](design-log/silk-living/silk-living-12.png) |
| 38 s, approved | ![Approved](../design/frames/silk-38.png) |
| 38 s, a second gust, living | ![Living](design-log/silk-living/silk-living-38.png) |
| 70 s, a gust from the left, living | ![Living](design-log/silk-living/silk-living-70.png) |
| 140 s, approved | ![Approved](../design/frames/silk-140.png) |
| 140 s, still air, living | ![Living](design-log/silk-living/silk-living-140.png) |

| Screen at 38 s | Picture |
| --- | --- |
| 540 x 960, before | ![Before](design-log/silk-living/silk-38-tall-before.png) |
| 540 x 960, after | ![After](design-log/silk-living/silk-living-38-tall.png) |
| 720 x 720, before | ![Before](design-log/silk-living/silk-38-square-before.png) |
| 720 x 720, after | ![After](design-log/silk-living/silk-living-38-square.png) |
| 1720 x 720, before | ![Before](design-log/silk-living/silk-38-wide-before.png) |
| 1720 x 720, after | ![After](design-log/silk-living/silk-living-38-wide.png) |

Measured on Mesa llvmpipe with the page's shader source, 2026-12-20:
- Strength 0 against the shader before the change, at 3, 38, 61.7 and 140 seconds: at most 0.0008 percent of pixels differ at 960 x 540, 0.0020 percent at 1920 x 1080 and 0.0023 percent at 3840 x 2160, each by one step of 255 (the box arithmetic rounds differently).
- Strength 0 against `design/frames/` with the limits of `LIMITS["silk"]` (0.1, 0.02, 0.01, 0.2): `silk-3` 0.040, 0.000, 0.000, mean 0.017; `silk-38` 0.006, 0.000, 0.000, mean 0.013; `silk-140` 0.021, 0.000, 0.000, mean 0.017. The shader before the change gives the same numbers on this renderer.
- Strength 1 against strength 0 over ten minutes (300 frames two seconds apart, 640 x 360): the ten-minute mean of each of 16 x 9 tiles differs by at most 5.05 steps (the largest difference in a single frame is 43.6, inside a gust); the whole-frame mean is 43.13 against 44.29; the blue channel is at 255 in 0.45 percent of pixels on average and 2.83 at most, against 0.43 and 1.56.
- Flash rule, strength 1, 40 seconds at 60 frames a second across two gusts: the mean of any quarter of the screen, and of the whole, changes by at most 0.113 steps between two frames, under 7 steps a second, where a flash is 25.5 steps three times a second.
- The gusts of the design's seed in the first two minutes: 6.7 to 21.7 s from the right, 32.9 to 44.4 s from the right, 61.8 to 78.9 s from the left, 88.9 to 102.8 s from the right; slot 14 (406 to 435 s) has none.
- `tools/check_silk.py` builds its probe from the page's text: the slice it takes is unchanged and its probe shader still compiles from the new page. `tests/test_shaders.py` still counts 24 programs.
- Cost on this software renderer, 1920 x 1080: 47 ms a frame approved, 205 ms living, because the fragment shader works the gust out per pixel; a painter works it out once per column.
- Not checked here: the page in a browser (the change to its script is the `silkLive` variable, the `live` uniform and the L key; `node --check` passes), any graphics card, and the HLSL in `src/gpu/silk.hlsl`, which still draws the approved picture alone.
