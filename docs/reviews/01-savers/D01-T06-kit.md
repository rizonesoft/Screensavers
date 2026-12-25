# Review: the site kit of Impossible Icons at bb6f038 and its workflows

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T04:43:35Z
- Candidate: 28ca70ab05c463fc69e8ad6e51958d928a68976e
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 38
- Digest: fa4c2433af62f2be

## adversarial: needs-attention

1. **P1.** A missing live row produces a false publication proof. `tools/drift.py:73-87` accepts an empty set of live checks and returns success. `.github/workflows/pages.yml:79-80` consequently emits `proven=yes` without reading a single published file.
   - Path: A maintainer removes the `live` row from `family.json` while editing the drift configuration.
   - Evidence: Ran `python3 -B` with the live row removed in memory, a matching build marker simulated and the live function instrumented. Observed `exit 0 live calls 0`. The upstream implementation explicitly rejects this case at `tools/common/drift.py:364-365`.

## integration: needs-attention

2. **P2.** Concurrent browser failures can retain the wrong trace. `tools/browser/product.mjs:10,40,48,258-263` runs seven failure scenarios concurrently but reports faults without supplying their browser context. The new trace collector at `tools/common/browser/check.mjs:42-44` therefore selects the most recently opened context.
   - Path: A browser regression breaks one of the concurrent worker or WebAssembly failure scenarios while another scenario remains open.
   - Evidence: Traced the parallel `Promise.all` calls through `visit`, `says` and `stands` to the collector's fallback. Reproduce by making the first scenario fail while a later context remains open. The retained trace can describe the later scenario instead.

## source-defect: needs-attention

3. **P2.** The local drift command bypasses the upstream restriction on combining metadata writes with checks. `tools/drift.py:69-72` processes `--about` before validating the other arguments. The copied kit explicitly refuses these combinations at `tools/common/drift.py:355-358`, with regression coverage at `tools/common/test_common.py:313-315`.
   - Path: An operator combines `--about` with a website comparison, expecting the requested comparison to run.
   - Evidence: Ran `python3 -B` with `--about --built build/site --live-only --wait 900` and mocked network operations. Observed `exit 0 about call(write=True) live calls 0`. The real write updates GitHub metadata and topics at `tools/common/drift.py:262-263`.

## consistency: approve

## quality: needs-attention

4. **P2.** The publication-proof regression test accepts a failed readback being deliberately ignored. `tests/test_family.py:319-324` checks substring ordering without checking whether the readback must succeed before the proof is emitted.
   - Path: A workflow maintainer adds `|| true` to the readback command, following the existing reporting pattern in `drift.yml`.
   - Evidence: Ran `Workflows.faults` against an in-memory replacement of `900` with `900 || true` in `pages.yml`. It returned `[]`. The existing three workflow tests also passed.

5. **P3.** The proof-output test does not verify the producing step's identifier. `tests/test_family.py:319-324` accepts changing `id: back` to `id: missing` while retaining `${{ steps.back.outputs.proven }}`. An in-memory mutation returned `[]`, although the workflow would lose its proof output.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Answers to round 1

1. Fixed: `tools/drift.py` refuses `--live-only` when no row of `family.json` is of the kind live. Test: `test_a_website_that_nobody_looked_at_is_no_success`.
2. Fixed: the helpers of `tools/browser/product.mjs` that several open contexts share name the context of their fault. Test: `test_a_fault_in_the_browser_names_its_context`.
3. Fixed: `--about` and `--permitted` stand alone, and the pairs the kit refuses are refused here too. Test: `test_options_that_do_not_go_together_do_nothing`.
4. Fixed: the last step of the job `proven` is compared word for word, and `|| true` is one of the planted faults.
5. Fixed: the same comparison holds the step's id, and another id is a planted fault.

## Round 2: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T06:03:09Z
- Candidate: 7eab686bb5cdc8bb2629b1549bd7401ae86c68e0
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 28
- Digest: 4ae428c622645a29

**Four findings, highest P1.** The copied kit matches Impossible Icons at `ac15655` byte for byte. The recorded commit `1231001` has the same `tools/common` Git tree. All 36 recorded copies passed verification.

