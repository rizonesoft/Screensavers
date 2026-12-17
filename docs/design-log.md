# Design log

Visual and measured comparisons for approved design changes (`design/SPEC.md`, "Changing the design").

## 2026-12-17: Starfield clouds (`D01 T03 §12`)

Operator words (2026-12-17): "The clouds are too much and overwhelming" and "make it look less like cotton and more like clouds".

Replaced isotropic Worley cotton lumps in `makeCloudNoise` and `clouds` (`design/screensavers.html`) with a domain-warped 96 x 96 x 96 four-channel nebula volume (large filamentary body, sheared medium flow warp, fine wispy ridges, crisp dust lanes), anisotropic flow shear, steep outer-veil-to-opaque-core density profiles, directional ionized rose H-alpha rims meeting cool blue reflection inside each bank, and crisp dark dust lanes. Also replaced undefined reversed `smoothstep` calls and negative-base `pow` across the Starfield shaders for strict GLSL ES 3.00 portability.

| State | Old (cotton baseline `d378b77`) | New (flow-warped star clouds) |
| --- | --- | --- |
| `starfield-3` | ![Old starfield-3](design-log/starfield-old/starfield-3.png) | ![New starfield-3](../design/frames/starfield-3.png) |
| `starfield-38` | ![Old starfield-38](design-log/starfield-old/starfield-38.png) | ![New starfield-38](../design/frames/starfield-38.png) |
| `starfield-140` | ![Old starfield-140](design-log/starfield-old/starfield-140.png) | ![New starfield-140](../design/frames/starfield-140.png) |

Measured in headless Chromium SwiftShader (`tests/test_starfield_clouds.py` and `design/check_preview.py`):
- Reference check (`design/check_preview.py --write --savers starfield`): `3 states match, and every planted difference is caught`; full 20-state `design/check_preview.py` passes with `LIMITS` unchanged.
- Archived baseline rejection (`design/check_preview.py --frames docs/design-log/starfield-old --savers starfield`, exit 1): `starfield-3` (`>2: 54.305%`, `>8: 42.423%`, `>24: 19.032%`, `mean: 12.285`), `starfield-38` (`>2: 59.417%`, `>8: 40.730%`, `>24: 16.132%`, `mean: 11.622`), `starfield-140` (`>2: 66.548%`, `>8: 51.804%`, `>24: 27.276%`, `mean: 16.956`).
- Open sky share (`T > 0.90`): `>= 50%` and stars brightest across `t = 3, 38, 140` and all 60 minute-spaced frames (`t = 0..3540`).
- Cloud morphology, lighting, depth, and colour (`tests/test_starfield_clouds.py`): higher structure-tensor wisp anisotropy than `d378b77` cotton baseline; every qualifying bank has brightest-tenth / darkest-tenth `>= 8.0`, both rose (`R > B * 1.15`, `>= 5%`) and blue (`B > R * 1.15`, `>= 5%`) inside the same bank, dark dust lanes (`1 - T > 0.35`), dense cores (`T < 0.15`) beside translucent veils (`0.35 <= T <= 0.85`).
- 1920 x 1080 median completed frame time (`quality = 1`, `gl.finish()`): `<= 1.33x` `d378b77` baseline in the same Chromium session.
- All 17 non-Starfield reference frames: byte-exact unchanged against `d378b77`; `LIMITS` in `design/check_preview.py` unchanged.
