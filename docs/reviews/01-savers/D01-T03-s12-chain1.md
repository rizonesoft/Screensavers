# Review findings: D01 T03 §12 (Star clouds that look like clouds)

## Plan self-check:

1. Every `Done when:` and `**Test checkpoint:**` are falsifiable: `design/check_preview.py` passes on the new Starfield frames and fails on the old Starfield frames, while automated image-analysis checks verify open sky >= 50% across 60 frames 60 s apart, stars brightest, bank dynamic range >= 8x, two-colour rose+blue presence inside banks, core vs veil transmittance, 1080p frame time <= 1.33x baseline, and all 17 non-Starfield frames unchanged.
2. Refusal and error recovery: `design/check_preview.py` refuses WebGL context loss, GL errors, page errors, symlink/traversal paths, and writes updated reference PNGs atomically via `atomic_save_png` (`os.replace`) so partial failures never truncate existing references.
3. No internal contradictions or unowned side effects: only `makeCloudNoise` and `clouds` (and `cloudmix` if needed) in `design/screensavers.html`, `design/frames/starfield-*.png`, `design/SPEC.md`, and `docs/design-log.md` (with before/after images) change; other savers are untouched.
4. External and CLI contracts are grounded in `design/check_preview.py` (`--write --savers starfield`, `--candidate`), `design/SPEC.md` ("Starfield", "Changing the design", "Pixel acceptance"), and WebGL 2 GLSL ES 3.00 in `design/screensavers.html`.
5. All paths (`design/screensavers.html`, `design/frames/starfield-{3,38,140}.png`, `design/SPEC.md`, `design/check_preview.py`, `docs/design-log.md`) match the current tree (`9a4ee70`).
6. Existing `design/check_preview.py` `LIMITS` are NOT raised; the 17 non-Starfield reference frames remain byte-exact; the `design/SPEC.md` contract is updated in the same commit.
7. Boundary and edge cases: WebGL 2 `clamp`/`smoothstep`/`exp` stay finite (no NaN/Inf, no division by zero), 3D texture coordinates wrap seamlessly (`GL_REPEAT` on 96x96x96 volume), and `T` transmittance stays in `[0, 1]`.
8. Concurrent runs use atomic `atomic_save_png` in `design/check_preview.py`; no shared mutable state outside the repo.
9. Works on Chromium, Edge, Firefox WebGL 2 and headless SwiftShader on Linux/WSL and Windows.
10. Symlink/junction and path-traversal checks in `design/check_preview.py` protect `design/frames/` writes.
11. Every non-`Commit:` checklist item names one action, a backticked path/symbol, a falsifiable `Done when:`, and a `Cheaper substitute:`.
12. `design/check_preview.py` checks `gl.isContextLost() || gl.getError() !== 0` and `pageerror` on every frame; failure exits non-zero without writing.
13. The tightened `**Threat model:**` line covers platforms/browsers, concurrent atomic writes, hostile filesystem objects, and deterministic uniform input origin.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: agy
- Writer model: gemini-4-neon-medium
- Run: 2026-12-17T01:53:22Z
- Candidate: 5e1f1d502f872e5012755997de3b4653940871e4
- Effort: medium
- Lenses: plan
- Lines: 22
- Digest: f3fb585d1c0d131b

1. **P1.** The prescribed rewrite can replace all 17 protected frames. §12 lines 368 and 373 must explicitly require `python3 design/check_preview.py --write --savers starfield`, with byte comparisons against the committed originals. Path: The implementer follows the referenced design-change procedure on a different renderer or PNG encoder, or encounters a disk failure during regeneration. Evidence: traced `design/SPEC.md:162` prescribes an unrestricted rewrite, `design/check_preview.py:237,249,269-274` selects and replaces every frame by default. Atomic replacement protects individual files but does not preserve the other savers.

2. **P1.** The central cloud-shape requirement has no discriminating acceptance test. §12 lines 368, 375 and 384 must require measurable evidence of directional wisps, distinct scales, varied edge sharpness and rejection of repeated round forms, with the original cotton-like treatment as a negative control. Path: A painter retains round noise while changing colour, contrast and opacity, then regenerates its references. Evidence: traced `design/check_preview.py:204-230,313-327` compares pixels and planted differences without testing cloud morphology. The proposed automated checks omit the feature's defining improvement.

3. **P2.** The depth requirement contradicts foreground visibility. §12 lines 368 and 376 must distinguish far stars blocked by dense cores from near stars passing in front, and test both using known star depths and cloud transmission. Path: A normal flight places a foreground star over a dense bank. Evidence: traced `design/SPEC.md:99` requires foreground visibility and `design/screensavers.html:352,363-366` applies attenuation according to star depth. The unconditional requirement for no stars through the core could reject correct rendering or encourage hiding foreground stars.

4. **P2.** The composition samples omit every approved reference time. §12 lines 368 and 379 must additionally check open sky and stellar brightness at 3, 38 and 140 seconds, specifying how cloud coverage and star brightness are separated and measured. Path: A bank overwhelms an approved view between minute samples. Evidence: traced `design/SPEC.md:98` requires compliance in every reference frame, `design/check_preview.py:33` defines those three times, and none belongs to the proposed 60-second sampling sequence.

5. **P2.** The lighting and colour checks can accept the wrong treatment. §12 lines 368 and 377-378 must define per-bank measurements excluding stars and background, verify the rim faces the light, and distinguish emission, scattering and foreground dust from arbitrary colour noise. Path: A painter produces an eightfold brightness range and adjacent rose and blue patches without directional lighting or dust occlusion. Evidence: traced `design/screensavers.html:326-335` already mixes noise-derived hues and computes directional shadows. The proposed colour and percentile checks alone cannot establish the required relationships.

6. **P2.** The performance proof can measure GPU submission instead of completed rendering. §12 lines 368 and 380 must specify identical fixed-resolution scenes, warm-up, repeated completed-frame measurements, GPU synchronization and a defined comparison statistic. Path: Chromium queues expensive shader work asynchronously while JavaScript returns quickly. Evidence: traced `design/screensavers.html:338-370` submits WebGL draws and postprocessing. The section specifies a ratio without defining where completed frame time is observed.

7. **P2.** Supported-browser rendering has no verification beyond Chromium. §12 lines 366, 368 and 384 must add WebGL 2 compilation and rendered-frame checks in Edge and Firefox, and exercise the declared Windows and Linux/WSL renderer paths. Path: A supported browser rejects the revised shader or produces a materially different cloud image. Evidence: traced `design/check_preview.py:183-199` launches only Chromium with SwiftShader. The prescribed checkpoint cannot detect failures in the other named browsers.

8. **P2.** The threat model omits common write and recovery failures. §12 lines 366-368 and 373 must cover full disks, interrupted regeneration and Windows sharing violations, including preservation of the archived originals, detection of partially updated reference sets and safe retry. Path: A write fails after one of the three Starfield references has already been replaced. Evidence: traced `design/check_preview.py:121-137,269-274` provides individual atomic writes and exits on failure without rolling back earlier replacements. The section supplies no recovery acceptance criterion.

9. **P2.** The negative checkpoint accepts unrelated failures. §12 lines 368 and 384 must require successful loading and rendering of all three archived references followed by actual Starfield pixel-limit failures, using `--frames` and `--savers starfield`, and separately require the new references to pass. Path: Missing archived PNGs, incorrect dimensions or a browser failure produce the expected nonzero exit without proving the design changed. Evidence: traced `design/check_preview.py:198-199,291-303,323-327` exposes these distinct failure causes through unsuccessful execution.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention
