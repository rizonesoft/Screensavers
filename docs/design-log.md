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

Browser measurements on 2026-12-21, Chromium 159.0.8154.6 with ANGLE Vulkan SwiftShader (Subzero), against the same pictures and times:

- At strength 0 against the original shader in e644702, the largest shares of changed pixels over 3, 38, 61.7 and 140 seconds were 0.000772% at 960 x 540, 0.001254% at 1920 x 1080 and 0.001604% at 3840 x 2160. Every changed channel moved by one step. Against the three approved PNGs the means were 0.000002, 0.000002 and 0.000008 with no pixels over two steps.
- At strength 1 against the Mesa mockups, the means at 12, 38, 70 and 140 seconds were 0.0125, 0.0137, 0.0156 and 0.0178. At 38 seconds the tall, square and wide means were 0.0076, 0.0140 and 0.0137. No comparison exceeded 0.027% of pixels over two steps or had any over eight.
- The mean worst-channel changes from strength 0 were 10.202, 8.090, 7.973 and 5.347 at those four times. At 12 seconds the right half changed by 13.231 against 7.173 on the left. The L key and `#living` both showed the living picture at 38 seconds and L returned to the approved one.
- Over 300 samples of 640 x 360 at two-second intervals, the largest change in ten-minute tile means was 5.054 steps. The mean light was 43.134 against 44.288. Blue reached 255 in 0.452% of pixels on average and 2.829% at most, against 0.435% and 1.559%.
- Over 2,400 frames at 60 frames a second from 5 seconds, the largest frame-to-frame change in the mean of any quarter was 0.11312 steps at 640 x 360.
- Firefox 159.0 on llvmpipe differed from Chromium at 12 seconds by over two steps in 8.350% of pixels with the two-slot loop. Evaluating the current and previous slot separately reduced that to 0.00945%. All four frames passed the original Silk limits with zero WebGL errors. The weave also uses increasing smoothstep edges with an inverted result so both browsers have defined interpolation.

Assets (checked 2026-12-21): the living Silk uses no picture, no texture and no new table. A gust is a formula of the saver's time and of `h1`, worked out as the painter runs (`D01 T03 §19`). The one table Silk reads, `engine/silk_tables.h`, holds the approved profiles, is unchanged by the living Silk and was made again with `python3 tools/silk_tables.py`, byte for byte the same. So there was nothing to make.

## 2026-12-20: Winter mountains for Aurora (`D01 T03 §21`)

Operator words (2026-12-20): "You should pay special attention to drift (every fish, movement, and realism), Starfield (realistic clouds that don't look like cotton), and Aurora (the mountains are pixelated and look unrealistic). But all of this on top of your own enhancements, fixes, and improvements." He was shown the winter land as a before and after video and said: "Yes, bring it in". Before he answered he was told that up close the snow still looks blotchy, improved and not yet lifelike, and that it is a little soft at 3840 x 2160; `D01 T03 §24` is the follow-up.

Added to `peaks`, `land` and `shore` in `design/screensavers.html`, behind the strength `auroraLive` (uniform `fine`). What he asked for, the mountains: both maps are read as a cubic B-spline over whole texels, so the crease grid of the 192 field and the facets of the 2048 map are gone on every card; four sizes of gullies follow the slope and branch; the cone trees are gone and the forest is dark clumps; winter snow lies by slope down to the tide line with rock on the steep ground; the light comes from two wide patches of sky above and behind the land with soft shadows. Found and fixed beside that: the height field ended in a wall up to 0.83 high at the near left, and now runs down to a shore; the water took seven slopes a pixel, which left a pattern of dots in the reflections, and takes thirteen. `design/SPEC.md` "The winter land" is the contract.

These pictures are mockups to build towards and to compare with, not reference frames: the page's own script was run with a recording WebGL 2 context and its calls replayed on Mesa llvmpipe (OpenGL 4.5 core, `#version 300 es`), because no browser was to hand. The same replay of the approved page is within a mean of 0.61 steps of `design/frames/aurora-*.png`, with 4 percent of pixels over 2 steps, all of them in the land, whose filtered reads differ between software renderers. `D01 T03 §21` draws the page in Chromium, checks the mockups and writes the reference frames.

| State | Picture |
| --- | --- |
| 3 s, approved | ![Approved](../design/frames/aurora-3.png) |
| 3 s, winter land | ![Winter](design-log/aurora-winter/aurora-winter-3.png) |
| 38 s, approved | ![Approved](../design/frames/aurora-38.png) |
| 38 s, winter land | ![Winter](design-log/aurora-winter/aurora-winter-38.png) |
| 140 s, approved | ![Approved](../design/frames/aurora-140.png) |
| 140 s, winter land | ![Winter](design-log/aurora-winter/aurora-winter-140.png) |

| Close-up at 38 s | Picture |
| --- | --- |
| Near mountain, 1920 x 1080, before | ![Before](design-log/aurora-winter/aurora-38-near-before.png) |
| Near mountain, 1920 x 1080, after | ![After](design-log/aurora-winter/aurora-winter-38-near.png) |
| Far ranges and cliff, 1920 x 1080, before | ![Before](design-log/aurora-winter/aurora-38-far-before.png) |
| Far ranges and cliff, 1920 x 1080, after | ![After](design-log/aurora-winter/aurora-winter-38-far.png) |
| Near mountain, 3840 x 2160, before | ![Before](design-log/aurora-winter/aurora-38-4k-before.png) |
| Near mountain, 3840 x 2160, after | ![After](design-log/aurora-winter/aurora-winter-38-4k.png) |
| Water, 1920 x 1080 three times larger, before | ![Before](design-log/aurora-winter/aurora-38-water-before.png) |
| Water, 1920 x 1080 three times larger, after | ![After](design-log/aurora-winter/aurora-winter-38-water.png) |

Measured on Mesa llvmpipe (2026-12-20):
- Strength 0 against the page before this change, 960 x 540: Aurora at 3, 38 and 140 seconds, and Silk, Drift and Starfield at 38 seconds, equal in every pixel.
- Strength 1 against strength 0, 960 x 540: 30 percent of the pixels above the waterline differ, by a mean of 14.8, 15.2 and 15.0 steps in the worst channel at 3, 38 and 140 seconds.
- Height map: the first row (z = 1.4) is at most 0.014 high against 0.83; texels at the 2.2 ceiling fall from 8,957 to 764.
- Water, 1920 x 1080, columns 950 to 1377 and rows 850 to 969: the green channel's mean step between neighbours in a row is 2.85 against 5.82, its mean second difference 4.59 against 10.56.
- Cost: first picture at 1920 x 1080 in 6.0 s against 6.4 s, at 3840 x 2160 in 21.4 s against 17.0 s; a later frame in 0.95 s against 0.91 s and 3.45 s against 3.63 s. The 1920 x 1080 first pictures are not like for like: the approved one built its height map in that time and the winter one had built it at a smaller size.
- Not measured then: any browser (below), any graphics card, the HLSL, the CPU painter. Not changed: the curtains, the stars, the sky, the approved frames and `tests/test_aurora_mountains.py`.

**In a browser (2026-12-23).** Drawn by `design/check_preview.py` with Firefox 159 (Mesa llvmpipe) and with Chromium's SwiftShader, 960 x 540, no WebGL error in either. Off the pictures above, in percent of pixels by more than 2, 8 and 24 steps, and the mean:

| State | Firefox | Chromium |
| --- | --- | --- |
| 3 s | 0.561, 0.024, 0.003, 0.153 | 2.305, 0.175, 0.015, 0.366 |
| 38 s | 0.607, 0.026, 0.001, 0.161 | 2.445, 0.203, 0.008, 0.421 |
| 140 s | 0.603, 0.018, 0.001, 0.157 | 2.458, 0.203, 0.010, 0.444 |

- Firefox comes closer in every number, so it draws the reference frames for [3 s](../design/frames/living/aurora-living-3.png), [38 s](../design/frames/living/aurora-living-38.png) and [140 s](../design/frames/living/aurora-living-140.png). Two of them have 0.607 and 0.603 percent of pixels over 2 steps where the limit is 0.6. The cause was looked for twice, in the renderer's inexact sine and in the half floats that browsers round differently, and neither explains it. Codex, shown each pair at full size without names, found nothing missing or in another place, a few ridge-edge pixels that differ, and of both pairs: "neither looks worse". `HELD` holds the two to one and a half times what was measured.
- Near shore: the first row of the winter's height map is at most 0.0137 high in both browsers (Mesa 0.014), and the approved one's 0.830 in Firefox and 0.828 in Chromium (Mesa 0.83). The approved map is the one of the page before the winter land, with no difference in any of its 2048 x 2048 texels in either browser. `tests/page_before_winter.html.gz` is that page, and the test draws both in one browser and compares every texel.
- Strength 1 against 0 at 38 s: a mean of 13.2 steps in the worst channel over the land. The near shore, the water's thirteen slopes (2.85 against 5.83) and the 16 passes of `land` are as on Mesa, and `tests/test_aurora_winter.py` holds them.
- Cost in Firefox, approved against winter, height map built, beside other work on the PC (load 16): first picture 4.3 against 8.0 s at 1920 x 1080 and 22.9 against 25.5 s at 3840 x 2160, a later frame 1.07 against 1.13 s and 3.81 against 3.39 s. At 960 x 540, 1.67 against 2.33 s and 0.24 against 0.22 s.
- Without float targets the maps are 8 bit, and the whole picture changes: at 38 s over the land by 7.4 steps for the winter land and by 8.8 for the approved one (Chromium 7.3 and 7.8), and in the sky by 4.5 to 4.9. The snow is rougher and everything stands in its place.

Assets (checked 2026-12-21): Aurora uses no picture and no texture file. Its one asset is the land table the CPU painter reads, `engine/fjord_data.h`, 2240 x 352 facets baked by `tools/bake_fjord.c` from the 192 field that `node tools/peaks.js` takes out of the page. The approved table was baked again on 2026-12-21 with the two commands at the top of `tools/bake_fjord.c` and came out byte for byte the same, in under 10 seconds. The winter land needs a second table, `engine/fjord_winter_data.h`, and it is not made: it can only come out of the fixed-point `detail_winter` and `trace_winter`, which are the work of `D01 T03 §22` and do not exist yet, and a table baked from code that no test and no reviewer has seen would look finished without being proven. Its input, the 192 field, is the approved one and needs nothing new. The GPU painter needs no table: it builds the land in its shaders (`D01 T03 §23`).

## 2026-12-21: Living sea life for Drift (`D01 T03 §25`)

Operator words (2026-12-20): "You should pay special attention to drift (every fish, movement, and realism), Starfield (realistic clouds that don't look like cotton), and Aurora (the mountains are pixelated and look unrealistic). But all of this on top of your own enhancements, fixes, and improvements." He was shown a first pass as a before and after video on 2026-12-21 and said: "When implementing in the repo, details, movement, and enhancements still need to be made and checked. For example, the fin rendering is still incorrect, and it looks like some fish got a texture downgrade. Also, it should look like the real fish it is imitating. The Mantar and Turtle still can be much improved." Asked whether to do another pass first, he said: "Another Drift pass now". He was shown the second pass with the approved fish, the first pass and the second side by side, each fin, each skin, the manta and the turtle up close, and said: "Bring it in". Before he answered he was told that the fish are a clear step up on both earlier versions, that the manta looks almost the same as the first pass and the turtle only a little better, so those two do not yet meet "much improved", that everything still looks drawn, that the pilchard's tail shows no rays at its size, and that nothing had been seen in a browser. `D01 T03 §28` to `§31` hold what is still short, one section for each of his four points.

Added to `design/screensavers.html` behind the strength `driftLive`: the nine kinds drawn and moved as the animals they imitate, under the approved program names `fish`, `manta`, `turtle` and `jelly`. What he asked for: every fish has its own outline from `LIVE` and is named for a real species; fins are rays with clear skin between them; the approved skin's light and scales are back, with each species' marks; the manta has a white spotted belly with curved gill slits and shaped head fins; the turtle has plated shell, scaled head and flippers with thickness. Added beside that: each fish wanders, mills and surges on its own and swims in bursts and glides; soft fins ripple and the tail's lobes trail; hunters no longer pitch steeply where a school turns and keep more room between them; fish give way to the manta, the turtle and the jellyfish; the turtle comes down close past the eye; the sun dapples its shell. `design/SPEC.md` "The living sea life" is the contract.

These pictures are mockups to build towards and to compare with, not reference frames, and where §28 to §31 say a mockup is short of the real animal it is a starting point, not the target. The page's own script was run with a recording WebGL 2 context and its calls replayed on Mesa llvmpipe (OpenGL 4.5 core, `#version 300 es`), because no browser was to hand. `D01 T03 §25` draws the page in Chromium, checks the mockups and writes the reference frames.

| State | Picture |
| --- | --- |
| 38 s, approved | ![Approved](design-log/drift-living/drift-38-before.png) |
| 38 s, living | ![Living](design-log/drift-living/drift-living-38.png) |
| 215 s, approved | ![Approved](design-log/drift-living/drift-215-before.png) |
| 215 s, living | ![Living](design-log/drift-living/drift-living-215.png) |
| 290 s, approved | ![Approved](design-log/drift-living/drift-290-before.png) |
| 290 s, living | ![Living](design-log/drift-living/drift-living-290.png) |
| 390 s, approved | ![Approved](design-log/drift-living/drift-390-before.png) |
| 390 s, living | ![Living](design-log/drift-living/drift-living-390.png) |

| Close-up at 3840 x 2160 | Picture |
| --- | --- |
| Yellowtail amberjack, before | ![Before](design-log/drift-living/drift-yellowline-before.png) |
| Yellowtail amberjack, living | ![Living](design-log/drift-living/drift-living-yellowline.png) |
| Giant trevally, before | ![Before](design-log/drift-living/drift-jack-before.png) |
| Giant trevally, living | ![Living](design-log/drift-living/drift-living-jack.png) |
| Pilchard, before | ![Before](design-log/drift-living/drift-sardine-before.png) |
| Pilchard, living | ![Living](design-log/drift-living/drift-living-sardine.png) |
| Great barracuda, before | ![Before](design-log/drift-living/drift-barracuda-before.png) |
| Great barracuda, living | ![Living](design-log/drift-living/drift-living-barracuda.png) |
| Schooling bannerfish, before | ![Before](design-log/drift-living/drift-bannerfish-before.png) |
| Schooling bannerfish, living | ![Living](design-log/drift-living/drift-living-bannerfish.png) |
| Yellowfin tuna, before | ![Before](design-log/drift-living/drift-tuna-before.png) |
| Yellowfin tuna, living | ![Living](design-log/drift-living/drift-living-tuna.png) |
| Reef manta ray at 38 s, before | ![Before](design-log/drift-living/drift-manta-before.png) |
| Reef manta ray at 38 s, living | ![Living](design-log/drift-living/drift-living-manta.png) |
| Green turtle at 390 s, before | ![Before](design-log/drift-living/drift-turtle-before.png) |
| Green turtle at 390 s, living | ![Living](design-log/drift-living/drift-living-turtle.png) |
| Sea nettles at 215 s, before | ![Before](design-log/drift-living/drift-215-jellyfish-before.png) |
| Sea nettles at 215 s, living | ![Living](design-log/drift-living/drift-living-215-jellyfish.png) |

The six fish close-ups are one fish of each kind alone on a slow straight path, side on, at the saver times 510, 30, 150, 270, 330 and 450 seconds for the kinds in the order above: the page's `KINDS[k].schools` was replaced by one school of one fish for the picture, and nothing else. The first pass is not kept as a picture; the video the operator saw holds it.

Measured on Mesa llvmpipe (2026-12-21):
- Strength 0 against the page before this change, 960 x 540: Drift at 38, 215, 290 and 390 seconds, and Silk, Aurora and Starfield at 38 seconds, equal in every pixel.
- Strength 1 against strength 0, 960 x 540: 7.57, 3.44, 4.27 and 5.77 percent of the pixels differ by more than 2 steps at 38, 215, 290 and 390 seconds, by a mean of 32.7, 28.8, 34.3 and 40.4 steps in the worst channel.
- Cost of a frame at 1920 x 1080, living against approved: 651 ms against 521 ms at 38 s, 413 against 381 at 215 s, 360 against 358 at 390 s.
- Geometry, points and triangles of the full mesh and of the reduced one in `engine/living_mesh.c`: amberjack and pilchard 1,487 and 2,648, reduced 97 and 116; trevally and barracuda 1,625 and 2,868, reduced 105 and 122; bannerfish 1,832 and 3,264, reduced 102 and 118; yellowfin 1,817 and 3,060, reduced 169 and 154; manta 4,267 and 7,968, reduced 164 and 216; turtle 3,700 and 6,640, reduced 188 and 216; sea nettle 5,682 and 8,832, reduced 404 and 400.
- The page has 24 program names, as before, and its script passes `node --check`.
- Not measured: any browser, any graphics card, the HLSL, the CPU painter. Not changed: the water, the shafts, the specks, the paths, the minute's company, the approved frames, `engine/fish_mesh.c` (rebuilt by `node tools/fish_mesh.mjs`, byte for byte the same).

Assets: Drift uses no picture and no texture file. Its one asset is geometry, `engine/living_mesh.c` with `engine/living_mesh.h`, made by `node tools/living_mesh.mjs`, which runs the page's own builders and writes each kind's full mesh and a reduced one for the CPU painter with the face across each edge. Made again it gives the same bytes. It compiles with `cc -std=c11 -Wall -Wextra -fsyntax-only -Iengine engine/living_mesh.c`. No painter reads it yet: `D01 T03 §26` and `§27` do.

## 2026-12-21: Living star clouds for Starfield (`D01 T03 §33`)

Operator words (2026-12-20): "You should pay special attention to drift (every fish, movement, and realism), Starfield (realistic clouds that don't look like cotton), and Aurora (the mountains are pixelated and look unrealistic). But all of this on top of your own enhancements, fixes, and improvements." He was shown the clouds below beside the approved ones as a before and after video on 2026-12-21, with two things said plainly: a cloud that passes very near still looks smooth, and the clouds cost about three times the approved ones in software and were not timed on a graphics card. He chose "Bring it in".

Added to `design/screensavers.html` behind the strength `starLive`, under the approved program names `cloudnoise`, `clouds`, `cloudmix` and `star`. What he asked for: each cloud is gas and dust around the star that lights it, a glowing cloud red with a paler heart and a bright edge on its dust, a scattering cloud blue, both with strands at four sizes, an edge torn into strands and dark lanes, in place of soft dark lumps with a flat rose puff. On top of it: the star that lights each cloud and three young stars beside it are drawn inside the gas; the sky is darker, with a band of far stars and a rift of dust; far stars dim and redden behind a cloud; and every lookup is as coarse as the step that reads it, so the clouds hold still as the camera moves. `design/SPEC.md` "The living star clouds" is the contract, with every number.

**Drawn by browsers since 2026-12-24:** Firefox on Mesa llvmpipe draws the reference frames, and every number below stands beside the browser's in "The living star clouds' reference frames" further down.

These pictures are mockups to build towards and to compare with, not reference frames, and where §36 says the near clouds are short of what is wanted the mockup is a starting point, not the target. The page's own script was run with a recording WebGL 2 context and its calls replayed on Mesa llvmpipe (OpenGL 4.5 core, `#version 300 es`); it was not opened in a browser, and §33 writes the reference frames from Chromium.

| State at 960 x 540 | Picture |
| --- | --- |
| 3 s, approved | ![Approved](design-log/starfield-living/starfield-3-before.png) |
| 3 s, living | ![Living](design-log/starfield-living/starfield-living-3.png) |
| 38 s, approved | ![Approved](design-log/starfield-living/starfield-38-before.png) |
| 38 s, living | ![Living](design-log/starfield-living/starfield-living-38.png) |
| 140 s, approved | ![Approved](design-log/starfield-living/starfield-140-before.png) |
| 140 s, living | ![Living](design-log/starfield-living/starfield-living-140.png) |
| 688 s, approved | ![Approved](design-log/starfield-living/starfield-688-before.png) |
| 688 s, living | ![Living](design-log/starfield-living/starfield-living-688.png) |
| 3300 s, approved | ![Approved](design-log/starfield-living/starfield-3300-before.png) |
| 3300 s, living, the fullest of 60 | ![Living](design-log/starfield-living/starfield-living-3300.png) |

| Close-up, 960 x 540 cut from 1920 x 1080 | Picture |
| --- | --- |
| Approved clouds at 140 s | ![Before](design-log/starfield-living/starfield-140-cloud-before.png) |
| Approved clouds at 260 s | ![Before](design-log/starfield-living/starfield-260-cloud-before.png) |
| A scattering cloud at 140 s | ![Living](design-log/starfield-living/starfield-living-140-blue-cloud.png) |
| A glowing cloud at 3 s | ![Living](design-log/starfield-living/starfield-living-3-glowing-cloud.png) |
| The heart of a glowing cloud at 3299 s | ![Living](design-log/starfield-living/starfield-living-3299-heart.png) |
| A near cloud at 688 s, smooth (§36) | ![Living](design-log/starfield-living/starfield-living-688-near-cloud.png) |

The close-ups are cut from whole frames at 1920 x 1080 with nothing changed: the boxes start at (0, 200) and (0, 540) for the approved clouds and at (800, 20), (960, 540), (960, 60) and (0, 540) for the living ones, each 960 x 540.

Measured on Mesa llvmpipe. With `starLive` 0 the page draws the approved Starfield with no pixel different at 1920 x 1080 at 3, 38, 140 and 260 seconds, and Silk, Aurora and Drift at 38 seconds are unchanged too. At strength 1, at 960 x 540, the share of pixels more than 2 steps from the approved frame is 99.3, 98.9 and 98.1 percent at 3, 38 and 140 seconds, because the sky itself is darker, and the mean difference 13.9, 12.3 and 12.8 steps. Open sky, the share of the cloud layer with more than 0.90 of the light behind it coming through, over 60 frames a minute apart at 480 x 270: never under 0.68, at 3300 seconds, and 0.86 on average. A frame at 1920 x 1080 took 716, 761 and 673 ms at 3, 38 and 140 seconds against 240, 267 and 269 ms approved. The cloud layer's second difference over three frames 1/60 second apart was 0.8, 0.8 and 1.0 of a step on average at 3, 688 and 3300 seconds, and 3.3, 3.0 and 4.3 at the 99th percentile. The page has 24 program names as before and its script passes `node --check`.

What was tried and dropped on the way, so that it is not tried again: clouds along the whole wall of the passage (the sky closed and it was "too much and overwhelming" again); a bank shaped by its ellipsoid alone (round balls, cotton again; the edge is now torn by the strands and the warp is larger); lookups at mip level 0 with a jittered start (grain that boils in motion); the cloud layer at the frame's full size (four times the cost for the same picture, since nothing in the gas is finer than the step); a heart lit without the `lit / (1 + 3.6 lit)` curve (a white blot); stars inside the clouds narrower than a layer pixel (square at 960 x 540).

Assets: the living Starfield uses no picture and no texture file. Its one new asset is the noise volume, which the page draws on the graphics card at start; `tools/nebula_volume.py` bakes the same 128 x 128 x 128 RGBA8 volume without one (`python3 tools/nebula_volume.py FILE` writes its 8,388,608 bytes and prints their SHA-256, which the tool checks against the one it records). Its volume was compared with the page's own, read back layer by layer from the replayed page: no value is more than one step away and 0.001 percent differ at all. The table the CPU painter reads is not made: its size and layout belong to the fixed-point sampler of §34, as `engine/cloud_volume.h` belongs to the approved one, and §34 names it and derives it from this tool.

## 2026-12-21: Living rain for Glyphfall (`D01 T03 §37`)

**Drawn by browsers since 2026-12-24:** the reference frames and each number beside the browser's are in "The living rain's reference frames" further down.

Operator words (2026-12-20): "You should pay special attention to drift (every fish, movement, and realism), Starfield (realistic clouds that don't look like cotton), and Aurora (the mountains are pixelated and look unrealistic). But all of this on top of your own enhancements, fixes, and improvements." He named nothing wrong with Glyphfall, which he had approved, so everything here is the planner's own. He was shown it beside the approved rain as a before and after video on 2026-12-21, with the notes that the change is small in a wide view and clearer up close, that it was not seen in a browser or on a graphics card, and that one planned part of the showers (two columns sharing a run of signs, §10) is not in it. He answered "Bring it in".

Added to `design/screensavers.html` behind the strength `glyphLive`, under the approved program name `rain`. A head no longer switches on as one white sign: it is struck, tries three signs as it lands, glows white and cools over the next cells. A sign that changes in a tail flares. A gap in a tail cools away where it used to switch off. The tail keeps the person's colour and deepens over its last two fifths, and leaves a faint afterimage. There is a third, farther sheet of rain, and the two sheets behind drift slowly sideways behind the front one. Each front column throws a faint shaft of light on the air beside it. The dark takes the chosen colour. And the rain comes in showers: each run takes its strength, from 0.6 to 1.2 of the approved one, from a slow field at the place and the second it begins. The cell, the 64 signs, the colour, the place and the timing of every head and `finish` are the approved ones. `design/SPEC.md` "The living rain" is the contract, with every constant.

These pictures are mockups to build towards and to compare with, not reference frames. The page's own script was run with a recording WebGL 2 context and its calls replayed on Mesa llvmpipe (OpenGL 4.5 core, `#version 300 es`); it was not opened in a browser, and §37 writes the reference frames there. That replay has no canvas text, so the sign atlas was not drawn by the page: level 0 of `engine/signs.h`, which `tools/make_signs.py` once read back from the page, was given to the replayed page in its place. With it the approved rain replayed at 3, 38 and 140 seconds has no pixel more than 8 steps from `design/frames/glyphfall-3.png`, `-38.png` and `-140.png`, and 1.1 to 1.2 percent of the pixels more than 2 steps.

| State at 960 x 540 | Picture |
| --- | --- |
| 3 s, approved | ![Approved](../design/frames/glyphfall-3.png) |
| 3 s, living | ![Living](design-log/glyphfall-living/glyphfall-living-3.png) |
| 38 s, approved | ![Approved](../design/frames/glyphfall-38.png) |
| 38 s, living | ![Living](design-log/glyphfall-living/glyphfall-living-38.png) |
| 140 s, approved | ![Approved](../design/frames/glyphfall-140.png) |
| 140 s, living | ![Living](design-log/glyphfall-living/glyphfall-living-140.png) |
| 38 s in `#3DDC84`, approved | ![Approved](../design/frames/glyphfall-38-green.png) |
| 38 s in `#3DDC84`, living | ![Living](design-log/glyphfall-living/glyphfall-living-38-green.png) |
| 430 s, living, a thin shower | ![Living](design-log/glyphfall-living/glyphfall-living-430-thin.png) |
| 507 s, living, a heavy shower | ![Living](design-log/glyphfall-living/glyphfall-living-507-heavy.png) |

| Close-up, 960 x 720 cut from 1920 x 1080 at (480, 180), 38 s | Picture |
| --- | --- |
| Approved | ![Approved](design-log/glyphfall-living/glyphfall-38-close-before.png) |
| Living | ![Living](design-log/glyphfall-living/glyphfall-living-38-close.png) |

Measured on Mesa llvmpipe. With `glyphLive` 0 the page draws the approved rain with no pixel different at 1920 x 1080 at 3, 38 and 140 seconds and at 38 seconds in `#3DDC84`, and Silk, Aurora, Drift and Starfield at 38 seconds are unchanged too. At strength 1, at 960 x 540, the share of pixels more than 2 steps from the approved frame is 70.1, 78.8 and 67.7 percent at 3, 38 and 140 seconds (88.2 in green), the share more than 8 steps 41.8, 48.4 and 36.7 percent (45.4 in green), and the mean light 18.6, 23.5 and 20.1 of 255 against 17.6, 19.1 and 18.5. Showers: over 100 moments 7 seconds apart (3 to 696 seconds, 960 x 540), the share of pixels brighter than 70 of 255 is between 0.82 and 1.18 of the same page with `shower` returning 1, at the same moments, and 1.02 on average; against that page's average it is between 0.80 and 1.26, thinnest at 430 seconds and heaviest at 178 and 507. In the two shower mockups that share is 0.043 and 0.067. Movement at 1920 x 1080 at 38 seconds, between frames 1/60 second apart: the mean step of a pixel is 2.3 of 255 against the approved 1.4, and 0.77 percent of the pixels step by more than 40 against 0.66. Signs that switch off: over 120 frames 1/30 second apart from 124 seconds at 1920 x 1080, 1 cell of the front grid whose mean was over 25 of 255 lost more than three quarters of it in one step (0.79), where the approved rain has 23 (0.84 at most, since the glow of its neighbours stays). A frame at 1920 x 1080 takes 0.15 to 0.16 seconds against 0.07 to 0.08 for the approved rain, about twice. Also drawn and looked at: 3840 x 2160, 1080 x 1920, 2560 x 1080 and 480 x 270, and the colours `#3DDC84`, `#FFB000`, `#FFFFFF` and `#FF2A2A`. The page has 24 program names as before, and its script passes `node --check`.

What was tried and dropped on the way, so that it is not tried again: a large sheet of rain in front, out of focus (it read as smudges with square edges, because a blurred sign is cut by its cell); a far sheet at 0.34 of the size (specks); an afterimage at 0.045 (the dark lanes filled up and the rain lost its contrast; it is 0.027); a halo of 0.7 and then 0.35 on the heads (the head became a white blob; it is 0.12); white heads on the sheets behind (they read as grey dust; they are tinted by `white` 0.35 and 0.5); a flare of full strength on a cell that changes nine times a second (it stayed white; the flare is divided by `1 + 0.6 turns`); a tail that deepens from its start (the rain was no longer the person's colour; it deepens over its last two fifths); a tail that fades as a power of 1.6 (the picture thinned); a shaft that started at full strength under the head (a hard line; it rises over a cell and a half).

After the video one bound was tightened, from 0.55 to 0.54 of a step, so that a head tries exactly three signs and not a fourth for a sliver of time; the mockups and the comparison with the approved frames are of the page as imported, the shower, movement, switch-off and cost numbers were taken just before that change, and nothing else differs from what he saw.

Not done: the shared run of signs of §10 is not designed in the page. Nothing was drawn in a browser, on a graphics card, by the CPU painter or in HLSL.

Assets: the living rain uses no picture and no file that is not already here. Its signs are the approved atlas, which the page draws at start and the painters read from `engine/signs.h` (`python3 tools/make_signs.py` regenerates it and checks it against the page; it needs fontTools and a Chromium from Playwright). The halo reads that atlas at mip level 3.7, which is 0.3 of level 3 and 0.7 of level 4; `engine/signs.h` holds levels 0 to 5, so nothing is added to it. The CPU painter will need fixed-point tables for `exp`, `smoothstep` and the shower's noise. They are not made here, on purpose: their format, range and rounding belong to the painter's own arithmetic in `engine/glyphfall.c`, so §38 has `tools/rain_tables.py` bake them into `engine/rain_tables.h` and says how each is checked.

## 2026-12-21: Living clock (`D01 T03 §40`)

Operator words (2026-12-20): "You should pay special attention to drift (every fish, movement, and realism), Starfield (realistic clouds that don't look like cotton), and Aurora (the mountains are pixelated and look unrealistic). But all of this on top of your own enhancements, fixes, and improvements." He named nothing wrong with Clock, which he had approved, so everything here is the planner's own. He was shown it beside the approved clock as a before and after video on 2026-12-21, with the notes that the change is subtle at normal size, that the new rim is a darker bronze than the bright gold one he approved, that it was drawn by a stand-in for a browser and that the cure for the rough rim is not proved in one, and said "Bring it in".

Added to `design/screensavers.html` behind the strength `clockLive`, in `clockLiveDraw`, which the approved `clock` calls after it has drawn the field and moved to the dial's centre. The dial is a made thing under one light: a copper rim with two chamfers and a groove, a face lit from the light's side with the approved sunrays and two bright fans, a minute track a step lower with a fine ring on its edge, raised hour marks that throw shadows, hands with two lit halves and a ridge whose shadows fall farther the higher the hand, a domed cap with a recess, and a glass that shows a faint crescent. The clock throws a shadow on the wall. The light starts where the approved one is, at the upper left, and goes round once in two hours. At night the whole scene has half its light. A new minute comes up from three quarters to full strength in half a second. AM or PM sits 0.085 radii closer to the figures. No line is drawn thinner than a pixel, and the dial is drawn in place every frame. The light's turn, the glass, the night and the new minute are §11's, built in the engine on 2026-12-20 without a picture: this is their picture, and the made dial is new. `design/SPEC.md` "The living clock" has every number.

These pictures are mockups to build towards and to compare with, not reference frames. Clock is drawn with the page's 2D canvas and its embedded faces, which the Mesa replay used for the other five savers cannot draw. A canvas library for Node could not be installed where this was designed (the install was refused there, and it was not got another way), so the planner wrote a stand-in: the page's own script run in Node with recording 2D contexts, and its calls replayed in Python with numpy and Pillow (paths of lines and arcs, linear, radial and conic gradients, a pattern, the overlay blend, shadows as Gaussian blurs of half the blur radius, text through FreeType with the page's faces converted from WOFF2). Its drawing of the approved clock against the browser's approved frames at 960 x 540 is 2.4, 2.3, 2.4 and 2.3 percent of the pixels over 2 steps, 1.5, 1.4, 1.5 and 1.5 over 8, and 0.5 to 0.7 over 24 at 3, 38 and 140 seconds and in 12 hours: just outside `LIMITS["clock"]` (2.3, 1.1, 0.35), from thin lines, which it draws more smoothly than a browser, and from text, which it does not kern. So it can show the design and cannot prove what a browser draws. §40 writes the reference frames in a browser.

| State at 960 x 540 | Picture |
| --- | --- |
| 3 s, approved | ![Approved](../design/frames/clock-3.png) |
| 3 s, living | ![Living](design-log/clock-living/clock-living-3.png) |
| 38 s, approved | ![Approved](../design/frames/clock-38.png) |
| 38 s, living | ![Living](design-log/clock-living/clock-living-38.png) |
| 140 s, approved | ![Approved](../design/frames/clock-140.png) |
| 140 s, living | ![Living](design-log/clock-living/clock-living-140.png) |
| 38 s in 12 hours, approved | ![Approved](../design/frames/clock-38-12h.png) |
| 38 s in 12 hours, living | ![Living](design-log/clock-living/clock-living-38-12h.png) |
| 3600 s, living, the light half way round | ![Living](design-log/clock-living/clock-living-3600.png) |
| 38 s at 22:30:10, living, at night | ![Living](design-log/clock-living/clock-living-38-night.png) |
| 38 s, living, tall, 540 x 960 | ![Living](design-log/clock-living/clock-living-38-tall.png) |

| Close-up at 38 s (the last two: 239 x 190 at (369, 6) of 960 x 540) | Picture |
| --- | --- |
| Approved by the stand-in, 960 x 720 of 3840 x 2160 | ![Approved](design-log/clock-living/clock-38-close-before.png) |
| Living, the same cut | ![Living](design-log/clock-living/clock-living-38-close.png) |
| The browser's approved frame, 4 times the size | ![Approved](design-log/clock-living/clock-38-edge-browser.png) |
| Living by the stand-in, the same cut and size | ![Living](design-log/clock-living/clock-living-38-edge.png) |

The rough rim. In `design/frames/clock-*.png`, written by a browser, the rim's edges are rough and the fine ring at 0.79 radii breaks into dots; the stand-in's drawing of the same page does not show it. Two measures on 720 rays from the dial's centre at 960 x 540 put numbers on it. The rim edge's step is the mean change, from one ray to the next, of the radius at which the light falls half way from the rim to the wall: 0.14, 0.18 and 0.16 pixels in the browser's approved frames at 3, 38 and 140 seconds, 0.11, 0.14 and 0.12 in the stand-in's approved clock, and 0.11 in its living clock at all three. The fine ring's step over its median is the median change, from one ray to the next, of the ring's brightest point less the face just inside it, over the median of that light: 0.25, 0.26 and 0.26 in the browser's frames, 0.14, 0.19 and 0.15 in the stand-in's approved clock and 0.15, 0.15 and 0.16 in its living clock. The cause in the browser is not established. The approved page strokes lines thinner than a pixel (the ring at 0.79 is 0.35 pixels wide at this size and the ring at 1.006 is 0.85) and keeps the dial in a canvas that it lays down at parts of a pixel. The living clock does neither. Whether that cures it can only be seen in a browser, and §40 starts by finding the cause. (Settled on 2026-12-24: "The living clock's reference frames" below.)

Measured with the stand-in. With `clockLive` 0 the page draws the approved clock with no pixel different at 960 x 540 at 3, 38 and 140 seconds, in 12 hours and at 23:30, at 1920 x 1080 and at 1080 x 1920, and Silk, Aurora, Drift, Starfield and Glyphfall at 38 seconds are unchanged on the Mesa replay. At strength 1, at 960 x 540, the share of pixels more than 2 steps from the browser's approved frame is 13.8, 13.6, 13.4 and 13.7 percent at 3, 38 and 140 seconds and in 12 hours, the share more than 8 steps 8.0, 7.9, 8.1 and 8.0 percent, the share more than 24 steps 3.4, 3.3, 3.3 and 3.4 percent, and the mean light 22.2, 22.1, 20.7 and 22.1 against 21.9, 21.7, 20.3 and 21.8. The light: at 0, 1800, 3600 and 5400 seconds the rim's brightest sector of 72 is at the light's direction, the wall's darkest sector against strength 0 is within 5 degrees of the opposite direction, and the centre of the face's brightest twentieth is within 23 degrees of the light. The glass: over 12 places of the minute hand at each of four places of the light the hands' contrast against the face beside them falls by 6.8 percent at worst, and the glass changes about 20,500 of the 56,750 pixels under it by 2 steps or more. The night: a block of the field has 0.515 of its 12:30 light at 22:30 and at 03:00, 0.737 at 21:55, 0.770 at 06:05, 1.006 at 21:49 and 0.988 at 06:11. The page's script passes `node --check` and still has 24 program names. No time was taken: the stand-in's speed says nothing about a browser's, and the dial is no longer cached, so §40 times it.

What was tried and dropped on the way, so that it is not tried again: the sunrays as one conic gradient of 490 stops (it drew a moiré flower at the centre; the rays are the approved lines in a canvas of their own); a glass of alpha 0x38 at its brightest (the minute hand lost 9.0 percent of its contrast when it pointed at the light and the face looked milky; it is 0x2c); a highlight dot in the cap's dark centre (it read as an eye; the centre is a recess, darker under its wall on the light's side); the rim's shade drawn over the marks (the minute marks near the light faded; the shade goes under them and the minute marks are 0.0075 wide in a paler `#d6b995`).

Not done: nothing was drawn in a browser, by the CPU painter or on a graphics card. The cause of the rough rim is not found. The cost is not timed. The date is English only in the page, and §11's work on the system's language is parked on the SDK.

Assets: the living clock uses no picture and no file that is not already here. Everything is drawn: the page draws with its two embedded faces of Selenium, which are in the page, and the CPU painter with `engine/clock_type.h` (regenerated as the first lines of `tools/make_clock_type.py` say, from a host build) and `engine/clock_tables.h` (made by `tools/clock_tables.py`). No new letter is used, so `engine/clock_type.h` is unchanged. If the CPU painter wants tables for the conic gradients, the blurs or the rays, they are better made by the tool that implements §41, in `tools/clock_tables.py`, because their steps and lengths depend on how it computes angles and blurs in fixed point, which is its choice; §41 holds each part to a double-precision copy of the page instead. The stand-in that drew these mockups is not in the repo: it is the planner's scratch, it is not a browser, and §40 replaces it with one.

## 2026-12-22: The second look (`D01 T03 §42`)

Operator words (2026-12-22): "Take each screensaver 1 by 1 and then show me how you would imporve it over the current plan." The operator was shown all six beside the living savers, live in one page, and accepted Silk, Aurora, Drift, Starfield and Clock. Glyphfall was refused ("do not add the shapes") and stays as it was. Drift was corrected twice before it was accepted: "I do not like the corel reef and the turtle has strange glowing flippers", then "It looks like there is gloing lights at the bottom flippers of the turtle and the reef looks bad. The movement of the fish in drift are not realistic and the turtle's flippers seems detached and moving throug hthe turtle", and "the glowing tips of the back flippers". Of Clock: "what does the moon show and why does it never change", and then to keep the moon.

Added to `design/screensavers.html` behind the strength `secondLook` (0 in the page, 1 with `#second` or the S key), on top of the living strengths. `design/SPEC.md` "The second look" is the contract. No stamped section is reopened. §42 proves it and §43 to §51 of `todo/01-savers/TODO-03-living-scenes.md` build it. Drift's part of it is gone from the page since 2026-12-23: the dive of the next entry, approved after it, took its place, and §47 and §48 are withdrawn. Its pictures below stay as the record.

| State at 960 x 540 | Picture |
| --- | --- |
| Silk, 38 s, living | ![Before](design-log/second-look/silk-38-before.png) |
| Silk, 38 s, second look | ![Second look](design-log/second-look/silk-38-second.png) |
| Aurora, 38 s, living | ![Before](design-log/second-look/aurora-38-before.png) |
| Aurora, 38 s, second look | ![Second look](design-log/second-look/aurora-38-second.png) |
| Drift, 38 s, living | ![Before](design-log/second-look/drift-38-before.png) |
| Drift, 38 s, second look | ![Second look](design-log/second-look/drift-38-second.png) |
| Drift, 330 s, living | ![Before](design-log/second-look/drift-330-before.png) |
| Drift, 330 s, second look | ![Second look](design-log/second-look/drift-330-second.png) |
| Drift, 385 s, living | ![Before](design-log/second-look/drift-385-before.png) |
| Drift, 385 s, second look | ![Second look](design-log/second-look/drift-385-second.png) |
| Starfield, 38 s, living | ![Before](design-log/second-look/starfield-38-before.png) |
| Starfield, 38 s, second look | ![Second look](design-log/second-look/starfield-38-second.png) |
| Clock, 38 s at 10:08, living | ![Before](design-log/second-look/clock-38-before.png) |
| Clock, 38 s at 10:08, second look | ![Second look](design-log/second-look/clock-38-second.png) |
| Clock at 22:30 on 24 December | ![Second look](design-log/second-look/clock-night-second.png) |
| The turtle's stroke, side and back | ![Stroke](design-log/second-look/drift-turtle-stroke-second.png) |

These pictures are mockups drawn in headless Chromium over Mesa's Vulkan software renderer, not reference frames: §42 writes those.

What was wrong in Drift, and its cause. The flippers were flat paddles hung under the shell, turned as one piece about a point outside the body, so they stood off it and cut into it on the upstroke. The hind tips glowed because the skin's direction was read at the tip, where the two skins meet and there is none, and such a point caught the sun: the brightest pixel of a hind flipper's outer third was 160 of 255 and is 104. The fish were placed in a frame that turned with their course, so 2 to 4 percent of the time a fish inside a turn moved backwards (now 0), up to 15 percent of the time one was carried up or down more steeply than its body pointed (now at most 0.2 percent, while it comes or goes), and the tail beat by the clock: hunters swam 0.43 to 0.54 of a length a beat and schools 0.94 to 1.07, where all now swim 0.64 to 0.69. Measured on 60 fish of each kind at most: the living fish over 60 seconds, the new ones over a whole visit of 180. The eye was followed for 24 hours at a tenth of a second: at most 3.93 degrees and 0.63 of a unit a second.

The pinned reviewer read the page's code (`docs/reviews/second-look-2026-12-22.md`) and found faults that the pictures had not shown, all mended before this entry closed: a school appeared and vanished in view at the start and end of its visit, tails beat backwards while it left, the eye did not follow the jellyfish's own movement, the clock's glow jumped at 19:00, the second hand's glow lay off its dot, the moon stood the wrong way up in some southern time zones, and two shaders used arithmetic that GLSL leaves undefined.

What was tried and dropped, so that it is not tried again: a coral reef under Drift, and pictures or shapes in Glyphfall's rain. The operator refused both.

Not done: no graphics card has timed it. Some fish still touch in passing in the page (over a visit, looked at every two seconds, 59 to 271 touching pairs in each of the three schooling kinds, four among jacks, one among barracuda, none among tuna), which §2's simulation ends in the painters. The moon is right to about half a day.

## 2026-12-22: The dive for Drift (`D01 T05 §1`)

Operator words (2026-12-22): "Add a few more fish types/species, som sharks, and a few surprises. Also, for the new and old species and fish, study current images and get it as close to the original as possible, including textures, proportions, etc. Study/research the movement and the environment and study movies etc." Then: "Not all species should be shown at once. This is a Screensaver, so there should always be something new when you look at the screen", "Also study/research the environment and improve that", "The turtle I think needs the most work", "Try and make the reef as realistic as possible", "And sea plants and life on the reef. Coral and sea anneonomies, clown fish, and fish in-between the rocks. But make it high quality and as realistic as possible." He was shown two before and after videos with the faults named (a night glow too faint, rock smeared up close, four animals drawn without photographs, never timed on a graphics card) and said: "I approve. So fix the glow and the rock first." He then asked that the plan be good enough for Sonnet 5.6 to build from, and set the last rule: "is it possible for the Screensaver not to have "transitions" between scenes. But to have the camera move into a scene. Also, scenes should never be the same". What follows this rule was made after his approval and is shown to him with this entry.

In `design/screensavers.html` behind `driftLive`, in place of the living sea life of 2026-12-21, whose fish, turtle and sources are gone from the page. `design/SPEC.md` "The dive" is the contract, `todo/01-savers/TODO-05-drift-dive.md` the work.

Its sixteen pictures, eight large ones and the strip of the swim were drawn at the pace of that day and are in commit `9815a77`. Those of the slower swim, in the next entry, took their place.

The sixteen 960 x 540 pictures `drift-dive-<seconds>.png` were drawn by `draw` of `design/check_preview.py` in Chromium with its software renderer, so §1 can take them for reference frames. `animals/` holds each of the 22 animals alone and eight strips of one stroke, from `python3 tools/dive_closeup.py`.

- The rock, fixed: its relief and its marks were laid along the sheet, so they were drawn out wherever the rock is steep. They are now read from three axes and melted by the slope.
- The glow, fixed: 26 sets of specks for 24, larger and seen farther, blue and not white, a film of light on the animals' own skins, and the nearest twelve reaches lit in place of the first twelve.
- No transitions: the viewer stood still while animals came by and the reef slid past at 0.115 m/s. It now swims 75 m from place to place in 62 seconds and moves slowly while it stays. Every animal belongs to a place in the water and is met there.
- Never the same: seven kinds of place, dealt with their rock, colonies, animals, light and way in from the seed and the place's number. 2,000 places in a row are all different for four seeds.
- Added on the way, not asked for: canyons, pinnacles and seagrass meadows; kinds of place that hold the animals that live there; a day that goes evening, night, dawn; a school that keeps the viewer company between two places; clouds overhead.

Measured 2026-12-22 in Chromium's software renderer:

- Strength 0 against the page before, 640 x 360: Drift at 3, 38, 140, 345 and 490 seconds and Silk, Aurora, Starfield and Glyphfall at 38 seconds equal in every pixel.
- The way over 90 minutes for seeds 12345, 7, 99 and 2026: at most 2.11 m/s, 0.52 m/s², 9.21 degrees a second; at least 1.24 m from an outcrop and 2.38 m from the bare wall.
- A film of 92 to 117 seconds at 30 frames a second, read at 320 x 180: two frames that follow one another differ by a mean of 1.96 steps and 3.55 at most, so there is no cut; no quarter of the screen changes its mean by over 1.25 of a step; nothing flashes.
- Cost of a frame on two processor cores, no graphics card: 2.4 to 2.8 s at 160 x 90, 5 to 8 s at 960 x 540. Working out each colony's place once a frame took a third off it. On a graphics card it was not timed (§23).

What was tried and dropped on the way, so that it is not tried again: a camera that turns to the next place as it leaves (it turned 14 degrees a second on arrival; the target now starts 13 seconds before the viewer); places held by a frame of their own with a fade between them (that is a transition); garden outcrops as free pillars (from the side they looked like cake stands; they are spurs of the reef now); a meadow as a flat-topped outcrop (a planter; it is now wide and runs into sand); glitter on the animals at night from fine noise (it read as white dust; it is now broad and slow); relief laid by one unrolled map over an outcrop (fur on its sides).

Assets: the dive uses no picture and no texture file. Its geometry is `engine/dive_mesh.c`, made by `node tools/dive_mesh.mjs` from the page's own builders: 39 models, each whole and reduced with neighbours, 4.5 MB in the program. Made again it gives the same bytes, it compiles with `clang -std=c11 -Wall -Wextra`, and no index or neighbour is out of range. No painter reads it yet. It takes the place of `engine/living_mesh.c`, which no painter read either. The ground tile is drawn by the page at start; §3 bakes a small one for the CPU painter.

Sources studied, for movement: green turtle strokes (PMC9622894), whale shark swimming (doi 10.3389/fmars.2015.00064), ocean sunfish (PMC2562982), sailfish hunting (PMC4043100, PMC5124094), humpback swimming (NSF PAR 10163006), dolphin flukes (Fish 1993; Rohr and Fish 2004), hammerheads on their side (doi 10.1038/ncomms12289); for light and water: Snell's window and the flicker of sunlight with depth; for shape and colour: field photographs of most species on iNaturalist, looked at and never copied. Of adult mahi-mahi, sailfish, dolphins and humpbacks under water no photograph was to hand.

## 2026-12-22: Drift's dive, slower and without seams (`D01 T05 §2`, `§4`)

Operator words, on the first film of the swim (2026-12-22): "Looks good, but do you think maybe the camera should be slower. And then the reef parts seem to have a slight blac kseem where it meets". Then: "The runner itself should also be able to make small improvements. Will the screensaver be higher quality than the video?" The first two are changed in the page here, the third is a rule in `design/SPEC.md` "Small improvements by the runner", and the last was answered: yes, the film was 960 x 540 at 30 frames a second and compressed, the saver draws at the screen's own size.

Approved by the operator on 2026-12-23, after the film of the slower swim and the live preview: "Almost perfect. But I think the runner can handle the rest." The page as it is in commit `cd80c0b` is the approved look of the dive.

One swim, 186 to 346 seconds in ten steps, from a garden to a pinnacle:

![The swim](design-log/drift-dive/swim-186-346.jpg)

| Place | Picture |
| --- | --- |
| Garden with anemones and clownfish, 168 s | ![Garden](design-log/drift-dive/drift-dive-168-large.jpg) |
| Pinnacle with manta rays and reef sharks, 346 s | ![Pinnacle](design-log/drift-dive/drift-dive-346-large.jpg) |
| Canyon, 986 s | ![Canyon](design-log/drift-dive/drift-dive-986-large.jpg) |
| Meadow with a turtle and sardines, 1146 s | ![Meadow](design-log/drift-dive/drift-dive-1146-large.jpg) |
| Blue water, a humpback and her calf, 1306 s | ![Blue](design-log/drift-dive/drift-dive-1306-large.jpg) |
| Slope at evening, 2586 s | ![Evening](design-log/drift-dive/drift-dive-2586-large.jpg) |
| Slope at night, a whale shark, 2906 s | ![Night](design-log/drift-dive/drift-dive-2906-large.jpg) |
| Sailfish at a ball of sardines, 3546 s | ![Ball](design-log/drift-dive/drift-dive-3546-large.jpg) |

The seams, the same two places from the same camera, before on the left:

![Canyon, 986 s](design-log/drift-dive/rock/seam-986-before-after.jpg)

![Wall, 1786 s](design-log/drift-dive/rock/seam-1786-before-after.jpg)

- **Slower.** A place every 160 seconds in place of 108, and the 75 m between two of them swum in 112 seconds in place of 62. The slow moves in a place settle, so they do not add up. Over 150 minutes of four seeds: at most 1.14 m/s (was 2.11), 0.20 m/s² (was 0.52) and 4.86 degrees a second (was 9.21).
- **Animals, because of it.** At the slower pace an animal that swam the viewer's way was carried into the next place, so what passes through now swims against it. Two places running had shared a kind in 23 of 100 cases; now none do, the seam between two chapters included.
- **The seams** had three causes. The dotted black lines: a card works out how small a copy of a tile to read from how fast the place in it changes, and that jumps where the painting takes another axis; the slopes are now given (`textureGrad`). The hard patches: one axis took over from another at once; the shares now melt. The dark step behind the seagrass: the reef stood up straight out of the sand; it is a slope there now. Two heads of coral that meet have a soft groove between them. Of any that are left he said: "You are going to go crazy attempting to fix all the seams. Let the runner do it while building." That is `D01 T05 §4`.
- **Not changed:** strength 0 equals the page before the dive in every pixel at 3, 38, 140, 345 and 490 seconds, and Silk, Aurora, Starfield and Glyphfall at 38 seconds too. `engine/dive_mesh.c` made again gives the same bytes.
- **As close as possible.** "Also, about the 1:1 pixel perfect; I meant as closely as possible." `design/SPEC.md` "Pixel acceptance" now says when the dive is close enough, and the plan follows it.
- **Film** of 148 to 158 seconds at 30 frames a second, read at 320 x 180: two frames that follow one another differ by a mean of 1.85 steps and 2.86 at most, no quarter of the screen changes its mean by over 1.18 of a step, and nothing flashes. Drawn by the software renderer; the dive was still never timed on a graphics card.

What was tried and does not work as a measure, so that it is not tried again: counting thin dark pixels over the whole picture. Branches of coral outnumber the seams, and the count hardly moves (4.03 to 4.00 percent at 986 seconds) though the seams are gone. Comparing the old and the new painter from the same camera, and looking where they differ most, shows them at once.

## 2026-12-23: The dive's reference frames (`D01 T05 §1`)

The sixteen states of the dive are reference frames now, in `design/frames/living/`. Fifteen are inside `LIMITS["drift"]` of the approved pictures of 2026-12-22, and the one at 3706 seconds is equal to its picture. The one at 3546 seconds is close enough by the operator's rule in `design/SPEC.md` "Pixel acceptance", as told below.

They are drawn in Firefox. The same page gave other pictures in Chromium: 12 percent of the garden's pixels were over 2 steps off. The causes, in the order they were found:

- **The renderer's own sine.** Chromium's software renderer is wrong by up to 0.00019 in a sine, and Mesa by 0.00039 in an arcsine. A ball of sardines that has circled for an hour stood elsewhere, and a coral took its tilt from a small difference of large sines. The page has its own sine now, right to 0.000001, for every place in the dive.
- **Half floats.** The places of the corals are kept in steps of 1.5 cm. Chromium's renderer rounds to the nearest step and Mesa cuts the rest off, so corals stood a pixel or two apart and one took another colour. The page cuts the rest off itself now.
- **Coarser edges, which stay.** Chromium's renderer places the corner of a triangle to a 16th of a pixel and Mesa to a 256th. Branches of coral are thinner than a pixel, so 9.2 percent of the garden still differs by over 2 steps. Nothing stands elsewhere. Smoothing from the centroid made it worse, no alpha to coverage helped by under 1 percent, and corners put on Chromium's grid only made both coarse.

Codex saw 13 of Chromium's pictures beside the approved ones, in a random order and without labels. It found nothing missing or misplaced, and called two of Chromium's slightly worse for their edges: the sunfish's fin at 660 seconds and the sea fan at 986. So Firefox draws the frames. Those two states are not held in Chromium at all, and these four, which were called no worse, are held to one and a half times what is measured here:

| Chromium against the frames | Over 2, % | Over 8, % | Over 24, % | Mean, steps |
| --- | --- | --- | --- | --- |
| 168 s | 9.200 | 4.815 | 1.184 | 1.467 |
| 1306 s | 0.232 | 0.058 | 0.014 | 0.179 |
| 1786 s | 4.601 | 2.273 | 0.335 | 0.740 |
| 2906 s | 4.163 | 1.214 | 0.139 | 0.489 |

Both pictures of each, at full size:

- 168 s: the frame [in Firefox](../design/frames/living/drift-dive-168.png) and [in Chromium](design-log/drift-dive/chromium/drift-dive-168.png).
- 1306 s: the frame [in Firefox](../design/frames/living/drift-dive-1306.png) and [in Chromium](design-log/drift-dive/chromium/drift-dive-1306.png).
- 1786 s: the frame [in Firefox](../design/frames/living/drift-dive-1786.png) and [in Chromium](design-log/drift-dive/chromium/drift-dive-1786.png).
- 2906 s: the frame [in Firefox](../design/frames/living/drift-dive-2906.png) and [in Chromium](design-log/drift-dive/chromium/drift-dive-2906.png).

**The state at 3546 seconds** is 2.160, 1.655, 0.788 and 0.531 off its approved picture. The ball of sardines is in its place, with the same size, density and colour, and single sardines in it stand elsewhere. The approved picture was drawn with the renderer's inexact sine, and after an hour of circling its error shows. Codex, shown both without labels: "Neither picture looks worse." `HELD` in `design/check_preview.py` holds it to one and a half times these numbers.

| 3546 s | Picture |
| --- | --- |
| Approved | ![Approved](design-log/drift-dive/drift-dive-3546.png) |
| Frame | ![Frame](../design/frames/living/drift-dive-3546.png) |

## 2026-12-24: The living clock's reference frames (`D01 T03 §40`)

The six states of the living clock are reference frames now, in `design/frames/living/`. They are drawn by Playwright's headless Chromium with its canvas on the CPU (`--disable-accelerated-2d-canvas`), which has the smallest worst mean of the three renderers that were measured: 1.225 steps, against 1.306 with the canvas on the software graphics card (SwiftShader) and 1.440 in Firefox.

**Why the approved dial is rough.** The approved page was drawn four ways in each renderer, at 960 x 540 and at 3, 38 and 140 seconds. The two measures are the rim edge's step in pixels and the fine ring's step over its median, those of "Living clock" above. The stand-in's living clock has 0.106 to 0.116 and 0.155 to 0.166 by the same script.

| The approved dial | Drawn on | Rim's step, pixels | Ring's step |
| --- | --- | --- | --- |
| As it is | software graphics card | 0.151, 0.212, 0.169 | 0.241, 0.313, 0.290 |
| As it is | CPU | 0.106, 0.177, 0.136 | 0.107, 0.182, 0.136 |
| As it is | Firefox | 0.139, 0.276, 0.192 | 0.106, 0.178, 0.146 |
| At whole pixels | software graphics card | 0.293, 0.312, 0.296 | 0.336, 0.356, 0.346 |
| At whole pixels | CPU | 0.211, 0.201, 0.207 | 0.210, 0.208, 0.204 |
| At whole pixels | Firefox | 0.354, 0.361, 0.361 | 0.216, 0.209, 0.211 |
| No line under a pixel | software graphics card | 0.123, 0.159, 0.137 | 0.118, 0.171, 0.139 |
| No line under a pixel | CPU | 0.080, 0.113, 0.095 | 0.098, 0.152, 0.114 |
| No line under a pixel | Firefox | 0.105, 0.160, 0.135 | 0.099, 0.138, 0.117 |
| Both | software graphics card | 0.208, 0.233, 0.218 | 0.191, 0.195, 0.195 |
| Both | CPU | 0.115, 0.123, 0.118 | 0.183, 0.173, 0.169 |
| Both | Firefox | 0.182, 0.183, 0.181 | 0.174, 0.165, 0.161 |

So there are two causes: the canvas of the software graphics card, which drew the approved frames, and lines thinner than a pixel. Laying the dial at parts of a pixel is no cause: at whole pixels it is rougher. The living clock has no thin lines, and its frames have 0.120, 0.110 and 0.114 pixels and 0.173, 0.182 and 0.193, against 0.151 to 0.212 and 0.241 to 0.313 in the approved frames, and 0.088 to 0.101 and 0.143 to 0.160 at 480 x 270. The plan asked for 0.12 and 0.17. What is left is the ring itself, a line of one pixel laid between pixels, which every renderer draws this way; `D01 T03 §41` holds the painter to the same two numbers.

![The same cut four times the size: the approved page on the software graphics card and on the CPU, then the living page on both](design-log/clock-living/clock-38-edge-four.png)

**What the page itself got wrong.** Codex, shown the first drawing beside the picture he had seen, without labels, called the browser's worse three times out of three. Two causes were the page's, and the review of the plan named a third fault:

- Its text had red and blue fringes, which a browser gives text on an opaque canvas. The living clock now writes on a clear canvas and lays that down.
- Its face had a blue tint in two wedges. The fans went from a clear blue to a dark grey, and a browser mixes the two colours before it counts how clear they are. The blue now ends before the grey begins.
- A paused page compared the seconds only, so a computer that woke at the second last shown kept the old time. It compares the whole time now.

With that done Codex called neither picture worse for Chromium on the CPU and for Firefox. It still called the software graphics card's worse, for jagged edges, so no frame is drawn with it and none is held in it. Everything is in its place in all three. What differs is the edge of each thin part, and the figures, which the stand-in did not kern.

| Against the picture he saw | Over 2, % | Over 8, % | Over 24, % | Mean, steps |
| --- | --- | --- | --- | --- |
| 3 s, the frame | 2.990 | 1.082 | 0.449 | 1.225 |
| 38 s, the frame | 2.955 | 1.024 | 0.394 | 1.180 |
| 140 s, the frame | 2.958 | 1.045 | 0.426 | 1.058 |
| 3600 s, the frame | 2.875 | 0.941 | 0.321 | 1.134 |
| 38 s, 12 hours, the frame | 2.985 | 1.049 | 0.411 | 1.188 |
| 38 s, night, the frame | 1.331 | 0.591 | 0.136 | 0.839 |
| 3 s, Firefox | 2.589 | 0.931 | 0.414 | 1.416 |
| 38 s, Firefox | 2.665 | 0.917 | 0.398 | 1.433 |
| 140 s, Firefox | 2.585 | 0.917 | 0.405 | 1.249 |
| 3600 s, Firefox | 2.663 | 0.847 | 0.326 | 1.361 |
| 38 s, 12 hours, Firefox | 2.693 | 0.942 | 0.415 | 1.440 |
| 38 s, night, Firefox | 1.153 | 0.500 | 0.161 | 0.732 |

`HELD` in `design/check_preview.py` holds the five frames outside `LIMITS["clock"]` to one and a half times these numbers, and `tests/test_clock_living.py` holds Firefox the same way. The night is inside the limits. A sign as small as AM is 0.03 percent of a frame, which no number of a whole frame sees, so the checker also looks at the pixels in which two settings of one moment differ, and refuses a picture that is not at least twice as near to its own.

- 3 s: [what he saw](design-log/clock-living/clock-living-3.png), [the frame](../design/frames/living/clock-living-3.png), [in Firefox](design-log/clock-living/firefox/clock-living-3.png).
- 38 s: [what he saw](design-log/clock-living/clock-living-38.png), [the frame](../design/frames/living/clock-living-38.png), [in Firefox](design-log/clock-living/firefox/clock-living-38.png).
- 140 s: [what he saw](design-log/clock-living/clock-living-140.png), [the frame](../design/frames/living/clock-living-140.png), [in Firefox](design-log/clock-living/firefox/clock-living-140.png).
- 3600 s: [what he saw](design-log/clock-living/clock-living-3600.png), [the frame](../design/frames/living/clock-living-3600.png), [in Firefox](design-log/clock-living/firefox/clock-living-3600.png).
- 38 s, 12 hours: [what he saw](design-log/clock-living/clock-living-38-12h.png), [the frame](../design/frames/living/clock-living-38-12h.png), [in Firefox](design-log/clock-living/firefox/clock-living-38-12h.png).
- 38 s, night: [what he saw](design-log/clock-living/clock-living-38-night.png), [the frame](../design/frames/living/clock-living-38-night.png).

The way from one clock to the other and back is walked in all three renderers, and each step is inside `LIMITS["clock"]` of what that renderer drew on 2026-12-24: [the approved clock on the CPU](design-log/clock-living/cpu/clock-38.png) and [in Firefox](design-log/clock-living/firefox/clock-38.png), [the living one on the software graphics card](design-log/clock-living/gpu/clock-living-38.png) and in Firefox above, and the two reference frames. Against the reference of the same clock those four are off by this share of pixels over 2, 8 and 24 steps and this mean: approved on the CPU 6.80, 1.12, 0.42 and 1.24, approved in Firefox 9.13, 1.43, 0.64 and 1.71, living on the software graphics card 6.17, 0.85, 0.30 and 1.27, living in Firefox 5.70, 0.64, 0.24 and 1.41. The test holds each to one and a half times that.

On Windows the same browsers write the figures with Windows' own font renderer. There the approved and the living clock are off the pictures above by 2.17, 1.48, 0.70 and 0.60 and by 2.87, 1.20, 0.61 and 0.85 on the software graphics card, and by 0.63, 0.60, 0.54 and 0.83 and by 0.59, 0.57, 0.52 and 0.81 in Firefox. On the CPU both are inside the limits. A PC with Windows 11 and GitHub's Windows gave the same numbers. The test holds each to one and a half times them on Windows only, and still refuses the other clock. The place of AM and PM is compared there with [a picture drawn on Windows](design-log/clock-living/windows/clock-living-38-12h.png), inside the same limits: it is 0.43, 0.38, 0.28 and 0.18 off the reference, all of it in the date, the time and AM.

**The rest of what "Living clock" claims,** in the frames' own renderer:

- At least 13 percent of the pixels are more than 2 steps from the approved clock at every state, and all of them at night.
- At 0, 1800, 3600 and 5400 seconds the rim is brightest within 3 degrees of the light, the wall darkest within 8 of the opposite side, as a share of its light in the approved clock, and the face brightest within 3.
- The night leaves 0.49 of the light at 22:30 and at 03:00, 0.74 at 21:55 and at 06:05 and all of it at 21:49 and at 06:11, the same within 0.01 for the wall, the dial, the hands and the figures.
- The minute hand loses 3.4 percent of its contrast to the glass at worst, the hour hand 1.7 and the second hand 6.1, over 12 places of the hands at four places of the light. The least contrast is 87, 97 and 70 steps in the same order. The glass alters 35 percent of the dial's pixels by 2 steps or more.
- A new minute has 0.75, 0.875, 1 and 1 of the figures' light at 0, 0.25, 0.5 and 30 seconds, within 0.03. A paused page kept three quarters of it for the whole first second, because it was drawn once a second. It is drawn at every frame of that half second now, and then rests.
- In the tall layout AM stands below the time: [with 24 hours](design-log/clock-living/cpu/clock-living-38-tall.png) and [with 12](design-log/clock-living/cpu/clock-living-38-tall-12h.png), both drawn by the frames' renderer.
- A frame takes 86 ms against the approved clock's 66 at 1920 x 1080, and 344 against 259 at 3840 x 2160, over 120 frames each, each read back before the next, on a busy PC with six cores. The approved clock keeps its dial in a picture and the living one draws it again each time, because its light moves. The painters keep theirs (`D01 T03 §41`).

## 2026-12-24: The living star clouds' reference frames (`D01 T03 §33`)

The four states of the living star clouds are reference frames now, in `design/frames/living/`. They are drawn by Playwright's headless Firefox on Mesa llvmpipe, whose worst mean against the pictures the operator saw is 0.328 steps, against 0.562 in headless Chromium on SwiftShader. All four are inside `LIMITS["starfield"]`, so none is in `HELD`.

| Against the picture he saw | Over 2, % | Over 8, % | Over 24, % | Mean, steps |
| --- | --- | --- | --- | --- |
| 3 s, the frame | 0.586 | 0.000 | 0.000 | 0.232 |
| 38 s, the frame | 0.060 | 0.000 | 0.000 | 0.207 |
| 140 s, the frame | 0.147 | 0.000 | 0.000 | 0.183 |
| 3300 s, the frame | 0.388 | 0.000 | 0.000 | 0.328 |
| 3 s, Chromium | 4.167 | 0.080 | 0.001 | 0.414 |
| 38 s, Chromium | 2.278 | 0.052 | 0.000 | 0.343 |
| 140 s, Chromium | 2.695 | 0.050 | 0.001 | 0.321 |
| 3300 s, Chromium | 6.550 | 0.038 | 0.000 | 0.562 |

**Why Chromium is further off.** Mesa takes a value between two points of the noise volume in coarse steps, and SwiftShader does not. The limit is 3.3 percent over 2 steps, and the thin gas at 3 and 3300 seconds passes it. Two things show that the filter is the cause. With the eight values round each place read and weighed in the shader, Firefox on Mesa is 3.857, 2.021, 2.426 and 6.427 percent off the same pictures and at most 0.40 percent off Chromium. On Windows, where Firefox draws with Microsoft's own renderer, it is 3.950, 2.042, 2.487 and 6.513 percent off with the page as it is. Codex, shown each of the two pairs without labels, in opposite orders, found nothing missing or misplaced and answered "neither worse" both times. `tests/test_starfield_living.py` holds those two states to one and a half times what was measured in the browsers that filter exactly, and shows that the bound refuses another moment and the approved clouds.

- 3 s: [what he saw](design-log/starfield-living/starfield-living-3.png), [the frame](../design/frames/living/starfield-living-3.png), [in Chromium](design-log/starfield-living/chromium/starfield-living-3.png).
- 38 s: [what he saw](design-log/starfield-living/starfield-living-38.png), [the frame](../design/frames/living/starfield-living-38.png).
- 140 s: [what he saw](design-log/starfield-living/starfield-living-140.png), [the frame](../design/frames/living/starfield-living-140.png).
- 3300 s: [what he saw](design-log/starfield-living/starfield-living-3300.png), [the frame](../design/frames/living/starfield-living-3300.png), [in Chromium](design-log/starfield-living/chromium/starfield-living-3300.png).

**The rest of what "Living star clouds for Starfield" claims,** in the frames' own renderer unless another is named:

- The share of pixels more than 2 steps from the approved Starfield is 99.3, 98.9, 98.1 and 98.8 percent at 3, 38, 140 and 3300 seconds, as Mesa measured.
- The volume is at most one step from that of `tools/nebula_volume.py`, and fewer than one value in 100,000 differs at all. Its seven smaller levels are there, it repeats on all three axes, and it is the same after a lost context.
- Open sky is never under 0.687 of the layer, at 3300 seconds, and 0.868 on average over 60 frames a minute apart. No gas is as bright as a star.
- The clouds hold still. In Chromium, whose filter is exact, the second difference over three frames 1/60 second apart at 1920 x 1080 is 0.03, 0.03 and 0.18 of a step on average and 0.6, 0.6 and 3.1 at the 99th percentile, at 3, 688 and 3300 seconds. With the finest level read everywhere it is 0.52 and 8.9 at 3300 seconds. Mesa's coarse filter adds a flicker of its own there: 0.41 and 7.4 in Firefox at 960 x 540, and 0.17 and 3.1, equal to Chromium, once the filter is exact. The numbers of 2026-12-21 were Mesa's.
- The second moments of the brightest star inside the clouds, across and down, are 1.17, 1.14 and 1.14 to 1 at 480 x 270, 960 x 540 and 1920 x 1080, on the disc alone: the page with its lighting stars less the page without them, four points of the layer round. Of that 1.07 is the flat perspective, which stretches what is not in the middle. Without its least breadth it is 1.30 to 1 at the smallest size.
- A frame at 1920 x 1080 at 3, 38 and 140 seconds takes 2.0 to 2.6 times the approved one's time in Firefox on Mesa: 1558, 1583 and 1844 ms against 615, 716 and 861, and in a second run 2057, 2148 and 1820 against 803, 920 and 914, both on 2026-12-24 at noon. Each time is taken in turns with the other's and the turn with the median ratio counts, because the least time of a few turns gave 1.2 to 3.6 on the same busy PC with six cores. By the least time, in a quieter hour that morning, it was 599, 636 and 579 ms against 236, 197 and 211, which is 2.5 to 3.2 times. All stay under the limit of 3.3. GitHub's machine measured 3.37 at 3 seconds, 678 ms against 201, so the march now reads nothing where no gas can be: where a cloud is faded out, inside the passage, and farther from both clouds than the warp can reach. No value of the cloud layer changes, in either browser at nine moments, and the processor time at 3 seconds fell from 3.5 to 3.1 times the approved one's. GitHub's machine still measured 3.36, 907 ms against 270, so each step asks once how far it is from the passage and reads the two clouds beside it only when it comes to the next one: again no value changes, and the processor time fell from 3.2, 3.2 and 2.5 times to 2.8, 2.7 and 2.2 at 3, 38 and 140 seconds.
- Without float targets the living clouds lose 3.4, 3.6, 4.0 and 3.3 steps on average at the four moments, against the approved clouds' 3.0, 3.7, 3.8 and 3.5, and stay far nearer to the float picture than to the approved Starfield.

## 2026-12-24: The living rain's reference frames (`D01 T03 §37`)

The six states of the living rain are reference frames now, in `design/frames/living/`. They are drawn by Playwright's headless Chromium on SwiftShader, whose worst mean against the pictures the operator saw is 0.305 steps, against 0.467 in headless Firefox on Mesa llvmpipe. Both browsers are inside `LIMITS["glyphfall"]` in all six, so none is in `HELD`.

| Against the picture he saw | Over 2, % | Over 8, % | Over 24, % | Mean, steps |
| --- | --- | --- | --- | --- |
| 3 s, the frame | 0.479 | 0.000 | 0.000 | 0.229 |
| 38 s, the frame | 0.669 | 0.001 | 0.000 | 0.304 |
| 140 s, the frame | 0.584 | 0.000 | 0.000 | 0.246 |
| 430 s, thin, the frame | 0.504 | 0.001 | 0.000 | 0.230 |
| 507 s, heavy, the frame | 0.688 | 0.001 | 0.000 | 0.305 |
| 38 s, green, the frame | 0.406 | 0.001 | 0.000 | 0.269 |
| 3 s, Firefox | 1.826 | 0.056 | 0.000 | 0.351 |
| 38 s, Firefox | 2.701 | 0.087 | 0.000 | 0.459 |
| 140 s, Firefox | 2.027 | 0.068 | 0.000 | 0.384 |
| 430 s, thin, Firefox | 1.730 | 0.058 | 0.000 | 0.345 |
| 507 s, heavy, Firefox | 2.759 | 0.090 | 0.000 | 0.467 |
| 38 s, green, Firefox | 2.155 | 0.069 | 0.000 | 0.392 |

- 3 s: [what he saw](design-log/glyphfall-living/glyphfall-living-3.png), [the frame](../design/frames/living/glyphfall-living-3.png).
- 38 s: [what he saw](design-log/glyphfall-living/glyphfall-living-38.png), [the frame](../design/frames/living/glyphfall-living-38.png).
- 140 s: [what he saw](design-log/glyphfall-living/glyphfall-living-140.png), [the frame](../design/frames/living/glyphfall-living-140.png).
- 430 s, a thin shower: [what he saw](design-log/glyphfall-living/glyphfall-living-430-thin.png), [the frame](../design/frames/living/glyphfall-living-430-thin.png).
- 507 s, a heavy shower: [what he saw](design-log/glyphfall-living/glyphfall-living-507-heavy.png), [the frame](../design/frames/living/glyphfall-living-507-heavy.png).
- 38 s, green: [what he saw](design-log/glyphfall-living/glyphfall-living-38-green.png), [the frame](../design/frames/living/glyphfall-living-38-green.png).

**The rest of what "Living rain for Glyphfall" claims,** in Chromium unless another is named:

- The share of pixels more than 2 steps from the approved rain is 70.1, 78.7 and 67.7 percent at 3, 38 and 140 seconds, as Mesa measured.
- The showers move the share of pixels over 70 of 255 between 0.83 and 1.21 of the same rain at one strength, over 100 moments 7 seconds apart, and it is 1.02 on average.
- No sign of the front sheet switches off in 120 frames 1/30 second apart from 124 seconds at 1920 x 1080. The approved rain has 26 in the first two of those seconds. On the front sheet's gaps alone there are none either, and 38 in two seconds once their light is not multiplied by `1 - smoothstep(1.5, 4.5, x)`.
- A head tries three signs and settles on the cell's own: in all 71 cells whose head lands and leaves inside a quarter of a second, the four signs are those that the contract's formulas give, computed apart from the shader and in their order, such as 35, 58, 46 and then 39. In 60 frames 1/240 second apart all 1243 heads that have settled show the sign that the approved rain's own shader has in that cell.
- After 1, 3 and 10 days 13.8, 15.6 and 16.8 percent of the pixels still change in 1/30 second, the light is 0.79, 0.86 and 0.83 of that at 38 seconds, and each head stands or falls one cell and never rises. **The limit:** the shader's seconds are a 32 bit number, for the approved rain as for the living one. After ten days it has only 16 values in a second, so 14 of 30 frames 1/30 second apart repeat the one before, where after three days none does. It moves at 32 values a second from 3.0 days on and at 16 from 6.1. The page keeps this, because it is a design page that nobody runs for days. Both painters are asked to do better, on the graphics card in `D01 T03 §39` and on the CPU in `D01 T03 §38`.
- Without float targets the living rain loses 6.9 to 7.7 steps on average in the six states, against the approved rain's 8.2 to 9.9, and stays nearer to the float picture than to the approved rain, which is 13.6 to 16.3 away.
- A frame at 1920 x 1080 at 3, 38 and 140 seconds took 568, 602 and 437 ms against 246, 295 and 201 approved in Firefox on Mesa, and 2636, 2222 and 3097 against 1054, 881 and 1329 in Chromium, on a busy PC with six cores: 2.0 to 2.3 times and 2.3 to 2.5 times. GitHub's machine measured 198 ms against 74 at 3 seconds, 2.68 times, over the limit of 2.6. A quarter of the frame was the shower, worked out in each pixel although a column shows two runs at most. The page draws it once into a small table now (`SHOWERS_FS`), and a frame takes 716, 924 and 953 ms against 443, 734 and 564 in Firefox, 1.3 to 1.7 times, and 1970, 2147 and 1919 against 1081, 1079 and 1102 in Chromium, 1.7 to 2.0 times. At 1920 x 1080, at ten moments in each browser, at most two pixels of a picture differ from the one before, by one step of 255.
- On Windows both browsers draw the signs with Windows' own font renderer. The signs, their places and their light are the same and their edges are not: Chromium has 10.1 to 15.4 percent of the pixels over 2 steps and 1.0 to 1.6 over 8, Firefox 14.8 to 20.6 and 6.2 to 9.3. GitHub's machine and a PC with Windows 11 gave the same numbers, and the tests hold Windows to one and a half times them, where the approved rain and the picture a second later still fail. The mean light of every 20 x 20 pixels is held besides, to 7.5 steps: both browsers are 3.3 to 4.9 off, and a missing strip of 14 pixels 35 and more. Codex was shown four pairs, the mockup and a browser on Windows at 38 and at 507 seconds, in mixed order and without names, and called neither worse in all four (2026-12-24).
- A kept colour that is no whole colour used to end the drawing. The page now takes back only six hexadecimal digits after a `#`, and draws blue otherwise.
