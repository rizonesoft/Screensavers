# GPU Shaders and Compiler Findings

Windows proof stages the exported SDK without Git history. For a WSL checkout, set `paths.windows_sdk_repo` in the ignored `.private/local.toml` to the Windows path reported by `wslpath -w "$(realpath ../SDK)"` (a TOML literal string preserves backslashes). An explicit `IMPOSSIBLE_SDK_REPO` takes precedence. The builder still verifies the exact `sdk.json` commit through `app_build.sdk_at`.

All 24 WebGL 2 shader programs from `design/screensavers.html` (plus the shared fullscreen triangle vertex shader) are ported to HLSL Shader Model 5.0 (`vs_5_0` / `ps_5_0`) under `src/gpu/` and compiled to DXBC 5.0 C byte arrays by `python3 tools/build_shaders.py` using the pinned Impossible SDK compiler (commit selected by `sdk.json`, `vkd3d-compiler 2.2`).

## Target Inventory

`tools/build_shaders.py` compiles 32 entrypoints across 25 HLSL files (1 shared `fullscreen.hlsl` VS, 17 fullscreen PS files, and 7 paired VS/PS files):

| Saver / stage | Source | Profiles | Wave reads (stage and LOD) |
| --- | --- | --- | --- |
| Shared | `fullscreen.hlsl` | `vs_5_0` | None |
| Post-process | `down.hlsl`, `up.hlsl`, `grade.hlsl` | `ps_5_0` | None |
| Silk | `silk.hlsl` | `ps_5_0` | None |
| Glyphfall | `rain.hlsl` | `ps_5_0` | None |
| Starfield | `cloudnoise.hlsl`, `clouds.hlsl`, `cloudmix.hlsl` | `ps_5_0` | None |
| Starfield | `star.hlsl` | `vs_5_0`, `ps_5_0` | None |
| Shared sea | `waves.hlsl` | `ps_5_0` | Writes wave map |
| Drift | `shafts.hlsl`, `blur.hlsl`, `water.hlsl` | `ps_5_0` | `shafts` PS `1.6`; `water` PS `Sample` |
| Drift | `fish.hlsl` | `vs_5_0`, `ps_5_0` | VS `SampleLevel 3.2`; PS `0.8` |
| Drift | `manta.hlsl`, `turtle.hlsl`, `jelly.hlsl` | `vs_5_0`, `ps_5_0` | PS `SampleLevel 0.8` only |
| Drift | `snow.hlsl` | `vs_5_0`, `ps_5_0` | VS `SampleLevel 1.0` |
| Aurora | `peaks.hlsl`, `land.hlsl`, `curtains.hlsl` | `ps_5_0` | None |
| Aurora | `skyback.hlsl`, `shore.hlsl` | `ps_5_0` | `shore` PS derivative `Sample` |
| Aurora | `stars.hlsl` | `vs_5_0`, `ps_5_0` | None |

Shared hash and noise helpers (`h1`, `h3`, `h4`, `vn`, `fbm`, `ign`) live once in `src/gpu/common.hlsl` and are included by every shader via `#include "common.hlsl"`.

## Compiler Refusals and Translation Notes

Every compiler refusal or HLSL translation requirement encountered with pinned `vkd3d-compiler 2.2` is recorded below with its file, line, cause, and resolution. None required a change to Impossible SDK (`contribute.py` was not needed).

