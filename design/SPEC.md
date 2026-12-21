# Screensavers design contract

[Interactive design](screensavers.html) · [Reference frames](frames/) · [Checker](check_preview.py)

This is the contract between the design and the programs. `screensavers.html` draws the six savers; this file says what in it is binding, what is free, and how a native frame is proved equal. Where the page and this file disagree, the page's picture wins and this file is corrected in the same commit. Imported 2026-12-17 from the operator's design round 14.

## What is decided

| Saver | Standing on 2026-12-17 | Binding |
| --- | --- | --- |
| Silk | Approved by the operator; living Silk accepted 2026-12-20 | Picture and motion |
| Glyphfall | Approved, colour `#248CFF`; living rain accepted 2026-12-21 | Picture and motion |
| Clock | Approved | Picture and motion |
| Aurora | Accepted as the import baseline; winter land accepted 2026-12-20 | Picture and motion |
| Starfield | Fewer clouds, the import baseline; living star clouds accepted 2026-12-21 | Picture and motion |
| Drift | Import baseline; living sea life accepted 2026-12-21 | Picture; motion until the school is simulated |

The operator's own words are requirements, and a change that brings back what they refused is a defect:

- Starfield: "The clouds are too much and overwhelming." Stars lead; clouds stay thin, dim, far and near the edges.
- Starfield: "make it look less like cotton and more like clouds". Done 2026-12-17 in `todo/01-savers/TODO-03-living-scenes.md` §12 (downstream sections using the new clouds: `D01 T01 §13`, `D01 T01 §14`, `D01 T02 §1`, `D01 T02 §7`; none were stamped, so none reopened).
- Starfield: "Starfield (realistic clouds that don't look like cotton)" (2026-12-20, after §12). Answered in the design by "The living star clouds" below, which he accepted on 2026-12-21 knowing that a cloud passing very near still looks smooth and that the cost was not timed on a graphics card; the painters, the near clouds and the cost on his card are still to be done: the same file, §33 to §36.
- Aurora: "can the mountains be realistic 3D mountains?" Still to be done: the same file, §13 and §16.
- Aurora: "the mountains are pixelated and look unrealistic" (2026-12-20). Answered in the design by "The winter land" below, which he accepted; the painters and the snow up close are still to be done: the same file, §21 to §24.
- Drift: "needs more variety and the schools need to behave like real schools of fish". Still to be done: the same file, §14 and §15.
- Drift: "The size of the fish is not the problem." Keep the lengths and distances below.
- Drift: "The fish has no depth now. All the same brightness; should some not be darker?" Light belongs to a place.
- Drift: "needs collision detection and proper physics with realistic lighting and fish movement".
- Drift: "pay special attention to drift (every fish, movement, and realism)" (2026-12-20). Answered in the design by "The living sea life" below, which he accepted on 2026-12-21; the painters are still to be done: the same file, §25 to §27.
- Drift: "the fin rendering is still incorrect, and it looks like some fish got a texture downgrade. Also, it should look like the real fish it is imitating. The Mantar and Turtle still can be much improved." (2026-12-21, of the first living pass). The second pass answered the fins and the skin of the six fish; what is still short of each of the four is required work: the same file, §28 to §31.
- All six: "during implementation, all the savers should go through several detail and movement-enhancement passes." "The passes should leave it looking better." (2026-12-21). "Enhancement passes" below is the rule.
- Drift: "let's remove the logo completely". No saver carries a logo, a name or any other text but Clock's time and Glyphfall's signs.

Drift's logo was removed at import. Three more things changed, none of them the look: Glyphfall's random numbers became whole-number ones, because the old ones chose different signs on different graphics cards; its digits use an embedded font, because the page used whatever the machine had; and Clock's grain got a fixed seed.

## Rules for all six

- **One picture, two painters, but for Clock,** which is flat drawing and has the CPU painter alone. The GPU painter is the reference picture. The CPU painter draws the same scene, from the same state, with less detail, for a machine without a usable GPU and for Impossible OS.
- **State is shared and exact.** Where everything is (stars, fish, columns, hands) is computed once, in `engine/`, in whole numbers from a seed and a time. Both painters read it. Only the painters differ.
- **Time is the only input.** The same seed, saver time, size and settings give the same picture. Nothing waits for a frame to be drawn, so a slow machine shows fewer frames and never slow motion. Saver time runs with the clock on the wall and pauses only while nothing can be drawn for more than 133 ms, as in sleep. Clock reads the wall's time.
- **Nothing rests.** No bright edge stays on one spot long enough to mark a screen. Clock keeps moving. Aurora's land stays dark.
- **No banding.** Every dark gradient is dithered by less than one step of 255.
- **No strobing.** No area larger than a quarter of the screen changes brightness more than three times a second.
- **Speed.** At the screen's own rate up to 60 frames a second. When a frame is late the render size falls, in steps of 15 percent to no less than half; the motion never slows.
- **Our own art.** No photograph, no generated picture, no font but the embedded ones and no logo. Everything else is computed.

### Enhancement passes

The operator's rule of 2026-12-21 for building every saver, in his words: "during implementation, all the savers should go through several detail and movement-enhancement passes." "The passes should leave it looking better." He set the number: "I'm thinking 3 passes." For clear gaps after the third he approved "until resolved, capped at 5 more" with "Yes, write it that way", and then said: "Not bring me; it is an unattended runner, so it should be filed. And please note that this is separate from the normal review passes, but still runs on the pinned reviewer."

- **When.** After a painter's picture of a saver first matches its mockups or reference frames, and before that saver is called done. It holds for all six savers and for both painters.
- **At least three passes.** Each pass improves detail, movement or both, and must leave the saver visibly better than the pass before it, shown by close-ups of the same place at the same saver time before and after. A pass that only holds the line does not count as one of the three. Nothing may get worse: that is the floor, not the aim.
- **Up to five more.** If clear gaps remain after the third pass, the passes go on until the gaps are closed, for at most five more. Each extra pass names the gaps it closes and shows them closed.
- **Then filed.** A gap still open after the fifth extra pass is filed by the runner through the `add-todo` skill, the way this repository files any work it does not finish: the saver, the gap, the close-ups and what was tried. The runner does not wait for the operator, and does not call the saver done.
- **Not a review pass.** These passes are separate from the review schedule of `.conclave/reviewers.toml`: they are none of its plan review, round, completion and reconciliation, they are not written in a section's findings file, and they do not count toward `pass_cap`. They are still judged by the pinned reviewer, the one reviewer that file's `[routes]` names for the writer, checked with `python3 scripts/review_pin.py --check`.
- **A suggested order, not the operator's.** Pass 1 detail, pass 2 movement, pass 3 the whole picture on a real screen. He was offered this split and has not answered it, so a pass may take another subject where the saver needs it.
- `todo/01-savers/TODO-03-living-scenes.md` §32 builds what runs the passes and keeps their record.

## Glossary of the page

Positions are fractions of the screen unless a unit is given. `t` is seconds since the start. Names in backticks are functions or shader programs in `screensavers.html`; read the numbers there, never from a picture.

| Pass | What it makes | Used by |
| --- | --- | --- |
| `present` | Render size, then the copy to the screen | all GPU savers |
| `pool` | Half-float target, 4-sample target with depth, six bloom levels, soft and half targets | all GPU savers |
| `finish` | Bloom, film curve, vignette, gamma and dither | all but Silk |
| `seaMap` | A tiling 512 x 512 sea: slope, focused light, height, from 46 waves | Drift, Aurora |
| `makeCloudNoise` | A tiling 96 x 96 x 96 noise volume | Starfield |
| `makeNebulaNoise` | A tiling 128 x 128 x 128 gradient noise volume with mip levels | Starfield, living |

The random numbers are `rand()` with seed 12345 and the whole-number hashes `h1`, `h4` and `h3`. A port uses the same integers, or every star and fish lands elsewhere and no frame can match.

## Silk

Four ribbons of blue cloth cross a near-black field. One, in front, is brighter and greener. Air moves them.

- Program `silk`. Colours are in steps of 255 and are not tone mapped: field `(1,3,22)` to `(5,22,69)` to `(2,9,30)` top to bottom, with a glow of `(0,81,213)`.
- The ribbon's centre, width, curl and shine are sums of sines of the column and `t`; each is constant down a column, so a painter may work them out once per column.
- The weave is irregular thread noise at 46, 128 and 300 cycles that fades before it can alias. Evenly spaced rings are the fault it replaced.

### The living Silk

Imported 2026-12-20. The operator saw it as a video (`docs/design-log.md`, 2026-12-20) and said "Yes, bring it in". The page draws it when `silkLive` is 1 (open the page with `#living`, or press L) and draws the approved picture alone when it is 0, which it is until the painters draw the living one (`todo/01-savers/TODO-03-living-scenes.md` §17 to §20 and §7). The shader takes the strength as the uniform `live`, and every addition below is multiplied by it, so strength 0 is the approved picture and the three approved frames go on proving the painter.

- **The box.** The cloth is laid out in a 16:9 box and keeps its proportions on every screen. `U = min(height, width * 0.9)` is the box's height in pixels and `K = width * 9 / (U * 16)` the share of its width in view. A pixel at screen fractions `(sx, sy)`, `sy` from the top, is at `bx = 0.5 + (sx - 0.5) * K` and `by = 0.5 + (sy - 0.5) * height / U` in the box. The approved equations read `bx` for their `x`, `U` for their `H` and box heights for their `y`. On a 16:9 screen the box is the screen and nothing changes. A wider screen shows more of the cloth to the sides, a taller one more field above and below. The field's gradient and glow stay in screen fractions. This holds at every strength: it is a fix, not an effect.
- **Gusts.** Time is cut into slots of `G = 29` seconds, slot `k = floor(t / G)`, and a pixel reads slots `k` and `k - 1`, never one below 0. The whole-number hash `h1(k, j)` of the page's `NOISE` gives each slot its gust: there is one when `h1(k,0) < 0.8`; its strength is `A = 0.5 + 0.5 * h1(k,1)`; it starts `7 * h1(k,2)` seconds into the slot; it runs right to left when `h1(k,3) < 0.7` and left to right otherwise (`dir` is -1 or +1); its speed is `sp = 0.11 + 0.06 * h1(k,4)` box widths a second; ribbon `m` takes the share `0.55 + 0.45 * h1(k, 6 + m)` of it.
- **The front.** With `age` the seconds since the gust began and `hw = K / 2`, the front is at `xf = 0.5 - dir * (min(hw, 1.5) + 0.14) + dir * sp * age`, and `d = dir * (xf - bx)` is how far behind the front the column is. The gust there is `en = A * share * smoothstep(-0.10, 0.04, d) * (1 - smoothstep(0.06, 0.80, d))`, its ripple `en * (0.62 * sin(22 * bx - dir * 4 * age + 2.1 * m) + 0.38 * sin(41 * bx - dir * 6.5 * age + 4.7 * m))`, and the sag after it `A * share * smoothstep(0.55, 0.95, d) * (1 - smoothstep(0.95, 1.5, d))`. The two slots add, and the sum of `en` is held to 1.
- **What a gust does.** It lifts the ribbon by `0.040 * en + 0.0060 * ripple - 0.014 * sag` box heights and widens it by the factor `1 + 0.24 * en` about its centre. The approved equations are not changed for this: they are asked about the row `y = ce + (by - ce + lift) / widening`, where `ce` is the ribbon's approved centre in that column. Its light is multiplied by `1 + 0.10 * en + 0.20 * ripple`.
- **Shade.** Ribbons are numbered 0 to 3 from the back. Each nearer ribbon `n` darkens ribbon `m` by the factor `1 - 0.17 * smoothstep(0, 0.10, vs) * (1 - smoothstep(1.7, 2.3, vs))`, where `vs = (by - 0.014 - top_n) / width_n` is the row's place across the living ribbon `n`, 0.014 box heights below it.
- **Light on the slopes.** With `slope` the rise of the living ribbon's upper edge over 0.008 box widths, in equal units (`(top(bx + 0.004) - top(bx - 0.004)) * 70.3125`), the ribbon's light is multiplied by `1 - 0.22 * clamp(1.6 * slope, -1, 1)`: a slope that climbs to the right is lighter.
- **The field.** The glow's centre moves by `(0.05 * sin(0.021 * t), 0.03 * sin(0.017 * t + 1.3))` screen fractions, so that it never rests.
- The same seed and time give the same picture, as for all six: a gust is a formula of `t`, never a state that is stepped. The design's seed is the page's `h1` as it is; a painter given another seed adds it to the slot before hashing.
- Measured 2026-12-20 on the page's shader, drawn by Mesa llvmpipe and not yet in a browser (§17 does that): strength 0 differs from the shader before it in under 0.003 percent of pixels by one step at 960 x 540, 1920 x 1080 and 3840 x 2160 and passes the three approved frames inside `LIMITS`; at strength 1 over ten minutes the mean of each of 16 x 9 tiles stays within 5.1 steps of the approved picture's, the blue channel is at 255 in 0.45 percent of pixels (0.43 approved), and no quarter of the screen changes by more than 0.12 steps between two frames at 60 a second.

## Aurora

Curtains of light stand over a snowy fjord and are mirrored in it.

- `curtains`: three folded sheets. A ray finds where it crosses each sheet, refined by five halvings, and takes its light from the height of the crossing. Green body, thin magenta foot, violet top. Folds brighten seen edge on and fade before they break. Each pixel takes four rays side by side, because a fold's edge is thinner than a pixel and breaks into beads with one.
- `peaks` and `land`: a 192 x 192 eroded alpine height field (exact topological D8 hydraulic flow accumulation, stream-power incision, 30-40 degree thermal talus relaxation, steep U-shaped glacier fjord walls with coves, hanging side valleys ending above the waterline, and 8-direction horizon sky-AO, cached across context restore) upsampled to 2048 x 2048 with downhill ribs, cliff buttresses, tilted faulted strata, shoreline boulders, and 3D spruce spires on lower slopes. Signed heights are normalized into `[0, 1]` so `RGBA8` fallback works without float extensions. `land` traces once per size in 16 jittered passes with slope/height/wind snow (bare cliffs over 50 degrees, snow-filled lee sides and gullies, broken snowline), stratified wet-shore rock, thinning conifers, ridge self-shadowing, valley sky-AO, and 3-range aerial perspective, then only relights each frame.
- `stars`: 2,600, turning slowly about a pole, dimmer towards the horizon.
- `shore`: land lit by broad patches of the sky, pale-blue distance haze separating near, middle and far ranges, dark land under the curtains (sky stays the brightest half), and water that mirrors land, sky and curtains through seven slopes a pixel.
- The low sky stays dark blue-green, and the shore has no black wedge. (Updated 2026-12-17 by `D01 T03 §13`; downstream sections `D01 T02 §1`, `D01 T02 §9`, `D01 T02 §10`, `D01 T02 §11`, `D01 T01 §11`, `D01 T01 §12` were not yet stamped so none were reopened.)

### The winter land

Imported 2026-12-20. The operator said "the mountains are pixelated and look unrealistic", saw the winter land as a before and after video (`docs/design-log.md`, 2026-12-20) and said "Yes, bring it in". The page draws it when `auroraLive` is 1 (open the page with `#living`, or press L, which also turns the living Silk on) and draws the approved land alone when it is 0, which it is until the painters draw the winter one (`todo/01-savers/TODO-03-living-scenes.md` §21 to §24). `peaks`, `land` and `shore` take the strength as the uniform `fine`; their approved lines are unchanged, and a change of strength builds the height map and traces the land once more. The curtains, the stars and the sky are as approved. The page's `fine` branches are the exact text; what follows is what a painter must keep.

