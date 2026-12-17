# Review findings: D01 T01 §8 (Reference frames and their comparison)

## Plan self-check:

1. Every `Done when:` and the `**Test checkpoint:**` (`python3 ../SDK/tools/app_build.py .`, `python3 design/check_preview.py`, `python3 -m unittest tests.test_check_frames`) are falsifiable: tests verify decoded BMP pixels against independent expectations, positive candidate pass and mutation failure, alternate-size pass and mismatch refusal, tile exact-12 pass vs >12 single-tile fail, and reopened diff PNG/JSON values.
2. Refusal and error recovery cover invalid CLI args, invalid setting combinations, missing files, corrupt images, full disk, interrupted writes, Windows sharing violations (`IM_SHARING_VIOLATION`/`IM_ACCESS_DENIED`), and failed atomic replacement, preserving existing complete files and exiting non-zero with diagnostics.
3. No internal contradictions or unowned side effects remain: `im_engine_render` in `engine/engine.h` and `engine/engine.c` defines the rendering contract with a deterministic harness test painter that Phase 1 painters replace cleanly.
4. External and CLI contracts are grounded in current repo files (`design/check_preview.py`, `design/SPEC.md`, `CMakeLists.txt`, `<impossible/text.h>`, `<impossible/file.h>`, `bmp.h`) and include fixing `--size` enforcement in `design/check_preview.py`.
5. All paths (`design/check_preview.py`, `CMakeLists.txt`, `AGENTS.md`, `engine/engine.h`, `engine/engine.c`, `tools/`, `tests/`) match the current repository.
6. Existing `design/check_preview.py` workflows and `design/frames/` stay backward-compatible while closing the `--size` mismatch bug.
7. Malformed arguments, invalid settings, oversized dimensions (`> 7680x4320`), zero/negative sizes, unknown savers, missing candidate files, corrupt images, and `--tiles` on `silk`/`glyphfall`/`clock` are explicitly refused.
8. Concurrent runs use per-run unique temp and scratch directories and unique temp filenames for `im_write` and `os.replace`, tested with concurrent invocations and failed replacement.
9. Linux, WSL (`wslpath -w` for `.exe`), and Windows are explicitly handled, with executable discovery (`--exe`, `IMPOSSIBLE_BUILD`, `build/`) and candidate-only Linux mode plus actionable diagnostics.
10. Symlinks, Windows junctions, path traversal, and candidate directories resolving to the reference directory (`samefile`/`realpath`) are explicitly refused and tested.
11. Every non-`Commit:` checklist item names one action, a backticked path/symbol/command, a falsifiable `Done when:`, and a `Cheaper substitute:`.
12. Every write (`im_write`, scratch diff PNG/JSON) and child invocation (`saver-frames`, `design/check_preview.py`) has explicit refusal, cleanup, and test coverage.
13. The widened `**Threat model:**` line covers platforms/interpreters, concurrent writers and filesystem/sharing failures, hostile/special filesystem objects (symlinks, junctions, traversal, candidate==reference), and input origin.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: agy
- Writer model: gemini-4-neon-medium
- Run: 2026-12-17T00:24:00Z
- Candidate: ab9730ce025eb0932c1ae335006e4102d73e549f
- Effort: medium
- Lenses: plan
- Lines: 24
- Digest: 7b9ff2feaa3d6f61

1. **P1.** The native rendering pipeline can remain disconnected from the comparison. §8 lines 259, 268-269 and 275. **Path:** A developer runs `python3 tools/check_frames.py silk` against the freshly built executable. **Evidence:** Traced `design/check_preview.py:110-116`, which consumes named PNGs, while §8 requires native BMP output and permits positive comparison tests using supplied candidates. Neither checkpoint proves that the wrapper invokes the executable for every requested state, converts its BMP correctly and compares that exact output. Require an end-to-end native harness test with independently generated expected pixels, including executable failure, missing output and incorrect state arguments.

2. **P1.** The checker can still certify the reference directory against itself. §8 lines 257, 267 and 269. **Path:** A developer accidentally supplies `design/frames` as the candidate to the documented direct checker. **Evidence:** Ran `python3 -B design/check_preview.py --candidate design/frames --savers silk` and received `3 states match, and every planted difference is caught`. The direct checker task requires size enforcement only. Require reference identity, traversal and link refusals in both entry points, including alternate reference directories, with direct CLI regression tests.

