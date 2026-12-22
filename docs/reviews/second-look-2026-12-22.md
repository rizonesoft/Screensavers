## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-22T02:24:04Z
- Candidate: f7be81851795d68594ba4e1dec9caf5b0f9453ba
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 80
- Digest: 13f0ea0b0d25879b

The specified range contains only three TODO files. The design page, specification and design log are in the excluded base commit `9f3a446`. Findings below concern the added plan against that design.

## adversarial: approve

## integration: needs-attention

1. **P2.** Clock lacks the UTC input required to calculate moon age.

   `todo/01-savers/TODO-03-living-scenes.md:1891-1893`

   Path: A user runs Clock in a time zone whose UTC offset exceeds seven hours, such as Auckland.

   Evidence: traced. `engine/engine.h:29-36` supplies calendar and wall-clock fields without a UTC offset. `engine/saver.h:33-36` takes those fields from the configuration. §51 adds hemisphere information but specifies no UTC timestamp or offset. The reference at `design/screensavers.html:2031` uses an absolute timestamp. A twelve-hour discrepancy exceeds the permitted 0.01 lunar month.

2. **P2.** The second-look frame checks bypass the repository's required acceptance path.

   `todo/01-savers/TODO-03-living-scenes.md:1717,1778,1835`

   Path: An implementer completes the new per-saver checks and runs the repository's standard frame acceptance command.

   Evidence: traced. `AGENTS.md:14` requires `tools/check_frames.py`. Its state selection at `tools/check_frames.py:486` reads `CP.STATES`. §42 explicitly leaves that collection unchanged at line 1624, and the painter sections assign acceptance to separate per-saver scripts without requiring integration of `SECOND` into the shared checker. The standard acceptance run can consequently omit every second-look frame.

## source-defect: needs-attention

3. **P2.** Aurora and Drift CPU acceptance contradicts the governing pixel contract.

   `todo/01-savers/TODO-03-living-scenes.md:1717,1778`

   Path: The CPU painter implementation reaches reference-frame acceptance.

   Evidence: traced. Both sections require strict `LIMITS` comparisons. `design/SPEC.md:329` explicitly excludes those CPU painters from strict acceptance and requires composition and 16 x 9 tile comparison within 12 steps. §49 correctly specifies tile mode for Starfield at line 1835. The inconsistent criteria can reject conforming painters.

4. **P2.** Drift permits a school arrival ten seconds faster than the accepted design.

   `todo/01-savers/TODO-03-living-scenes.md:1775`

   Path: The simulation implements a 20-second approach and satisfies the proposed acceptance check.

   Evidence: traced. `design/SPEC.md:292` requires a 30-second approach and return. `design/screensavers.html:879` implements both transitions over 30 seconds. The checklist accepts approaches lasting only 20 seconds and gives no corresponding duration check for departure.

## consistency: needs-attention

5. **P3.** Release dependency rows exceed the Markdown width limit.

   `todo/01-savers/TODO-04-release.md:37-38`

   Reproduction: Count the characters in the two changed rows. They contain 220 and 204 characters respectively. `AGENTS.md:30` limits each Markdown table row to 120 characters.

## quality: needs-attention

6. **P2.** The zero-strength regression test uses a baseline that intervening planned work changes.

   `todo/01-savers/TODO-03-living-scenes.md:1623`

   Path: The runner processes Phase 0 in the published order before reaching §42.

   Evidence: traced. `todo/implementation-plan.md:22-32` places the snow, fish, turtle and cloud improvements before §42. For example, §31 explicitly changes the living manta's position and appearance at `todo/01-savers/TODO-03-living-scenes.md:1196-1205`. §42 subsequently requires byte-identical living frames against `ea2d477`, before those improvements. The test conflates intentional intervening design changes with regressions caused by `secondLook`.

## optimization: needs-attention

7. **P2.** Starfield's prescribed performance fallback removes required design detail.

   `todo/01-savers/TODO-03-living-scenes.md:1864`

   Path: The GPU implementation misses its 60 FPS target at 3840 x 2160 and follows the specified first optimization.

   Evidence: traced. §50 directs the implementer to reduce the number of star grids first. `design/SPEC.md:294` requires three sizes, §49 requires three grids at line 1833, and §50 requires matching the CPU star positions at line 1862. Removing a grid sacrifices accepted content and makes those requirements incompatible.

## design: approve

LENS adversarial: clean
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: findings
LENS design: clean

HIGHEST: P2
OVERALL: needs-attention

## Round 2: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-22T02:26:32Z
- Candidate: b33c8f4ae1f9fe03e1101bd3cc33d67b217dfe95
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 71
- Digest: a9917a7535040dda

## adversarial: approve

## integration: needs-attention

1. **P2.** Southern time zones can display the moon upside down. `design/screensavers.html:2033`

   Path: A user opens Clock in Buenos Aires, Fiji or Dar es Salaam.

   Evidence: ran the candidate's `south` expression through Node with `TZ` set to each zone. All three returned `false`. In particular, `America/Argentina/Buenos_Aires` resolves to `America/Buenos_Aires`, which the expression misses. This contradicts `design/SPEC.md:296`.

## source-defect: needs-attention

2. **P2.** Departing fish reverse their tail beat. `design/screensavers.html:879,884,913`

   Path: Every school reaches its scheduled departure during normal playback.

   Evidence: traced. The shader subtracts `away(t)` from accumulated travel. At age 170, the departure term grows by 2.044 units per second. A bannerfish at line 679 has nominal speed 0.6528, and even its maximum push cannot offset that subtraction. Its beat therefore runs backwards while it swims away. This violates the distance-based beat contract at `design/SPEC.md:292`.

3. **P3.** The camera exceeds its absolute turning limit during extended playback. `design/screensavers.html:1325-1335`

   Reproduction: Run the candidate's `chooseCompany`, pose and camera functions in Node, sampling the angle between successive forward vectors at 0.1-second intervals over 24 hours. The measured rate reaches 4.0233 degrees per second at 61,055.8 seconds. `design/SPEC.md:288` specifies a maximum of 4. The proposed 1,080-second check misses this crossing.

## consistency: needs-attention

4. **P3.** Release dependency rows exceed the repository's Markdown width limit. `todo/01-savers/TODO-04-release.md:37-38`

   Reproduction: Count the characters in the changed rows. They contain 220 and 204 characters respectively, against the 120-character limit in `AGENTS.md`.

## quality: needs-attention

5. **P2.** Silk relies on undefined GLSL interpolation results. `design/screensavers.html:327,340`

   Path: Every WebGL renderer drawing second-look Silk evaluates both expressions.

   Evidence: traced. Both `smoothstep(.17,.05,w0)` and `smoothstep(-.2,-1.25,lean)` supply descending edges. GLSL leaves the result undefined when the first edge is greater than or equal to the second. The contract at `design/SPEC.md:284` repeats the first undefined expression, propagating the defect into planned ports. Use ascending edges with an explicit complement.

6. **P2.** Aurora's mist raises negative values to a floating-point power. `design/screensavers.html:1883`

   Path: The mist shader processes the horizon and the reflected landscape during every second-look Aurora frame.

   Evidence: traced. At `d.y = 0`, `(d.y-.075-.03*n)/.022` is negative for the ordinary noise range. GLSL `pow` leaves negative bases undefined even with exponent `2.`. A renderer can consequently produce invalid veil and colour values. Square the signed expression by multiplication.

7. **P3.** The moon renderer declares an unused argument. `design/screensavers.html:2034,2092`

   Reproduction: Inspect `moonWindow(r,lam,dark)`. Its caller supplies two arguments and the function never reads `dark`.

## optimization: approve

## design: needs-attention

8. **P2.** Clock's glow jumps at 19:00 and falls below the specified minimum. `design/screensavers.html:2127`

   Path: Clock runs through dusk or dawn with the second look enabled.

   Evidence: traced. At 19:00 the modulo expression resets `since` from nearly 24 to zero, changing the glow multiplier from approximately 0.6204 to 1 in one frame. The resulting opacity jumps from approximately 0.187 to 0.301. At 18:40 the opacity is approximately 0.072, below the minimum specified in `design/SPEC.md:296`. The discontinuity also conflicts with the no-visible-step requirement at `todo/01-savers/TODO-03-living-scenes.md:1896`.