- **Why.** The approved land read its maps through the card's linear filter: the 192 field left a crease at every cell in the 2048 map, the 2048 map gave flat facets wherever the land was nearer than a texel a pixel, and both changed with the card. Its trees were cones 0.067 apart, its snow and rock two flat tones cut by thresholds, its two lights low and in front with hard shadows, and its field ended 1.4 in front of the eye in a wall up to 0.83 high.
- **The smooth read.** Both maps are read as a cubic B-spline over 16 whole texels, never through a filter. For a map `N` texels a side and a point `u` in 0 to 1: `q = u * N - 0.5`, `i = floor(q)`, `f = q - i`, weights `w = ((1 - f)^3, 3f^3 - 6f^2 + 4, -3f^3 + 3f^2 + 3f + 1, f^3) / 6` and slope weights `d = (-(1 - f)^2, 3f^2 - 4f, -3f^2 + 2f + 1, f^2) / 2` on each axis. The value is the sum of texel `(i + a - 1, j + b - 1)` times `w_a(f.x) * w_b(f.y)`, and the height's slope the same sum with `d_a * w_b` and `w_a * d_b`, times `2.5 * N / 20` along x and `2.5 * N / 14` along z. In `peaks` the indices clamp to 0 to 191; in `land` a texel outside 0 to 2047 is `(0.04, 0, 0, 1)`, which is water.
- **The near shore.** With `nt = clamp((z - 1.4) / 1.2, 0, 1)` and `ns = nt * nt * (3 - 2 * nt)`, land above 0 is lowered to `y * ns` and its slope becomes `slope * ns + (0, y * 6 * nt * (1 - nt) / 1.2)`: the land runs down to the water before the field ends.
- **Gullies.** `gullies(q, dir)` sums, over the 16 cells `c = floor(q) - o`, `o` from -2 to 1 on each axis, the wave `(cos m, -sin m * dir)` with `m = 2 * pi * dot(pp, dir)`, `pp = fract(q) + o - (h1(c + 0.5) - 0.5, h1(c + (37.5, 17.5)) - 0.5) * 0.5` and weight `exp(-2 * dot(pp, pp))`, and divides by the weights' sum. `h1` is the page's, which takes whole parts toward zero. With `grad` the smooth slope and `sl` its length, `dir = (grad.z, -grad.x) * 2 * min(1, 1.1 / max(sl, 0.001))`, and four sets are added, `h += gullies(p * 2.5 * f, dir + (h.z, -h.y) * 2) * a * (1, f, f)` with `a` 0.5, 0.25, 0.125, 0.0625 and `f` 1, 2, 4, 8. They cut `(h.x - 0.30) * 0.10 * mask * (1 - 0.6 * talus) * smoothstep(0.05, 0.45, sl)` into the height, `mask = smoothstep(-0.02, 0.10, y)`. Flat ground gets none, and each finer set branches off the one before.
- **Crags, ledges, boulders.** With `cliff = smoothstep(0.55, 1.25, sl)`, the height gains `mask * cliff * (crag - 0.022 + bed)`, `crag` being ridged noise of 0.030 at 9.5, 0.013 at 22 and 0.006 at 47 cycles and `bed` the approved strata's 0.016, and boulders of `0.020 * vn(18 * p)^2` in the approved shore zone. There are no tree spires.
- **The crossing.** `land` marches and halves as approved, then settles the crossing on the smooth read of the 2048 map: six halvings between `x - 0.014` and `x + 0.010`. Height, slope, flow, talus and sky light are read there, `n0 = normalize(-slope.x, 1, -slope.z)`, and `fp = x * 2 * lens.y / res.y` is a pixel's width on the land.
- **Rock.** The approved strata and cracks with `rockAlb = (0.050 + 0.060 * bed + 0.026 * subBed + 0.022 * vn(38 * p)) * (0.70 + 0.30 * crack)`, mixed towards `0.064 + 0.026 * vn(65 * p)` by `0.60 * talus`, and times `mix(1, 0.40, wet)` with `wet = 1 - smoothstep(0.003, 0.016, y + 0.006 * (vn(31 * p) - 0.5))`.
- **Snow.** `rough = 0.16 * (fbm(13 * p) - 0.5) + 0.16 * streak + 0.08 * (vn(57 * p) - 0.5) + 0.04 * (vn(141 * p) - 0.5)`, where `streak = vn(46 * dot(p, across), 7 * dot(p, down)) - 0.5` is drawn out down the fall line (`down` the slope's direction, or `(1, 0)` where the slope is under 0.02). `lie = smoothstep(0.56, 0.70, n0.y + rough + 0.10 * flow - 0.05 * talus)`, `ledge = smoothstep(0.55, 0.85, bed) * smoothstep(0.30, 0.50, n0.y + rough)`, and `snow = max(lie, 0.55 * ledge) * smoothstep(0.004, 0.014, y + 0.007 * (vn(23 * p) - 0.5))`: snow lies down to the tide line wherever the ground is under about 50 degrees, and the ledges catch some.
- **Forest.** `trees = treeElev * smoothstep(0.60, 0.72, stand) * smoothstep(0.62, 0.80, n0.y + 0.5 * rough)` with `treeElev = smoothstep(0.012, 0.035, y) * (1 - smoothstep(0.07, 0.24, y))` and `stand = fbm(4.5 * p) + 0.28 * (1 - smoothstep(0.04, 0.24, y)) + 0.22 * (fbm(21 * p) - 0.5) + 0.10 * (vn(83 * p) - 0.5)`: dark clumps with ragged edges, never single cones.
- **Colour.** `snowAlb = 0.60 + 0.06 * vn(9 * p) - 0.06 * talus`, `alb = mix(rockAlb, snowAlb, snow)`, then mixed by `0.85 * trees` towards `0.030 + 0.030 * vn(110 * p) + 0.10 * snow * vn(190 * p)`.
- **Fine relief.** `micro(q, fp)` sums four ridged noises, `lam * 0.17 * (1 - smoothstep(0.30, 0.95, fp / lam)) * (1 - abs(2 * vn(q * fr + 13.7 * k) - 1))` with `fr = 44 * 2.3^k` and `lam = 1 / fr`, so each size fades before it is smaller than a pixel. Its slope over `e = max(0.6 * fp, 0.0012)`, times `mix(1, 0.34, snow)`, is added to the smooth slope for the lit normal `nm`.
- **Light.** Two wide patches of sky above and behind the land, `L1 = normalize(-0.52, 0.72, 0.34)` for the first channel and `L2 = normalize(0.62, 0.64, 0.30)` for the second. Each gives `alb * (d * sh * 1.05 + amb)` with `d = clamp((dot(nm, L) + 0.20) / 1.20, 0, 1)`, `amb = 0.20 * ao^2 * (0.55 + 0.45 * nm.y)` and the soft shadow `sh`: from `p + 0.012 * n0`, 18 steps along `L` starting at 0.035 and growing by 1.30, keeping the least `gap / (0.30 * s)`, stopped below 0, clamped, eased by `sh * sh * (3 - 2 * sh)` and never under 0.14. The third channel, the air, is as approved. `shore` gives the two channels the colours of the sky's patches as approved, so the snow brightens and dims with the curtains above it.
- **Water.** In `shore` the two sky lights are read once a pixel and the water takes thirteen slopes, `j = (i - 6 + ign - 0.5) / 6` for `i` 0 to 12, each `g1 + (0.004 * j, 0.030 * j)`, with the curtains read at level 1 of their map. Seven slopes left a pattern of dots in the reflections.
- Measured 2026-12-20 on the page's own script and shaders, replayed call for call on Mesa llvmpipe and not yet in a browser (§21 does that): at strength 0 the page equals the page before this change in every pixel at 3, 38 and 140 seconds, and Silk, Drift and Starfield at 38 seconds likewise; the near edge of the height map falls from 0.83 to 0.014; the water's mean step between neighbours falls from 5.82 to 2.85 steps; the first picture at 3840 x 2160 takes 21.4 s against 17.0 s, both with the height map already built, a later frame 0.95 s against 0.91 s and 3.45 s against 3.63 s.
- Known limits, told to the operator before he accepted it: up close the edge between snow and rock is drawn in soft blots, and at 3840 x 2160 the near snow is a little soft, because the 2048 map holds nothing finer than 0.03 (§24); a screen taller than it is wide shows the left mountain alone, as the approved picture does.

## Drift

A live sea from twelve metres down: the sun through moving water, shafts, and a rotating cast of nine kinds of sea life chosen by the minute (3 kinds scheduled per minute, 3 to 5 visible kinds over any rolling two-minute window, never all 9 in one frame), all defined in one unified `KINDS` table. Drift has no logo (operator, 2026-12-17).

| Kind | Group | Count | Length | Path / motion |
| --- | --- | --- | --- | --- |
| `yellowline` (far) | School | 120 | 0.80 m | `18, -9.4, -25` (unchanged) |
| `yellowline` (near) | School | 130 | 0.80 m | `10.8, -9.6, -13.2` (unchanged) |
| `sardine` | School | 140 | 0.62 m | slim silver, fast nervous beat |
| `bannerfish` | School | 48 | 0.68 m | deep flat diamond, tall pennant fins |
| `jack` | Hunter | 7 | 1.55 m | `11, -10.9, -10.5` (unchanged) |
| `barracuda` | Hunter | 4 | 2.15 m | long narrow pike, rear-set fins |
| `tuna` | Hunter | 5 | 1.85 m | heavy torpedo, crescent lunate tail |
| `turtle` | Slow | 1 | 1.55 m | domed carapace, rows with front flippers |
| `jellyfish` | Slow | 3 | 0.88 m | translucent pulsing bell, rises on pulse |
| `manta` | Slow | 1 | 2.15 m half span | crosses in 38 s, wings beating every 4.3 s |

- `water`: refraction at the surface, with the bright window overhead and mirrored water outside it.
- `shafts`: 30 steps through the water, each asking how brightly the surface above focused the sun there.
- `fish`: one parametric mesh builder `makeFish(kind)` and one `fish` shader serve all six bony-fish kinds from `KINDS` rows (a new fish kind is a new row and no new shader), with per-instance length spread `>= 15%`, body depth variation, tint shift, and subtle scars so no two individuals in a frame are equal.
- **Light belongs to a place.** Each fish's `lit` is the product of three things: in a shaft or not, under its neighbours or not, and its own tone. Its underside is dark. Distance takes it into the water's colour. Fish against the sun are darker. At any moment a school must hold both bright silver and near-dark fish.
- `turtle`, `jelly`, `manta`: slow swimmers with distinct rowing, pulsing-rise, and wing-beat motion. (Updated 2026-12-17 by `D01 T03 §14`; downstream sections `D01 T02 §1`, `D01 T02 §12`, `D01 T02 §13`, `D01 T02 §14`, `D01 T01 §12` were not yet stamped so none were reopened.)

### The living sea life

Imported 2026-12-21. The operator asked for "every fish, movement, and realism" (2026-12-20). He saw a first pass as a before and after video and said: "the fin rendering is still incorrect, and it looks like some fish got a texture downgrade. Also, it should look like the real fish it is imitating. The Mantar and Turtle still can be much improved." He chose "Another Drift pass now", saw the second pass beside the first and the approved one (`docs/design-log.md`, 2026-12-21) and said "Bring it in". The page draws it when `driftLive` is 1 (open the page with `#living`, or press L, which also turns the living Silk and the winter land on) and draws the approved sea life alone when it is 0, which it is until the painters draw the living one (`todo/01-savers/TODO-03-living-scenes.md` §25 to §27). The water, the shafts, the specks, the nine kinds, their counts, lengths, paths and the minute's company are as approved. The living kinds add no program: `variant(id, vs, fs)` compiles a second source under the names `fish`, `manta`, `turtle` and `jelly`, so the page keeps its 24 program names. The page's `LIVE`, `STATIONS`, `makeFishLive`, `LIVEFISH_VS`, `LIVEFISH_FS`, `makeRayLive`, `MANTA_VS`, `MANTA_FS`, `makeTurtleLive`, `TURTLE_VS`, `TURTLE_FS`, `makeJellyLive`, `JELLY_VS`, `JELLY_FS`, `mantaPose`, `turtlePose`, `jellyPose`, `liveReaches`, `drawLiveFish` and `drawLiveSlow` are the exact text; what follows is what a painter must keep.

Each kind imitates one real animal, and must be recognisable as it:

| Kind | Animal | Recognised by |
| --- | --- | --- |
| `yellowline` | Yellowtail amberjack, *Seriola lalandi* | spindle body, gold stripe eye to tail, yellow forked tail |
| `jack` | Giant trevally, *Caranx ignobilis* | steep head, deep chest, sickle fins, scutes by the tail |
| `sardine` | Pilchard, *Sardinops sagax* | slim silver body, row of dark spots, gill cover rays |
| `barracuda` | Great barracuda, *Sphyraena barracuda* | pike body, two small back fins far apart, low dark blotches |
| `bannerfish` | Schooling bannerfish, *Heniochus diphreutes* | flat body, two black bands, white pennant, yellow fins |
| `tuna` | Yellowfin tuna, *Thunnus albacares* | torpedo body, yellow sickle fins and finlets, gold band |
| `manta` | Reef manta ray, *Mobula alfredi* | pointed wings, white spotted belly, five gill slits a side |
| `turtle` | Green turtle, *Chelonia mydas* | teardrop shell of rayed plates, small scaled head, long flippers |
| `jellyfish` | Sea nettle, genus *Chrysaora* | scalloped bell, four frilled arms, 24 thin tentacles |

- **Why.** The approved fish were one tube with flat fins on it, the manta a kite, the turtle a dome with paddles and the jellyfish a cap with strands, and every fish swam as a copy of its neighbour. The first living pass gave them real outlines but lost the approved skin: it dropped the light that faces the eye and the scales' glint, so the fish went dark blue and smooth, and its fins were flat opaque shapes. The second pass is what the page holds.
- **Body.** A fish is lofted through the 12 `STATIONS` (0 to 0.86 of its length) from three outlines in `LIVE`: the back `top`, the belly `bot` and the half width `wid`, read as Catmull-Rom curves and never under 0.0015. Its section is a superellipse of power `flat` (2.1 to 2.8): flat sided, not an ellipse. The body is 34 rings of 22 points, ring `i` at `0.86 * (i / 34)^1.25`.
- **Fins as parts.** Every point carries its part: 0 body, 2 tail, 3.0, 3.1 and 3.2 the fins on the midline in the order of `med`, 4 pectoral, 5 finlet, 6 pelvic. A fin's points carry their place on the fin (along, across) where the body's carry the normal. A midline fin is `[start, length, height, sweep, front, fall, rear, side, curl]`: it rises over `front` of its length, falls over `fall` to `rear` of its height, leans back by `sweep`, and the bannerfish's first one curls back by `curl * H * v^2`, which is its pennant. The tail is a fan from the root, `[root, reach, power, spread]`, forked or crescent by the power. The tuna has 8 finlets a side from 0.635, 0.026 apart.
- **Fin skin.** A fin is rays with clear skin between them: the rays are lines along the fin that fade before they are finer than a pixel (by `fwidth`), the leading edge is solid, the skin between rays mixes towards the water's colour, and the rear edge is scalloped by the rays in the alpha. Only the trevally, the barracuda and the tuna have a spiny first back fin, drawn as separate spines. The yellowfin's second back fin, anal fin and finlets are gold, the finlets with dark tips; the bannerfish's soft back fin and tail are yellow and its pennant white.
- **Skin.** The approved fish's light is kept: `fill = (0.30, 0.62, 0.76) * (0.035 + 0.30 * nv^1.5) * (0.10 + 0.90 * lit) * (1 - 0.75 * against)` and `c = alb * (S * (nl * 1.25 + 0.10) + fill + ambient(up) * 0.35 * (0.5 + 0.5 * n.y))`, the mirror of the water around it with the scales' glint `(0.7 + 0.7 * sc.x)`, the sun's glints, and the approved eye. Scales are drawn on every fish, sized by `fine_` (pilchard 0.80, yellowfin 1.5, barracuda 1.5, bannerfish 1.2, the others 1.0) and weighted by `strong`. Each kind has its own marks: the amberjack's gold stripe and yellow rear, the trevally's scutes along the rear lateral line and black specks, the pilchard's row of dark spots and gill cover rays, the barracuda's chevrons and low blotches, the bannerfish's two black bands, eye bar and yellow rear, the yellowfin's golden band and pale belly lines; then a lateral line, scars, gill cover, cheek and jaw.
- **Light belongs to a place,** as approved: `lit = mix(0.30, 1.15, cover) * mix(0.42, 1.75, beam) * (0.70 + 0.60 * tone)` with `beam = smoothstep(0.55, 1.10, focus(c, 3.2))`, and the underside is dark, `c *= mix(0.30, 1.12, smoothstep(-1.0, 0.30, y))`.
- **Movement.** A fish's place is its path, plus milling, wander and surge of its own (`swim` = wander, milling, pectoral spread, tail stiffness), then moved out of up to four reaches. Its heading keeps `0.10 * size` of the path's direction and its pitch is held to 0.26 of its level speed, so a hunter never stands on its nose where the school turns. It banks and bends into turns and swims in bursts and glides, `gait = 0.40 + 0.60 * smoothstep(-0.3, 0.5, sin(0.43 t + 40 e.z) + 0.5 * sin(0.19 t + 17 e.x))`. The soft fins ripple, `0.012 * n.y * sin(1.6 * beat - 7 * n.x + 10 * e.x) * gait`; the tail's lobes trail the root, `0.030 * n.x^2 * sin(ph - 1.1) * stiffness * gait`; the pectorals open in turns and while gliding. Hunters keep half as much room again between them as the approved rows gave (`crowd` times 1.5).
- **Giving way.** `liveReaches` gives the fish up to four spheres, the manta's (radius 1.9), the turtle's (1.5) and each jellyfish's (1.25 times its size), as `shy0` to `shy3`. A fish inside one is moved straight out, from distance `r` to `r + 0.55 * R * k^2` with `k = 1 - r / R`.
- **Manta.** `makeRayLive`: two wing surfaces of 72 by 24 cells, a tail of 6 by 24 and two head fins of 16 by 12; the mesh carries `(u, v, part)` alone and `MANTA_VS` shapes it. The wings are pointed and swept back with a hollow rear edge and a thick body between them; they beat as a wave that runs out to the tips, `b = beat - 2.0 * s^1.3`, and the tips trail and curl; it glides between beats. `mantaPose`: the pass takes ages 16 to 54, `beat = 1.30 t + 0.5 * sin(0.23 t)`. Belly: white, shading to dark grey along the rear edge and the tips, with dark spots of two sizes behind the gills and round the middle, five curved gill slits a side with pale lips and a dark mouth; it is lit by where the skin faces, darkest where it faces straight down. Head fins: dark outside, white inside. The back, seen only at the wings' edges, is near black with pale shoulder bars.
- **Turtle.** `makeTurtleLive`: the shell's top (44 by 30), its underside (30 by 20), neck and head as one loft (20 by 18), each flipper as an upper and a lower skin so that it has thickness (front 22 by 8, hind 12 by 6), and a tail (6 by 8). `turtlePose`: it crosses during ages 40 to 140 and comes down past the eye so that its shell shows; a stroke takes the first 78 percent of each 4.4 s and it glides for the rest. The front flippers are long blades with a bend at the wrist that beat down and back with the leading edge turned down and come forward feathered; the hind ones are short rounded paddles that trail and steer; the head looks about and nods with the stroke. Shell: five plates down the middle, four a side and a ring of edge plates, each with soft grooves, rays from its middle and dark flecks. Head and flippers: dark plates, paler at their middles, set in paler skin, larger along a flipper's leading edge, cream underneath; a horn beak and a dark eye in a pale ring. The sun reaches it as moving dapple, `S *= mix(0.55, 2.3, smoothstep(0.50, 1.15, focus(W, 3.2)))`.
- **Jellyfish.** `makeJellyLive`: an outer and an inner bell skin (26 by 48 each) so that the jelly between them shows as thickness, a scalloped edge of 16 lobes, four frilled mouth arms (44 by 6) and 24 thin tentacles (36 cells) of lengths 1.5 to 2.6. The bell squeezes and opens every 3.9 s and the animal rises on the squeeze, `jellyLift`.
- Measured 2026-12-21 on the page's own script and shaders, replayed call for call on Mesa llvmpipe and not yet in a browser (§25 does that): at strength 0 the page equals the page before this change in every pixel at 38, 215, 290 and 390 seconds, and Silk, Aurora and Starfield at 38 seconds likewise; at strength 1, 7.6, 3.4, 4.3 and 5.8 percent of the pixels differ by more than 2 steps at those four times; a frame at 1920 x 1080 takes 651 ms against 521 ms at 38 s (manta, amberjack, trevally), 413 against 381 at 215 s and 360 against 358 at 390 s; the page still has 24 program names.
- Known limits, told to the operator before he accepted it: the animals still look drawn, not photographed; the manta is little changed from the first pass and the turtle only a little better, so neither yet meets "much improved" (§31); the turtle's scale lines are plain and its hind flippers flat (§31); the pilchard's tail shows no rays at its size (§28); the bannerfish's and the yellowfin's scales are finer and fainter than the approved fish's (§29); two hunters can still overlap now and then (§2); nothing was seen in a browser or on a graphics card (§25).

## Starfield

A flight between star clouds that eases in and out of warp every 46 seconds.

- `star`: three depths of stars, 7,000, 3,000 and 1,700, filling the view evenly at each depth. A star is a round-ended streak from where it was to where it is, dimmer as it lengthens. Boxes and square stars are the fault it replaced.
- Speed runs from 2.6 to 7.6 units a second; the view rolls and drifts.
- `clouds`: 60 steps through the 96 x 96 x 96 domain-warped nebula volume (large filamentary body, sheared medium flow warp, fine wispy ridges, crisp dust lanes), five more towards the light for the shadow, along a winding open passage. Each bank fades to a translucent outer veil where far stars show through and thickens into an opaque dark core; bright rose H-alpha rims face the light, cool blue reflection scatters across outer veils and flanks, and dark dust lanes cut across lit ridges. The nearest cloud starts 3.2 units away and is whole at 8; all are gone by 24.
- At least half the screen is open sky in every reference frame, and the stars stay the brightest thing.
- Far stars go behind clouds; near ones pass in front.

### The living star clouds

Imported 2026-12-21. After §12 the operator still asked for "Starfield (realistic clouds that don't look like cotton)" (2026-12-20). He saw the clouds below beside the approved ones as a before and after video, was told that a cloud passing very near still looks smooth and that the cost was not timed on a graphics card, and chose "Bring it in". They are in `design/screensavers.html` behind `starLive`, which is 0 until the painters draw them (`todo/01-savers/TODO-03-living-scenes.md` §33 to §36); `#living` or the L key shows them at 1, and at 0 the page draws the approved Starfield exactly. The pictures are in `docs/design-log/starfield-living/`.

- **Why.** The approved clouds are one soft dark lump after another with a flat rose puff on it, all lit by one light far away, with little fine detail, over a flat blue black sky. A real cloud between the stars is gas and dust around the stars that light it: gas that glows red where a hot star reaches it, dust that scatters a star's light blue, dark lanes of dust in front of the glow, and an edge that is torn into strands.
- **The flight is the approved one.** `starfieldLive(q, w, h, t, aspect, speed, dist, roll, cx, cy)` takes the approved `speed`, `dist`, `roll` and heading and draws the whole frame: the clouds into `q.half()`, the far sky, the stars and `finish(q, w, h, .34, 1.15)`. The three depths of stars, their streaks and the warp every 46 seconds are unchanged.
- **The volume.** `makeNebulaNoise` draws a tiling 128 x 128 x 128 RGBA8 volume once, with mip levels (`generateMipmap`), trilinear, on texture unit 6, by the second source of `cloudnoise`. `gn(p, m, s)` is gradient noise of period `m`: the gradient at a lattice corner is `vec3(hs(cell mod m + s) >> 8) / 8388608 - 1` (not made unit length), the fade is `f^3 (f (6 f - 15) + 10)`, and the sum is times 1.5. R, G and B are `clamp(0.5 + 0.62 * fb(p, 4, s))` for `s` = 1, 41 and 83, where `fb` adds four octaves, the period doubling and the weight halving from 0.5, the salt rising by 7. A is `clamp(1.06 * rm(p, 5, 131))`, where `rm` adds four octaves of `r = (1 - min(1, 1.6 * |gn|))^2` with the same weights, each octave after the first times `clamp(1.7 * r)` of the octave before, the salt rising by 5. `tools/nebula_volume.py` bakes the same volume without a graphics card.
- **A lookup is never finer than its step.** `vol(x, scale)` below reads the volume at `x` at the mip level `log2(max(1, 24 * ds * scale))`, where `ds` is the length of the step that reads it. This is what keeps the clouds still while the camera moves; without it they shimmer.
- **Where the clouds are.** Cloud space is the approved one: the eye is at `(0, 0, 0.16 * dist)` and `way(z) = (1.1 sin(0.16 z), 0.8 sin(0.21 z + 1))` is the passage. There is one cloud for every whole number `k`, 9 units apart. Its star `lamp(k)` is at `z = 9 (k + 0.5) + 3 (hk(k, 1) - 0.5)` and `xy = way(z) + (1.5 cos a, sin a) * (5.8 + 2.8 hk(k, 3))` with `a = 2 pi hk(k, 2)`, and has the strength `0.6 + 0.8 hk(k, 4)`. The cloud's size is `3.1 + 2.1 hk(k, 5)`, it scatters when `hk(k, 6) < 0.3` and glows otherwise, and `hk(k, 7)` is its hue. `bank(p) = 1 - |(p - star) / ((1.35, 1, 1.5) * size)|` is 1 at the star and 0 at the cloud's rim. `hk(k, s)` is the whole-number hash `n = k * 2654435761 + s * 40503; n ^= n >> 15; n *= 2246822519; n ^= n >> 13; n *= 3266489917; n ^= n >> 16`, then `(n >> 8) / 2^24`, in 32 bits without sign.
- **Shape.** At a point `p`, with `n = floor(p.z / 9 - 0.5)`, only the clouds `n` and `n + 1` count. `w1 = 6.5 * (vol(0.023 p + (0.13, 0.57, 0.31)).rgb - 0.5)` at mip level 0, `q = p + w1`, `room = smoothstep(2, 4.6, |(p.xy - way(p.z)) * (0.62, 1)|)`, `env` is the larger `bank(q)` of the two, `a = vol(q * (0.047, 0.063, 0.039) + (0.71, 0.23, 0.05), 0.05)`, and `base = max(0, (1.05 env + 3.4 (a.r - 0.5) + 1.2 (a.b - 0.5) - 0.30) * room)`, or 0 where `env < -0.6`.
- **Strands, a torn edge and lanes.** `q2 = q + 2.4 (a.gbr - 0.5)`, `b = vol(0.17 q2, 0.17)`, `d = vol(0.53 q2 + 0.35 (b.rgb - 0.5), 0.53)`, `fil = 0.74 (0.62 b.a + 0.38 d.a) + 0.54 vol(1.17 q2 + 0.22 (d.rgb - 0.5), 1.17).a`, and nearer than 11 units `fil` gains `0.55 (vol(3.3 q2 + 0.15 (d.gbr - 0.5), 3.3).a - 0.30) * (1 - smoothstep(5, 11, x))`. The edge is torn: `base -= 0.55 (1 - fil) * (1 - smoothstep(0, 0.55, base))`, and where that leaves nothing the step is empty. `lane = smoothstep(0.49, 0.58, vol(0.085 q2 + (0.5, 0.2, 0.8), 0.085).a + 0.20 (d.r - 0.5)) * smoothstep(0.04, 0.26, base)`.
- **Light.** The cloud that lights a point is the one with the larger `bank(p)` at the unwarped point. With `r2` the squared distance to its star and `L` the direction to it, three steps towards the star (`st` = 0.3, 0.6, 1.2) add `sh += body * st`, where `body` is `base` before the tearing at `u + w1`, read with the step `st`. `near = strength / (r2 + 1.2)`, `lit = near * (0.12 + 0.88 exp(-1.1 sh))`, then `lit = lit / (1 + 3.6 lit)` so that the heart of a cloud never burns out white. `soft = base * (0.55 + 0.9 a.g)` and `strand = max(fil, 0)^3`.
- **A cloud that scatters.** `e = mix((0.30, 0.50, 1), (0.52, 0.66, 1), hue) * (0.16 soft + 6.5 strand * base) * (lit + 0.006) * 1.45` and `tau = 0.28 soft + 5 lane * base`.
- **A cloud that glows.** `glow = (0.54 soft^2 + 7 strand * base) * (0.010 + 2.3 lit)`, `hot = smoothstep(0.16, 0.95, near)`, `ha = mix((1, 0.15, 0.30), (1, 0.27, 0.17), hue)`, `e = mix(ha, 0.74 ha + 0.46 (0.25, 0.82, 0.80), hot) * (glow + 4.4 lane (1 - lane) * base * lit) + 0.30 (0.30, 0.48, 1) * lane * lit` and `tau = 0.24 soft + 5.5 lane * base`: red hydrogen, a paler and greener heart by the star, and a bright edge on the dust that faces it.
- **The march.** `x` starts at `3 + 0.05 ign(pixel)`, a step is `ds = 0.05 + 0.011 x`, there are at most 128, and the ray ends past 24 units or when `T < 0.012`. Where both clouds' unwarped `bank(p)` are under -1.75 the ray strides `3.2 ds` and reads nothing. `zfade = smoothstep(3.6, 9.5, x) * (1 - smoothstep(15, 24, x))`, `sum += T * e * zfade * exp(-0.045 x) * 2.1 ds`, `T *= exp(-tau * zfade * ds)`. The layer is `(sum, T)` at half the frame's size, as the approved clouds are.
- **The stars inside.** The four clouds from `floor(eye.z / 9 - 0.5)` show their star and three young stars beside it, drawn in the cloud layer so that gas in front dims them. For a star at distance `t` along the ray and `m` off it: `f = smoothstep(3.2, 7, t) * (1 - smoothstep(16, 24, t))`, `w = t * max(0.0022, 1.3 / rows)` with `rows` the layer's height, `c0 = 22 (0.0022 t / w)^2`, and its light is `exp(-m^2 / w^2) * c0 + 0.0009 / (m^2 + 0.0006 t^2)`. The young stars are at the star plus `2.4 * ((hk(k, 10 + 3j), hk(k, 11 + 3j), hk(k, 12 + 3j)) - 0.5)` for `j` = 0, 1, 2, with the weight `0.10 + 0.22 hk(k, 20 + j)` and the light `exp(-n^2 / (0.7 w^2)) * c0 + 0.0004 / (n^2 + 0.0006 t^2)`. The four lights are added, times the strength and `f`, in the colour `(0.80, 0.90, 1)` and times the `T` of the moment the ray passes `t`, or the last `T` if the ray ended first. `w` never under a pixel of the layer keeps them round at every size: square stars are the fault the approved stars replaced.
- **The far sky.** The second source of `cloudmix` reads the layer with a 3 x 3 tent, 0.75 of a layer pixel apart, weights `(2 - |x|)(2 - |y|) / 16`. With the approved `p`, `ba = 1.2 (p.y + 0.34 p.x)`, `band = exp(-ba^2)`, `along = p.x - 0.34 p.y`, `rift = 1 - 0.72 smoothstep(0.34, 0.62, fbm((1.1 along, 2.6 ba + 3) + 7)) * exp(-2.2 ba^2)`, `knots = fbm(3.1 (along, ba) + 11)` and `grain = fbm(9 p + 3)`, the sky is `(0.0007, 0.0010, 0.0034) + band * rift * ((0.0060, 0.0058, 0.0075) * (0.30 + 1.1 knots) + (0.0050, 0.0042, 0.0036) * grain * knots)` and the frame is `layer.rgb + layer.a * sky`: a darker sky with a band of far stars and a rift of dust across it.
- **Stars behind dust.** The second source of `star` keeps the approved vertex stage. With `T = mix(1, layer.a, deep)` a star's light is times `T * (1, mix(0.72, 1, T), mix(0.45, 1, T))`: far stars dim and redden behind a cloud, near ones pass in front as before.
- **Stars lead.** His earlier word holds: "The clouds are too much and overwhelming." Over 60 frames a minute apart (0 to 3540 seconds, 480 x 270) the share of the layer with `T > 0.90` was never under 0.68 and 0.86 on average, against the half that §12 demands, and no cloud's gas is as bright as a star.
- **Measured** 2026-12-21 on the page's own script and shaders, replayed call for call on Mesa llvmpipe and not yet in a browser (§33 does that). At strength 0 the page equals the approved Starfield with no pixel different at 1920 x 1080 at 3, 38, 140 and 260 seconds. At strength 1, at 960 x 540 at 3, 38 and 140 seconds, 99.3, 98.9 and 98.1 percent of the pixels differ from the approved frame by more than 2 steps (the sky itself is darker), with a mean of 13.9, 12.3 and 12.8 steps. A frame at 1920 x 1080 took 716, 761 and 673 ms against the approved 240, 267 and 269 ms: 2.5 to 3.0 times. Over three frames 1/60 second apart the cloud layer's second difference is 0.8 to 1.0 of a step on average and under 5 for 99 percent of its pixels (measured at 3, 688 and 3300 seconds at 1920 x 1080). The volume of `tools/nebula_volume.py` is within one step of the page's on every value, and differs at all on 0.001 percent of them.
- **Known limits.** A cloud nearer than about 8 units looks smooth: its strands are broad at that distance and its folds even in tone (§36 has the measure). The cost is 2.5 to 3 times the approved clouds' in software and is not timed on any graphics card (§35). The stars inside the clouds are drawn at half size and are softer than the other stars. It has not been seen in a browser, and neither painter draws it yet.

## Glyphfall

Signs fall in columns, with a fainter, smaller, slower layer behind.

- Program `rain`. A cell is `max(8, min(width / 26, height / 37))` pixels high and 0.84 of that wide. The layer behind is 0.56 of the size, 0.62 of the speed and 0.085 of the light.
- 64 signs: 46 katakana, mirrored, then `012345678901234567` in Cobalt Mono Bold, so a digit up to 7 is twice as likely as 8 or 9.
- The head is near white with a glow in the chosen colour, the cell it just left cools over one step, and the tail fades with its length.
- The colour is the person's choice; the default is `#248CFF`.

### The living rain

Imported 2026-12-21. The operator approved Glyphfall as it is, and on 2026-12-20 asked for the planner's "own enhancements, fixes, and improvements" on every saver. He saw the rain below beside the approved rain as a before and after video, was told that the change is small in a wide view and clearer up close, that it was not seen in a browser or on a graphics card and that the shared run of signs of `todo/01-savers/TODO-03-living-scenes.md` §10 is not in it, and chose "Bring it in". It is in `design/screensavers.html` behind `glyphLive`, which is 0 until the painters draw it (§37 to §39 of that file): `#living` in the address or the L key sets it to 1, and at 0 the page draws the approved rain with no pixel different.

- **Why.** In the approved rain a head is one white sign that switches on, and the sign it left cools in one step. A gap in a tail switches off. Behind a tail the screen is black at once. There are two flat sheets, and it rains at one strength for ever.
- **What stays.** The program name `rain` (its second source `RAIN_FS` is compiled through `variant`), the cell (`unit` high, 0.84 of that wide), the 64 signs and their atlas, `mixer` and `h4`, the column's values `a`, `b`, `grp` and `s`, `rows`, `dur`, the speed `6 + 8 a.y` cells a second, `head`, `tip`, `cyc`, `age`, the sign of a settled cell, the gaps `s.z < 0.066`, `energy`, the approved back sheet's size, speed, light and offset, the person's colour `rgb`, and `finish(q, w, h, .30, 1.35)`. A head of the front sheet is in the same cell at the same moment as in the approved rain, wherever the shower lets its run fall.
- **Three sheets.** `rain(px, un, salt, rate, soft, white)` is one sheet, and the frame adds three: the far sheet `0.038 * rain(p + (1.7 unit + 0.70 sway, 0), 0.40 unit, 13, 0.45, 1.3, 0.35)`, the approved back sheet `0.085 * rain(p + (0.3 unit + 0.42 sway, 0), 0.56 unit, 7, 0.62, 1.1, 0.5)` and the approved front sheet `rain(p, unit, 1, 1, 1, 1)`, where `p` is the pixel counted from the top left. `sway = unit * (0.9 sin(0.071 t) + 0.5 sin(0.043 t + 2))`: the two sheets behind drift sideways behind the front one, which stands still, at no more than 0.06 of a front cell a second.
- **The background.** `0.0012 rgb + (0.0002, 0.0003, 0.0006)`, so the dark takes the chosen colour and not always blue.
- **Showers.** `wave(p)` is value noise of `h4(...).x` on whole numbers with the fade `f^2 (3 - 2 f)`. `shower(x, at) = 0.6 + 0.6 smoothstep(0.17, 0.69, n)` with `n = 0.65 wave(1.5 x + 0.011 at + 40, 0.019 at + 40) + 0.35 wave(3.7 x - 0.015 at + 90, 0.037 at + 70)`: 1 is the approved strength, 0.6 the thinnest and 1.2 the heaviest. A run reads it once, as `wet`, at `x = (cell.x + 0.5) * 0.84 un / height` (its place in screen heights) and `at = dur * (cyc - a.x) / v` (the second its head entered at the top, with `v = (6 + 8 a.y) * rate`), and keeps that value for its whole fall, so nothing changes under the eye. The run is not drawn when `grp.x > wet`. Its length is `span = min(dur - 6, (12 + floor((0.73 grp.w + 0.27 a.z) * min(rows, 39))) * max(1, wet))`.
- **A cell's time.** `x = age + tip` is how many cells ago the head arrived, and `rem = span - x` how much of the tail is still to pass.
- **The sign.** As approved, `turns = 9 (b.x s.y)^3`, `u = (t + 9 s.w) * turns` and `turn = floor(u)`; new is `since = (u - turn) / max(turns, 0.0001)`, the seconds since the sign last changed. A head tries signs as it lands: `trial = 1 + floor(5.5 tip)` while `age < 0.5` and `tip < 0.55`, and 0 otherwise. The sign is `k = floor(64 * h4(cell.y + 13 cyc + salt, 3 cell.x + turn + 57 trial).x)`, which is the approved sign whenever `trial` is 0.
- **Ink and halo.** `ink` is the atlas read as approved, with both gradients of `textureGrad` equal to `soft / un / 8` and the place in the cell held between `0.01 + 0.5 soft / un` and `0.99 - 0.5 soft / un`. `halo` is the atlas at mip level 3.7 (`textureLod`), with the place in the cell held between 0.07 and 0.93.
- **Light.** `deep = rgb * rgb / max(r, g, b, 0.001)`. `energy` is the approved one. `level = min(1, rem / 5) * (0.36 + 0.64 rem / span) + 0.027 (1 - min(1, rem / 5))`. `hot = exp(-0.9 x) * smoothstep(0, 0.3, x)`: the sign is struck, glows white and cools over the next cells. `flare = 0.8 exp(-7 since) / (1 + 0.6 turns)` where `x > 1.5` and `since < 1`, and 0 otherwise: a sign that changes in the tail flares. The colour is `mix(deep, rgb, min(1, 2.5 rem / span + flare))`, so the tail keeps the person's colour and deepens only over its last two fifths, then mixed towards white by `min(0.9, (0.8 hot + 0.35 flare) * white + pale)`, with `pale = 0.14` in the front sheet where `s.w > 0.95` and 0 elsewhere. The cell's light is that colour times `ink * (energy * level * (1 + 1.3 flare) + 3 hot) + halo * (0.16 energy * level + 0.12 hot + 0.25 flare)`.
- **Gaps.** A gap cell is lit like any other while the head passes, times `1 - smoothstep(1.5, 4.5, x)`, and is dark from `x = 4.5` on. It has no afterimage.
- **Afterimage.** Once the tail has gone (`rem < 0`) any other cell keeps `deep * ink * 0.027 * exp(rem / 8) * (1 - smoothstep(30, 40, -rem))` and nothing below `rem = -40`.
- **Shafts.** Each column of the front sheet throws a faint light on the air beside it. `shaft(col, row, un, salt)` takes the column's `a`, `b`, `dur` and `v = 6 + 8 a.y`, then `r = a.x dur + t v - row`, `cyc = floor(r / dur)`, `x = r - dur cyc`, the same `wet` test and `span` as above, and is 0 where the run is not drawn or `rem < 0`, and otherwise `((0.78 + 0.22 b.y)(0.72 + 0.28 grp.y) min(1, rem / 5)(0.36 + 0.64 rem / span) + 2.2 exp(-0.5 x)) * smoothstep(0, 1.5, x)`. With `q = p / (0.84 unit, unit)`, `col = floor(q.x)` and `fx = q.x - col - 0.5`, the frame adds `0.010 rgb * mist`, where `mist` sums `exp(-((fx - k) / 0.62)^2) * shaft(col + k, q.y - 0.5, unit, 1)` over `k` = -1, 0 and 1.
- **Measured** on Mesa llvmpipe, in `docs/design-log.md`. With `glyphLive` 0 no pixel differs from the approved rain. At 1, at 960 x 540, 70.1, 78.8 and 67.7 percent of the pixels are more than 2 steps from the approved frame at 3, 38 and 140 seconds and 41.8, 48.4 and 36.7 percent more than 8. Over 100 moments 7 seconds apart the showers move the lit share of the screen between 0.82 and 1.18 of the same rain at one strength, 1.02 on average. A frame costs about twice the approved one.
- **Known limits.** In a wide view the change is small: it shows up close and in motion. It was drawn only by Mesa llvmpipe from the page's own script, never in a browser or on a graphics card. Two neighbouring columns sharing a run of signs (§10) is not designed in the page. The far sheets move under the front one by fractions of a pixel a frame, which a painter without filtering would show as shimmer.

## Clock

A copper-rimmed midnight dial and the time in figures drift together over a dark field.

- `clock`: the dial is 0.262 of the shorter side when wide and 0.249 when tall, where the figures go below it.
- Follow the page trajectory except when the stacked 12-hour display would clip AM or PM. Reserve 0.59 dial radii below the figures' centre at the lowest point. If the page leaves less room, reduce vertical travel just enough to fit at that point (sine factor 0.92), scaling the entire excursion from its original anchor. Keep phase, horizontal motion, wide layouts and 24-hour motion unchanged.
- Faceted hands with shadows: the facet turned to the upper left is bright. The second hand sweeps.
- Selenium UI Light and Semibold. Date as `THU 17 DEC`. Figures in 24 hours, or 12 hours with AM or PM below.
- It tells the right time always: paused, with animation turned off, after sleep, and when the clock is changed.

## Settings

Each saver opens its own window from the system's Settings button, and from the screen saver selector in Impossible OS.

| Saver | Setting | Control | Default |
| --- | --- | --- | --- |
| Glyphfall | Colour, with Reset | Colour picker and button | `#248CFF` |
| Clock | 24-hour clock | Toggle switch | The system's own format |
| Silk, Aurora, Drift, Starfield | None: the window says so and shows the saver | None | None |

- The window is the Impossible SDK's Windows 11 window with its title bar, and every control is Impossible UI's: no control is drawn here.
- A live picture of the saver fills the top at 16 to 9, and a change shows in it at once.
- OK keeps the change, Cancel and Escape bring back what was there. Every control is reached and worked by keyboard, has a name for assistive technology and is right in light, dark and high contrast.

The review page's cards, decisions, Pause, Export and version number belong to the page and are not built.

## Pixel acceptance

Run `python3 design/check_preview.py`. It draws 22 states of the page at 960 x 540 with Chromium's software renderer and compares them with `frames/`. The program proves itself with `--candidate DIR`, a folder of its own frames under the same names, and `--savers` names the savers it already draws.

States: each saver at 3, 38 and 140 seconds, Drift at 345 and 490 seconds (so every one of Drift's nine kinds appears in at least one reference state), Glyphfall in `#3DDC84`, and Clock in 12 hours. Clock's time is 10:08:36 on 17 December 2026.

**What counts as equal.** Two correct graphics cards do not give the same bytes: the same page, drawn by an RTX 2060 and by the software renderer, differs a little, mostly where edges are smoothed. `LIMITS` in the checker is that measured difference with half as much again for another card, and nothing looser. It is a share of pixels more than 2, 8 and 24 steps of 255 away, and a mean. Every run first proves that a picture moved by one pixel, dimmed by a third, or taken from another moment is refused.

- Never raise a limit to make a frame pass. A limit changes only with a measurement from two correct renderers, recorded here.
- Never compare a program's frame with another of its own frames as proof of the design.
- At 1920 x 1080 and 3840 x 2160, draw the reference with `--size` and `--out`, compare with `--frames`, and use the same limits; they were checked at 1920 x 1080 with one state of each saver. Those frames are not committed.
- The CPU painters of Silk, Glyphfall and Clock are held to `LIMITS`. Those of Aurora, Drift and Starfield are not. Their sections state the measure: the same state, the same composition, and the same average light in each of 16 x 9 tiles within 12 steps of 255.

Measured 2026-12-17, the worst of each saver's states, RTX 2060 against the software renderer. The limit is one and a half times that, and never below the smallest step that can be told. Starfield's 2026-12-17 §12 cloud revision, Aurora's 2026-12-17 §13 mountain revision, and Drift's 2026-12-17 §14 species revision kept `LIMITS` unchanged (not raised); hardware-vs-software re-measurement on a GPU host is verified when `D01 T02 §7` (Starfield), `D01 T02 §9` (Aurora), and `D01 T02 §14` (Drift, 1080p and 4K) run on a GPU host.

| Saver | Over 2, % | Over 8, % | Over 24, % | Mean, steps |
| --- | --- | --- | --- | --- |
| Silk | 0.038 | 0.000 | 0.000 | 0.106 |
| Aurora | 0.378 | 0.028 | 0.003 | 0.290 |
| Drift | 1.432 | 0.563 | 0.100 | 0.379 |
| Starfield | 2.177 | 0.369 | 0.068 | 0.394 |
| Glyphfall | 2.916 | 0.576 | 0.214 | 0.739 |
| Clock | 1.493 | 0.688 | 0.219 | 0.829 |

## Changing the design

1. Change `screensavers.html`, look at it, and have the operator approve a change to an approved saver's look.
2. Run `python3 design/check_preview.py --write`, then look at every frame that changed.
3. Measure the limits again on a graphics card and on the software renderer, and correct the table above and `LIMITS` together.
4. Correct this file in the same commit, name the sections it reopens, and put old and new side by side in `docs/design-log.md`.

A section of the plan that carries the operator's own words may change the page without asking again. The operator sees the result in `docs/design-log.md` and at the end (`todo/01-savers/TODO-04-release.md` §5), and a remark there becomes a section.

A section that improves a saver (`todo/01-savers/TODO-03-living-scenes.md`) adds motion or light to this design. It keeps the composition, the palette and the operator's words above, and it keeps the reference state drawable, so that the frames here still prove the painter.

## Licences

Everything drawn is original. Embedded: Selenium UI and Cobalt Mono (SIL Open Font License 1.1) and a katakana subset of Droid Sans Fallback (Apache License 2.0). Their notices are inside `screensavers.html` and travel with every program that embeds them.