1. **P1.** An invalid family address can pass the website build.
   - Path: A maintainer sets `site` to `""` on a non-header member of `family.json`, such as Impossible Icons.
   - Evidence: Ran `PYTHONPATH=tools python3 -B` with the altered member in memory. `website.addresses()` accepted it while `common.drift.member()` rejected it. `tools/website.py:94` treats an empty address as absent, and `tools/common/shell.py:121` substitutes the repository address. This violates the build refusal requirement at `todo/01-savers/TODO-06-repository.md:126`. The kit permits explicit `null` for this case.

2. **P2.** An empty GitHub comparison response falsely reports that the SDK pin left main.
   - Path: The scheduled drift check receives an empty response or a JSON object without a comparison status from GitHub.
   - Evidence: Ran `python3 -B` with the comparison response mocked as `b''` and `{}`. Both produced `sdk: changed` and exit 1. `tools/copies.py:228-229` converts an absent status into a definite ancestry failure. The workflow consequently treats an outage as actionable drift instead of reporting `unreachable` with exit 2.

3. **P2.** The standalone metadata command loses the unreachable exit contract.
   - Path: An operator runs `python3 tools/drift.py --about`, GitHub accepts the metadata updates, then returns an incomplete object during readback.
   - Evidence: Ran `python3 -B` with the writes mocked and readback returning `{}`. `drift.main()` raised an uncaught `Unreachable`. `tools/drift.py:74-77` calls the kit directly, bypassing the error handling used for rows. The new validation at `tools/common/drift.py:264-266` reaches this exception. The command exits 1 instead of the documented 2.

4. **P2.** An owner-listed part filename crashes record generation before staging.
   - Path: Impossible Icons contains a tracked `.0000000000000000.site-kit-part` file, and a maintainer copies the complete kit locally before running `tools/copies.py --write` and staging it. The upstream kit explicitly supports owner-listed files with these names.
   - Evidence: Ran `PYTHONPATH=tools python3 -B` with a matching owner blob and untracked local file. Observed `KeyError 'tools/common/.0000000000000000.site-kit-part'`. `tools/copies.py:37-38` excludes the file, lines 85-86 restore it to the owner pairs, and lines 99-100 index a digest map that still excludes it. The upstream contract is exercised at `tools/common/test_common.py:443-454`.

The explicit `--wait=0` rejection checks passed. The sandbox refused the temporary-directory regression test, so I verified the relevant paths through code inspection and isolated in-memory execution. No files were changed.

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: clean
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Answers to round 2

1. Fixed: `addresses` in `tools/website.py` asks `member` of the kit what a whole row is, so an empty address builds nothing and `null` still says that there is none. Test: `test_an_address_that_is_none_builds_nothing`.
2. Fixed: `pin` in `tools/copies.py` reads the answer with the kit's `told`, and one without a status is unreachable. A commit that GitHub does not know is still named. Test: `test_a_pin_that_left_main_is_named`.
3. Fixed: `tools/drift.py --about` ends with 2 when the box cannot be read back. Test: `test_a_box_that_cannot_be_read_back_is_unreachable`.
4. Fixed: the record is written from the files of the owner's list, and a file that the record names is a file whatever it is called. Test: `test_a_file_of_the_owner_that_looks_like_a_part_is_recorded`.

## Round 3: none

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T16:02:24Z
- Candidate: 31e407349c7aeae13342a331b46cd89e800065e6
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Skipped: astra (incomplete: no final round verdict line)
- Lines: 23
- Digest: 689d14789d0d5565

Reviewed HEAD `31e4073`. Three findings. All 38 copies match the record, and the `tools/common` Git tree is identical at HEAD and both cited Impossible Icons revisions.

1. **P2.** A missing link masks an unreachable link in the workflow verdict. `tools/drift.py:96`, `.github/workflows/drift.yml:182`
   - Path: A scheduled check encounters one deleted address and another address that times out.
   - Evidence: Ran `drift.look()` with mocked responses of `None` and `Unreachable("timeout")`. The result was `state="changed"` with both faults listed. The local command consequently returns 1 instead of its documented 2, and the workflow's unreachable check stays green. The kit explicitly tests this mixed result at `tools/common/test_common.py:642`. The integration needs to preserve both outcomes.

2. **P3.** The tracked temporary-file test still mocks the previous `known()` contract. `tests/test_family.py:154`
   - Path: The planted test exercises a tracked `.site-kit-part` file.
   - Evidence: The mock returns `{part}`, a set. The kit now returns a dictionary of paths to blob IDs. The real expression at `tools/copies.py:38` currently works, but the test substitutes the old contract despite having a real Git index available.

3. **P3.** Concurrent browser exceptions can retain the wrong trace. `tools/browser/product.mjs:259`
   - Path: One parallel visit rejects during navigation or page evaluation while another context remains open.
   - Evidence: Traced `visit()` and the parallel callbacks through `tools/common/browser/check.mjs:48,104`. Exceptions without `error.context` fall back to the last open context. The test at `tests/test_site.py:86` checks explicit `say()` calls only. The browser check still fails, but its diagnostic trace can belong to another scenario.

No scheduled repair write-scope regression found. The copied release helper remains unused. This checkout has no local `tools/readme.py`. Full write-dependent tests were not run in the read-only environment.

LENS adversarial: findings
LENS integration: findings
LENS source-defect: clean
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
HIGHEST: P2

## Answers to round 3

The reply had no verdict line, so it is no review. Its findings were looked at all the same.

1. The kit means it so and tests it: a row of links with a lost address and a silent one is changed and names both, and the issue holds both. What was wrong is what `tools/drift.py` said of its exit code, and that is corrected.
2. Fixed: the test puts the file into the git index of its planted repository, so the real `known` answers. Test: `test_a_part_that_a_killed_run_left_holds_up_no_repair`.
3. Fixed: what breaks off in `visit`, or in one of the scenarios that run at the same time, names its context. Test: `test_what_breaks_off_in_the_browser_names_its_context`.

## Round 4: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T16:21:45Z
- Candidate: b46510f09da0bead273a1227d6d2abdb68b93407
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 27
- Digest: 654ae378d88cd348

Reviewed `31e4073` and `b46510f` (HEAD) with `git show`. Three findings remain.

1. **P2.** The record-rejection test can pass for the wrong reason. `tests/test_family.py:165-166`
   - Path: The test changes both the local code and the picture after the first successful repair.
   - Evidence: Traced `tests/test_family.py:82,104-105,158-166`. Git holds `new a`, the owner supplies `newer a`, and the test writes `old a`. The new protection at `tools/common/drift.py:195-199` leaves that picture untouched. Consequently, `tools/copies.py:101-106` rejects the picture independently of the code edit. The assertion accepts either failure.
   - Remove the second picture edit and assert that the record explicitly rejects `tools/kit/x.py`.

2. **P3.** The browser regression test does not exercise concurrent exceptions. `tests/test_site.py:93-101`
   - Path: A parallel scenario fails during `says()` or `stands()` while another context remains open.
   - Evidence: Traced the test. Its executable example creates one context and fails during navigation. The concurrent case checks source text with a regular expression. It never verifies which context receives the exception from a parallel scenario.
   - The implementation appears correct. The test overstates its behavioural coverage.

3. **P3.** The exit-code documentation overstates what the issue names. `tools/drift.py:12`
   - Path: A scheduled check finds five missing addresses and one silent address.
   - Evidence: Ran `PYTHONPATH=tools python3 -B` with mocked responses against the repository's actual family addresses, calling `drift.links()` and `issue.text_of()`. The report contained all six faults. The issue named five missing addresses and ended with `and 1 more in the report of the run`. The kit deliberately caps each row at five faults in `tools/common/issue.py:63`.
   - Correct the local description to distinguish the complete report from the issue summary.

**Verification:** All 38 recorded copies matched. The `tools/common` Git tree matched both `3e10919` and `604c052` of Impossible Icons. The ownership test passed. I found no scheduled repair write-scope regression, engine-selection regression or local release-helper invocation. The read-only environment prevented running the write-dependent suite.

LENS adversarial: clean
LENS integration: findings
LENS source-defect: clean
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P2
OVERALL: needs-attention

## Answers to round 4

1. Fixed: the test edits the code alone, and the record has to name that file. Test: `test_newer_code_of_an_owner_holds_up_no_picture`.
2. Fixed: two contexts are open and the one that breaks off first is the one that the error names. That the scenarios of the website go through the same function is still read from the source. Test: `test_what_breaks_off_in_the_browser_names_its_context`.
3. Fixed: `tools/drift.py` says that the report names both and the issue the first five.