3. **P1.** Reference generation can truncate approved frames during a failed write. §8 lines 257, 267 and 275. **Path:** An approved design refresh or alternate-resolution capture encounters a full disk, interruption or Windows file lock. **Evidence:** Traced `design/check_preview.py:96-104`, where both `--out` and `--write` save directly to destination PNGs. The build steps leave these writers unchanged despite the threat model's atomicity guarantee. Require unique temporary files, atomic replacement, cleanup, actionable failure diagnostics and preservation tests for both modes.

4. **P1.** Tile acceptance does not establish the required composition or detect displaced pictures. §8 lines 269 and 271. **Path:** A CPU painter introduces a one-pixel coordinate error across an otherwise correct scene. **Evidence:** Ran a Python/NumPy comparison of all nine committed Aurora, Drift and Starfield frames against `np.roll(frame, 1, axis=1)` using the proposed 16 × 9 RGB means. Every shifted frame passed, with maximum tile differences between 0.484 and 1.871, far below 12. `design/SPEC.md:141-146` requires displacement controls and matching composition. Specify and test a composition-sensitive check that preserves legitimate CPU approximations, and distinguish its acceptance criteria from strict pixel comparison.

5. **P2.** Executable discovery misses the SDK's actual default build directories. §8 lines 259, 269 and 275. **Path:** A developer builds with the prescribed command and subsequently runs the checker in a fresh shell without `IMPOSSIBLE_BUILD`. **Evidence:** Traced pinned SDK `tools/app_build.py:349-352`, `tools/bootstrap.py:36-37` and `tools/build.py:89-103`. Outputs land under `build/linux` or `build/windows`, and the environment override is supplied to the test subprocess. Add host-specific discovery and test standalone invocation without an environment override, including WSL execution and path conversion.

6. **P2.** Candidate-only comparison still depends on an installed browser automation package. §8 lines 259, 267 and 269. **Path:** A Linux or Windows build environment with Pillow and NumPy runs offline candidate comparison without Playwright. **Evidence:** Traced `design/check_preview.py:20-22`, which imports Playwright unconditionally, and `tests/test_check_preview.py:1-23`, which explicitly accommodates environments without it. Move the browser dependency into the drawing path and exercise the actual candidate CLI without Playwright. Require a useful dependency diagnostic when drawing is requested.

7. **P2.** Failure diagnostics cannot meet their stated contract for non-comparable images. §8 lines 259 and 270. **Path:** A native run omits a frame, produces a corrupt image or returns the wrong dimensions. **Evidence:** Traced `design/check_preview.py:61-69,105-116`. Missing inputs and decoding failures provide no comparable pixel arrays, and unequal shapes return before metrics are calculated. Define the JSON fields, unavailable metric values, PNG representation and console output for each failure class. Require reopened artifact assertions for each class, including failure to write diagnostics themselves.

8. **P2.** The CLI mapping and refusal contract remains underspecified. §8 lines 259 and 268-269. **Path:** A painter developer invokes `saver-frames` directly or the wrapper translates the approved states into native arguments. **Evidence:** Traced `design/check_preview.py:26-30,52-53` and `design/SPEC.md:139`. The source expresses saver time in seconds, the proposed configuration uses milliseconds, and the plan lists flags without defining `--time` units, `--setting` syntax, accepted ranges or invalid combinations. Specify the conversion, argument grammar, calendar validation, saver-specific settings and independent expected invocation for every state. Require refusal tests against those definitions.

9. **P2.** The native checkpoint does not prove the required BMP encoding. §8 lines 263, 268 and 275. **Path:** The encoder emits a deterministic 32-bit BMP whose decoded RGB pixels equal the expected image. **Evidence:** Traced pinned SDK `parts/bmp/bmp.h:70-91`, which supports multiple output formats. Identical bytes across runs and decoded pixel equality permit the wrong encoding. Require explicit verification of the 24-bit BI_RGB header, dimensions, row padding and orientation using an asymmetric image with an odd width.

10. **P2.** The design checkpoint can pass without exercising the newly required size validation. §8 lines 265, 267 and 275. **Path:** A change accepts equally sized reference and candidate images that both disagree with the requested dimensions. **Evidence:** Traced `design/check_preview.py:94-95,108-119` and `tests/test_check_preview.py:39-43`. The existing comparison checks relative shape only, while the default replay uses the correct size throughout. Require direct CLI tests for both sides independently and both sides simultaneously disagreeing with `--size`, including alternate resolutions and malformed or oversized dimensions.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