9. **P2.** The second hand's glow is disconnected from its physical dot. `design/screensavers.html:2115,2137`

   Path: A user views the second-look Clock at night.

   Evidence: traced. The painted dot sits at positive `0.205*r` on the counterweight. The glow is placed at negative `0.70*r` on the opposite side of the pivot. At zero seconds, the physical dot is below the centre while its glow appears above it, 0.905 radii away.

LENS adversarial: clean
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
LENS design: findings
HIGHEST: P2
OVERALL: needs-attention

## Round 3: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-22T02:31:59Z
- Candidate: 9958758be7ffd7c76c148e4702b846cc0a42e993
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 57
- Digest: 74104192551dbcbc

## adversarial: approve

## integration: needs-attention

1. **P2.** Clock still displays the moon upside down in southern time zones. `design/screensavers.html:2036`

   Path: A user opens the second-look Clock with the system time zone set to `Pacific/Niue`.

   Evidence: ran `git show 9958758:design/screensavers.html | sed -n '2036p' | cat - <(echo 'console.log(Intl.DateTimeFormat().resolvedOptions().timeZone,south)') | TZ=Pacific/Niue node`. Output was `Pacific/Niue false`. The renderer consequently skips the rotation at line 2045, contrary to `design/SPEC.md:296`. Comparing the expression against `/usr/share/zoneinfo/zone.tab` also identifies `Asia/Pontianak` as missing.

## source-defect: needs-attention

2. **P2.** Drift tracks a fixed point instead of the moving jellyfish. `design/screensavers.html:1336`

   Path: A user watches second-look Drift during the jellyfish visit.

   Evidence: traced. `design/SPEC.md:288` requires the eye to follow the animal 1.2 seconds late. The jellyfish branch always supplies `[-.1,-8.6,-11.2]` to `see()`, although `jellyPose()` at lines 1045-1047 computes changing positions for all three animals. Reproduce by comparing the camera target with the three computed poses at 150 and 160 seconds. The target remains identical regardless of their movement.

## consistency: needs-attention

3. **P3.** Seven changed Markdown table rows exceed the repository's 120-character limit. `design/SPEC.md:11,14-16`, `docs/design-log.md:341`, `todo/01-savers/TODO-04-release.md:37-38`

   Reproduction: Run `git diff ea2d477d 9958758b -- '*.md' | awk '/^\+\|/ && length > 121 {print length-1, $0}'`. The changed rows measure between 122 and 220 characters, including both release dependency rows flagged in the preceding review.

## quality: needs-attention

4. **P3.** Starfield supplies an unused time uniform to the cloud compositor. `design/screensavers.html:463,508`

   Reproduction: Inspect `NEBMIX_FS` from lines 463-483. It declares `t` but never reads it. The caller nevertheless passes it on every draw.

5. **P3.** Aurora's mist depth calculation contains a dead expression. `design/screensavers.html:1883`

   Reproduction: Inspect `mist()`. The term `g.b*0.` contributes nothing to the depth calculation, which reads the land texture directly. It misleadingly suggests the incoming ground colour participates in determining depth.

## optimization: approve

## design: needs-attention

6. **P2.** Drift's schools can appear and disappear inside the viewport at minute boundaries. `design/screensavers.html:879,1023`

   Path: Normal second-look playback enters or finishes a fish species' 180-second visit.

   Evidence: traced. `chooseCompany()` at lines 691-700 adds and removes entire species at minute boundaries. The second look disables the previous vertical displacement at line 1023 and substitutes a maximum retreat of 46 units. The projection at line 1370 retains geometry to approximately 100 units, while the fish shader at lines 931 and 1012 retains opaque bodies with nonzero colour contrast. Reproduce by comparing Drift immediately before and after 60 seconds, when the 140 sardines enter their visit. Their starting depth is approximately 60 units, inside the viewing volume. The school therefore materialises at finite visibility instead of entering continuously from the distance.

7. **P3.** The browser's Save shortcut changes the preview. `design/screensavers.html:2239`

   Reproduction: Open the design page and press Ctrl+S or Command+S. The handler accepts modified `s` keystrokes and toggles `secondLook` while enabling every living strength. Cancelling the browser's Save dialog leaves the preview changed.

LENS adversarial: clean
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
LENS design: findings
HIGHEST: P2
OVERALL: needs-attention

