# Review: the cost of two living looks, and the living rain on Windows

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T15:29:05Z
- Candidate: c678a5a20cf6b0ee6c4d3d8c8c33acfa80e9ebc7
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 42
- Digest: 6486de4c20e7e854

## adversarial: approve

No findings.

## integration: approve

No findings.

## source-defect: needs-attention

1. **P2.** The wider Windows bounds lack the required visual acceptance evidence. `tests/test_glyphfall_living.py:31` introduces thirteen measurements, but `todo/01-savers/TODO-03-living-scenes.md:1535` requires an unlabelled comparison by the reviewer before accepting wider browser bounds. The Windows entry in `docs/design-log.md:607` records measurements without that review.
   - Path: Windows CI runs the living rain comparisons with the wider bounds.
   - Evidence: traced through `tests/test_glyphfall_living.py:380-386` and the committed §37 review record. The record contains no corresponding blind comparison of the Windows pictures.

## consistency: approve

No findings.

## quality: needs-attention

2. **P2.** The Windows shower equivalence test accepts widespread incorrect pixels. `tests/test_glyphfall_living.py:346-349` ignores every difference of eight steps or less, across every tested time and resolution. The documented rounding discrepancy affects 0.05 percent of pixels after a day.
   - Path: A change to the shower table's strength calculation introduces a systematic brightness error on Windows.
   - Evidence: traced through `tests/test_glyphfall_living.py:341-354`. An eight-step difference at every pixel produces `(apart > 8).mean() == 0` and passes. The planted faults only exercise incorrect table indexing. Retain a bound on smaller differences and isolate the measured rounding exception.

3. **P2.** The Firefox Windows comparison accepts a missing strip of the picture. `tests/test_glyphfall_living.py:381` applies the enlarged global tolerances without checking whether discrepancies are confined to glyph edges.
   - Path: A Windows rendering regression clips the leftmost 14 columns of the 960 × 540 living rain.
   - Evidence: ran `python3 -B -c` with `preview.approved_picture("glyphfall-living-38")`, copied the array, set `b[:, :14] = 0`, and called `preview.held("glyphfall", a, b, (20.631, 9.044, 3.623, 3.186))`. It returned `None`. The ordinary comparison rejected the picture with 1.457 percent over eight steps and 0.527 percent over 24. Even adding those discrepancies to the recorded Windows measurements leaves all four metrics within the enlarged bounds.

## optimization: approve

No findings.

Browser rendering and performance measurements were not rerun. The pixel comparison reproduction used the committed mockup and checker directly.

LENS adversarial: clean
LENS integration: clean
LENS source-defect: findings
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P2
OVERALL: needs-attention

- Implemented: gap 1, four pairs from Windows were shown to the reviewer in mixed order and without names, and it called neither worse in each, in 9dd57dd60cc67e5ba0fa225e4582b999daa07012 at docs/design-log.md:607; the four answers read "neither worse" -> OK
- Implemented: gap 2, on Windows the table is held at three levels, 2 percent of the pixels over 0 steps, 0.4 over 1 and 0.1 over 8, in 9dd57dd60cc67e5ba0fa225e4582b999daa07012 at tests/test_glyphfall_living.py:357; `test_the_table_of_showers_is_the_shower` -> OK on Linux and on Windows
- Implemented: gap 3, the mean light of every 20 x 20 pixels is held to 7.5 steps, and the picture without its leftmost 14 columns is refused in every state and browser, in 9dd57dd60cc67e5ba0fa225e4582b999daa07012 at tests/test_glyphfall_living.py:54; `test_both_browsers_draw_the_approved_pictures` -> OK on Linux and on Windows
