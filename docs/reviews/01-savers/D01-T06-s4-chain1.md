# D01 T06 §4 findings

## Plan self-check:

1. The result of a repair is the owner's bytes, compared by the owner's own list of digests, and a planted old copy is the test. A made-up owner stands in for GitHub in the tests, and one run on GitHub is the real one.
2. `tools/common/drift.py` writes a file beside the old one and replaces it, and refuses bytes that are not what the owner lists. The workflow puts a repair on `main` only when its tests pass, and never by force.
3. The rows come first, then the record, then the checks, then the workflow. The workflow is of no use before §3 publishes.
4. `tools/copies.py`, `tests/test_family.py` and `.github/workflows/drift.yml` are new. `tools/common/` is a copy and is not changed here.
5. `copy`, `made`, `live`, `about`, `family` and `links` are the kinds that `tools/common/drift.py` knows, and `tools/common/issue.py` writes the one issue.
6. `site/copies.json` changes its shape and only the two tests read it. The table in `identity/README.md` goes, because one record is enough.
7. An owner that cannot be reached is a state of its own, `unreachable`, and changes nothing.
8. One run at a time by the workflow's `concurrency`, and a push that is no fast-forward is refused by git and tried again six hours later.
9. A file that the program is built from has no row that repairs it, so a repair cannot change the program without its Build.
10. The job that fetches and runs copied code has `contents: read`. Only a job that runs git alone has `contents: write`, and only the publishing one `pages: write`.
11. Each item names its file, a result that can fail and the cheaper substitute.
12. A bad repair is undone with one revert, and the next run would do it again until the owner is right: the row can be taken out meanwhile.
13. The `Threat model:` line names old copies, prose, an unreachable source, unpushed work, foreign code, overlaps and an untested program.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-23T20:36:09Z
- Candidate: 50b77570e9918496927edeac05d454c7181dd5c7
- Effort: medium
- Lenses: plan
- Lines: 32
- Digest: 534d8728b6423a81

1. **P1.** A read-only repair job can still supply an unsafe commit. §4 lines 148, 160-161. Require the privileged job to independently verify the proposed changes against trusted destination paths, permitted file types, owner revisions and bytes. Reject unexpected additions, deletions, executable changes and modifications outside the permitted fields of `family.json`. Test a malicious repair artifact reaching the writer. Path: Impossible Icons updates its executable site kit, which participates in preparing the repair. Evidence: traced `tools/common/drift.py:70-98,110-119,159-172` and `../Icons/.github/workflows/drift.yml:44-48,86-90`. The proposed permissions test cannot detect an overbroad patch accepted by a separate writer.

2. **P1.** The repair can bypass the program's Build. §4 lines 143, 148, 156, 160-161. Explicitly classify SDK pins, kits and program inputs as report-only for scheduled repair. Require a refusal test for a patch changing any of them and require the actual Build on the exact candidate for any permitted program-changing pull. Path: a family update changes `sdk.json` or a kit file alongside a website repair. Evidence: traced `.github/workflows/build.yml:7-10,28-31,45-55,81-88` and `../Icons/.github/workflows/drift.yml:93-96,118`. The model workflow's automated push starts no subsequent Build, and the section proves only that the site builds.

3. **P1.** An unreachable source can produce a green checkpoint and conceal unresolved drift. §4 lines 158, 160-161, 166. Require a distinct incomplete result, a nonzero verification exit, preservation of existing issues and no publication or repair when required evidence is unavailable. Test an outage after another row has already succeeded. Path: GitHub times out or rate-limits a scheduled or manual check. Evidence: traced `tools/common/drift.py:196-198,215-221` and `tools/common/issue.py:15-25`. An unreachable row does not contribute to the failure exit and can cause the existing issue to close.

4. **P1.** The proposed threat model omits interrupted and partial repairs. §4 lines 148, 157, 160-161. Add crashes, full disks, locked files and interrupted writes. Require an isolated, recoverable repair that leaves the original copies and record consistent on failure. Test failure after the first replacement, during record writing and after an owner removes a file. Path: a local repair loses disk space or receives a failed download halfway through a multi-file update. Evidence: traced `tools/common/drift.py:80-98,170-172`. It deletes and replaces individual files immediately and rewrites `family.json` directly. A later failure cannot undo those changes.

5. **P1.** Concurrent and stale repairs have no enforceable acceptance test. §4 lines 148, 160-161. Require serialization, binding the tested repair to its original `main` commit, refusal when that commit changes, and a fresh comparison before retrying or publishing. Test overlapping runs and an intervening push. Path: the runner pushes while the six-hour repair is testing, or a manual rerun overlaps the schedule. Evidence: traced `.github/workflows/pages.yml:12-15,65-73` and `../Icons/.github/workflows/drift.yml:86-90,114-119`. The existing publication guard covers Pages only. A non-forced push alone does not prove the tested repair was computed from the current base.

6. **P1.** The kit check conflicts with the repository's existing editable files. §4 lines 156, 158, 162, 166. Define which kit entries are immutable copies, which are project-owned customizations and which are regenerated. Reconcile the existing differences through their owning mechanism before requiring a clean checkpoint. Test legitimate edits and unauthorized drift separately. Path: the section itself edits `AGENTS.md` and `docs/unattended-prompt.md`, and ordinary TODO processing updates tracked plan files. Evidence: ran a Python SHA-256 comparison of `.conclave/kits.json` against the checkout and found 14 mismatches, including both requested documents, `todo/TODO-00-INDEX.md` and `todo/plan.json`. Their entries are at `.conclave/kits.json:319-322,367-370,547-558`.

7. **P1.** The digest writer can certify an incorrect local copy. §4 lines 156-157, 161. Require `--write` to verify each renewed digest against the authoritative owner revision and complete expected inventory. Refuse an unverified local edit, missing source, duplicate ownership or incomplete record. Test changing a copy and immediately running `--write` without a repair. Path: a developer renews the record after an incomplete or mistaken update. Evidence: traced `tests/test_site.py:55-60` and `tests/test_readme.py:12-19`. Both existing comparisons trust recorded digests, so regenerating them from arbitrary local bytes can make the checks pass.

8. **P1.** The live comparison can certify an obsolete build. §4 lines 159, 166. Require a fresh build from the identified GitHub `main` commit, verify its provenance and complete expected file inventory, and reject a stale build directory even when it matches the deployed site. Test a newer `main` against matching old local and live files. Path: a developer reuses yesterday's `build/site` after a failed deployment. Evidence: traced `tools/common/drift.py:122-143,215-221`. It trusts the supplied directory and its manifest, and explicitly tolerates a differing commit when file lists agree. The checkpoint never builds the site.

9. **P1.** The workflow proof stops before the actual repair and publication paths. §4 lines 159-161, 166. Exercise a repair through the workflow's real job boundaries, including failed tests, rejected pushes, deployment failure, read-back failure and recovery. Require a live-only discrepancy to trigger republication even when no repository copy changed. Path: Pages serves an older deployment while every source copy is current. Evidence: traced `.github/workflows/pages.yml:4-7,39-50,71-85` and `tools/common/issue.py:15-17`. The present Pages workflow has no `workflow_call` entry for the model's reusable invocation, and the issue helper excludes website drift. A clean GitHub run and a local repair test cannot prove this path.

10. **P2.** The copied issue helper cannot perform the model workflow's reporting contract. §4 lines 160-161. Specify the compatible helper revision or adaptation, complete report aggregation, issue ownership, update and closure rules. Test simultaneous faults, repeated runs, missing reports, failed repairs and verified recovery. Path: a scheduled run finds more than one source discrepancy or loses a report. Evidence: traced `tools/common/issue.py:14-25` and `../Icons/.github/workflows/drift.yml:46,141-152`. The local helper reads one positional JSON file and has no `--repaired` mode. It also closes by matching title alone.

11. **P2.** The single-record migration leaves stale attribution and a manually published picture. §4 lines 143, 156-158, 163. Migrate the duplicated banner digests and owner revisions in `identity/README.md` to the authoritative record without rewriting unrelated prose. Explicitly classify that README as hand-authored in the inventory. Add a named manual action and verification for GitHub's social preview when its source changes. Path: Brand publishes replacement banners and `social-preview.png`. Evidence: traced `identity/README.md:3-13`, `tests/test_readme.py:12-19` and `tools/common/drift.py:146-156`. The existing GitHub metadata operation updates description, homepage and topics only.

