# Screensavers design contract

[Interactive design](screensavers.html) · [Reference frames](frames/) · [Checker](check_preview.py)

This is the contract between the design and the programs. `screensavers.html` draws the six savers; this file says what in it is binding, what is free, and how a native frame is proved equal. Where the page and this file disagree, the page's picture wins and this file is corrected in the same commit. Imported 2026-12-17 from the operator's design round 14.

## What is decided

| Saver | Standing on 2026-12-17 | Binding |
| --- | --- | --- |
| Silk | Approved; living Silk accepted 2026-12-20, second look 2026-12-22 | Picture and motion |
| Glyphfall | Approved, colour `#248CFF`; living rain accepted 2026-12-21 | Picture and motion |
| Clock | Approved; living clock accepted 2026-12-21, second look 2026-12-22 | Picture and motion |
| Aurora | Import baseline; winter land accepted 2026-12-20, second look 2026-12-22 | Picture and motion |
| Starfield | Import baseline; living clouds accepted 2026-12-21, second look 2026-12-22 | Picture and motion |
| Drift | Import baseline; the dive accepted 2026-12-22 | Picture and motion |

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
- Drift: "pay special attention to drift (every fish, movement, and realism)" (2026-12-20), and "the fin rendering is still incorrect, and it looks like some fish got a texture downgrade. Also, it should look like the real fish it is imitating. The Mantar and Turtle still can be much improved." (2026-12-21). Answered by "The dive" below; what may still be short of these words is checked and built in `todo/01-savers/TODO-05-drift-dive.md` §4 to §7.
- Drift: not all kinds at once, "always something new when you look at the screen", no "transitions" between scenes but "the camera move into a scene", "scenes should never be the same" (2026-12-22). Answered in the design by "The dive" below, which he approved before the last three were in it; the painters are still to be done: `todo/01-savers/TODO-05-drift-dive.md`.
- All six: "during implementation, all the savers should go through several detail and movement-enhancement passes." "The passes should leave it looking better." (2026-12-21). "Enhancement passes" below is the rule.
- Drift: "I do not like the corel reef and the turtle has strange glowing flippers", then "the reef looks bad. The movement of the fish in drift are not realistic and the turtle's flippers seems detached and moving throug hthe turtle", and "the glowing tips of the back flippers" (2026-12-22). Said of the second look's Drift. "The dive" below, reef included, took its place and he approved it on 2026-12-23. No flipper may stand off the body, pass through it or glow, and no fish may swim against its own heading: `todo/01-savers/TODO-05-drift-dive.md` §5 and §6 check both.
- Glyphfall: "do not add the shapes" (2026-12-22). No pictures or shapes in the rain.
- Clock: "what does the moon show and why does it never change" (2026-12-22). It shows tonight's phase. The operator chose to keep it, and a check must show it change from day to day.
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
- **At least three passes.** Each pass improves detail, movement or both, and must leave the saver visibly better than the pass before it, shown by close-ups of the same place at the same saver time before and after. A pass that only holds the line does not count as one of the three, and none of the three is let go: it is tried again until it counts. Nothing may get worse: that is the floor, not the aim.
- **Up to five more.** If clear gaps remain after the third pass, the passes go on until the gaps are closed, for at most five more. Each extra pass names the gaps it closes and shows them closed.
- **Then filed.** A gap still open after the fifth extra pass is filed by the runner through the `add-todo` skill, the way this repository files any work it does not finish: the saver, the gap, the close-ups and what was tried. The runner does not wait for the operator, and does not call the saver done.
- **Not a review pass.** These passes are separate from the review schedule of `.conclave/reviewers.toml`: they are none of its plan review, round, completion and reconciliation, they are not written in a section's findings file, and they do not count toward `pass_cap`. They are still judged by the pinned reviewer, the one reviewer that file's `[routes]` names for the writer, checked with `python3 scripts/review_pin.py --check`.
- **A suggested order, not the operator's.** Pass 1 detail, pass 2 movement, pass 3 the whole picture on a real screen. He was offered this split and has not answered it, so a pass may take another subject where the saver needs it.
- `todo/01-savers/TODO-03-living-scenes.md` §32 builds what runs the passes and keeps their record.

### Small improvements by the runner

The operator, 2026-12-22, after the plan for the dive was written: "The runner itself should also be able to make small improvements." It holds for all six savers. A session that builds or checks a saver may make one without asking and without a section for it. His words give the right; the limits below were written with it so that a picture he approved stays the one he approved.

- **What is small.** One thing the eye can point at, made nearer to its source or smoother: a marking, a fin's edge, a stroke's timing, how light lies on one kind, a colony's spread, a fault seen up close. It fits one commit with no other change in it, named `improve: <saver>, <what>`.
- **What it may not touch.** The composition, the palette, which kinds there are and how many are seen at once, the pace and its bounds, "no transitions", "scenes should never be the same", the operator's other words, the reference states' times, the approved picture at strength 0, a limit of "Pixel acceptance", the "Speed" target, settings, and the "Our own art" rule. A change that needs any of these is not small.
- **How.** The page first, then both painters where they already draw that part, then the reference frames that changed, written with `--write` and looked at. Before and after, the same place at the same saver time, go in `docs/design-log.md` with one sentence on why.
- **Who judges.** The pinned reviewer sees the pair without being told which is new. Called better, and nothing else worse, it stays. Anything else, and it is reverted the same day and the entry says so.
- **How many.** At most two in a section, and never in place of the section's own work: a section is not done because it was improved. They do not count as enhancement passes. A seam between parts of the dive's reef is taken out wherever it is seen and does not count towards the two.
- **Larger ideas** are filed through the `add-todo` skill with a picture of what is wrong, not built and not brought to him.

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
- Measured 2026-12-20 on the page's shader, drawn by Mesa llvmpipe (browser measurements in `docs/design-log.md`, §17): strength 0 differs from the shader before it in under 0.003 percent of pixels by one step at 960 x 540, 1920 x 1080 and 3840 x 2160 and passes the three approved frames inside `LIMITS`; at strength 1 over ten minutes the mean of each of 16 x 9 tiles stays within 5.1 steps of the approved picture's, the blue channel is at 255 in 0.45 percent of pixels (0.43 approved), and no quarter of the screen changes by more than 0.12 steps between two frames at 60 a second.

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
- Proved in Firefox and Chromium on 2026-12-23 (§21, `tests/test_aurora_winter.py`; numbers in `docs/design-log.md`, "Winter mountains for Aurora"). Measured 2026-12-20 on the page's own script and shaders, replayed call for call on Mesa llvmpipe: at strength 0 the page equals the page before this change in every pixel at 3, 38 and 140 seconds, and Silk, Drift and Starfield at 38 seconds likewise; the near edge of the height map falls from 0.83 to 0.014; the water's mean step between neighbours falls from 5.82 to 2.85 steps; the first picture at 3840 x 2160 takes 21.4 s against 17.0 s, both with the height map already built, a later frame 0.95 s against 0.91 s and 3.45 s against 3.63 s.
- Known limits, told to the operator before he accepted it: up close the edge between snow and rock is drawn in soft blots, and at 3840 x 2160 the near snow is a little soft, because the 2048 map holds nothing finer than 0.03 (§24); a screen taller than it is wide shows the left mountain alone, as the approved picture does.

## Drift

The approved sea, which the page draws at `driftLive` 0 and which goes on proving the painters; the saver itself becomes "The dive" below. A live sea from twelve metres down: the sun through moving water, shafts, and a rotating cast of nine kinds of sea life chosen by the minute (3 kinds scheduled per minute, 3 to 5 visible kinds over any rolling two-minute window, never all 9 in one frame), all defined in one unified `KINDS` table. Drift has no logo (operator, 2026-12-17).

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

### The dive

Imported 2026-12-22. It takes the place of the living sea life of 2026-12-21, whose fish, manta, turtle and jellyfish are gone from the page but for the manta's and the jellyfish's shapes. The operator asked on 2026-12-22 for "a few more fish types/species, som sharks, and a few surprises", for new and old kinds "as close to the original as possible, including textures, proportions", with movement and environment studied; said "Not all species should be shown at once. This is a Screensaver, so there should always be something new when you look at the screen", "The turtle I think needs the most work", "Try and make the reef as realistic as possible", "And sea plants and life on the reef. Coral and sea anneonomies, clown fish, and fish in-between the rocks. But make it high quality and as realistic as possible"; saw two before and after videos and said "I approve. So fix the glow and the rock first." With the same words he set the rule of this section: "is it possible for the Screensaver not to have "transitions" between scenes. But to have the camera move into a scene. Also, scenes should never be the same".

The page draws the dive when `driftLive` is 1 (open the page with `#living`, or press L) and the approved sea alone when it is 0, which it is until the painters draw the dive (`todo/01-savers/TODO-05-drift-dive.md`). It needs a half-float colour target (`HDR` in the page); without one the page draws the approved sea. `driftSeed` is the run's seed (12345, or `#seed=N`), and `driftMood` holds one mood for a picture to be compared ('' lets the day go by). The page's text is the exact source; what follows is what a painter must keep, and where to read it.

**The rules that are his.**

- One swim, never a cut and never a fade: no picture is ever a mix of two scenes, and the viewer's place, heading and height are continuous to their second derivative but for the bounds below.
- The viewer moves into each place: it comes out of the haze, is entered, and is left behind in the haze.
- No two places are the same: a place is dealt from the run's seed and its own number, and each start of the saver takes a new seed.
- Never all kinds at once: at a place at most two kinds at home and one visitor, and at most one school on the way between two places.
- Realistic: each kind can be named as its animal, in shape, skin, proportion and movement.
- Slow: "do you think maybe the camera should be slower" (2026-12-22, on the first film of the swim). The way takes about half the speed it had, and the bounds below hold it there.
- No seams: "the reef parts seem to have a slight" black "seam where it meets" (the same day). Where two parts of the reef meet there is a soft groove and never a line. The seams found so far are out of the page; for any that are left he said: "Let the runner do it while building."

**Where things are.** Metres and seconds; x runs along the reef, y up with the surface at 0, z towards the viewer, the reef at negative z.

| Page source | What it makes |
| --- | --- |
| `chance`, `dealt`, `chapterOrder`, `sceneOf` | the deal: which place, who is home, who visits, the rock's numbers |
| `glideTo`, `viewIn`, `diveAt`, `diveCam` | the viewer's way |
| `formsAt`, `inSight` | the rock's numbers near the viewer, and the places drawn |
| `MOODS`, `moodAt`, `toneAt`, `dayAt` | the light of the hour |
| `CAST`, `makeCast` | nineteen animals from outlines |
| `CAST_FLEX`, `SCHOOL_VS`, `SINGLE_VS`, `CAST_FS` | their swimming and their skins |
| `SCHOOLS`, `VISITS`, `poseOn`, `rolled` | what each does |
| `REEF`, `GROUND_FS`, `LAND_VS`, `LAND_FS`, `SKIN`, `REEFLIGHT` | the reef's rock |
| `makeCorals`, `SPOT_VS`, `CORAL_VS`, `CORAL_FS` | the colonies on it |
| `makeTiny`, `TINY_VS`, `TINY_FS` | small fish over the coral |
| `GROWS`, `outcropPlan`, `GLAND_VS`, `GLAND_FS` | gardens, pinnacles and meadows |
| `makeGardenShapes`, `PLACED_VS`, `PLACED_FS`, `gardenLife` | what grows and lives there |
| `makeTurtleCast`, `TURTLE_VS`, `TURTLE_FS`, `turtleCast` | the green turtle |
| `makeRayLive`, `MANTA_VS`, `MANTA_FS`, `mantaCast` | the reef manta |
| `makeJellyLive`, `JELLY_VS`, `JELLY_FS`, `jellyPose` | the sea nettles |
| `BUBBLE_VS`, `BUBBLE_FS`, `dolphinBreath` | the dolphins' breath |
| `DIVE_WATER_FS`, `DIVE_SHAFTS_FS`, `DIVE_SPECKS_VS`, `DIVE_LIT` | the water, its light and its specks |
| `drawCast`, `drawReef`, `drawGarden`, `castProgram` | the order of drawing |

- **The deal.** `chance(a, b)` is whole-number: `n = (a * 1597334677) ^ (b * 3812015801) ^ ((seed - 12345) * 668265263)`, then `n = (n ^ n >> 15) * 2246822519`, `n ^= n >> 13`, `n *= 3266489917`, and `(n ^ n >> 16) / 2^32`, all in unsigned 32 bits. `dealt(deck, n, salt)` shuffles a deck once a round by sorting on `chance(round * 64 + i, salt)`, round 0 included, and gives card `n`; a card that would come twice running across two rounds goes to the back of its round.
- **Places.** `LEG` 160 s, `SPACE` 75 m, `PLACES` 24 to a chapter of 1,800 m. A chapter begins and ends with `blue`; the 22 between are dealt from `HABITATS` (garden 5, slope 4, wall 3, canyon 3, pinnacle 3, meadow 2, blue 2) so that no kind of place comes twice running but the two blues where chapters meet. The run's first place is the second of its chapter, and its middle is at `FIRST` 26 s; place `k` has its middle at `26 + 160 k`. A chapter lasts 64 minutes. Its homes and its visitor are dealt from `HOMES` and `GUESTS` by how many places of that kind came before (`chapterCast`); a card that was seen in the place before is passed over for the next in its deck, across the chapter's seam too, so that no kind is met in two places running; a second home comes in 42 of 100; `quiet` means no visitor. `way` is the school on the swim to the next place, 78 in 100.
- **Why a chapter is 1,800 m.** At its end x starts again at 0 (`base`), so that numbers stay small enough for 32-bit floats. The wave map repeats every 18 m, its turned copies every 900 m (this is why `DIVE_WATER_FS` reads one at 0.30 where the approved water has 0.31), and the specks' box every 22.5 m, so nothing moves on the screen when it happens; the reef is out of sight there, because both sides are blue.
- **The viewer.** `viewIn(place, s)` gives place and target for a slow move of its own in each kind of place, `s` seconds from its middle and settling towards 70 s on either side (`soft`), so that a slow stay never adds up to a long way: close round an anemone with its clownfish, looking down on it by at most about 26 degrees, round a pinnacle, along a canyon's floor, up the foot of a wall, low over the grass, along a slope, up towards the surface in the blue. `diveAt` melts the moves of two neighbours into one swim: `glideTo` (a speed that rises over the first 30 percent, holds, and falls over the last 30) over `TRAVEL` 112 s for the place, and a longer, softer one that starts 20 s earlier for the target, so that the viewer looks ahead before it goes and has turned to a place when it gets there. On the way it swings out by up to 1.6 m and rises or dips. Over an outcrop it is lifted, softly, to stay clear. `diveCam` adds a lean into turns of at most 0.07 rad.
- **Bounds of the way**, held by `node tools/check_dive_route.mjs`: at most 1.3 m/s, 0.5 m/s² and 6 degrees a second; at least 0.9 m from any outcrop, and in front of the wall even where its relief stands at its highest (2.2 m on rock, a quarter of that on sand); 2,000 places in a row all different. Measured on seeds 12345, 7, 99 and 2026 over 150 minutes each: 1.14 m/s, 0.20 m/s², 4.86 degrees a second, 1.18 m, and 0.23 m to spare before the highest relief at worst.
- **End of sight.** Everything fades into the water between 46 and 62 m (`SIGHT` 62) and below 19 m of depth to nothing at 40 m, with the shafts' glow rising to full in the same span, so that no edge of the world is ever seen and nothing pops in or out. Places within `SIGHT + 44` m are drawn, an animal within `SIGHT` plus 0.6 of its length.
- **Rock.** A sheet of 280 x 150 cells, 128 m long, that slides with the viewer in whole cells: up the wall from 19 m below the crest, over it and 34 m back. Its large shape is `wall`, sines times the numbers of `FORMS` melted between places (`formAt`): how much reef, how high the crest, how near, how deep the grooves, a knoll, and sand. A canyon has a second sheet facing the first (`wallSide` -1). Relief comes from one baked tile of 1024 x 1024 (`GROUND_FS`: height, colony, how far inside it, large noise), read from the three axes and melted by the slope (`relief`, `facing`, `planeAt`), so that it is never drawn out on a cliff: this is the cure for the smeared rock he was told of. The painter reads the mounds as they were raised (`Mound`) and the fine marks as the raised face lies (`Fine`), each from its two strongest axes with shares that reach nothing where an axis drops out (`pair`), and colours once from what was gathered (`skinAll`). Every reading of a tile there is a `textureGrad` with the slopes of the unbroken position: with the slopes a card works out by itself, the smallest copy of the tile is read along every line where the axis changes, and that is the dotted black seam he saw. The tile has a groove between two heads that meet, and cups fade at a head's edge (`rim`). Where the ground is sand the front rises as a slope and not as a step.
- **What grows.** Six colonies in `reef.corals`: 170 tables, 330 staghorns, 126 fans, 32 barrel sponges, 190 whips, 300 lettuce corals, on a belt of 124 m that repeats round the viewer. Where each stands is worked out once a frame per colony into a table of 512 x 24 half floats (`SPOT_VS`), never per point. Soft kinds lean in a swell of about seven seconds. 870 small orange, blue and dark fish hang over the coral and draw in to it when something large passes (`alarm`).
- **Outcrops.** `outcropPlan` lays out the groups of `GROWS` (33 for a garden, 24 for a pinnacle, 7 for a meadow) by a whole-number generator from the place's number: a garden (three large anemones, five species' worth of coral, clams, sponges, weed), a pinnacle, a meadow of 320 tufts of grass on rippled sand. The garden's and the meadow's back runs into the reef; a pinnacle stands alone. An outcrop's rock has the same relief at 9 and 30 m tiles.
- **Its own animals.** Five clownfish at the first anemone and three at the others, close over the tentacles; eight chromis over each of up to four staghorns; one moray in its hole, breathing, that draws back when something large passes.
- **The light of the hour.** Eight moods; a day is nine stretches of 400 s, the last 150 s of each melting into the next: six by day in a new order each time (reef, ocean, noon, cloud, bloom, ocean), then evening, night and dawn. A mood is a colour for the water (`day`), one for sunlight (`sunTone`), the sun's height (`high`), one for the shafts (`rayTone`) and `night`. The hour goes by while the viewer swims; it is never a scene change.
- **Night.** Plankton burns blue where something swims: 26 sets of 700 specks, lit inside up to twelve reaches (`stir`, the nearest first), a tenth of the rest faintly, and a film of light along an animal's back and fins (`night` in `CAST_FS`, `TURTLE_FS`, `MANTA_FS`). This is the cure for the glow that was too faint.
- **Strength 0** is the approved picture, pixel for pixel.

**Each kind is one animal,** and must be told as it by someone who is not told its name.

| Kind | Animal | Told by |
| --- | --- | --- |
| amberjack | *Seriola lalandi* | spindle body, gold stripe, yellow forked tail |
| trevally | *Caranx ignobilis* | steep head, dark specks, sickle fins, scutes by the tail |
| sardine | *Sardinops sagax* | slim silver body, one row of dark spots |
| barracuda | *Sphyraena barracuda* | pike body, bars above, blotches below, two small back fins far apart |
| bannerfish | *Heniochus diphreutes* | two black bands, white pennant, yellow fins |
| tuna | *Thunnus albacares* | torpedo, long yellow sickles, yellow finlets |
| fusilier | *Caesio teres* | blue body, yellow from the back to the tail |
| mahi | *Coryphaena hippurus* | blunt head, blue sail along the whole back, gold flank with blue specks |
| sailfish | *Istiophorus platypterus* | bill, high blue sail raised in the hunt, dark as it strikes |
| remora | *Echeneis naucrates* | dark band from snout to tail, disc on its head |
| clownfish | *Amphiprion ocellaris* | orange, three white bands edged with black |
| chromis | *Chromis viridis* | small, pale green blue, forked tail |
| moray | *Gymnothorax*, spotted | long yellow brown body with dark spots, gaping |
| reefshark | *Carcharhinus amblyrhynchos* | grey, dark rear edge to the tail, five gill slits |
| hammerhead | *Sphyrna lewini* | wide scalloped head, high back fin, some rolled on their side |
| whaleshark | *Rhincodon typus* | flat wide head, white spots and lines, ridges along the flank |
| dolphin | *Tursiops truncatus* | beak, grey cape, tail beating up and down |
| mola | *Mola mola* | a head with two tall fins, no tail, scalloped rear edge |
| humpback | *Megaptera novaeangliae* | knobbed head, white fins a third of its length, throat pleats |
| turtle | *Chelonia mydas* | blotched teardrop shell, one pair of scales between the eyes, long flippers |
| manta | *Mobula alfredi* | pointed wings, white spotted belly, five gill slits a side |
| jellyfish | *Chrysaora* | scalloped bell, four frilled arms, thin tentacles |

**Which way they go.** What passes through a place swims against the viewer's way, so that it leaves the picture behind and is never carried into the next place; dolphins alone may go either way.

**Movement, from measurements of the animals.** The numbers in the page follow these, and a pass that changes one changes it towards the source.

| Animal | What was measured | Source |
| --- | --- | --- |
| Green turtle | a stroke of 4.2 s in five stages, 20, 19, 19, 28 and 14 percent | PMC9622894 |
| Whale shark | 0.58 to 0.81 m/s, 0.35 to 0.65 beats a second | doi 10.3389/fmars.2015.00064 |
| Ocean sunfish | both fins together, 0.31 to 0.56 a second, 0.4 to 0.7 m/s | PMC2562982 |
| Sailfish | sail up and body dark before a strike; they take turns | PMC4043100, PMC5124094 |
| Humpback | about one beat in 4 s and 2 m/s at 11 m long | NSF PAR 10163006 |
| Dolphin | the flukes swing a fifth of the body's length | Fish 1993; Rohr and Fish 2004 |
| Hammerhead | great hammerheads swim rolled on their side | doi 10.1038/ncomms12289 |

- **Measured** 2026-12-22 in Chromium's software renderer. At strength 0 the page equals the page before this change in every pixel at 3, 38, 140, 345 and 490 seconds, and Silk, Aurora, Starfield and Glyphfall at 38 seconds too. No flash was found in the scenes filmed.
- **Known limits, told to him or found since.** Never timed on a graphics card. Up close a few coral heads are still drawn out where a mound is steep. The manta's belly is lit nearly flat and its mouth has no depth. The schools keep to set paths and are not yet the simulated school of `engine/school.c`. No photographs of adult mahi-mahi, sailfish, dolphins or humpbacks under water were to hand, so these four rest more on descriptions. The passes of `todo/01-savers/TODO-05-drift-dive.md` start from this list.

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
- **Measured** 2026-12-24 in browsers (`docs/design-log.md`, "The living star clouds' reference frames"). In Firefox on Mesa the page is inside `LIMITS` of the approved pictures at 3, 38, 140 and 3300 seconds, and in Chromium at 38 and 140. At 3 and 3300 seconds Chromium has 4.2 and 6.6 percent of the pixels over 2 steps, because it filters the volume exactly and Mesa in coarse steps, and the reviewer called neither picture worse. The cloud layer's second difference over three frames 1/60 second apart at 1920 x 1080 is at most 0.18 of a step on average and 3.1 for 99 percent of its values where the filter is exact, and Mesa adds a flicker of its own. A frame at 1920 x 1080 takes 2.0 to 2.6 times the approved one by the median of turns, and took 2.5 to 3.2 by the least time of four.
- **Measured before that** 2026-12-21 on the page's own script and shaders, replayed call for call on Mesa llvmpipe. At strength 0 the page equals the approved Starfield with no pixel different at 1920 x 1080 at 3, 38, 140 and 260 seconds. At strength 1, at 960 x 540 at 3, 38 and 140 seconds, 99.3, 98.9 and 98.1 percent of the pixels differ from the approved frame by more than 2 steps (the sky itself is darker), with a mean of 13.9, 12.3 and 12.8 steps. A frame at 1920 x 1080 took 716, 761 and 673 ms against the approved 240, 267 and 269 ms: 2.5 to 3.0 times. Over three frames 1/60 second apart the cloud layer's second difference is 0.8 to 1.0 of a step on average and under 5 for 99 percent of its pixels (measured at 3, 688 and 3300 seconds at 1920 x 1080). The volume of `tools/nebula_volume.py` is within one step of the page's on every value, and differs at all on 0.001 percent of them.
- **Known limits.** A cloud nearer than about 8 units looks smooth: its strands are broad at that distance and its folds even in tone (§36 has the measure). The cost is 2.5 to 3 times the approved clouds' in software and is not timed on any graphics card (§35). The stars inside the clouds are drawn at half size and are softer than the other stars. Neither painter draws it yet.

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

### The living clock

Imported 2026-12-21. The operator approved Clock as it is, and on 2026-12-20 asked for the planner's "own enhancements, fixes, and improvements" on every saver. He saw the clock below beside the approved clock as a before and after video, was told that the change is subtle at normal size and clearer up close, that the new rim is a darker bronze than the bright gold one he approved, that it was drawn by a stand-in for a browser and that the cure for the rough rim is therefore not proved, and said "Bring it in" on 2026-12-21. It is in `design/screensavers.html` behind the strength `clockLive` (0 in the page, 1 with `#living` or the L key), and with `clockLive` 0 the page draws the approved clock as before. `docs/design-log.md` "Living clock" has the mockups and what was measured. The light's turn, the glass, the night and the new minute were first built in the engine without a picture (`todo/01-savers/TODO-03-living-scenes.md` §11); this is their picture, and where the two differ this contract holds.

- **Why.** The approved dial is a flat picture under a fixed light: a rim that is one band, marks and hands printed on the face, shadows that never move. In the approved frames written by a browser the rim's edges are rough and the fine ring breaks into dots. AM or PM sits 0.535 radii under the figures' centre, far from them.
- **What stays.** `bg`, the two `glow`s and the grain, the dial's size `r` (0.262 of the shorter side when wide, 0.249 when tall), its path `x`, `y`, the layout, the faces and sizes of the date and figures, the hands' outlines (`hand(a, n, w)` with the hour hand 0.52 long and 0.052 wide and the minute hand 0.80 and 0.038), the second hand and its ring, every colour of the text, and the approved function `clock`, which calls `clockLiveDraw(r, t, wide, hours, mins, sec, hr)` after `g.translate(x, y)` when `clockLive` is 1 and returns. Lengths below are in dial radii and angles in radians clockwise from the positive x axis of the screen, as the canvas counts them.
- **One light.** `lam = -3π/4 + 2π t / 7200` is the direction towards the light and `(lx, ly) = (cos lam, sin lam)`: at the start it is the approved upper left, and it goes round clockwise once in two hours of the saver's time. `lit(nx, ny) = 0.5 + 0.5 (nx lx + ny ly)` is how much a side facing `(nx, ny)` gets, and `tone(k, lo, hi)` mixes two colours by it, channel by channel, rounded.
- **No line under a pixel.** A line or mark of width `v` pixels is drawn `max(v, 1)` wide with its alpha times `min(1, v)`, so a thin line becomes a paler line of one pixel and never a broken one. The dial is drawn in place every frame; only the rays are kept in a picture of their own.
- **Order of drawing.** Wall shadow, face, rays, fans, minute track, fine ring, rim's shade, minute marks, hour marks, rim, chamfers, groove, text, hour hand, minute hand, second hand, cap, recess, glass, night.
- **Wall shadow.** A disc of radius 1.004 in `#02060d` with a shadow `#000c`, blur 0.16, offset `-0.07 (lx, ly)`: the clock stands off the wall.
- **Face.** A disc of radius 0.952 filled with a radial gradient from `(0.42 lx, 0.42 ly)` at radius 0 to the centre at radius 1: `#27486a`, `#132c44`, `#08131e`, `#02060d` at 0, 1/3, 2/3 and 1.
- **Rays.** The approved 490 rays from 0.06 to 0.936, alternately `#000000` at alpha 24/255 and `#b9deff` at 9/255 (the first ray drawn, at `2π/490` clockwise from 12, is the dark one), each 0.002 wide under the pixel rule, drawn once per size into a canvas `2 ceil(0.94 r) + 2` pixels square and laid on the face at the dial's centre.
- **Fans.** A disc of radius 0.936 filled with a conic gradient that starts at `lam`: `#a8d4ff20` at 0 and 1, `#a8d4ff0e` at 0.07 and 0.93, `#a8d4ff00` and then `#00000000` at 0.2 and the same two in the other order at 0.8, `#00000010` at 0.3 and 0.7, `#a8d4ff08` at 0.43 and 0.57, `#a8d4ff13` at 0.5. Light ends before shade begins: without the clear black stops a browser blends the two and tints the face blue. A brushed face shows a bright fan towards its light and a weaker one away from it.
- **Minute track.** The ring between 0.79 and 0.952 is filled with a radial gradient over that span: `#00000048` at 0, `#0000001a` at 0.12, `#00000030` at 1. The fine ring at 0.79 is 0.004 wide under the pixel rule, with a conic gradient from `lam`: `#3a2418` at 0 and 1, `#b98a5e` at 0.25 and 0.75, `#ffe2b6` at 0.5.
- **Rim's shade.** A disc of radius 0.955 filled with a radial gradient from `(0.035 lx, 0.035 ly)` at radius 0.84 to the centre at radius 0.955: `#00000000` at 0, `#00000030` at 0.6, `#000000b0` at 1. It is drawn before the marks, which keep their strength.
- **Minute marks.** 48 marks in `#d6b995`, 0.0075 wide under the pixel rule, from 0.867 to 0.9.
- **Hour marks.** Twelve raised bars 0.03 wide from 0.778 to 0.896, two at 12 centred 0.026 either side. Each has a shadow `#000b`, blur 0.022, offset `-0.012 (lx, ly)`, and a gradient across its width `edge(-1)`, `#f3d6ae`, `#e6c08f`, `edge(1)`, where `edge(s) = tone(lit(s cos a, s sin a), (110, 62, 36), (255, 246, 222))` and `a` is the mark's angle clockwise from 12.
- **Rim.** A ring at 0.981, 0.058 wide, with a conic gradient from `lam`: `#fff1d2` at 0 and 1, `#f0c391` at 0.06 and 0.94, `#8b4b2c` at 0.2 and 0.8, `#5c2c19` at 0.34 and 0.66, `#c08658` at 0.44 and 0.56, `#f1cfa0` at 0.5. Its chamfers use `bevel`: `#fff3d8` at 0 and 1, `#c58a5c` at 0.22 and 0.78, `#3b1c10` at 0.5; the outer one is a ring at 1.004, 0.012 wide, from `lam`, and the inner one a ring at 0.957, 0.010 wide, from `lam + π`. A groove at 0.9505, 0.005 wide, is `#0b0605`.
- **Text.** As approved, with three changes. It is written on a clear canvas `words` and laid down at whole pixels, because a browser gives text on an opaque canvas red and blue fringes: its edges are smoothed in the text's own colour only. The figures' alpha is `0.75 + 0.25 min(1, sec / 0.5)`, where `sec` is the seconds of the wall clock with their fraction: a new minute comes up from three quarters to full strength in half a second, and the right minute is readable throughout. AM or PM sits 0.45 under the text's origin, where the approved page has 0.535 (the figures' centre is 0.11 under that origin in both). It is 0.085 higher, so the reserve of "Clock" above for the stacked 12-hour display falls by the same 0.085, from 0.59 to 0.505 radii below the figures' centre.
- **Hands.** `hand(a, n, w, lift)` fills the approved outline in `#c98a5c` with a shadow `#000b`, blur `0.02 + 0.6 lift`, offset `-lift (lx, ly)` in screen directions, then each half in `tone(lit(side cos a, side sin a), (128, 76, 48), (255, 238, 208))` for `side` -1 and 1, then a ridge `#fff8e6` at alpha 0.55, 0.004 wide under the pixel rule, from 0.15 behind the centre to 0.97 of the hand's length. The hour hand has `lift` 0.020 and the minute hand 0.030. The second hand is the approved one, 0.008 wide under the pixel rule, with a shadow `#000a`, blur 0.03, offset `-0.04 (lx, ly)`.
- **Cap.** A disc of radius 0.054 with a radial gradient from `(0.022 lx, 0.022 ly)`: `#fff6e2`, `#f1c08e` at 0.45, `#8f5231`, and a shadow `#0009`, blur 0.02, offset `-0.012 (lx, ly)`. Its recess is a disc of radius 0.026 with a radial gradient from `(-0.010 lx, -0.010 ly)`: `#1b2331` to `#06080c`.
- **Glass.** A disc of radius 0.95 filled with a radial gradient centred at `(1.02 lx, 1.02 ly)` from radius 0 to 1.05: `#cfe6ff2c`, `#cfe6ff0c` at 0.45, `#cfe6ff00`. The hands' contrast against the face falls by under 10 percent through it.
- **Night.** `day` is the wall clock in hours with its fraction. `night` is 1 from 22:00 to 06:00, rises in a straight line from 0 at 21:50 to 1 at 22:00, falls from 1 at 06:00 to 0 at 06:10 and is 0 otherwise. Black at alpha `0.5 night` covers the whole screen last, so every displayed value is halved at night.
- **Measured** with the planner's stand-in for a browser's 2D drawing, in `docs/design-log.md`. With `clockLive` 0 no pixel differs from the approved clock. At 1, at 960 x 540, 13.8, 13.6 and 13.4 percent of the pixels are more than 2 steps from the browser's approved frame at 3, 38 and 140 seconds and 8.0, 7.9 and 8.1 percent more than 8. The glass lowers the hands' contrast by 6.8 percent at worst.
- **Measured in browsers** on 2026-12-24, in `docs/design-log.md` "The living clock's reference frames". Chromium with its canvas on the CPU draws the six states at 2.96, 2.99 and 2.96 percent of the pixels over 2 steps from the pictures he saw at 38, 3 and 140 seconds, 2.88 at 3600, 2.99 in 12 hours and 1.33 at night, and all six means are under the limit of 1.3. Firefox has 2.59 to 2.69 and 1.15. The rim is brightest within 3 degrees of the light and the wall darkest within 8 of the opposite side, the night halves the wall, the dial, the hands and the figures alike, and a hand loses 3.4 percent of its contrast to the glass at worst.
- **The rough rim** of the approved frames has two causes: the canvas of the software graphics card that drew them, and lines thinner than a pixel. The living clock has no such lines, and its frames are drawn on the CPU.
- **Known limits.** It was never drawn by the CPU painter or on a real graphics card. At normal size the change is subtle. The rim on the side away from the light is a darker bronze than the approved gold. The date is English only, as in the page.