## Round 4: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-22T02:43:17Z
- Candidate: 7458fc79a8a1cbba88dd2ca5902e0d6125aab086
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 45
- Digest: 202e3196fedf7650

## adversarial: approve

## integration: approve

## source-defect: needs-attention

1. **P2.** Starfield still draws long streaks at cruise. `design/screensavers.html:489-498`

   Path: Open `#second` at 1920 × 1080 and inspect Starfield at three seconds, a planned reference state.

   Evidence: ran the candidate's deterministic seed generation and vertex projection equations in Node. At speed 2.807, 37 visible stars with brightness seed above 0.6 exceeded twice their diameter in projected streak length. Instance 1576 in the 11-unit layer measured 15.25 pixels long with a radius of 0.934 pixels. Scaling the exposure interval by 0.10 still permits long streaks close to the camera, contradicting `design/SPEC.md:294` and the acceptance criterion at `todo/01-savers/TODO-03-living-scenes.md:1834`.

2. **P3.** Drift applies the camera delay inconsistently. `design/screensavers.html:1335-1337`

   The manta and turtle receive delayed visit ages but current animation times. Their vertical movement therefore leads the specified 1.2-second tracking delay. Run `mantaPose(36.8,38)` and `mantaPose(36.8,36.8)` using the candidate functions. Their vertical positions are respectively −7.60833 and −7.55885. The jellyfish already receive both delayed arguments.

## consistency: needs-attention

3. **P3.** Release dependency rows exceed the repository's Markdown width limit. `todo/01-savers/TODO-04-release.md:37-38`

   Read the two changed rows and count their characters excluding line endings. They measure 220 and 204 characters against the 120-character maximum in `AGENTS.md`.

## quality: needs-attention

4. **P3.** The fish regression requires every individual measurement to fail on the living renderer. `todo/01-savers/TODO-03-living-scenes.md:1631`

   The planned assertion that “each number fails at `secondLook` 0” includes absence from the first and last frames. The living renderer already moves schools down by 26 units at those boundaries (`design/screensavers.html:1021-1024`). Reproduce by evaluating `sinkY` at ages 0 and 180 with `secondLook` disabled. The checklist demands a negative control that can retain valid existing behaviour.

## optimization: approve

## design: needs-attention

5. **P3.** Holding S repeatedly switches the entire preview between modes. `design/screensavers.html:2240`

   Open a scene and hold S past the keyboard repeat delay. Every repeated `keydown` reverses `secondLook`, leaving the final mode dependent on how long the key was held. Ignore repeated events for this toggle.

LENS adversarial: clean
LENS integration: clean
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
LENS design: findings
HIGHEST: P2
OVERALL: needs-attention

## Round 5: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-22T02:47:07Z
- Candidate: c17afa020670aa1dad8974aa6bea0e25d117883c
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 45
- Digest: aa0bdb684f37b020

## adversarial: approve

## integration: approve

## source-defect: needs-attention

1. **P2.** Starfield scales exposure time instead of projected streak length. `design/screensavers.html:489-493`

   Path: Open Starfield with `#second` at 1920 × 1080 and advance to 23 seconds, when warp speed reaches 7.6.

   Evidence: ran `node` with the candidate's deterministic seed generation and projection equations. Instance 1576 in the 11-unit layer produced a living streak of 153.78 pixels and a second-look streak of 187.70 pixels, a ratio of 1.221. The required ratio is 1.35. Perspective projection makes the multiplier applied before projection underestimate the required length, contradicting `design/SPEC.md:294` and `todo/01-savers/TODO-03-living-scenes.md:1834`.

## consistency: needs-attention

2. **P3.** Release dependency rows still exceed the repository's Markdown width limit. `todo/01-savers/TODO-04-release.md:37-38`

   Counting the characters in the candidate's two changed rows gives 220 and 204 characters. `AGENTS.md` limits every Markdown table row to 120 characters.

## quality: needs-attention

3. **P3.** The fish regression permits weaker behaviour than the design contract describes. `todo/01-savers/TODO-03-living-scenes.md:1631`

   The proposed check accepts distances of 0.5 to 0.9 body lengths per beat for only eight fish in ten. `design/SPEC.md:292` describes measured distances of 0.52 to 0.86. A renderer producing 0.89 for every fish would pass the proposed distance check while exceeding the documented range.

