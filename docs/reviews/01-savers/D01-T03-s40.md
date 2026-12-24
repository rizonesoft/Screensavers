# D01 T03 §40 findings

## Plan self-check:

1. Each picture check compares with a stored PNG inside `LIMITS["clock"]`, which `controls` in `design/check_preview.py` proves by shifted, darkened and other-moment pictures. The light, the night, the glass and the new minute each name the change of the page with which their test must fail, or a number that was measured.
2. `draw` raises `SystemExit` with the state's name on a page error, a lost context or a page that did not draw the living look, and `unlike_approved` refuses another picture, all before `atomic_save_png_set` stages a file. A failed run leaves the references as they were.
3. The checkpoint counts no other saver's states. The section changes no look.
4. `--living`, `--write` and `--savers` exist in `main` of `design/check_preview.py`, and `--savers` is checked against the savers of the chosen set.
5. In `design/screensavers.html`: `clockLive` at line 2611, `clockLiveDraw` at 2647 with `conic` at 2653, and its call at 2750. The six mockups are PNGs in `docs/design-log/clock-living/` with the names of the states.
6. The 22 approved states and their frames stay, because `tools/check_frames.py` reads them. No format changes.
7. A missing reference, another size, a corrupt PNG and an unsupported saver are refused by the checker today, and the new states go through the same code.
8. `locked_dir_for_read` and the publication's recovery cover `design/frames/living/`, and the existing tests hold them.
9. Chromium with SwiftShader and Firefox both run on GitHub's Linux and Windows jobs, and the Windows run of the test measures the second renderer there. No process is started outside Playwright.
10. `check_safe_dir` and `check_safe_child_file` guard the folder and every file before a read or a write.
11. Each item names one action, a path or symbol, a `Done when:` that can fail and a cheaper substitute.
12. The write publishes every frame or none, and the page's own failure is loud: an error reaches `pageerror`, and `RAN` catches a page that quietly draws the approved picture.
13. The threat model names the browsers and platforms, two embedded faces, `createConicGradient`, blurred shadows, the rays' canvas over many sizes, `now` that the checker pins and two clocks that must not be taken for each other. The page reads no input from outside.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T02:14:05Z
- Candidate: e5db115744b3c3b6eee0995e19381ede43c44a40
- Effort: medium
- Lenses: plan
- Lines: 14
- Digest: 69ad168ad433ad5d

1. **P1.** The 12-hour reference can pass with the wrong display. Section lines 1622, 1624, 1627 and 1642. Path: The checker captures the 12-hour state at 10:08, when both formats show identical figures and only AM distinguishes them. Evidence: ran `python3 -B -c` comparing the committed `clock-living-38.png` and `clock-living-38-12h.png` mockups through `design.check_preview.compare("clock", ...)`. It returned `None` (pass), with only 0.0355% of pixels differing by more than two steps. Require a negative test substituting the 24-hour frame, a local assertion for the AM/PM text, and an afternoon or midnight case proving conversion of the figures. Exercise the actual toggle in both directions.
2. **P1.** The second browser can establish its own passing tolerance from a defective picture. Section lines 1612 and 1637. Path: Chromium and Firefox render the gradients, shadows and text differently during the required browser comparison. Evidence: traced `design/SPEC.md:394-397` and `design/check_preview.py:550-553`. The non-reference browser can pass at 1.5 times its recorded discrepancy without the required investigation, completeness check and independent visual acceptance. Apply the same exception criteria to both browsers before accepting a measured bound, and prove that the bound rejects defective pictures.
3. **P2.** The stacked living layout has no browser proof. Section lines 1622, 1626 and 1633. Path: A user opens the living clock in a portrait or near-square window with 12-hour time selected. Evidence: traced `design/screensavers.html:2741-2743,2692-2697` and `design/SPEC.md:324-325,348`. Every specified reference is landscape. The existing `clock-living-38-tall.png` mockup is unused, and §41 line 1678 covers the CPU painter alone. Add browser checks for stacked placement and unclipped AM and PM at the lowest excursion, including the revised 0.505-radius reserve.
4. **P2.** Font readiness can pass with a missing embedded face. Section lines 1610 and 1626. Path: An embedded Selenium face is absent or its declaration fails, leaving the browser to render fallback figures. Evidence: traced `design/screensavers.html:2693-2697,2858` and `design/check_preview.py:521`. The proposed `document.fonts.check` assertions do not establish that matching embedded faces exist. Require successful nonempty loads for both exact weights and negative tests for missing or failed faces that preserve all references.
5. **P2.** The night test permits a partly dimmed clock. Section line 1632. Path: The living clock crosses dusk or dawn while displaying bright hands and figures. Evidence: traced `design/SPEC.md:352` and `design/screensavers.html:2719-2722`. Sampling only the background permits a painter that dims the field while leaving the dial or text bright, particularly during the ramps. Compare matched renders with and without the final cover across the field, dial, hands and text, including the transition endpoints.
6. **P2.** The minute test bypasses paused and changed wall time. Section lines 1633 and 1642. Path: A user pauses the preview, resumes after sleep or changes the system clock. Evidence: traced `design/SPEC.md:328` and `design/screensavers.html:2846-2855`. The paused repaint decision compares only the seconds component, so a wall-clock change preserving that component can leave the old minute displayed. The checker disables the animation loop at `design/check_preview.py:523`. Add an actual page-loop test for these transitions with saver time held still and require the displayed time and night exposure to follow the new wall time.
7. **P2.** The threat model omits interrupted reference publication. Section lines 1610, 1626 and 1642. Path: A reference rewrite encounters a full disk, a Windows sharing violation or process termination during replacement. Evidence: traced `design/check_preview.py:381-445,638-645` and `tests/test_aurora_mountains.py:195-216`. The existing transactional writer and recovery checks address this failure class, but the proposed model excludes it and the checkpoint does not establish that Clock retains that protection. Include these failures in the model and require the existing publication and recovery tests alongside proof that all six Clock frames use one transaction.
8. **P3.** The state-persistence premise is inaccurate. Section lines 1610 and 1622. Evidence: traced `design/check_preview.py:519-525`. Each state currently navigates to a fresh document, which resets the page globals. The actual ordering defect is that the checker assigns `NOW` after the setting. Correct the premise and specify a same-document sequence if testing retained state, including restoration of the hour toggle.
9. **P3.** The final documentation condition can pass without documenting the result. Section line 1639. Evidence: traced `design/SPEC.md:332,353,390`. Removing the unproved wording alone satisfies the stated completion condition. Require the six state names, selected browser, measurements, accepted exceptions and invocation to be present in the resulting specification.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

- Planned: gap 1, the figures at midnight and in the afternoon, the toggle and the place of AM and PM, in 27f6ffc33aeae19b5bdb80cb6839fdec1ec88f0d
- Planned: gap 2, a wider bound needs the reviewer's eye and refuses wrong pictures, in 27f6ffc33aeae19b5bdb80cb6839fdec1ec88f0d
- Planned: gap 3, the tall and the nearly square window, in 27f6ffc33aeae19b5bdb80cb6839fdec1ec88f0d
- Planned: gap 4, both faces are loaded or nothing is written, in 27f6ffc33aeae19b5bdb80cb6839fdec1ec88f0d
- Planned: gap 5, the dial, a hand and the figures dim with the field, also in dusk and dawn, in 27f6ffc33aeae19b5bdb80cb6839fdec1ec88f0d
- Planned: gap 6, a wall clock that jumps while the page is paused, in 27f6ffc33aeae19b5bdb80cb6839fdec1ec88f0d
- Planned: gap 7, one transaction for the six frames, and its tests, in 27f6ffc33aeae19b5bdb80cb6839fdec1ec88f0d
- Planned: gap 8, the order in the checker is told as it is, in 27f6ffc33aeae19b5bdb80cb6839fdec1ec88f0d
- Planned: gap 9, the specification has to name what was measured, in 27f6ffc33aeae19b5bdb80cb6839fdec1ec88f0d

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T02:59:50Z
- Candidate: ec37f2c64e888b66d169f50f640b3beaec12b366
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 43
- Digest: aaaf3506c4a62f3b

## adversarial: approve

## integration: needs-attention

1. **P1.** The checker accepts the 24-hour picture as the 12-hour reference. `design/check_preview.py:598,670,744` applies whole-frame limits that cannot distinguish the two states. The AM indicator occupies too few pixels.
   - Path: A regression in the 12-hour state setting leaves `#hour` checked when `--living --write --savers clock` regenerates the references.
   - Evidence: ran `python3 -B -c 'import design.check_preview as p; f=lambda s:p.load_rgb_image(p.FRAMES/"living"/(s+".png"),s); a="clock-living-38-12h"; b="clock-living-38"; print(p.unlike_approved(a,f(b)),p.compare("clock",f(a),f(b)),p.metrics(f(a),f(b)))'`. Both checks returned `None`. Only 0.03183% of pixels differed by more than two steps. The dedicated AM-region comparison in `tests/test_clock_living.py:273-275` never participates in publication or candidate acceptance.