## The second look

Accepted 2026-12-22 for Silk, Aurora, Starfield and Clock, after the operator had seen each beside the living saver in one page. Glyphfall has none and stays as "The living rain". Drift has none either: its second look, accepted the same day, was replaced by "The dive", which the operator approved after it. It is in `design/screensavers.html` behind the strength `secondLook` (0 in the page, 1 with `#second` or the S key), which draws only on top of the living strengths at 1. At 0 no pixel changes. It changes how things are lit and how they move. The composition, the palette and the operator's words above stay. The page's source is the full contract for every number; the numbers here are the ones a painter must not lose.

**Silk** (`secondLook` branch of the ribbon loop). The cloth has one breadth, so where a ribbon narrows it folds: `tight = 1 - smoothstep(0.05, 0.17, half breadth)` and the folds' depth runs from 0.34 to 1 with it. Three sizes of fold (1, 2.37 and 5.3 times 2.1 to 3.75 folds a breadth) fade out before they are finer than a pixel. One light crosses in front of the cloth, `0.5 + 0.46 sin(0.052 t)`, about two minutes for a full crossing and return, with a sheen along each fold, and the valleys keep it out. The three ribbons behind have a soft upper edge.

**Aurora** (`curtains` and `shore`). Rays come in bundles with quiet sheet between them. Red stands above the green, four times as strong over a bundle as over the quiet sheet, and violet lies at the foot. The land takes 1.75 and 1.65 times the sky's light and stays dark. Mist lies on the water at the foot of the far ranges. A rowing boat with one lantern crosses the fjord in 420 seconds; it is 0.027 of the picture's height long, and its light has a broken reflection in the water.

**Starfield** (`cloudmix` and `star`). A star is a point at cruise and a streak only in warp: the exposure, the time the star moves in before it is projected, is times 0.10 below a speed of 3.6 and 1.35 above 7.4, and below 3.6 the streak is never more than the star's own breadth, however near it passes. The far band is a Milky Way made of small stars of one breadth in three grids (300, 172 and 68 to the picture's height), each sparser and brighter than the one before, with dark lanes. Clouds run from deep colour where thin to a pale heart. They are no larger, nearer or more numerous than in "The living star clouds".

**Clock** (`HOURS`, `moonWindow` and the lume in `clockLiveDraw`). The face and the two lights on the wall take their colour from the hour, blended between nine times of the day. A window of radius 0.150 at 0.43 below the centre shows tonight's moon, with its age taken from the new moon of 2000-01-06 18:14 UTC and a month of 29.530588853 days, right to about half a day, and turned the other way up in southern time zones. From 18:12 to 07:00 the marks, the hands and the second hand's dot glow green. The glow comes up from 18:12 to 20:24, is then at its brightest, fades but never below 0.62 of that, and goes out from 05:12 to 07:00, with no step. It is laid over the night's black cover, the one thing the night does not halve.

**Known limits.** No graphics card has timed it. In software one frame took about 1.25 times the living Aurora and 1.44 times the living Starfield. The sections that prove and build it are §42 to §51 of `todo/01-savers/TODO-03-living-scenes.md`. No stamped section is reopened: the painters of the living savers are not stamped yet.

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

Use `python3 design/check_preview.py --living` for the separate living references in `frames/living/`. Silk is drawn at 12, 38, 70 and 140 seconds, and Drift's dive at 26, 168, 266, 346, 660, 986, 1146, 1306, 1786, 1946, 2586, 2906, 3386, 3546, 3706 and 3866 seconds. The dive is drawn in Firefox, whose software renderer gives the approved pictures. Chromium's gives thin coral coarser edges. Aurora's winter land is drawn at 3, 38 and 140 seconds, in Firefox too, which comes closest to its approved pictures. The living star clouds are drawn at 3, 38, 140 and 3300 seconds (`starfield-living-3`, `-38`, `-140` and `-3300`), in Firefox for the same reason, and none is held in `HELD`. The living clock is drawn at 3, 38, 140 and 3600 seconds, at 38 in 12 hours and at 38 at 22:30:10 (`clock-living-3`, `-38`, `-140`, `-3600`, `-38-12h` and `-38-night`), in Chromium with its canvas on the CPU, because the canvas of its software graphics card draws edges more roughly than the approved pictures have them. All but the night are held in `HELD`. `--savers` takes one of `drift`, `silk`, `aurora`, `starfield` and `clock`. A page that draws the approved sea in place of the dive, the approved land in place of the winter, the approved clouds in place of the living ones or the approved clock in place of the living one, or that has not loaded a face the clock writes with, is refused. `--write` writes nothing when a state of the dive, the winter, the star clouds or the living clock is not the approved picture of `docs/design-log/drift-dive/`, `docs/design-log/aurora-winter/`, `docs/design-log/starfield-living/` or `docs/design-log/clock-living/` again. The same limits and planted differences apply.

States: each saver at 3, 38 and 140 seconds, Drift at 345 and 490 seconds (so every one of Drift's nine kinds appears in at least one reference state), Glyphfall in `#3DDC84`, and Clock in 12 hours. Clock's time is 10:08:36 on 17 December 2026.

**What counts as equal.** Two correct graphics cards do not give the same bytes: the same page, drawn by an RTX 2060 and by the software renderer, differs a little, mostly where edges are smoothed. `LIMITS` in the checker is that measured difference with half as much again for another card, and nothing looser. It is a share of pixels more than 2, 8 and 24 steps of 255 away, and a mean. Every run first proves that a picture moved by one pixel, dimmed by a third, or taken from another moment is refused.

- Never raise a limit to make a frame pass. A limit changes only with a measurement from two correct renderers, recorded here.
- **Two settings of one moment are told apart** where they differ: the AM of the clock with 12 hours and the green rain. There a picture has to be at least twice as near to its own reference as to the other's.
- **The dive, the winter land, the living star clouds and the living clock are as close as possible, not identical.** The operator, 2026-12-22: "about the 1:1 pixel perfect; I meant as closely as possible". For Drift at `driftLive` 1, Aurora at `auroraLive` 1, Starfield at `starLive` 1 and Clock at `clockLive` 1, whose pictures came from another renderer or a stand-in, `LIMITS` is the aim. Where a part is still outside after its cause was looked for twice, stage by stage, it is close enough when all of this holds: everything is there and in its place; the pinned reviewer, shown the page and the program unlabelled at full size, names no difference that makes either look worse; and the state, what was measured, the cause as far as it is known and both pictures are in `docs/design-log.md`. The test then holds that state to one and a half times what was measured, so that it cannot drift further, and the work goes on. A thing missing, in the wrong place, or visibly worse is never close enough. The deal and the way are whole numbers and stay exact, and the approved picture at strength 0 keeps `LIMITS`.
- **The living references are written, and `--living` is run, on Linux or in WSL.** On Windows the same browsers draw with Microsoft's renderer and fonts: the tests of each saver hold them there, to the same pictures or to a stored one of that renderer, and `--write` there is refused with this reason when a picture is another one.
- **A reference belongs to the renderer that drew it.** Another one is held to a stored picture of its own, inside the same `LIMITS`, and that picture to one and a half times what was measured between it and the reference. `tests/test_clock_living.py` does so for the way from one clock to the other, which one page takes and two renderers drew, and `tests/test_starfield_living.py` for the two moments at which a renderer with an exact volume filter leaves `LIMITS`.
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

A section of the plan that carries the operator's own words may change the page without asking again, and so may a small improvement inside the limits of "Small improvements by the runner". The operator sees the result in `docs/design-log.md` and at the end (`todo/01-savers/TODO-04-release.md` §5), and a remark there becomes a section.

A section that improves a saver (`todo/01-savers/TODO-03-living-scenes.md`) adds motion or light to this design. It keeps the composition, the palette and the operator's words above, and it keeps the reference state drawable, so that the frames here still prove the painter.

## Licences

Everything drawn is original. Embedded: Selenium UI and Cobalt Mono (SIL Open Font License 1.1) and a katakana subset of Droid Sans Fallback (Apache License 2.0). Their notices are inside `screensavers.html` and travel with every program that embeds them.