1. **Default loop unrolling timeout and bytecode bloat** (`src/gpu/clouds.hlsl:52`, `src/gpu/clouds.hlsl:63`, `src/gpu/cloudnoise.hlsl:14`, `src/gpu/land.hlsl:37`, `src/gpu/land.hlsl:62`, `src/gpu/curtains.hlsl:36`, `src/gpu/curtains.hlsl:42`): `vkd3d-compiler 2.2` auto-unrolls constant-bound `for` loops unless annotated with `[loop]`. On `clouds.hlsl` (60 outer raymarch steps x 5 inner shadow steps = 300 inlined `puff()` calls), unrolling caused compilation to exceed 120 seconds and time out; on `cloudnoise.hlsl`, unrolling inflated output from 295 KB to 1.4 MB (192 KB DXBC). Resolution: annotate raymarch and multi-iteration loops in HLSL with `[loop]` so `vkd3d-compiler` emits real DXBC `loop`/`endloop` instructions without hand-unrolling. Compilation of all 32 entrypoints completes in under 10 seconds.
2. **Texture sampling inside non-uniform loops and vertex shaders** (`src/gpu/fish.hlsl:44`, `src/gpu/fish.hlsl:99`, `src/gpu/snow.hlsl:23`, `src/gpu/snow.hlsl:60`, `src/gpu/shore.hlsl:49`): HLSL `vs_5_0` and non-uniform `ps_5_0` loops forbid implicit-derivative `Sample()`. Resolution: use `SampleLevel(..., lod)` where WebGL uses explicit LODs or loops (`3.2` in `fish` VS, `1.0` in `snow` VS, `1.6` in `shafts` PS, `0.8` in `sunlight` PS, `0.0` in `land`/`peaks`), while preserving derivative-based mipmapped `waves_tex.Sample(wrap_smp, ...)` in `water.hlsl` and `shore.hlsl:49`.
3. **Direct3D render-target UV and clip-space depth conventions** (`src/gpu/fullscreen.hlsl:7`, `src/gpu/waves.hlsl:16`, `src/gpu/peaks.hlsl:12`, `src/gpu/cloudnoise.hlsl:30`, `src/gpu/fish.hlsl:63`, `src/gpu/snow.hlsl:29`): Direct3D texture row 0 is at the top of a render target (opposite WebGL) and clip depth is `[0, w]` (versus WebGL `[-w, w]`). Resolution: `fullscreen.hlsl` emits both bottom-up procedural `uv` (for screen-space view rays) and top-down `tex_uv = float2(uv.x, 1.0 - uv.y)` (for both render-target sampling passes and procedural data-texture writers `waves.hlsl`, `peaks.hlsl`, and `cloudnoise.hlsl` so consumers sample exact matching coordinates); Drift `view_proj` converts clip Z via `(z*1.004 - 0.4008 + z) * 0.5 = z * 1.002 - 0.2004` to keep the 0.2 near plane exact.
4. **GLSL `mod` versus HLSL `fmod`** (`src/gpu/common.hlsl:15`): HLSL `fmod(x, y)` truncates toward zero and disagrees with GLSL `mod(x, y)` for negative inputs. Resolution: define `glsl_mod` and `glsl_mod3` (`x - y * floor(x / y)`) once in `src/gpu/common.hlsl`.
5. **GLSL column-major `mat2` multiplication** (`src/gpu/common.hlsl:82`, `src/gpu/clouds.hlsl:44`, `src/gpu/cloudmix.hlsl:26`, `src/gpu/star.hlsl:42`, `src/gpu/water.hlsl:70`): GLSL `mat2(a, b, c, d) * v` is column-major (`(a*v.x + c*v.y, b*v.x + d*v.y)`). Resolution: expand each 2x2 rotation/shear explicitly in HLSL so matrix-order defaults never transpose a rotation.
6. **WebGL `gl_PointSize` replacement** (`src/gpu/snow.hlsl:56`, `src/gpu/stars.hlsl:47`): Direct3D 11 has no programmable point-size output. Resolution: expand each particle into a camera-facing instanced quad corner `q in [-1, 1]^2` scaled by `psize / res` in clip space.

## Compiler Refusals vs Build-Host Failures

- **Compiler refusals** are HLSL syntax, semantic, register, or codegen errors from `vkd3d-compiler` on valid source intent; each is logged above with file, line, cause, and resolution.
- **Build-host failures** are environmental faults outside shader source (missing or malformed `sdk.json` commit, missing `IMPOSSIBLE_SDK_REPO`, missing cached compiler binary, unwritable `--out` directory, or interrupted publication). `tools/build_shaders.py` resolves `sdk.json` strictly via `app_build.sdk_at` with no fallback, kills the full compiler process tree on timeout, validates raw recovered DXBC bytes (and `_size`/`_len` declarations) via `shaders.py check-bytecode`, publishes an immutable generation switched atomically via `CURRENT.json` (never deleting a generation in an exception handler, pruning inactive generations only when not held by `open_published_generation()` reader locks), and refuses mixed partial subsets.