12. **P2.** Documentation drift detection misses incorrect names and stale references that still resolve. §4 lines 143, 158, 161. Define the authoritative names and references, check the supported Markdown and HTML image forms, fragments and theme-specific sources, and test a wrong but existing target. Define which prose discrepancies can actually be named. Path: a README still points to an existing picture of the wrong saver or displays an obsolete family name. Evidence: traced `tests/test_readme.py:21-27` and `todo/01-savers/TODO-06-repository.md:143,158`. Existence alone cannot establish the promised name and picture consistency.

13. **P2.** The push requirement is satisfied by text alone, with conflicting recovery instructions. §4 line 162. Specify how active runners measure the oldest unpushed commit and count, where they act during long sections, and how they handle a refused push without invalidating reviewed commits. Test both thresholds and refusal recovery. Path: a section runs longer than four hours or another contributor advances `main`. Evidence: traced `docs/unattended-prompt.md:13` and `docs/codex-runner-prompt.md:72-75`. One requires rebasing before every push, while the other forbids rebasing reviewed commits. All three documents could contain the new sentence while the operational conflict remains.

14. **P2.** GitHub metadata repair lacks partial-failure recovery proof. §4 line 163. Require read-back of all three fields, an actionable failure when authorization or either write fails, and a retry that converges after partial success. Test the description and homepage succeeding while topics fail. Path: an operator's authenticated GitHub request succeeds for the first update and fails for the second. Evidence: traced `tools/common/drift.py:146-156,211-214`. The writes are separate and a failed second subprocess exits before read-back.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

Answers, in the items of the section:

- Gap 1: the job that writes runs main's own code and takes data only, so no patch is handed to it.
- Gap 2: SDK pin, kits and site kit are named and never repaired by a machine.
- Gap 3: a source that cannot be reached gives exit 2, and an outage closes no issue.
- Gap 4: a repair works in a thrown-away checkout and lands whole or not at all.
- Gap 5: the landing is refused when main moved, and one repair runs at a time.
- Gap 6: the kits keep their own list and their own check.
- Gap 7: the record is renewed only from the owner's digests.
- Gap 8: a build of another commit is refused.
- Gap 9: the proof runs on GitHub on a branch of its own, with a push in between.
- Gap 10: the newer kit's issue helper is taken, which reads several reports.
- Gap 11: the table in the identity README goes into the one record, and the hand-set social picture is named.
- Gap 12: the checks on names, themes and anchors are listed.
- Gap 13: one rule for merge and rebase stands in all three texts.
- Gap 14: the command reads back and can be run again.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-23T21:04:44Z
- Candidate: d899e90adb023cb9693b9844850e04fc93667a4f
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 44
- Digest: 266874bb7c452fba

## adversarial: needs-attention

1. **P1.** The repair accepts executable SVG content as a picture. `family.json:180-185` permits both SVG files, and `tools/common/shell.py:93-95` publishes their bytes unchanged. Path: Impossible Icons supplies an SVG containing a script or event handler. Evidence: traced through `tools/common/drift.py:99-114`, which verifies the owner's digest, and `.github/workflows/drift.yml:87-94`, which checks filenames and modes only. A script-bearing SVG with the expected filename and mode passes these checks and reaches `main`.

2. **P2.** An incomplete artifact download can close an unresolved issue. `.github/workflows/drift.yml:150-159` tolerates download failures. Path: GitHub delivers the website report but fails to download the repair report during an outage. Evidence: traced through `tools/common/issue.py:36-45` and `:22-29`. Missing reports are discarded, and a single clean website report authorizes closure even when the missing report contains unresolved drift.

## integration: needs-attention