## source-defect: needs-attention

2. **P2.** The roughness regression silently relaxes the specified thresholds and leaves the smaller size unchecked. `tests/test_clock_living.py:228-232` prints the 480 x 270 measurements without asserting either and accepts 0.125 and 0.20 at 960 x 540.
   - Path: A subsequent change to the living dial makes the small ring visibly discontinuous while preserving the larger rendering.
   - Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1639` requires 0.12 and 0.17 at both sizes or a documented remaining defect with follow-up work. `docs/design-log.md:485` reports that the smaller rendering already meets both thresholds. Its measurements can regress arbitrarily without failing this test.

## consistency: approve

## quality: needs-attention

3. **P2.** The hand contrast test samples beside the minute hand at several positions. `tests/test_clock_living.py:332,338-341` varies the seconds but always computes the minute hand's angle using 15 seconds.
   - Path: The required glass readability test runs its normal twelve minute positions at each of four light directions.
   - Evidence: traced `design/screensavers.html:2753,2715`. At minute 40 the test supplies 55 seconds but samples the direction for 15 seconds. The resulting four-degree error displaces the sample centre by approximately 0.042 radii at 0.6 radii, almost three times the sampling half-width of 0.015. The reported worst contrast loss therefore does not establish the required result.

4. **P2.** The entry and return test switches browser instances between successive expected pictures. `tests/test_clock_living.py:448-457` draws each expected state only on the browser selected for that picture.
   - Path: A user opens `#living`, presses L to return to the approved clock, then presses L again in the same browser.
   - Evidence: traced lines 449-456. The CPU Chromium page supplies the first and third pictures, while ordinary Chromium supplies the second. Neither page proves the complete transition sequence. A renderer-specific failure to return to the approved clock on CPU Chromium passes this test.

## optimization: advisory

5. **P3.** The timing test amortizes one rendering synchronization over ten frames. `tests/test_clock_living.py:433-441` calls `done()` only after ten consecutive paints of the same canvas. Reproduce by comparing those measurements with a synchronization after each paint. Deferred rendering can discard intermediate work, so the recorded 45 ms against 28 ms at 1080p does not establish the cost of individually presented frames.

## design: approve

The review used the committed candidate and read-only measurements. Browser execution and publication tests were not rerun in the read-only sandbox.

LENS adversarial: clean
LENS integration: findings
LENS source-defect: findings
LENS consistency: clean
LENS quality: findings
LENS optimization: findings
LENS design: clean
HIGHEST: P1
OVERALL: needs-attention

- Implemented: gap 1, two settings of one moment are told apart where their pictures differ, in what is written, compared and planted, in 89c4c1b17a90c808bb46fc5d0fe523582c386458 at design/check_preview.py:596; `tests.test_check_preview` refuses the 24 hours as the 12 -> OK
- Implemented: gap 2, the smaller size is held to 0.12 and 0.17, and what is left at 960 x 540 stays recorded in `docs/design-log.md` with its item in D01 T03 §41, in 89c4c1b17a90c808bb46fc5d0fe523582c386458 at tests/test_clock_living.py:230; `test_the_rim_and_the_ring_are_whole` -> OK
- Implemented: gap 3, the minute hand is looked for at its own second, worst loss 3.4 percent, in 89c4c1b17a90c808bb46fc5d0fe523582c386458 at tests/test_clock_living.py:343; `test_the_hands_stay_readable_through_the_glass` -> OK
- Implemented: gap 4, one page takes the whole way in each renderer, in 89c4c1b17a90c808bb46fc5d0fe523582c386458 at tests/test_clock_living.py:450; `test_the_ways_in_and_back` -> OK
- Implemented: gap 5, each frame is read back before the next, 86 ms against 66 and 344 against 259, in 89c4c1b17a90c808bb46fc5d0fe523582c386458 at tests/test_clock_living.py:443; `test_the_cost` -> OK

## Done-when check:

- Candidate: e1b1eb97a24a32cb5437a2c261e50918e565c36f
1. [PASS] Find why the approved dial's edges are rough -> `test_why_the_approved_dial_is_rough` and `docs/design-log.md` "The living clock's reference frames" -> four ways in three renderers recorded at 3, 38 and 140 seconds beside the stand-in's; the software graphics card's canvas and lines under a pixel are the causes, whole pixels are not
2. [PASS] Draw the approved states with the page as it is -> `python3 design/check_preview.py` -> 22 states match, exit 0, `LIMITS` unchanged, a script error ends the check
3. [PASS] Add six states to `LIVING` -> `test_the_states` and `--living --savers clock` -> `STATES` has 22 entries, 6 living states of the clock match, each state has a page of its own and the night's `now` is set after the checker's
4. [PASS] Refuse a page that did not draw the living clock -> `test_a_page_without_its_clock_or_its_faces_writes_nothing` -> each planted page ends with the state's name and every file is as before
5. [PASS] Hold what `--write` has drawn to the mockups -> `test_only_the_approved_picture_is_written` and `tests.test_check_preview` -> inside the held bound written, beyond it and another moment refused, the 24 hours refused as the 12
6. [PASS] Choose the browser by measurement -> six states in three renderers, numbers in `docs/design-log.md`; `test_each_state_is_drawn_in_the_browser_the_table_names` -> worst mean 1.225 in Chromium on the CPU, 1.306 on the software graphics card, 1.440 in Firefox
7. [PASS] Prove the 12 and the 24 hours -> `test_the_12_and_the_24_hours` -> 10:08 AM, 12:08 AM and 03:08 PM, the toggle pressed both ways, the place of AM and PM told apart
8. [PASS] Prove the tall layout -> `test_the_tall_layout` -> text under the dial at 540 x 960 and 700 x 720, nothing cut, mean 1.31 steps from the approved tall picture
9. [PASS] Write the living frames -> `python3 design/check_preview.py --living --write --savers clock` -> 6 states written in one transaction, a missing or failed face writes nothing
10. [PASS] Compare each living frame with its mockup -> `test_the_frames_are_the_approved_pictures` -> the night inside `LIMITS`, five held at one and a half times what was measured, both pictures of each linked in `docs/design-log.md`
11. [PASS] Prove that the rim and the fine ring are whole -> `test_the_rim_and_the_ring_are_whole` -> 480 x 270 under 0.12 and 0.17; at 960 x 540 rim 0.110 to 0.120 and ring 0.173 to 0.193, better than the approved 0.151 to 0.212 and 0.240 to 0.313, what is left recorded with its cause and an item in D01 T03 §41
12. [PASS] Prove that strength 1 is not the approved clock -> `test_both_browsers_draw_the_living_clock` -> at least 13.3 percent of the pixels differ by more than 2 steps at each state; 12 of 14 page tests fail with the living clock never drawn
13. [PASS] Prove that one light moves everything -> `test_one_light_moves_everything` -> rim within 3 degrees, wall within 8, face within 3 at 0, 1800, 3600 and 5400 seconds; a held light is refused
14. [PASS] Prove that the hands stay readable through the glass -> `test_the_hands_stay_readable_through_the_glass` -> worst loss 3.4 percent over 12 places and four lights, each hand at its own second; the glass alters at least 25 percent of the dial
15. [PASS] Prove the night -> `test_the_night` -> 0.492 at 22:30 and 03:00, 0.738 at 21:55 and 06:05, 1.0 at 21:49 and 06:11, the same within 0.01 for wall, dial, hands and figures
16. [PASS] Prove the new minute -> `test_a_new_minute` -> 0.76, 0.88, 1 and 1 of the light at 0, 0.25, 0.5 and 30 seconds
17. [PASS] Prove that the rays' canvas is rebuilt only on a change of size -> `test_the_rays_are_drawn_once_for_a_size` -> once in 300 frames, 51 times after 50 sizes and the last, no canvas made
18. [PASS] Prove the cost at strength 1 -> `test_the_cost` -> 86 ms against 66 at 1920 x 1080 and 344 against 259 at 3840 x 2160, the reason in `docs/design-log.md`
19. [PASS] Prove the ways in and back -> `test_the_ways_in_and_back` -> one page takes the whole way in each renderer, plainly opened and with `#living`
20. [PASS] Draw the living clock in Firefox -> `test_both_browsers_draw_the_living_clock` -> six states in both with no script error, Firefox held at one and a half times what was measured after the reviewer called neither picture worse
21. [PASS] Put the browser's numbers beside the stand-in's -> `docs/design-log.md` "The living clock's reference frames" -> renderer, browser and each number
22. [PASS] Say in `design/SPEC.md` what the browsers measured -> "The living clock" and "Pixel acceptance" -> six states, browser, command and held states
23. [PASS] Take out of `clockLiveDraw` what a browser drew worse -> `test_a_paused_clock_follows_the_wall` and two looks by the reviewer without labels -> fails without the mend and passes with it; second look: neither worse

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T04:30:30Z
- Candidate: e1b1eb97a24a32cb5437a2c261e50918e565c36f
- Effort: low
- Lenses: plan-delivery, record
- Lines: 32
- Digest: ddac30b4dc943c66

