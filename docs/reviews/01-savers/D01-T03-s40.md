# D01 T03 §40 findings

## Plan self-check:

1. The way in and back is refused by the other clock in every renderer, and each stored picture by the other reference. Each picture check compares with a stored PNG inside `LIMITS["clock"]`, which `controls` in `design/check_preview.py` proves by shifted, darkened and other-moment pictures. The light, the night, the glass and the new minute each name the change of the page with which their test must fail, or a number that was measured.
2. `draw` raises `SystemExit` with the state's name on a page error, a lost context or a page that did not draw the living look, and `unlike_approved` refuses another picture, all before `atomic_save_png_set` stages a file. A failed run leaves the references as they were.
3. The checkpoint counts no other saver's states. The section changes no look.
4. `--living`, `--write` and `--savers` exist in `main` of `design/check_preview.py`, and `--savers` is checked against the savers of the chosen set.
5. In `design/screensavers.html`: `clockLive` at line 2611, `clockLiveDraw` at 2647 with `createConicGradient` at 2635, and its call at 2755. The section is built and this is its second chain: only the item on the ways in and back is new, in `tests/test_clock_living.py` with `STORED` and `OFF`. The six mockups are PNGs in `docs/design-log/clock-living/` with the names of the states.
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
- Run: 2026-12-24T05:22:21Z
- Candidate: 63ce6be1d472a1b9dcbadb5c7e6ef5d700b5c75d
- Effort: medium
- Lenses: plan
- Lines: 18
- Digest: c39b3e29f79ef271

1. **P1.** The wrong hour format can become an accepted reference. §40 lines 1622, 1624, 1627 and 1637. Path: The checker draws the 12-hour state at 10:08, when the figures are identical in both formats and only AM distinguishes them. Evidence: ran a Python pixel comparison of the candidate's `clock-living-38.png` and `clock-living-38-12h.png` mockups using `git show` and the calculation in `design/check_preview.py:534-547`. The differences were 0.0355%, 0.0351%, 0.0330% and mean 0.0549, all inside Clock's limits. Require `--write` to reject a missing or incorrect AM/PM label independently of whole-frame limits. Test the actual hour switch in both directions, including midnight, noon and an afternoon hour.

2. **P1.** The browser proof misses incorrect time while paused. §40 lines 1632-1633 and 1642. Path: A user pauses the preview, resumes after sleep or changes the wall clock without changing the seconds value. Evidence: traced `design/screensavers.html:2846-2855`, where paused redraw depends on `now.getSeconds()` changing, and `design/check_preview.py:522-525`, where the checker disables that loop and paints directly. The planned minute test can pass while the displayed time remains stale or the half-second fade stalls. Exercise the real frame loop with paused and reduced motion, wall-clock jumps and sleep recovery. Verify the displayed date, hands, figures, night exposure and minute fade while saver time stays fixed, as required by `design/SPEC.md:328,348,352`.

3. **P2.** The stacked 12-hour layout is unproved and already violates its reserve. §40 lines 1622, 1628 and 1634. Path: A user opens the living preview in a square or near-square window and the dial reaches its lowest point. Evidence: traced `design/screensavers.html:2692-2697,2741-2750` against `design/SPEC.md:324-325,348`. At 540 x 540 the required lower edge reaches 549.05 pixels. The proposed reference and small-frame tests are wide. Add stacked browser tests at maximum travel, verify the 0.505-radius reserve and correct the living trajectory where necessary. §41 line 1678 covers the CPU painter only.

4. **P2.** The font check can accept fallback figures. §40 lines 1610 and 1626. Path: An embedded Selenium face is absent or unavailable when the browser captures a frame. Evidence: traced `design/screensavers.html:2693-2697,2858` and `design/check_preview.py:520-526`. The existing load promise does not verify that it returned matching faces, and `document.fonts.check` alone can succeed when no matching face is registered. Require successful loading of the actual embedded 300 and 600 faces before painting, with separate missing-face and failed-load tests that refuse publication and preserve existing references.

5. **P2.** The second browser can bless its own rendering defect. §40 lines 1612, 1625, 1627 and 1637. Path: Chromium and Firefox render the thin strokes or shadows differently, and the non-reference browser exceeds `LIMITS`. Evidence: traced `design/SPEC.md:394-397` and §40 line 1637. The latter permits 1.5 times the measured discrepancy without requiring the same investigation, completeness check and unlabelled full-size review required for a held reference. Apply those requirements to each exceptional browser-state pair before accepting its measured bound, and test that a missing detail fails despite that bound.

6. **P2.** The threat model omits interrupted reference publication. §40 lines 1610, 1626 and 1642. Path: A Windows sharing violation, full disk or interrupted process occurs while replacing the six PNGs. Evidence: traced `design/check_preview.py:400-441,629-645,660-697`. The existing transactional writer and recovery path own this behaviour, but the proposed threat model omits these failures and the checkpoint exercises successful publication and rendering refusals only. Include those conditions in the model and require the existing transaction tests to cover Clock's six-file publication, including recovery and read-back after a partial replacement.

7. **P2.** The glass test can pass with an unreadable hand. §40 line 1631. Path: A hand is missing, misplaced or drawn with insufficient contrast before the glass is applied. Evidence: traced `design/SPEC.md:326,335,349-351` against the proposed relative contrast measurement. A nearly invisible hand can lose less than 10% of its contrast while the glass still changes a quarter of the dial. Require each hand to be present at its expected angle and length with a readable baseline, and demonstrate failure when a hand is removed or substantially darkened.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

- Planned: gap 1, two settings of one moment are told apart by `another_state`, the place of AM and PM is compared alone, and the switch itself is pressed at midnight, noon and in the afternoon, in 71d2221c131c682cfbed07a518438666127fbc2c
- Planned: gap 2, `test_a_paused_clock_follows_the_wall` runs the page's own loop, paused, over a wall clock that jumps by whole hours, in 71d2221c131c682cfbed07a518438666127fbc2c
- Planned: gap 3, 540 x 540 joins the two stacked windows at the ends of the way, where the lowest edge of the text is inside, in 71d2221c131c682cfbed07a518438666127fbc2c
- Planned: gap 4, the checker loads both faces and refuses to draw or write without them, and a missing and a failed one are tested, in 71d2221c131c682cfbed07a518438666127fbc2c
- Planned: gap 5, the item on Firefox and "Pixel acceptance" ask for the cause and the reviewer's eye before a wider bound, in 71d2221c131c682cfbed07a518438666127fbc2c
- Planned: gap 6, the line "Added by the plan review" of the threats names them, and the six frames go through the one tested transaction, in 71d2221c131c682cfbed07a518438666127fbc2c
- Planned: gap 7, each hand has to stand at the angle of its time with 25 steps of contrast at least, and the least is 90, in 71d2221c131c682cfbed07a518438666127fbc2c

## Writer note: the design check

The Opus design check of the first chain (`D01-T03-s40-chain1.md`) was clean, and `design/screensavers.html` and the living frames have not changed since.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T05:28:45Z
- Candidate: 6f616d133aee1df68225fac48f2981b9f48e8749
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 34
- Digest: 04c8696dc5c2e618

## Adversarial: needs-attention

1. **P2.** A failed setting check can leave invalid approved references on disk. `design/check_preview.py:697-705,744,771` publishes approved frames before checking whether the two hour settings are distinguishable. Path: A regression that ignores the hour toggle during `--write --savers clock` replaces the 12-hour reference with the 24-hour picture. Evidence: ran an in-memory Python reproduction using the committed frames, assigning `f['clock-38-12h']=f['clock-38']`. `list(controls(f))` returned `[]`. `another_state` subsequently reported `has the same picture as clock-38`. The rejection occurs after publication. Validate the setting distinctions before committing the transaction.

## Integration: needs-attention

2. **P3.** Setting-specific failures lose their diagnostic artifacts. `tools/check_frames.py:639-641` repeats only `CP.compare` when diagnosing a rejected candidate. Reproduce by substituting the approved 24-hour frame for `clock-38-12h`. The new sibling comparison rejects it, but the diagnostic loop skips it because the whole-frame comparison returns `None`. A simultaneous failure in another state also suppresses the original checker output at lines 653-656.

## Source-defect: needs-attention

3. **P2.** Firefox can lose AM without failing its fidelity test. `tests/test_clock_living.py:222-231` applies the whole-frame bound without the setting-specific comparison required by `design/SPEC.md:399`. Path: Firefox renders the living 12-hour state without its AM indicator while retaining the correct figures. Evidence: ran `preview.held` against the committed Firefox `clock-living-38.png` using the 12-hour mockup and `OTHER` bound. It returned `None`, accepting the wrong setting with metrics `(2.701, 0.952, 0.431, 1.487)`. Exercise the sibling distinction in Firefox too.

## Consistency: approve

## Quality: needs-attention

4. **P2.** The hand readability test checks the unobscured hands for the minimum contrast. `tests/test_clock_living.py:310-320` stores the displayed picture in `contrast[0]` and the picture without glass in `contrast[1]`, then asserts the 25-step minimum only against `contrast[1]`. Path: A lighting or glass change lowers a displayed hand below the required contrast. Evidence: traced the calculation. A bare contrast of 26 and displayed contrast of 24 passes both the minimum assertion and the 10 percent loss assertion, despite violating §40.