## optimization: approve

## design: needs-attention

4. **P2.** The Milky Way's three grids produce stars of the same physical radius. `design/screensavers.html:465-467,481`

   Path: Open Starfield with `#second` at any normal preview resolution.

   Evidence: traced the three `dust` calls with grid frequencies 150, 86 and 34. Both the distance from the star and its radius are multiplied by the grid frequency, which cancels in `exp(-d*d/(r*r))`. At 1080 pixels high, every grid therefore has the same 0.725-pixel Gaussian radius. The grids vary density and brightness, but `design/SPEC.md:294` requires three sizes.

Review limitation: I evaluated the candidate's equations and inspected its source and consumers. I did not render browser frames.

LENS adversarial: clean
LENS integration: clean
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
LENS design: findings
HIGHEST: P2
OVERALL: needs-attention

## Round 6: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-22T02:49:32Z
- Candidate: d3888c74b0f30cd90ad2038d08067adb38fb5106
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 58
- Digest: 71a3c483aac05e69

## adversarial: approve

## integration: needs-attention

1. **P3.** Clock retains the original hemisphere after a time-zone change. `design/screensavers.html:2039,2048,2255`

   The page evaluates `south` once, while refreshing the local time every frame. Open Clock in London, change the system time zone to Johannesburg and leave the page running. The hands adopt the new local time while the moon retains its northern orientation.

   Running the candidate's hemisphere expression in Node and changing `process.env.TZ` produced `Africa/Johannesburg 20 false`.

## source-defect: needs-attention

2. **P2.** Starfield doubles the specified Milky Way grid frequencies. `design/screensavers.html:465,475,481`

   Path: Open Starfield with `#second` at time zero, when roll is zero.

   Evidence: traced `uv.y` from 0 to 1 through `p=(uv*2.-1.)*vec2(aspect,1)-heading` and then `q=p*n`. The three grids span 300, 172 and 68 cells vertically. `design/SPEC.md:294` specifies 150, 86 and 34 cells per picture height. This also changes the number of candidate stars per unit area by a factor of four.

## consistency: needs-attention

3. **P3.** Release dependency rows exceed the repository's Markdown width limit. `todo/01-savers/TODO-04-release.md:37-38`

   The changed rows contain 220 and 204 characters respectively. `AGENTS.md` limits Markdown table rows to 120 characters.

## quality: needs-attention

4. **P2.** The planned zero-strength regression cannot detect unconditional changes to the living picture. `todo/01-savers/TODO-03-living-scenes.md:1623`

   Path: A painter developer accidentally changes an existing living colour or geometry expression while implementing the second look.

   Evidence: traced the proposed comparison between the candidate at zero strength and that same candidate with its `secondLook` branches removed. An unconditional change survives in both versions. For example, change the living Clock face stop `#27486a` at `design/screensavers.html:2067` in both expressions and the comparison still passes. The separate approved-state check does not exercise that living face. This leaves the promised pixel preservation unproved.

## optimization: approve

## design: needs-attention

5. **P2.** Clock's glow bypasses the required night dimming. `design/screensavers.html:2129-2144`

   Path: Display Clock with `#second` at 22:30, one of the planned reference states.

   Evidence: traced the black overlay at line 2130 followed by the additive glow using `lighter` at lines 2142-2143. The glow receives no night attenuation. `design/SPEC.md:276` requires the black overlay to cover the whole screen last, halving every displayed value at night. The ordering also conflicts with the requirement in `todo/01-savers/TODO-03-living-scenes.md:1897` to show the glow under the night's half light.

6. **P3.** Drift's floating specks jump in brightness at the near-field boundary. `design/screensavers.html:1538-1540`

   Follow a speck crossing 4.2 units from the eye. Immediately inside the boundary, `near` approaches zero and the interpolation approaches the original alpha. Immediately outside, `a*=1.35` applies. The resulting 35 percent brightness step defeats the otherwise smooth transition.

Review limitation: I inspected the pinned diff and evaluated the camera and time-zone equations in Node. I did not render browser frames or measure GPU performance.

LENS adversarial: clean
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
LENS design: findings

HIGHEST: P2
OVERALL: needs-attention

## Round 7: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-22T02:52:45Z
- Candidate: 99c1f8e64a4d169e99df8b46b2eadb025ff8d90d
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 46
- Digest: 7ef140a08bbc784a

## adversarial: approve

## integration: needs-attention

1. **P2.** Drift breaks the existing scene reference generator. `design/screensavers.html:1331`

   Path: Developers regenerating scene vectors or running Drift's transition checks through `tools/check_drift.py:551`.

   Evidence: ran `node tools/scene_reference.mjs --transitions` and `node tools/scene_reference.mjs`. Both exit 1 with `Error: const yaw=.20*sin`. The same transition generator supplied with the base revision's HTML exits 0.

   `tools/scene_reference.mjs:24` extracts the camera equations using the original `const yaw` declaration. The candidate changes it to `let yaw`. Updating the extraction marker alone also leaves `secondLook` undefined in the generator's evaluation context.

## source-defect: approve

## consistency: needs-attention

2. **P3.** Release dependency rows exceed the repository's Markdown width limit. `todo/01-savers/TODO-04-release.md:37-38`

   Counting characters in the changed rows gives 220 and 204 respectively. `AGENTS.md` limits Markdown table rows to 120 characters. The added dependencies extend both violations.

## quality: needs-attention

3. **P2.** The planned zero-strength comparison cannot establish pixel preservation independently. `todo/01-savers/TODO-03-living-scenes.md:1623`

   Path: A developer inadvertently changes an existing living painter while implementing the second look.

   Evidence: traced the proposed comparison against the same candidate with its second-look branches removed. An unconditional alteration to the living Clock face colour at `design/screensavers.html:2067` survives in both versions. The separate existing `LIVING` mapping at `design/check_preview.py:39` currently contains only Silk, and the approved Clock states exercise a different painter.

   The proposed comparison can therefore pass despite a changed living picture. An independent pre-change reference is needed for the preservation claim.

## optimization: approve

## design: approve

Review limitation: I inspected the pinned diff and exercised the reference generator, camera equations and time-zone classification. I did not render browser frames or measure GPU performance.

LENS adversarial: clean
LENS integration: findings
LENS source-defect: clean
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
LENS design: clean

HIGHEST: P2
OVERALL: needs-attention

## Writer's notes

- The two release rows of `todo/01-savers/TODO-04-release.md` stay wider than 120 characters. The table takes one cell a dependency list, has no form for a range, and both rows were already 139 and 123 wide before this work. Dropping a dependency to fit the width would let a release go out without that painter.

## Round 8: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-22T02:56:26Z
- Candidate: 0f909bcdcc5c56e55f42d90c1e6c5715dd5f0992
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 31
- Digest: b2a1db39ea0e12a8

## adversarial: approve

## integration: approve

## source-defect: needs-attention

1. **P3.** Aurora adds red light between strong ray bundles. `design/screensavers.html:1848-1852` retains a `0.25` red contribution when `pack` is zero. Evaluate the shader at `y=1.05`, `pack=0` and positive `I`. The red contribution remains positive despite `design/SPEC.md:286` requiring red only over strong rays.

## consistency: needs-attention

2. **P3.** Two release dependency rows exceed the repository's Markdown width limit. `todo/01-savers/TODO-04-release.md:37-38` measures 220 and 204 characters respectively against the 120-character maximum in `AGENTS.md`. Reproduce with `awk '/^\|/ && length>120 {print NR,length}' todo/01-savers/TODO-04-release.md`.

## quality: needs-attention

3. **P3.** The transition regression accepts unrelated output. `tests/test_scene_reference.py:20-21` checks only that stdout contains something. Removing the `--transitions` branch from `tools/scene_reference.mjs:36-49` would make the generator emit the ordinary C header instead, and this test would still pass. The existing consumer at `tools/check_drift.py:548-556` expects JSON containing 27 specific transition timestamps.

## optimization: approve

## design: approve

The review was read-only. Both scene-reference tests passed. Browser rendering and GPU timing were not independently verified.

LENS adversarial: clean
LENS integration: clean
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
LENS design: clean
HIGHEST: P3
OVERALL: needs-attention
