# D01 T03 §32 findings

## Plan self-check:

1. Each `Done when:` names an exit code, a printed word or a file that a stand-in reviewer can make wrong, and the tests must fail when the branch is removed.
2. A broken pin exits 2 with the pin's own words. A missing CLI, a timeout, an empty reply and a reply without a `PASS:` line are recorded as `PASS: unavailable` with the reason, count for nothing and leave the number free. A record is a temporary file renamed, so a full disk leaves none.
3. The runner writes only under `docs/enhancements/` and its scratch folder. It changes neither the dispatcher nor the pin nor a findings file, and a test compares their bytes.
4. `load_pin`, `route_for`, `faults` and the `--caps` flag exist in `scripts/review_pin.py`. `command`, `run`, `find_cli`, `kill_tree` and `remove_scratch` exist in `scripts/review-dispatch.py`; `run` starts the reviewer in its own session, bounds its output and ends the whole tree. Codex takes pictures with `-i`, which was run by hand on 2026-12-23 for 14 pairs.
5. `docs/enhancements/` and `scripts/enhancement-pass.py` do not exist yet. `scripts/tests/` holds the kit's tests, and `docs/completion-review-prompt.md` is the form of a prompt file.
6. No record exists, so nothing is migrated. A record whose form is not known is refused by name by `--status`.
7. Pairs are matched by file name in both folders. A name in one folder only, no pair, another size of the two pictures, a file that is no PNG and a name with a path in it are refused before the reviewer starts.
8. One lock file a saver and painter, made exclusively and removed at the end, keeps two runs apart, and the record's name is claimed once.
9. Python's standard library alone. Paths come from `pathlib`, the reviewer's tree is ended by the dispatcher's own code on Windows and Linux.
10. The saver and the painter are taken from fixed lists, so no name can leave `docs/enhancements/`. Links among the pictures are refused.
11. Each item names one file, a result that can fail and the cheaper substitute.
12. After any refusal the same command can be given again. A lock of a dead process is taken over by its process number.
13. The `Threat model:` line names the platforms, the missing or silent reviewer, the label's pull, what the scratch folder holds, whole records and two runs.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-23T16:37:08Z
- Candidate: e41575845054a8a861fe508621c782c6209a56f7
- Effort: medium
- Lenses: plan
- Lines: 34
- Digest: 4f2ecac754aa5747

1. **P1.** The blind reviewer cannot determine whether the change is better. Path: The reviewer receives shuffled pairs without knowing which picture is newer, yet must return a directional `PASS:` verdict. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1248-1249,1264-1266`. Require the runner to decode each preference using the recorded permutation and calculate the verdict itself. Test both orders, mixed preferences, equal pairs and a regression alongside improvements. No regression may count.

2. **P1.** Invalid reviewer output can count as an improvement. Path: A CLI returns a partial response, duplicate pair numbers, a missing pair, contradictory answers or a convincing `PASS: better` followed by a failing exit. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1256,1264-1269`. Extend the threat model and parser contract to require a successful invocation, exactly one valid answer per supplied pair and a complete gaps block. Test malformed, truncated and unsuccessful responses as unavailable.

3. **P1.** The runner can compare unrelated or incomplete pictures. Path: An unattended capture omits a crop, produces an empty image, changes the saver time or supplies fewer than eight movement frames. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1245-1247,1265,1269` and `design/SPEC.md:55`. Define the input manifest, matching rules and refusal behaviour for missing, unreadable, mismatched and incomplete pairs. Require tests that verify the actual images delivered to the reviewer, including movement strips.

4. **P1.** Record publication can lose or mix evidence. Path: Concurrent runs target one saver, or a crash, full disk or file lock interrupts picture copying or record replacement. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1256,1266,1269`. A temporary Markdown file and an overwrite check do not protect the accompanying pictures or serialize writers. Require saver-level locking, isolated evidence paths, complete publication, failure recovery and tests for concurrent writers and interrupted writes. Status must refuse incomplete evidence.

5. **P1.** Recorded failures prevent the required retry. Path: The reviewer returns unavailable, equal or worse, and the runner retries the same numbered pass after recovery or correction. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1249,1266-1268` and `todo/01-savers/TODO-05-drift-dive.md:864,895,927`. Define separate attempt and pass identities, preserve unsuccessful attempts, permit the corrected retry and prevent duplicate counted passes. Test retries across process restarts and require evidence that rejected changes were corrected or reversed.

6. **P1.** Earlier unresolved gaps can disappear from status. Path: A later reviewer sees different crops, omits a previous gap or returns unavailable. The last reply alone can then make the saver appear clean. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1250-1251,1267-1269` and `design/SPEC.md:56-57`. Persist outstanding gaps across attempts, require affirmative closure evidence and define how unsuccessful extras affect the five-pass cap. Test omitted gaps, unsuccessful extras, early closure and refusal of a ninth pass.

7. **P1.** Filing can falsely complete a saver or duplicate work. Path: The fifth extra leaves multiple gaps, or the runner stops after creating a section but before updating its record. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1251,1267,1271-1272` and `design/SPEC.md:57`. Resolve the contradictory exit rules for `filed`, distinguish release of the painter workflow from completion of the saver, and require resumable filing with verified section references. Test multiple gaps, partial filing, repeated invocation and outstanding filed work.

8. **P1.** The workflow creates a dependency cycle for Drift. Path: The runner applies the proposed completion rule to Drift's GPU and CPU painter sections before their dedicated enhancement sections become eligible. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1272-1274` and `todo/01-savers/TODO-05-drift-dive.md:70-81`. GPU §29 requires §22 and §23, while CPU §33 requires §27 and §29. Define which sections establish the baseline and which own enhancement completion. Verify the resulting execution order through the TODO graph.

9. **P1.** Previously completed painters have no executable route to their owed passes. Path: The unattended runner selects ready TODO rows while already stamped painters receive only a README entry. Evidence: traced `todo/01-savers/TODO-01-screensavers.md:41-42,46,53-56`, `todo/01-savers/TODO-03-living-scenes.md:1274` and `docs/codex-runner-prompt.md:41-42`. Assign each outstanding saver and painter to an executable section or an explicit runner action. Test that the runner discovers and processes the debt without editing stamped sections.

10. **P1.** The unattended failure path is incomplete. Path: The reviewer hangs, leaves child processes running, repeatedly fails, or continually judges attempted improvements equal. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1249-1251,1256,1268-1269` and `docs/codex-runner-prompt.md:37,52-54`. Specify bounded invocation, process-tree teardown, finite retry behaviour, durable parking and continuation to other work. Test hangs, surviving descendants, repeated unavailability and repeated rejected improvements.

11. **P1.** Scratch isolation and the reviewer boundary are unproved. Path: A normal before/after directory contains descriptive filenames, metadata or unrelated files, or the reviewer CLI receives repository context despite its scratch working directory. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1248,1256,1265,1269`. Require an explicit picture allowlist, neutral filenames and metadata, controlled reviewer context and read-only invocation. Test the actual scratch contents, CLI arguments, working directory and image delivery. Treat external reviewer text as data throughout recording and filing.

12. **P2.** The command cannot reliably populate its required record. Path: A writer runs the documented command with only saver, painter, pass number and picture directories. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1244,1260-1266,1271` and `.conclave/reviewers.toml:35-38`. Define how the runner obtains the writer, subject, intended gaps, commits, capture metadata and attempted fixes. Require read-back tests against known inputs and verification that the selected CLI, model and effort match the writer's pin.

13. **P2.** The prompt does not support the active Drift review requirements. Path: Drift requests photographic realism assessments and identification of 22 animals. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1264`, `todo/01-savers/TODO-05-drift-dive.md:862,893,979` and `todo/01-savers/TODO-03-living-scenes.md:13`. The optional species question points to withdrawn §30. Define the active supplementary questions, response handling and tests for the current Drift consumers.

14. **P2.** The skill verification command cannot run. Path: The writer executes the required acceptance command after updating the three skills. Evidence: ran `python3 -B scripts/hooks/pre-commit`, which returned `SyntaxError: unmatched ')'` at line 40. `scripts/hooks/pre-commit:1` declares a shell script. Correct `todo/01-savers/TODO-03-living-scenes.md:1273` to invoke the hook with its declared interpreter.

15. **P2.** The final checkpoint accepts an unverified real pass. Path: A genuine reviewer returns equal, worse or an incomplete judgment, and a record exists alongside passing stand-in tests. Evidence: traced `todo/01-savers/TODO-03-living-scenes.md:1260-1262,1275-1278` and `design/SPEC.md:54-55`. Require a verified matching baseline, actual before and after evidence, a correctly decoded counted improvement, persisted status read-back and confirmation that the painter still passes its applicable acceptance checks. Record existence alone cannot establish success.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

## Plan gaps answered:

All fifteen are taken into the section's text, before anything is built.

1. The reviewer gives no `PASS:` line. The script works the verdict out from the pairs and the order it drew, and one pair worse makes the pass worse.
2. A failing exit, half an answer, a pair missing or twice, and a gap unanswered are `unavailable`.
3. Names carry the place and the saver time, a strip has exactly 8 frames, and anything else is refused before a reviewer starts.
4. A record is a folder renamed as one, one live run a painter, and `--status` refuses half a record.
5. A pass has tries. Every try is kept, a counted pass is not run again, and three judged tries that were not better spend it.
6. A gap has a number and stays open until a counted try shows it gone.
7. Filing is by the gap's name in the section's title, so it can be taken up where it stopped. `filed` lets the section be stamped and does not call the saver done.
8. Each painter has one owning section, the last that changes its picture. Drift's are D01 T05 §29 to §33.
9. No painter is stamped without a later open section of its own, so each debt has a row the runner meets.
10. The dispatcher's `run` bounds time and output and ends the tree. Three tries without a verdict exit 3, and the section is parked.
11. Neutral names, pixels written again without metadata, and Codex started with the scratch folder as its working folder.
12. `--writer`, `--subject`, `--closes` and `--from` fill the record.
13. `--ask` carries Drift's further questions.
14. The hook is run with `sh`.
15. The real run is a trial whose right verdict is known beforehand, and it counts for no painter.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-23T17:00:41Z
- Candidate: 07f9907fbb1c6655288c8d0610dd0c89cd7b3519
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 54
- Digest: 6a47eca8b7812696

## Adversarial

**Verdict: needs-attention**

1. **P1.** Cancellation leaves the reviewer running without supervision. `scripts/enhancement-pass.py:358` calls the dispatcher's `run()` without acquiring its recovery lock. The reviewer starts in a separate session, so terminating the enhancement runner with SIGTERM leaves the reviewer and its children alive, releases the painter lock and permits another run. Path: an unattended runner is stopped while reviewing. Evidence: traced through `scripts/review-dispatch.py:444,479,2509-2514`. The process-group registration returns immediately without a held dispatcher lock. Reproduce by terminating the enhancement process during the hanging-reviewer fixture and checking both descendant PIDs.

2. **P2.** Invalid PNG streams pass validation. `scripts/enhancement-pass.py:93` checks the decompressed byte count without checking stream completion or scanline filter validity. Path: a damaged or malformed input picture reaches the unattended reviewer. Evidence: ran `plain_png()` against two in-memory 1×1 PNGs with valid chunk CRCs, one missing its zlib checksum and one containing invalid filter byte 5. Both returned `(1, 1)` instead of refusing the picture before dispatch.

3. **P2.** A malformed reviewer number crashes the runner instead of recording an unavailable verdict. `scripts/enhancement-pass.py:184-186,194` converts arbitrarily long decimal strings with `int()`. Path: the external reviewer returns malformed repetitive output within its output allowance. Evidence: ran `read_reply()` with a 5,000-digit pair number and a complete reply structure. Python raised `ValueError: Exceeds the limit (4300 digits)`. Neither the reply handler at line 429 nor the outer handler at line 551 catches it. Repeated failures therefore never reach the parking threshold.

4. **P2.** Directory links bypass the picture-link refusal. `scripts/enhancement-pass.py:103-106` follows a symbolic link supplied as either input directory. The check at line 66 examines only the final file. Path: an input directory points to another capture set through a symlink. Evidence: traced `find_pairs()` through `Path.is_dir()`, `iterdir()` and `plain_png()`. Reproduce by passing a symlink to a directory containing otherwise valid matching pictures. The reviewer starts despite §32 requiring links to be refused.

## Integration

**Verdict: needs-attention**

5. **P2.** The documented acceptance command cannot run a pass. `scripts/enhancement-pass.py:544-548` requires `--from` on every non-trial invocation, while `todo/01-savers/TODO-03-living-scenes.md:1282` explicitly names a working command without it. Path: the unattended writer follows the checked-off instruction. Evidence: ran `python3 -B scripts/enhancement-pass.py --writer claude --saver drift --painter cpu --pass 1 --subject detail --before . --after .`. It returned `enhancement-pass: it needs --from` before inspecting the pictures. The test helper always supplies the missing argument.

6. **P2.** Previously filed gaps remain eligible for stamping after their TODO sections disappear. `scripts/enhancement-pass.py:274-287,473-488` trusts the saved mapping without resolving its references again. Path: a filed TODO is moved, withdrawn or removed during subsequent plan maintenance. Evidence: traced `file_gap()` validating the reference at line 510, followed by `state_of()` testing only whether the number exists in the mapping. Reproduce by filing every gap, removing the referenced section and running `--status` again. It still returns `filed`, exits zero and explicitly permits stamping.

## Source-defect

**Verdict: needs-attention**

7. **P1.** An extra pass counts without closing any gap it claims to close. `scripts/enhancement-pass.py:397-402,438-449` requires an existing gap number but determines success solely from picture preferences. This contradicts `design/SPEC.md:56`, which requires each extra pass to show its named gaps closed. Path: a reviewer prefers the improved picture while reporting the targeted defect remains visible on both sides. Evidence: ran `standing()` with three counted passes and a fourth better pass naming gap 1, with gap 1 still seen in both pictures. It returned counted passes `[1, 2, 3, 4]`, retained gap 1 and advanced to pass 5. The existing test at `scripts/tests/test_enhancement_pass.py:281-285` actively expects this behaviour through pass 8.

## Consistency

**Verdict: needs-attention**

8. **P2.** The reviewer process starts in the repository despite the scratch-directory requirement. `scripts/enhancement-pass.py:357-358` supplies Codex's `-C` argument, but `scripts/review-dispatch.py:470` launches the executable with `cwd=ROOT`. Path: the pinned CLI or its launcher inspects its initial working directory before applying CLI arguments. Evidence: traced the actual `Popen` call. Reproduce with the stand-in reviewer recording `os.getcwd()` before parsing its arguments. It sees the repository, while the existing test inspects only the directory named by `-C`. The scratch directory should be the actual launch directory.

## Quality

**Verdict: needs-attention**

9. **P2.** The required pixel-preservation test checks only one pixel per image. `scripts/tests/test_enhancement_pass.py:43-48,142-151` extracts a single decompressed shade byte from uniform pictures and checks those values. Path: a change to the PNG rewriting logic corrupts subsequent pixels while preserving the first sample. Evidence: traced the fixture and assertions. Replace every remaining pixel with another shade while preserving the first sample and valid PNG encoding. The test still passes despite §32 requiring the reviewer to receive the same pixels.

10. **P3.** The ownership test accepts a command for the wrong painter. `scripts/tests/test_enhancement_pass.py:384` makes the entire painter argument optional. A CPU ownership section containing only `--saver drift --painter gpu` satisfies its CPU assertion because the expression can stop after `--saver drift`. Remove the CPU command and leave the GPU command to reproduce.

## Optimization

**Verdict: needs-attention**

11. **P3.** PNG chunk accumulation repeatedly copies the entire compressed stream. `scripts/enhancement-pass.py:85` uses `pixels += chunk[8:-4]` on immutable bytes. Reproduce with a large PNG split into thousands of small IDAT chunks. The cumulative copying grows quadratically with chunk count. A bytearray or a single join avoids that cost. No measured runtime target was supplied, so this remains advisory in severity.

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: findings
HIGHEST: P1
OVERALL: needs-attention

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-23T17:10:52Z
- Candidate: 85e2be03a71070b2fd4f5e50aa566a1e14992fad
- Effort: low
- Lenses: plan-delivery, record
- Lines: 60
- Digest: b860dd0b49e7bf16

## Part 1. Completeness

The candidate is incomplete. Three gaps affect the section's delivery and the reliability of its evidence.

1. **present** Blind comparison prompt, structured answers and supplementary questions. `docs/enhancement-pass-prompt.md:1-27`, `scripts/enhancement-pass.py:145-208`, `test_the_further_question_changes_no_verdict`.
2. **missing-in-scope, P1** Complete PNG validation. `scripts/enhancement-pass.py:83-101` accepts an indexed PNG without its required palette. The checked refusal requirement is unmet.
3. **present** Neutral filenames, metadata removal and seeded ordering. `scripts/enhancement-pass.py:422-433`, `test_the_reviewer_is_given_the_pictures_alone`.
4. **present** Pinned reviewer invocation, timeout, cancellation and process cleanup. `scripts/enhancement-pass.py:358-405`, `test_a_reviewer_that_hangs_is_ended_with_its_child`, `test_a_run_that_is_told_to_stop_ends_its_reviewer`.
5. **present** Verdict calculation and incomplete-answer refusal. `scripts/tests/test_enhancement_pass.py:137-148,217-243`.
6. **missing-in-scope, P2** Evidence for unavailable attempts. `scripts/enhancement-pass.py:434-457` discards the pictures when an answer cannot be parsed. The test at `scripts/tests/test_enhancement_pass.py:227` explicitly expects their absence.
7. **present** Atomic publication, interrupted-run cleanup, locking and disk failure handling. `scripts/enhancement-pass.py:310-357`, `scripts/tests/test_enhancement_pass.py:367-395`.
8. **missing-in-scope, P1** Gap closure requires a counted attempt. `scripts/enhancement-pass.py:263-267` closes gaps on an uncounted improvement.
9. **present** Pass sequencing, retry limits, unavailable-reviewer parking and exhaustion. `scripts/enhancement-pass.py:273-285,406-411,465-469`, `scripts/tests/test_enhancement_pass.py:319-366`.
10. **present** Filing, graph resolution and subsequent status checks. `scripts/enhancement-pass.py:478-536`, `test_what_is_open_after_eight_passes_is_filed`.
11. **present** Separation from scheduled reviews. `scripts/tests/test_enhancement_pass.py:408-420`.
12. **present** Workflow and painter ownership integration. `docs/unattended-prompt.md:12`, `docs/todo-workflow.md:20`, `.codex/skills/process-todo-section/SKILL.md:141`, `scripts/tests/test_enhancement_pass.py:438-444`.
13. **present** Real isolated trial. `docs/enhancements/trial/drift/gpu-pass-1-try-1/record.json:6-32` records the planted comparison and pinned reply. I read it back through `load_records`, which returned `better`. Running `python3 scripts/enhancement-pass.py --status --saver drift` reported `needs 3` for both painters.

The section has no graphical surface. Menu, keyboard, dialog and accessibility controls do not apply. I inspected the tests without running the full suite or hooks in this read-only review.

## Part 2. Excellence

The strongest directly comparable alternative is a manually administered blind A/B review using the same pinned reviewer, a complete image archive and a separately maintained gap ledger. It provides an independent record against which each closure can be checked.

The candidate does not yet beat that alternative on evidence reliability.

1. **in-scope, P1** Reject every undecodable comparison image before invoking the reviewer. Target zero accepted indexed PNGs without palettes.
2. **in-scope, P2** Preserve comparison evidence for every recorded attempt. Target 100% of unavailable attempts retaining their submitted pictures.
3. **in-scope, P1** Preserve unresolved gaps through unsuccessful attempts. Target zero gap closures attributable to uncounted attempts.

## Gap list

1. **P1.** Invalid indexed PNGs reach the reviewer. `missing-in-scope`, `in-scope`.
   
   Class: incomplete-png-validation
   
   Path: A damaged or malformed externally supplied indexed PNG enters either comparison folder.
   
   Evidence: ran `python3 -B` with an in-memory 1×1 indexed PNG containing valid IHDR, IDAT and IEND chunks but no PLTE. `plain_png` returned `(1, 1)`. `scripts/enhancement-pass.py:83-101` checks decompression and row filters without requiring the palette. The checked refusal requirement needs a regression covering this input.

2. **P2.** Unavailable attempts lose their comparison pictures. `missing-in-scope`, `in-scope`.
   
   Class: unavailable-record-evidence
   
   Path: The pinned reviewer returns a truncated or malformed answer during an unattended pass.
   
   Evidence: traced `scripts/enhancement-pass.py:442-457`. The exception leaves `pictures` empty and publication receives `{}`. `scripts/tests/test_enhancement_pass.py:227` enforces that omission despite the record requirement at `todo/01-savers/TODO-03-living-scenes.md:1284`. Preserve the submitted pictures alongside the unavailable verdict and reason.

3. **P1.** An uncounted extra attempt closes an existing gap. `missing-in-scope`, `in-scope`.
   
   Class: uncounted-gap-closure
   
   Path: An extra pass targets two open gaps. The reviewer prefers the new picture, sees one gap resolved and the other still present. The attempt does not count.
   
   Evidence: traced `scripts/enhancement-pass.py:249-267`. `counts` returns false, but `standing` removes the resolved gap because `stays` checks only `verdict == "better"`. A subsequent attempt can omit that gap permanently. This contradicts `todo/01-savers/TODO-03-living-scenes.md:1251`. Retain the improvement while requiring counted evidence for closure, with a two-gap regression.

LENS plan-delivery: findings
LENS record: findings
HIGHEST: P1
COMPLETION: gaps

- Implemented: gap 1, only plain 8 bit grey or colour PNGs are taken, so none needs a palette, in 3ce5d90b635f4529151a6070e8a30aab47bcb6c9 at scripts/enhancement-pass.py:89; `python3 -m unittest scripts.tests.test_enhancement_pass` -> 22 tests, OK
- Implemented: gap 2, a try without a verdict keeps the pictures that were shown, in 3ce5d90b635f4529151a6070e8a30aab47bcb6c9 at scripts/enhancement-pass.py:459; `test_half_an_answer_is_no_verdict` -> OK
- Implemented: gap 3, only a try that counts closes a gap, in 3ce5d90b635f4529151a6070e8a30aab47bcb6c9 at scripts/enhancement-pass.py:269; `test_a_try_that_does_not_count_closes_none_of_two_gaps` -> OK

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-23T17:15:45Z
- Candidate: 4d575bb700f82449d144f386383c996ecde24e4d
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 45
- Digest: 7ba48ea35073dd82

1. **open, P1.** PNG validation still accepts undecodable pictures. (recurring: completion, reconciliation 1)

   Class: incomplete-png-validation

   Path: A malformed externally supplied PNG has zero width and an otherwise valid compressed scanline.

   Evidence: ran `python3 -B` with an in-memory PNG. `plain_png` returned `(0, 1)`. The checks at `scripts/enhancement-pass.py:89` and `scripts/enhancement-pass.py:103` allow it. The implementation receipt at `docs/reviews/01-savers/D01-T03-s32.md:223` addresses indexed images but leaves the complete validation obligation unmet.

2. **closed.** Unavailable attempts retain their pictures.

   Class: unavailable-record-evidence

   Verified the resolving commit `3ce5d90b`, publication at `scripts/enhancement-pass.py:459`, picture validation at `scripts/enhancement-pass.py:238`, and the regression at `scripts/tests/test_enhancement_pass.py:236`. The passing implementation receipt is at `docs/reviews/01-savers/D01-T03-s32.md:224`.

3. **closed.** Only counted attempts close gaps.

   Class: uncounted-gap-closure

   Verified the resolving commit `3ce5d90b` and the counted-attempt condition at `scripts/enhancement-pass.py:269`. The two-gap regression at `scripts/tests/test_enhancement_pass.py:323` exercises both unsuccessful and successful closure. The passing implementation receipt is at `docs/reviews/01-savers/D01-T03-s32.md:225`.

4. **P1.** The repair removes transparency from valid comparison pictures.

   Class: png-transparency-loss

   Path: An externally supplied grayscale or truecolour PNG uses a valid `tRNS` chunk to identify transparent pixels.

   Evidence: ran `python3 -B` with a valid 1×1 grayscale PNG containing a transparent black pixel. `plain_png` accepted it and returned bytes without `tRNS`. The changed whitelist at `scripts/enhancement-pass.py:93` turns that pixel opaque, violating the same-pixels requirement at `todo/01-savers/TODO-03-living-scenes.md:1281`. The reviewer can consequently judge a different picture.

5. **P2.** The repair rejects valid indexed PNGs previously supported.

   Class: png-format-narrowing

   Path: A comparison folder contains a valid palette-encoded close-up produced by a PNG optimiser.

   Evidence: ran `python3 -B` with a valid 1×1 indexed PNG containing its required palette. `scripts/enhancement-pass.py:87` rejects the entire colour type. The repair also rejects valid 16-bit pictures. The unchanged contract at `todo/01-savers/TODO-03-living-scenes.md:1281` contains neither restriction.

The section text is unchanged between the reviewed commits. I verified the full repair diff and resolving commit locations. The supplied suite results were not independently rerun in this read-only review.

LENS adversarial: findings
LENS integration: findings
LENS plan-delivery: findings
LENS record: clean
HIGHEST: P1
RECURRING: 2
RECONCILIATION: gaps

- Redesign: incomplete-png-validation came back in a second pass, so the mechanism that kept making it, a PNG reader of our own, is gone. Pillow decodes each picture whole, what it lets pass (a lost end, lost rows, a missing palette) is looked for beside it, and a new PNG is written from the pixels alone, in e8e67a97d3b56f0b8ef7f8a6489f6203bb5992a2 at scripts/enhancement-pass.py:90. The regression is for the class: every cut of a file, every kind of fault named so far, and 4000 files damaged at random with their check sums made right are refused or shown and never end the run; `test_what_cannot_be_drawn_is_refused_and_every_still_png_is_shown_as_it_is` -> OK
- Implemented: gap 1, no picture that cannot be drawn whole reaches a reviewer, in e8e67a97d3b56f0b8ef7f8a6489f6203bb5992a2 at scripts/enhancement-pass.py:90; `python3 -m unittest scripts.tests.test_enhancement_pass` -> 24 tests, OK
- Implemented: gap 4, transparency stays, in e8e67a97d3b56f0b8ef7f8a6489f6203bb5992a2 at scripts/enhancement-pass.py:90; the same test, "clear grey", "clear colour" and "clear palette" -> OK
- Implemented: gap 5, indexed, 1 bit, 16 bit and interlaced pictures are taken, in e8e67a97d3b56f0b8ef7f8a6489f6203bb5992a2 at scripts/enhancement-pass.py:90; the same test -> OK

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-23T17:40:05Z
- Candidate: daefcf6579cb9be6c4a0da2e70192b3f26554cad
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 51
- Digest: 9905ab990bdd77e4

1. **open, P1.** PNG validation still accepts damaged pictures. (recurring: completion, reconciliation 1, reconciliation 2)

   Class: incomplete-png-validation

   Path: An externally supplied indexed PNG references a colour outside its palette, or a comparison PNG has a damaged final checksum.

   Evidence: ran `python3 -B` against `plain_png` with both inputs. The invalid palette index became opaque black, and the corrupted IEND checksum was accepted. `scripts/enhancement-pass.py:108` and `scripts/enhancement-pass.py:112` do not establish complete validity. The implementation receipt at `docs/reviews/01-savers/D01-T03-s32.md:285` leaves the original refusal obligation unmet.

2. **closed.** Unavailable attempts retain their comparison pictures.

   Class: unavailable-record-evidence

   Verified resolving commit `3ce5d90b`, the passing receipt at `docs/reviews/01-savers/D01-T03-s32.md:224`, unconditional publication at `scripts/enhancement-pass.py:477`, and the regression at `scripts/tests/test_enhancement_pass.py:310`.

3. **closed.** Only counted attempts close existing gaps.

   Class: uncounted-gap-closure

   Verified resolving commit `3ce5d90b`, the passing receipt at `docs/reviews/01-savers/D01-T03-s32.md:225`, the counted-attempt condition at `scripts/enhancement-pass.py:287`, and the two-gap regression at `scripts/tests/test_enhancement_pass.py:397`.

4. **open, P1.** Valid transparent pictures can still become opaque. (recurring: reconciliation 1, reconciliation 2)

   Class: png-transparency-loss

   Path: An externally supplied 16-bit grayscale or truecolour PNG identifies a transparent pixel through `tRNS`.

   Evidence: ran `python3 -B` with both valid formats using transparent sample `0x8010`. Both returned RGBA `(128, 128, 128, 255)` instead of alpha zero. The conversion at `scripts/enhancement-pass.py:115` through `scripts/enhancement-pass.py:118` loses transparency. The receipt at `docs/reviews/01-savers/D01-T03-s32.md:286` covers narrower examples.

5. **closed.** Valid indexed and higher-depth PNG formats are accepted again.

   Class: png-format-narrowing

   Verified resolving commit `e8e67a97`, the passing receipt at `docs/reviews/01-savers/D01-T03-s32.md:287`, and format coverage at `scripts/tests/test_enhancement_pass.py:270`. An independent in-memory indexed PNG returned its expected colour `(97, 98, 99, 255)`. Pixel precision is a separate defect below.

6. **P2.** Re-encoding discards genuine 16-bit pixel differences. (recurring: reconciliation 2)

   Class: png-sample-precision-loss

   Path: A painter supplies 16-bit close-ups whose subtle shading changes occupy the lower eight bits.

   Evidence: ran `python3 -B` with distinct grayscale samples `0x8010` and `0x8011`. Both became identical eight-bit samples of 128. `scripts/enhancement-pass.py:117` explicitly reduces precision, and `scripts/tests/test_enhancement_pass.py:279` accepts that reduction. This weakens the same-pixels requirement at `todo/01-savers/TODO-03-living-scenes.md:1281`.

The section contract is unchanged across the full repair. I verified the resolving commit locations and ran targeted read-only probes. The supplied full-suite and mutation results were not independently rerun.

LENS adversarial: findings
LENS integration: findings
LENS plan-delivery: findings
LENS record: clean
HIGHEST: P1
RECURRING: 3
RECONCILIATION: gaps