5. **P2.** The cross-browser test does not observe asynchronous page errors. `tests/living_page.py:139-155` installs no `pageerror` listener, and `tests/test_clock_living.py:215-231` checks only the resulting pixels. Path: A browser-specific initialization callback throws while the clock remains drawable. Evidence: traced the page setup and evaluation. Reproduce by adding a throwing `load` listener to a test page without changing its painter. Unlike `design/check_preview.py:537-538`, the Firefox test never collects the error, so its required error-free rendering claim remains untested.

## Optimization: approve

## Design: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
LENS design: clean

HIGHEST: P2
OVERALL: needs-attention

- Implemented: gap 1, pictures that cannot be told apart are refused before the first file is staged, in 82594179651bafd6a2d7f5f62a4ef9e10aebac42 at design/check_preview.py:703; `test_two_settings_with_one_picture_are_not_written` -> OK
- Implemented: gap 2, the frame check looks at the other setting too, writes its artifacts, and says what no line of it named, in 82594179651bafd6a2d7f5f62a4ef9e10aebac42 at tools/check_frames.py:644; `test_the_picture_of_another_setting_is_named_beside_another_fault` -> OK
- Implemented: gap 3, each state is told apart from its other setting in Firefox too, with the page's own picture of that setting refused, in 82594179651bafd6a2d7f5f62a4ef9e10aebac42 at tests/test_clock_living.py:232; `test_both_browsers_draw_the_living_clock` -> OK
- Implemented: gap 4, the least contrast is asked of the hands as they are shown too, in 82594179651bafd6a2d7f5f62a4ef9e10aebac42 at tests/test_clock_living.py:322; `test_the_hands_stay_readable_through_the_glass` -> OK, 87 steps at the least
- Implemented: gap 5, every page of these tests collects what it throws and fails with it, in 82594179651bafd6a2d7f5f62a4ef9e10aebac42 at tests/living_page.py:144; `test_both_browsers_draw_the_living_clock` -> OK

## Done-when check:

- Candidate: 01f3ac8ca522fdd3f78e8849f522d699f7919e8e
1. [PASS] Find why the approved dial's edges are rough -> `test_why_the_approved_dial_is_rough` and `docs/design-log.md` "The living clock's reference frames" -> four ways in three renderers recorded at 3, 38 and 140 seconds beside the stand-in's; the software graphics card's canvas and lines under a pixel are the causes, whole pixels are not
2. [PASS] Draw the approved states with the page as it is -> `python3 design/check_preview.py` -> 22 states match, exit 0, `LIMITS` unchanged, a script error ends the check
3. [PASS] Add six states to `LIVING` -> `test_the_states` and `--living --savers clock` -> `STATES` has 22 entries, 6 living states of the clock match, each state has a page of its own and the night's `now` is set after the checker's
4. [PASS] Refuse a page that did not draw the living clock -> `test_a_page_without_its_clock_or_its_faces_writes_nothing` -> each planted page ends with the state's name and every file is as before
5. [PASS] Hold what `--write` has drawn to the mockups -> `test_only_the_approved_picture_is_written` and `tests.test_check_preview` -> inside the held bound written, beyond it and another moment refused, the 24 hours refused as the 12
6. [PASS] Choose the browser by measurement -> six states in three renderers, numbers in `docs/design-log.md`; `test_each_state_is_drawn_in_the_browser_the_table_names` -> worst mean 1.225 in Chromium on the CPU, 1.306 on the software graphics card, 1.440 in Firefox
7. [PASS] Prove the 12 and the 24 hours -> `test_the_12_and_the_24_hours` -> 10:08, 00:08, 12:08 and 15:08 each with its own sign or none, the toggle pressed both ways, the place of AM and PM told apart
8. [PASS] Prove the tall layout -> `test_the_tall_layout` -> text under the dial at 540 x 960, 700 x 720 and 540 x 540 at the ends of its way, nothing cut, the tall picture has its composition
9. [PASS] Write the living frames -> `python3 design/check_preview.py --living --write --savers clock` -> 6 states written in one transaction, a missing or failed face writes nothing
10. [PASS] Compare each living frame with its mockup -> `test_the_frames_are_the_approved_pictures` -> the night inside `LIMITS`, five held at one and a half times what was measured, both pictures of each linked in `docs/design-log.md`
11. [PASS] Prove that the rim and the fine ring are whole -> `test_the_rim_and_the_ring_are_whole` -> 480 x 270 under 0.12 and 0.17; at 960 x 540 rim 0.110 to 0.120 and ring 0.173 to 0.193, better than the approved 0.151 to 0.212 and 0.240 to 0.313, what is left recorded with its cause and an item in D01 T03 §41
12. [PASS] Prove that strength 1 is not the approved clock -> `test_both_browsers_draw_the_living_clock` -> at least 13.3 percent of the pixels differ by more than 2 steps at each state; 12 of 14 page tests fail with the living clock never drawn
13. [PASS] Prove that one light moves everything -> `test_one_light_moves_everything` -> rim within 3 degrees, wall within 8, face within 3 at 0, 1800, 3600 and 5400 seconds; a held light is refused
14. [PASS] Prove that the hands stay readable through the glass -> `test_the_hands_stay_readable_through_the_glass` -> worst loss 3.4 percent over 12 places and four lights, at least 86 steps over the face with the glass and without; the glass alters at least 25 percent of the dial
15. [PASS] Prove the night -> `test_the_night` -> 0.492 at 22:30 and 03:00, 0.738 at 21:55 and 06:05, 1.0 at 21:49 and 06:11, the same within 0.01 for wall, dial, hands and figures
16. [PASS] Prove the new minute -> `test_a_new_minute` -> 0.76, 0.88, 1 and 1 of the light at 0, 0.25, 0.5 and 30 seconds
17. [PASS] Prove that the rays' canvas is rebuilt only on a change of size -> `test_the_rays_are_drawn_once_for_a_size` -> once in 300 frames, 51 times after 50 sizes and the last, no canvas made
18. [PASS] Prove the cost at strength 1 -> `test_the_cost` -> 86 ms against 66 at 1920 x 1080 and 344 against 259 at 3840 x 2160, the reason in `docs/design-log.md`
19. [PASS] Prove the ways in and back -> `test_the_ways_in_and_back` and `test_the_stored_pictures_are_of_the_two_references` -> OK in three renderers, both ways, each step at its own stored picture and refused for the other clock, on Linux inside `LIMITS`, on Windows inside the bound measured there
20. [PASS] Draw the living clock in Firefox -> `test_both_browsers_draw_the_living_clock` -> OK, six states in both with no page error, each told from its other setting, Firefox held at one and a half times what was measured on each system
21. [PASS] Put the browser's numbers beside the stand-in's -> `docs/design-log.md` "The living clock's reference frames" -> renderer, browser and each number
22. [PASS] Say in `design/SPEC.md` what the browsers measured -> "The living clock" and "Pixel acceptance" -> six states, browser, command and held states
23. [PASS] Take out of `clockLiveDraw` what a browser drew worse -> `test_a_paused_clock_follows_the_wall` and two looks by the reviewer without labels -> fails without the mend and passes with it; second look: neither worse

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T06:56:44Z
- Candidate: 01f3ac8ca522fdd3f78e8849f522d699f7919e8e
- Effort: low
- Lenses: plan-delivery, record
- Lines: 44
- Digest: 22c2c2f9e3b56046

## Part 1. Completeness

The candidate has two gaps in its required regression coverage. I reviewed the pinned diff and recorded evidence without modifying files or rerunning browser measurements.

1. **present** Roughness diagnosis across four drawing methods. `tests/test_clock_living.py:193-207`, `docs/design-log.md:469-486`.
2. **present** Approved frames and six separate living states. `tests/test_clock_living.py:116-133`, `docs/reviews/01-savers/D01-T03-s40.md:118-119`.
3. **present** Missing fonts, missing conic gradients and absent living drawing refusal. `tests/test_clock_living.py:134-157`.
4. **present** Mockup acceptance, held bounds and wrong-state rejection. `tests/living_page.py:107`, `tests/test_check_preview.py:37-63`.
5. **present** Browser selection and cross-browser measurements. `tests/test_clock_living.py:122-133,231-251`.
6. **missing-in-scope, P2** Windows skips the required isolated AM/PM pixel comparison. `tests/test_clock_living.py:269-275`.
7. **present** Hour formatting, toggle operation and tall layout. `tests/test_clock_living.py:253-296`.
8. **present** Six stored references and transactional publication through the existing checker. `docs/reviews/01-savers/D01-T03-s40.md:125-126`.
9. **present** Remaining ring roughness is measured and explicitly assigned to §41 under the contract's permitted deferral. `docs/design-log.md:486`, `tests/test_clock_living.py:209-222`.
10. **present** Living appearance, directional lighting, hand contrast and glass coverage. `tests/test_clock_living.py:231-251,298-353`.
11. **present** Night dimming, wall-clock independence and minute brightness. `tests/test_clock_living.py:355-393`.
12. **missing-in-scope, P2** The paused-clock regression allows eventual recovery instead of proving the required next-frame update. `tests/test_clock_living.py:394-412`.
13. **present** Rays reuse, resize behaviour and fresh-page equivalence. `tests/test_clock_living.py:414-430`.
14. **present** Both timing comparisons and the documented explanation for exceeding the performance target. `tests/test_clock_living.py:432-446`, `docs/design-log.md:533`.
15. **present** Plain opening, `#living` and reversible L-key switching across three renderers. `tests/test_clock_living.py:448-479`.
16. **present** Browser measurements, specification updates and visual review record. `design/SPEC.md:354-355,392-400`, `docs/reviews/01-savers/D01-T03-s40.md:137-139`.

## Part 2. Excellence

The relevant alternative is the approved Clock rendered in Chromium, alongside the operator-approved living mockups. These are the comparison surfaces established by §40.

1. **In-scope, P2** The Windows proof provides weaker protection against incorrect hour indicators. Target an isolated indicator comparison on every supported platform.
2. **In-scope, P2** The paused-clock proof permits visible stale time after a wall-clock jump. Target exactly one animation frame before the correct time and night brightness appear.

The recorded rendering cost and remaining fine-ring roughness have explicit treatment under the section's contract. I found no additional delivery or record gap for those measurements.

## Gap list

1. **P2.** Windows skips the isolated AM/PM acceptance test. `missing-in-scope`, `in-scope`. Path: A Windows browser renders the hour indicator incorrectly while the surrounding clock remains sufficiently similar. Evidence: traced `tests/test_clock_living.py:269-275`, where Windows returns before both isolated pixel assertions. The unconditional checklist pass at `docs/reviews/01-savers/D01-T03-s40.md:123` overstates coverage. Retain the isolated comparison with a measured Windows reference.
   
   Class: windows-hour-indicator-coverage

2. **P2.** Paused-clock recovery is permitted to take 30 seconds. `missing-in-scope`, `in-scope`. Path: A paused living clock experiences a whole-hour wall-clock adjustment with unchanged seconds. Evidence: traced `tests/test_clock_living.py:408-412`, where polling accepts any successful repaint within 30 seconds before checking brightness. The requirement at `todo/01-savers/TODO-03-living-scenes.md:1654` specifies the next frame. Advance one controlled animation frame and assert both time and brightness immediately.
   
   Class: paused-clock-next-frame

LENS plan-delivery: findings
LENS record: findings
HIGHEST: P2
COMPLETION: gaps

- Implemented: gap 1, the place of AM and PM is compared on Windows too, inside `LIMITS` of a picture drawn there, and the 24 hours are refused, in b5f27ca4e91febcdffae34dbe4e57964f08d30c6 at tests/test_clock_living.py:276; `test_the_12_and_the_24_hours` on Windows 11 and on Linux -> OK
- Implemented: gap 2, the test gives the page each frame itself, and the first one after the jump shows the new time and its night, in b5f27ca4e91febcdffae34dbe4e57964f08d30c6 at tests/test_clock_living.py:428; `test_a_paused_clock_follows_the_wall`, which fails when the page compares the seconds alone -> OK

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T07:09:58Z
- Candidate: 59c5b04fc50ba8e90d8d54bc5053d749463f352b
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 17
- Digest: 9d3e776843f83a5f

1. **closed.** Windows now checks the isolated AM/PM region against its measured reference and rejects the 24-hour rendering under unchanged limits. Verified at `tests/test_clock_living.py:269-278`, with the resolving commit and passing Windows and Linux checks recorded at `docs/reviews/01-savers/D01-T03-s40.md:197`.
   
   Class: windows-hour-indicator-coverage

2. **closed.** The paused-clock test controls animation frames, establishes a settled baseline, advances exactly one frame after the wall-clock jump and immediately checks both time and night brightness. Verified at `tests/test_clock_living.py:405-429`, with the resolving commit and passing regression recorded at `docs/reviews/01-savers/D01-T03-s40.md:198`.
   
   Class: paused-clock-next-frame

No new findings. The repair preserves the original obligations at `todo/01-savers/TODO-03-living-scenes.md:1645` and `todo/01-savers/TODO-03-living-scenes.md:1654`. Browser results were supplied by the writer and were not independently rerun.

LENS adversarial: clean
LENS integration: clean
LENS plan-delivery: clean
LENS record: clean
HIGHEST: none
RECURRING: none
RECONCILIATION: complete