- Planned: gap 1 (native rendering pipeline contract and end-to-end native harness test) in 45feb3c
- Planned: gap 2 (reference-identity, traversal, and link refusals in both design/check_preview.py and tools/check_frames.py) in 45feb3c
- Planned: gap 3 (atomic temp-then-replace writes in design/check_preview.py --write and --out with preservation tests) in 45feb3c
- Planned: gap 4 (composition-sensitive alignment check alongside 16x9 tile brightness in --tiles) in 45feb3c
- Planned: gap 5 (host-specific SDK default build/linux and build/windows executable discovery and WSL path conversion) in 45feb3c
- Planned: gap 6 (lazy Playwright import in design/check_preview.py so offline --candidate works without Playwright) in 45feb3c
- Planned: gap 7 (complete failure diagnostic JSON/PNG/console contract for all five failure classes and write-failure handling) in 45feb3c
- Planned: gap 8 (exact CLI grammar, seconds-to-ms conversion, calendar validation, and 20-state mapping tests) in 45feb3c
- Planned: gap 9 (explicit 24-bpp BI_RGB bottom-up BMP header, row padding, and BGR channel verification on odd-width image) in 45feb3c
- Planned: gap 10 (direct CLI --size mismatch tests for reference, candidate, both, alternate sizes, and malformed sizes) in 45feb3c

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: agy
- Writer model: gemini-4-neon-medium
- Run: 2026-12-17T00:38:57Z
- Candidate: 50d580b42df7efd0c8370a3ef6de6cb6e86bbc59
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 60
- Digest: 1c37e25dceb25418

## Adversarial: needs-attention

1. **P1.** Native output accepts traversal and junction paths. `tools/saver_frames.c:236-243,310` checks only that `--out` is nonempty before requesting replacement. Path: Windows callers supply an output beneath a junction or containing `..`. Evidence: traced through pinned SDK `src/file.c:157-180`, which constructs the temporary filename and replaces the destination without checking path components. Reproduce with otherwise valid arguments and `--out subdir\..\existing.bmp`. The required refusal never occurs.

2. **P1.** Corrupt PNGs can pass acceptance. `design/check_preview.py:120-126` and `tools/check_frames.py:498-500` decode RGB without verifying PNG integrity. Path: an interrupted candidate export leaves complete pixel data but loses the final PNG chunk. Evidence: ran `CP.load_rgb_image(io.BytesIO(p.read_bytes()[:-12]), 'x')` against `design/frames/silk-3.png`. Comparing the result with the original returned `True`. Both comparison modes can accept the truncated image.

3. **P1.** Python directory validation accepts traversal and linked ancestors. `design/check_preview.py:67-88` checks only the final directory component and resolves the supplied directory as its own containment boundary. `tools/check_frames.py:139-147` repeats the issue for scratch output. Path: callers supply nested candidate or output directories through an existing symlink or junction. Evidence: ran `CP.check_safe_dir('tools/../design/frames', 'x')`, which returned `tools/../design/frames` without refusal. A linked ancestor likewise escapes the leaf-only check.

4. **P2.** Concurrent native writes can receive identical temporary names. `tools/saver_frames.c:297-310` combines the system timestamp with a deterministic destination hash. Path: simultaneous renders targeting the same BMP during one Windows clock tick. Evidence: traced pinned SDK `src/file.c:164-167,264-267`. Both processes construct the same suffix and the second `CREATE_NEW` fails if the first temporary file still exists.

5. **P2.** An explicitly empty setting bypasses validation. `tools/saver_frames.c:97-98,228-235` treats an empty string as an omitted setting. Path: automation expands an unset setting variable into an empty argument. Evidence: traced `--saver silk --setting ""` through `apply_setting`, which returns true despite Silk refusing settings.

## Integration: needs-attention

1. **P1.** Python 3.10 cannot resolve configured scratch storage. `tools/check_frames.py:123-133` imports `tomllib`, introduced in Python 3.11, without handling `ImportError`. Path: a supported Python 3.10 checkout containing `.conclave/local.toml` or `.private/local.toml`, using the documented invocation without `--scratch`. Evidence: traced `main()` at line 419 into `resolve_scratch_root()`. The uncaught import failure prevents even a successful offline comparison.

2. **P2.** Native execution failures escape the checker's diagnostic handling. `tools/check_frames.py:304,408-414,438` allows `OSError` and `subprocess.TimeoutExpired` to escape. Path: Windows refuses execution, WSL interoperability fails, or a renderer exceeds its timeout. Evidence: traced the subprocess calls into an exception handler limited to `RuntimeError`. Reproduce with an existing non-executable file supplied through `--exe` on a supported execution host.

3. **P2.** Native missing and corrupt outputs bypass scratch diagnostics. `tools/check_frames.py:308-315,411-414` returns before the diagnostic machinery is initialized. Path: `saver-frames.exe` exits successfully without producing a BMP or produces an unreadable BMP. Evidence: traced both exceptions through the immediate return at line 414. Neither produces the required state-specific diagnostic JSON.

