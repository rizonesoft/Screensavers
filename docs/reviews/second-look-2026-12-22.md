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