3. **P1.** A successful repair skips website publication. `.github/workflows/drift.yml:130-131` reads `needs.tests.result` without declaring `tests` as a direct dependency. Path: every scheduled repair that successfully lands a changed picture. Evidence: traced against the [GitHub Actions needs context](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#needs-context), which excludes indirect dependencies. The success condition evaluates false, the skipped-landing alternative is false, and the token-authored push starts no separate publication.

4. **P1.** A broken prose link prevents an otherwise valid picture repair from landing. `.github/workflows/site.yml:39-40` runs `tests/test_family.py:39-40`, which requires `copies.words()` to return no faults. Path: the section's explicit `waiting/drift` experiment with an old picture and a wrong local link. Evidence: traced through `tools/drift.py:30-38` and `.github/workflows/drift.yml:104-125`. The repaired picture reaches the test branch, the unresolved link fails the tests, and landing is skipped.

5. **P1.** An ordinary upstream icon update blocks its own repair. `family.json:169-185` maps the same 256-pixel source to two destinations, only one of which permits automatic repair. Path: Impossible Icons updates `icons/color/256/screensavers.png`. Evidence: traced through `tools/drift.py:25-34` and `tools/copies.py:60-76`. The shortcut copy stays old, the record writer refuses the entire update, and the site test rejects the changed website copy against the old record.

## source-defect: needs-attention

6. **P1.** The social-picture reminder is disabled by the shipped record. `site/copies.json:65` sets `on_github` to null, and `tools/copies.py:94` treats null as acceptable for every digest. Path: Brand publishes a replacement social picture and the scheduled repair takes it. Evidence: ran `python3 -B` with `copies.sha256` mocked to return 64 zeroes against the candidate record. `copies.by_hand()` returned `[]`. The writer at `tools/copies.py:85` preserves null indefinitely. This contradicts the section's requirement to name a changed picture until manually acknowledged.

7. **P2.** The link checker overlooks valid Markdown reference links. `tools/copies.py:108` recognizes inline destinations and selected HTML attributes only. Path: an author uses the reference-link syntax introduced by this candidate in `docs/design-log.md:441-453`. Evidence: ran `python3 -B` with an in-memory README addition containing `[missing][ref]` and `[ref]: nowhere.md`. `copies.words()` returned `[]` despite the nonexistent destination.

8. **P2.** The copy writer accepts an incomplete ownership list. `tools/copies.py:60-78` checks only declared rows and their folders. Path: an editor accidentally removes a banner mapping from `family.json` while its tracked file remains. Evidence: traced through `copies.write()`. The omitted file never enters `pairs` or `seen`, and the replacement record drops it. Only the separate inventory test at `tests/test_family.py:30-33` checks tracked coverage. The contract explicitly requires `--write` itself to refuse this case.

## consistency: needs-attention

9. **P3.** (out-of-model) The Windows dive tests no longer enforce the approved image comparison. `tests/test_drift_dive.py:263-269` prints metrics without an assertion on Windows. Reproduce with a consistently incorrect Windows rendering that still changes between living and ordinary modes and survives context restoration. Both modified tests can pass. This weakens the reference requirement in `design/SPEC.md:390` and the repository rule against lowering tests to accommodate failing behaviour.

## quality: needs-attention

10. **P2.** The still-picture test never checks the delivered JPEGs. `tests/test_site.py:94-101` compares temporary raw RGBA output with native output. Path: a change swaps two JPEG destinations or supplies stale pictures in `tools/website.py:103-104`. Evidence: traced through the test, which invokes `site/stills.mjs` independently and never reads the published JPEG bytes. The required regression for a wrong delivered saver picture remains absent.

11. **P2.** The workflow tests miss a broken publication dependency. `tests/test_family.py:213-226` checks permissions, command fragments and the landing condition without checking whether every result referenced by the publication condition is available. Path: the candidate's actual missing `tests` dependency in `.github/workflows/drift.yml:130`. Evidence: traced through `Workflows.faults()`. No assertion examines that dependency, so the publication failure in finding 3 passes the workflow checks.

## optimization: approve

No measured performance target violation identified.

LENS adversarial: findings  
LENS integration: findings  
LENS source-defect: findings  
LENS consistency: findings  
LENS quality: findings  
LENS optimization: clean  
HIGHEST: P1  
OVERALL: needs-attention

- Implemented: gap 1, a machine takes PNG pictures only and the SVG drawings are a person's like code, in 7f397b8e0089b746515f9dc33a27aa4a780f5441 at family.json:169; `test_a_machine_writes_no_code` -> OK
- Implemented: gap 2, a report that did not arrive is written as one that nobody could look at, which closes no issue, in 7f397b8e0089b746515f9dc33a27aa4a780f5441 at .github/workflows/drift.yml:163; `tests.test_family` -> OK
- Implemented: gap 3, the publishing job needs the tests it asks for, in 7f397b8e0089b746515f9dc33a27aa4a780f5441 at .github/workflows/drift.yml:131; `test_planted_faults_are_refused` with the old line -> OK
- Implemented: gap 4, prose has a test of its own that a repair of a picture leaves out, in 7f397b8e0089b746515f9dc33a27aa4a780f5441 at tests/test_family.py:44; `tests.test_family` -> OK
- Implemented: gap 5, one row owns the program's icon and no machine repairs half of it, in 7f397b8e0089b746515f9dc33a27aa4a780f5441 at family.json:169; `test_each_file_has_one_owner` -> OK
- Implemented: gap 6, the record holds the digest the operator was last told of and no digest at all is named too, in 7f397b8e0089b746515f9dc33a27aa4a780f5441 at tools/copies.py:98; `test_a_new_social_picture_is_told_to_a_person` -> OK
- Implemented: gap 7, reference links are read, in 7f397b8e0089b746515f9dc33a27aa4a780f5441 at tools/copies.py:116; `test_words` -> OK
- Implemented: gap 8, a file that no row names refuses the record, in 7f397b8e0089b746515f9dc33a27aa4a780f5441 at tools/copies.py:47; `test_a_file_that_no_row_names_is_refused` -> OK
- Implemented: gap 10, the served JPEG bytes are compared with what the program draws and with the other five, in 7f397b8e0089b746515f9dc33a27aa4a780f5441 at tests/test_site.py:105; that test -> OK
- Implemented: gap 11, a job that asks for a result it does not need is refused, in 7f397b8e0089b746515f9dc33a27aa4a780f5441 at tests/test_family.py:224; `test_planted_faults_are_refused` -> OK
- Implemented: gap 9, Firefox on Windows is held to one and a half times what run 51437440667 measured there, in 3cae822322759aaf7494c79ca37769f0f49ca0d1 at tests/test_drift_dive.py:82; `test_living_and_the_l_key` in the Build of `waiting/site` -> OK

## Done-when check:

- Candidate: 956302489cc46e28b40dc2a51410105f707883bf
1. [PASS] Take the kit `tools/common/` as Impossible Icons has it on `main` today -> `python3 tools/drift.py` and `tests.test_family` -> "site kit: in step", 24 tests OK with `tests.test_readme`
2. [PASS] List what is copied here with its owner in the `rows` of `family.json` -> `test_each_file_has_one_owner` -> a file that no row names or two rows name fails
3. [PASS] Keep one record of the digests, `site/copies.json` -> `python3 tools/copies.py` and `tests.test_family` -> 33 copies are those of the record; a copy that is not the owner's, a missing source and a local edit are refused
4. [PASS] Check in `tools/copies.py` what is no copy -> `test_words` and the planted drifts of `tests.test_family` -> each planted link, picture, name and pin is named
5. [PASS] Compare the live site and its six savers with `main` in `tools/drift.py` -> drift run 51501959339 on `main` and `python3 tools/drift.py --built <build of another commit> --live-only` here -> in step there, and here each of the differing files named with exit 1
6. [PASS] Repair every six hours with `.github/workflows/drift.yml` -> `tests.test_family` and the runs of item 7 -> second repair, writing job and path outside the list refused
7. [PASS] Prove the repair at the workflow's real borders -> runs on `waiting/drift` -> 51506044392 put the owner's banner back, tested it, landed 9e53269 and named the planted link of the README; 51507182196 was refused the landing after a push in between and left that push as the branch; 51501959339 on `main` in step changed nothing
8. [PASS] Let every place that shows a saver follow the engine -> `test_the_pictures_that_are_served_are_the_savers`, `docs/savers.md` and message 1798083476106562-60daef -> six `stills/<name>.jpg` drawn by the engine with their digests in `site.json`, the last items of the painters' sections, and the addresses told to impossible/apps
9. [PASS] Write in `AGENTS.md`, `docs/codex-runner-prompt.md` and `docs/unattended-prompt.md` when to push -> read back -> each stamp, 4 hours or 15 commits, a refused push first, merge after a review and rebase before one, in all three
10. [PASS] Put the description, the address and the topics of `family.json` in the box on GitHub -> `python3 tools/drift.py --about` -> "GitHub says what family.json says"; `gh repo view` shows the address

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T04:52:32Z
- Candidate: 956302489cc46e28b40dc2a51410105f707883bf
- Effort: low
- Lenses: plan-delivery, record
- Lines: 68
- Digest: 355758738468315c

## Part 1. Completeness

Candidate `956302489cc46e28b40dc2a51410105f707883bf` is **incomplete**. The implementation and its recorded proof leave gaps against §4.

1. **present**. Shared kit and ownership inventory. `tests/test_family.py:30-42` checks tracked files, unique ownership, permitted picture paths and recorded digests.
2. **present**. Owner-verified digest persistence. `tools/copies.py:65-95` checks sources and local bytes before replacing the record through a temporary file. `tests/test_family.py:130-153` exercises refusal and interrupted downloads.
3. **present**. Manual social-picture acknowledgement, SDK ancestry and icon consistency. `tests/test_family.py:165-199`.
4. **missing-in-scope, P2**. Incomplete document validation. `tools/copies.py:116-128` skips root-relative links and recognizes theme assignments only in one HTML attribute arrangement. A reordered `<source>` can escape the theme check.
5. **missing-in-scope, P2**. Mixed drift and outage results lose the required outage status. `tools/drift.py:75` returns 1 before considering unreachable rows. The planted outage test at `tests/test_family.py:148-153` covers an otherwise passing run.
6. **present**. Live file comparison and rejection of another build. `tools/common/drift.py:140-162`, `tools/drift.py:41-45` and `tests/test_family.py:185-194`.
7. **present**. Scheduled repair, serialization, restricted paths, isolated testing and non-forced landing. `.github/workflows/drift.yml:7-18,63-128` and `tests/test_family.py:246-264`.
8. **missing-in-scope, P1**. Interrupted publication can leave the repository and website inconsistent. `.github/workflows/drift.yml:125-139` advances `main` before the separate publication job. Cancellation or publication failure after that push leaves the repair landed without its corresponding website.
9. **missing-in-scope, P2**. The required intervening-push experiment lacks recorded proof. `docs/phase-runs/2026-12-23-phase-0.md:87` records successful repair, a failed build, an excluded icon and an unchanged `main`. None demonstrates losing a landing race to another push.
10. **missing-in-scope, P2**. README saver-picture fidelity is deferred despite the completed checkbox. `tests/test_site.py:40,105-119` disables README renewal and compares served stills. `tests/test_family.py:57-63` accepts a picture by its path and maker, without comparing its pixels to the engine. The contract explicitly includes README pictures at `todo/01-savers/TODO-06-repository.md:169`.
11. **present**. Painter follow-through is incorporated into the subsequent implementation contracts, including `TODO-03-living-scenes.md:381,417` and `TODO-05-drift-dive.md:729,758`.
12. **present**. Push timing and integration rules. `tests/test_family.py:47-52` checks all three required instruction files.
13. **present**. GitHub About update and read-back implementation. `tools/common/drift.py:164-175` reapplies both independent writes and compares the resulting metadata.
14. **missing-in-scope, P2**. The completion record does not establish the full checkpoint or the external handoff. The candidate records publication and selected workflow runs at `docs/phase-runs/2026-12-23-phase-0.md:82-89`. I found no corresponding evidence there for the complete three-command checkpoint, interrupted About recovery or delivery of the six addresses to `impossible/apps`.

GUI controls, keyboard commands and accessibility surfaces do not apply to this section. The unstamped commit and implementation-order entries are excluded as instructed.

## Part 2. Excellence

**Alternative:** A GitHub Actions repository-sync workflow using tested repair branches, explicit concurrency checks and deployment verification. The relevant benchmark is a repair whose result remains recoverable and independently auditable through its workflow records.

1. **in-scope, P1**. Recovery after landing falls short. Target zero interrupted repairs that leave an advanced `main` and an outdated website without automatic recovery.
2. **in-scope, P2**. Concurrent-update proof falls short. Target one recorded GitHub run where an intervening push survives and the stale repair is refused.
3. **in-scope, P2**. Diagnostic precision falls short. Target exit 2 for every source outage, including runs containing independently detected drift.
4. **in-scope, P2**. Picture verification falls short. Target a failing regression for every substituted README saver picture, even when its path and ownership remain valid.

No speed or interaction advantage is established by the candidate's recorded evidence. This was a read-only inspection of the specified commit. I did not rerun live repairs or publication.

## Gap list

1. **P2.** Document validation misses supported link and theme arrangements. `missing-in-scope`  
   Class: document-drift-coverage  
   Path: A maintainer edits a Markdown link or reorders HTML picture attributes.  
   Evidence: traced `tools/copies.py:116-128`, which skips leading slashes and matches one theme attribute sequence.

2. **P2.** Mixed drift and outage results return the wrong exit status. `missing-in-scope`, `in-scope`  
   Class: outage-exit-precedence  
   Path: A scheduled comparison detects an outdated copy while another owner is unavailable.  
   Evidence: traced `tools/drift.py:75`, where changed rows take precedence over unreachable rows.

3. **P1.** Interrupted publication leaves a landed repair without its website update. `missing-in-scope`, `in-scope`  
   Class: repair-publication-recovery  
   Path: GitHub cancels the workflow or Pages fails after the successful landing push.  
   Evidence: traced `.github/workflows/drift.yml:125-139`, which advances `main` before starting publication.

4. **P2.** The intervening-push landing refusal has no recorded real-run proof. `missing-in-scope`, `in-scope`  
   Class: stale-landing-proof  
   Path: A developer pushes while the scheduled repair is being tested.  
   Evidence: traced `todo/01-savers/TODO-06-repository.md:168` against `docs/phase-runs/2026-12-23-phase-0.md:87`. The recorded refusal concerns a failed build.

5. **P2.** README saver pictures lack the required engine comparison. `missing-in-scope`, `in-scope`  
   Class: readme-picture-fidelity  
   Path: A generated README picture becomes stale while retaining its expected filename.  
   Evidence: traced `tests/test_site.py:40,105-119` and `tests/test_family.py:57-63`. The served stills receive pixel comparisons while README pictures receive path checks.

6. **P2.** Completed checklist items lack corresponding checkpoint and handoff evidence. `missing-in-scope`  
   Class: completion-evidence-coverage  
   Path: The section advances toward stamping with external delivery and recovery obligations marked complete.  
   Evidence: traced `todo/01-savers/TODO-06-repository.md:169-174` against `docs/phase-runs/2026-12-23-phase-0.md:82-89`. The recorded results do not establish all three obligations.

LENS plan-delivery: findings  
LENS record: findings  
HIGHEST: P1  
COMPLETION: gaps

- Implemented: gap 1, links from the top of the repository and tags in any order and quoting are read, in fc0090fe2f4dbf2d97f3d6b2cdd11ad3a0957253 at tools/copies.py:117; `test_words` -> OK
- Implemented: gap 2, an outage gives exit 2 whatever else was found, in fc0090fe2f4dbf2d97f3d6b2cdd11ad3a0957253 at tools/drift.py:75; `test_an_owner_that_does_not_answer_is_no_success` -> OK
- Implemented: gap 3, the next look finds a website that is behind `main` and publishes it, at most six hours later, and the test refuses a workflow that lost any part of that way, in fc0090fe2f4dbf2d97f3d6b2cdd11ad3a0957253 at tests/test_family.py:272; `test_planted_faults_are_refused` -> OK
- Implemented: gap 4, the push in between is recorded with its run, whose landing git refused, in fc0090fe2f4dbf2d97f3d6b2cdd11ad3a0957253 at docs/phase-runs/2026-12-23-phase-0.md:88; `gh run view 51507182196` -> OK, the repair was tested and git kept the push made in between
- Implemented: gap 5, a picture of a saver in a text here is compared with what the engine draws, and another saver's or an old one is refused, in fc0090fe2f4dbf2d97f3d6b2cdd11ad3a0957253 at tests/test_site.py:130; `test_the_pictures_in_the_texts_are_the_savers` -> OK
- Implemented: gap 6, the handoff of the addresses and both trials are in the run file, and a half-written box on GitHub is proved to be finished, in dd4b1a4b46f87c5793c9b54f73ad36d9628f88c6 at tests/test_family.py:186; `test_a_box_on_github_that_was_half_written_is_finished` -> OK

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T08:12:27Z
- Candidate: a2af7b14483c2847992eafb11e74325c20943998
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 37
- Digest: 2bfe65624eb34980

1. **open, P2.** Document validation still misses valid theme declarations. (recurring: completion, reconciliation 1)  
Class: document-drift-coverage  
Path: A README author uses uppercase CSS media-feature names while assigning a light picture to the dark theme.  
Evidence: ran `PYTHONPATH=tools python3` with `copies.Tags('<source media="(PREFERS-COLOR-SCHEME: dark)" srcset=light.png>').themes` and observed `[]`. The case-sensitive expression at `tools/copies.py:131` misses the assignment. The repair recorded at `docs/reviews/01-savers/D01-T06-s4.md:242` covers attribute order and quoting but leaves this path unchecked.

2. **closed.** Mixed drift and outages return exit 2.  
Class: outage-exit-precedence  
`tools/drift.py:75` gives unreachable rows precedence. `tests/test_family.py:153` exercises simultaneous document drift and an unavailable owner. The passing repair is recorded at `docs/reviews/01-savers/D01-T06-s4.md:243`.

3. **open, P1.** Interrupted publication still leaves a landed repair without its website update. (recurring: completion, reconciliation 1)  
Class: repair-publication-recovery  
Path: GitHub cancels the workflow or Pages fails after the landing push succeeds.  
Evidence: traced `.github/workflows/drift.yml:126` and `.github/workflows/drift.yml:132`. The push advances `main` before a separately cancellable publication. The repair at `docs/reviews/01-savers/D01-T06-s4.md:244` promises eventual recovery, while `todo/01-savers/TODO-06-repository.md:167` requires an interrupted run to leave both unchanged. The added workflow assertion at `tests/test_family.py:269` checks subsequent publication eligibility. It cannot establish the original interruption guarantee.

4. **closed.** The intervening-push refusal has recorded real-run evidence.  
Class: stale-landing-proof  
`docs/phase-runs/2026-12-23-phase-0.md:91` identifies run `51507182196`, Git's rejected landing and surviving commit `8064ad3`. The resolving commit and successful check are recorded at `docs/reviews/01-savers/D01-T06-s4.md:245`.

5. **open, P2.** Reference-style README pictures bypass engine comparison. (recurring: completion, reconciliation 1)  
Class: readme-picture-fidelity  
Path: A maintainer uses ordinary reference-style Markdown for a saver picture whose existing file becomes stale.  
Evidence: ran `PYTHONPATH=tools python3` with `copies.pictures("![Silk][s]\n\n[s]: docs/pictures/silk.jpg")` and observed `[]`. `tools/copies.py:114` omits reference-style images. Both `tests/test_family.py:60` and `tests/test_site.py:130` consume that incomplete inventory, so neither examines the substituted picture. The passing test recorded at `docs/reviews/01-savers/D01-T06-s4.md:246` does not cover this path.

6. **open, P2.** The complete checkpoint remains unsubstantiated. (recurring: completion, reconciliation 1)  
Class: completion-evidence-coverage  
Path: The writer advances the section toward stamping using the supplied gate results and publication records.  
Evidence: traced `todo/01-savers/TODO-06-repository.md:174`, `docs/phase-runs/2026-12-23-phase-0.md:91` and `docs/reviews/01-savers/D01-T06-s4.md:247`. The handoff and interrupted About recovery now have evidence. The required complete checkpoint still lacks a recorded successful full drift comparison. `.github/workflows/pages.yml:64` uses `--live-only`, while `.github/workflows/drift.yml:45` tolerates comparison failure. Neither establishes that every row passed together.

The section contract is unchanged between the two candidates. The unstamped Commit item and implementation-order row are excluded by the stated rule.

LENS adversarial: findings
LENS integration: findings
LENS plan-delivery: findings
LENS record: findings
HIGHEST: P1
RECURRING: 2
RECONCILIATION: gaps
