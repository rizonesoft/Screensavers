## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: agy
- Writer model: gemini-4-neon-medium
- Run: 2026-12-17T05:21:09Z
- Candidate: d5b0d3906da40f177624b04c14a8dff80068b0c7
- Effort: medium
- Lenses: plan
- Lines: 42
- Digest: c5907b10a9cb04a2

The corrected plan covers all 24 programs and the shared fullscreen vertex shader, giving **32 compiled entrypoints**. Four gaps remain.

1. **P1.** The planned wave sampling contradicts the reference shaders.

   **Path:** Porting Drift exactly as specified changes fish and snow lighting and introduces unnecessary vertex texture reads for manta, turtle and jelly.

   **Evidence:** traced `todo/01-savers/TODO-02-gpu-scenes.md:64` specifies `SampleLevel(..., 0)` for all five vertex shaders. `design/screensavers.html:588,643,792` uses explicit LOD 3.2 for fish and 1.0 for snow. Lines 723-724, 746-748 and 772-774 place the other three swimmers' sunlight sampling in their fragment shaders.

   Preserve the reference stages and LODs, and test those requirements. Compilation alone accepts the incorrect translation.

2. **P1.** The proposed bytecode verification has an incompatible input format.

   **Path:** Every normal build that passes the generated C file directly to `check-bytecode` fails validation.

   **Evidence:** traced pinned `../SDK/tools/shaders.py:815-840,879-882`. Compilation creates temporary raw DXBC, validates it, deletes the temporary directory and emits C source. `check-bytecode` reads raw binary bytes.

   Specify how to recover the emitted array's exact bytes, verify its declared length and run `check-bytecode` with the expected profile. Test rejection of corrupted emitted bytes and a mismatched profile.

3. **P2.** The coverage and shared-definition tests can pass incomplete ports.

   **Path:** A developer omits one stage of a paired program, accidentally duplicates `ign`, or removes a helper while retaining its name in a comment or prototype.

   **Evidence:** traced `todo/01-savers/TODO-02-gpu-scenes.md:64,71-76,80`. The proposed program-name comparison does not establish stage completeness. The original checklist omits `ign`, and the corrected plan leaves definition recognition unspecified.

   Assert the exact 32 source/profile/entry combinations and their distinct emitted artifacts. Recursively scan `src/gpu/` with a definition-aware parser or regex, requiring exactly one definition of each of the six helpers in `common.hlsl`. Exercise duplicate and missing definitions. Include a real compilation using `#include "common.hlsl"`.

4. **P2.** The threat model omits the build failures this section owns.

   **Path:** A developer builds with a missing pinned commit, an unavailable compiler cache, a broken shared include, or a full or locked output directory. A failed rebuild can leave previously generated shaders alongside updated ones.

   **Evidence:** traced `todo/01-savers/TODO-02-gpu-scenes.md:57-64,76-80`, pinned `../SDK/tools/app_build.py:34-72` and `../SDK/tools/shaders.py:746-759,812-840`. The SDK verifies the archived commit and writes individual outputs atomically. The plan supplies no acceptance criteria for failed multi-shader builds or stale outputs.

   Extend the threat model to cover build-host failures. Require validated pin resolution without fallback, nonzero failure with actionable diagnostics, protection against consuming incomplete output sets, and successful recovery on retry. Distinguish environmental failures from compiler refusals recorded in `docs/shaders.md`.

**Verified coverage:** 17 fullscreen pixel shaders, seven paired VS/PS programs and one shared fullscreen VS. `cloudmix`, `turtle` and `jelly` are included. The SDK pin matches `sdk.json`. The proposed refusal documentation covers file, line, cause and resolution. UI, Ctrl+K, settings and persistence are inapplicable to this build-only section.

This is a static plan review at `d5b0d39`. The implementation and its tests do not yet exist.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention
