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