## Source-defect: needs-attention

1. **P1.** Tile alignment permits a displaced frame. `tools/check_frames.py:227-233` requires a shifted correlation advantage greater than `0.0001`, weakening §8's strictly greater zero-lag requirement. Path: smooth CPU approximations and alternate-resolution references. Evidence: ran `CF.compare_tiles(base, np.roll(base, 1, axis=1))` using the gradient constructed in `tests/test_check_frames.py:306-310`. It returned `ok=True`, `tile_max_diff=0.627`, and `composition_corr=0.9968`. The one-pixel displacement passes.

2. **P2.** Tile mode silently checks fewer than 144 tiles. `tools/check_frames.py:187-196` skips empty partitions while reporting 16 by 9 acceptance. Path: callers use supported alternate dimensions below 16 pixels wide or nine pixels high. Evidence: ran `CF.compare_tiles(a[:8,:15], a[:8,:15])`, which returned `ok=True` despite only 120 nonempty tiles. This cannot establish the composition requirement in `design/SPEC.md:146`.

3. **P2.** Tile acceptance omits the required per-run negative controls. `tools/check_frames.py:485-527` compares candidates directly without exercising shifted, dimmed and wrong-moment references. Path: every `--tiles` invocation, especially alternate reference sets. Evidence: traced the tile branch against `design/SPEC.md:141` and `design/check_preview.py:177-187`. The first finding demonstrates a displacement that such a control would expose.

## Consistency: needs-attention

1. **P3.** Scratch discovery hardcodes a machine-specific fallback. `tools/check_frames.py:134-135` selects `/mnt/r/scratch` ahead of the operating system temporary directory. This contradicts `AGENTS.md:32` and the repository's discovery rules. Reproduce on WSL with that mount present and no configured scratch path.

2. **P3.** The preview writer silently ignores the requested size. `design/check_preview.py:214-217` always renders `960x540` for `--write`, then checks against the parsed size at line 246. Reproduce with `--write --size 1920x1080`. It rewrites the default references before reporting a size mismatch.

## Quality: needs-attention

1. **P2.** The preservation test never exercises a native write failure. `tests/test_check_frames.py:435-456` supplies exclusively invalid arguments. Path: a disk-full or Windows sharing failure during a valid render. Evidence: traced every case to argument rejection before `tools/saver_frames.c:310`. A regression that destroys the previous BMP during a failed write passes this test.

2. **P2.** The native pipeline tests omit the promised executable-failure and missing-output cases. `tests/test_check_frames.py:458-497` exercises success and a changed reference only. Path: renderer failure or successful exit without a BMP. Evidence: traced both invocations to the real executable with valid arguments. Neither exercises the failure branches at `tools/check_frames.py:305-315`.

3. **P2.** The harness cannot distinguish all supported seed bits. `engine/engine.c:41-44,54-70` uses XOR and multiplication before emitting only the low 24 hash bits. Path: callers supply valid 32-bit seeds differing only in their upper byte. Evidence: traced seeds `12345` and `16789561`. Their difference remains confined above bit 23 throughout every mixing operation, producing identical pixels. `tests/test_check_frames.py:383-418` uses only the default seed, leaving this undetected.

4. **P3.** The symlink tests assume Windows symlink creation privileges. `tests/test_check_frames.py:237,244` unconditionally invokes `os.symlink`. Reproduce on Windows without Developer Mode or the corresponding privilege. The tests fail during setup before exercising the checker.

## Optimization: needs-attention

1. **P2.** Strict mode duplicates the entire reference set across processes. `tools/check_frames.py:380-402,429-441` retains every decoded reference while `design/check_preview.py:242-259` independently loads both references and candidates. Path: checking all 20 states at the supported `7680x4320` resolution. Evidence: traced the retained arrays. Each RGB set requires 1,990,656,000 bytes. The three simultaneous sets require approximately 5.56 GiB before comparison temporaries, including an avoidable 1.85 GiB in the parent.

2. **P3.** Tile correlation repeatedly copies full-resolution floating-point arrays. `tools/check_frames.py:172-180,185-186,220-229` casts arrays already stored as `float64` and allocates centered copies for each lag. At `7680x4320`, four full-sized double arrays alone require approximately 1 GiB per correlation calculation. Reproduce by inspecting the allocations for one maximum-resolution tile comparison.

Native Windows execution was not performed. Native findings use the candidate and pinned SDK source. Python reproductions ran in memory without modifying files.

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: findings
HIGHEST: P1
OVERALL: needs-attention