## Part 1: Completeness

1. **Present.** Roughness investigation, four drawing variants and recorded causes. `tests/test_clock_living.py:207`, `docs/design-log.md:468-487`.
2. **Present.** Approved states, six living states and browser selection. `design/check_preview.py:39-61`, `tests/test_clock_living.py:109-126`.
3. **Present.** Refusal of incorrect pictures, absent drawing functions and unavailable fonts. `tests/test_clock_living.py:127-162`, `tests/test_check_preview.py:35-44`.
4. **Present.** Six 960 × 540 reference PNGs, mockup comparisons and browser-specific measurements. `tests/test_clock_living.py:238-261`, `docs/design-log.md:514-519`.
5. **Present.** Hour formats, toggle operation and tall layout. `tests/test_clock_living.py:263-300`.
6. **Present.** Rim and ring measurements, with residual roughness explicitly assigned to §41 under the permitted deferral. `tests/test_clock_living.py:223-236`, `todo/01-savers/TODO-03-living-scenes.md:1689`.
7. **Present.** Moving light, glass contrast, night, minute transition and paused clock. `tests/test_clock_living.py:317-415`.
8. **Present.** Canvas reuse, resizing and measured rendering cost. `tests/test_clock_living.py:416-448`, `docs/design-log.md:528`.
9. **Missing-in-scope.** Entry and return testing compares against freshly generated pictures instead of the required stored references. `tests/test_clock_living.py:450-462`.
10. **Present.** Browser measurements and fidelity documentation. `design/SPEC.md:354-355,392`, `docs/design-log.md:468-528`.

## Part 2: Excellence

The strongest directly applicable alternative is the existing approved Clock, which supplies the project's stored visual baseline. Under the two scheduled lenses, the following comparison remains unproved.

1. **In-scope.** Visual fidelity through entry and reversal. Target every specified plain-page, `#living` and L-key transition against its applicable stored reference within `LIMITS["clock"]`. Retain the same-page transition checks.

## Gap list

1. **P2.** Entry and reversal can pass against a consistently incorrect picture. `missing-in-scope`, `in-scope`.  
   Class: clock-transition-reference  
   Path: A user opens the plain page or `#living` and switches between the approved and living clocks with L.  
   Evidence: traced `tests/test_clock_living.py:453-462`. Both expected pictures come from the candidate itself through `self.clock()`. A rendering regression common to the direct draw and keyboard paths passes this comparison. The contract at `todo/01-savers/TODO-03-living-scenes.md:1650` explicitly requires comparison with the stored references. The working-copy completion record at `docs/reviews/01-savers/D01-T03-s40.md:137` marks that obligation passed without establishing it.

The review inspected the pinned tree and existing evidence. Browser execution was not repeated in the read-only environment. The completion checklist in the review document is an uncommitted working-copy addition.

LENS plan-delivery: findings  
LENS record: findings  
HIGHEST: P2  
COMPLETION: gaps

- Implemented: gap 1, each step is the stored frame where the renderer drew it, and nearest to the right stored frame in the others, in 09160478915ca3af5458eea521d1863b8e27d879 at tests/test_clock_living.py:406; `test_the_ways_in_and_back` -> OK

## Reconciliation review: none

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T04:41:35Z
- Candidate: 7cc2dca971e587504afad3cd657a61d8cda5939f
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Skipped: astra (incomplete: item 1 (P2) has no Class line and the ledger's open class clock-transition-reference not reported closed or open)
- Lines: 17
- Digest: 9b78de507e72e2d6

1. **open, P2.** Entry and reversal still accept consistently incorrect pictures in non-reference renderers. (recurring: completion, reconciliation 1)

Class: clock-transition-reference

Path: A user opens the plain page or `#living` in Firefox and switches clocks with L. A rendering regression affects both direct drawing and keyboard transitions.

Evidence: traced `tests/test_clock_living.py:408-423`. The repair uses stored references only in their originating renderer. Other renderers still compare against freshly generated pictures, supplemented by a relative mean-distance check that does not enforce `LIMITS["clock"]`. An in-memory experiment adding four steps to a 150 × 90 region of the approved frame produced 2.604% above two steps, exceeding the 2.3% limit at `design/check_preview.py:66`, while passing the relative comparison with means of 0.104 and 3.507. The implementation record at `docs/reviews/01-savers/D01-T03-s40.md:187` therefore does not establish the full obligation at `todo/01-savers/TODO-03-living-scenes.md:1650`.

The section contract is unchanged. No additional repair defects identified. Browser gates were not rerun during this read-only review.

LENS adversarial: findings
LENS integration: clean
LENS plan-delivery: findings
LENS record: findings
HIGHEST: P2
RECURRING: 2
RECONCILIATION: gaps

- Implemented: gap 1, every step in every renderer is held to its stored frame, inside `LIMITS` where the renderer drew it and inside one and a half times what was measured in the others, which is the bound of "Pixel acceptance", and no step is compared with a fresh picture any more, in cbf2b89d67242a3ecb4c43b8162bfe083082a2f4 at tests/test_clock_living.py:414; `test_the_ways_in_and_back` -> OK

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T04:49:24Z
- Candidate: 876273f1c5b75c04fdb54590c8bab33d8f529531
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 19
- Digest: 6f6cc355da19fdb1

1. **open, P2.** Entry and reversal still accept approved frames outside the required limits. (recurring: completion, reconciliation 1)

   Class: clock-transition-reference

   Path: A user opens the plain clock or returns to it with L in Firefox or CPU-rendered Chromium.

   Evidence: ran `python3 -B -c` with an in-memory four-step difference across 150 × 90 pixels of the stored approved frame. The standard comparison rejected it with `2.604 over 2.3`. Both assertions at `tests/test_clock_living.py:427-428` accepted it using Firefox's measured bounds.

   The repair now uses stored references, but `tests/test_clock_living.py:26-31` widens the strength-zero bounds contrary to `design/SPEC.md:400` and `todo/01-savers/TODO-03-living-scenes.md:1650`. The implementation record at `docs/reviews/01-savers/D01-T03-s40.md:219` therefore overstates closure.

The section contract is unchanged. No additional repair defects identified. Browser gates were not rerun.

LENS adversarial: findings
LENS integration: clean
LENS plan-delivery: findings
LENS record: findings
HIGHEST: P2
RECURRING: 2
RECONCILIATION: gaps

## Redesign: clock-transition-reference

Mechanism: every comparison of the way in and back with a fresh picture or with a wider bound is gone. Each of the three renderers has a stored picture of both clocks, two of which are the reference frames, and one page in each renderer takes the whole way with every step inside `LIMITS["clock"]` of that renderer's stored picture and outside it for the other clock.
Regression: `tests/test_clock_living.py` `test_the_ways_in_and_back`, with `STORED` naming the six pictures.

- Implemented: gap 1, no step of the way has a bound wider than `LIMITS["clock"]`, in any renderer, in 58686b6cf218f7ac62616e1bba891e971c8a1872 at tests/test_clock_living.py:413; `test_the_ways_in_and_back` -> OK

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T04:51:51Z
- Candidate: 2be589ee5d986c9e39268795eb68129440c653b9
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 19
- Digest: b0b1bb0a5a1bd710

1. **open, P2.** Renderer-specific baselines still allow transitions outside the required reference limits. (recurring: completion, reconciliation 1, reconciliation 2)

   Class: clock-transition-reference

   Path: A user opens the plain clock or returns to it with L in Firefox or CPU-rendered Chromium.

   Evidence: ran `python3 -B -c` comparing the stored pictures at `tests/test_clock_living.py:26-30` with the canonical references using `preview.compare`. The approved CPU picture differs by 6.802% over two steps and Firefox by 9.131%, against the 2.3% limit. The living GPU and Firefox pictures similarly exceed it at 6.175% and 5.702%.

   The redesign at `tests/test_clock_living.py:413-426` retains same-page transitions and restores the numeric limits, but substitutes renderer-specific pictures for the references defined at `design/SPEC.md:390-392`. Consequently, the implementation record at `docs/reviews/01-savers/D01-T03-s40.md:257` does not establish the original obligation at `todo/01-savers/TODO-03-living-scenes.md:1650`. The approved clock retains its limits under `design/SPEC.md:400`.

The section contract is unchanged. No additional repair defects identified. Browser gates were not rerun.

LENS adversarial: findings
LENS integration: clean
LENS plan-delivery: findings
LENS record: findings
HIGHEST: P2
RECURRING: 3
RECONCILIATION: gaps
