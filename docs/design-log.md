# Design log

Visual and measured comparisons for approved design changes (`design/SPEC.md`, "Changing the design").

## 2026-12-17: Starfield clouds (`D01 T03 §12`)

Operator words (2026-12-17): "The clouds are too much and overwhelming" and "make it look less like cotton and more like clouds".

Replaced isotropic Worley cotton lumps in `makeCloudNoise` and `clouds` (`design/screensavers.html`) with a domain-warped 96 x 96 x 96 four-channel nebula volume (large filamentary body, sheared medium flow warp, fine wispy ridges, crisp dust lanes), anisotropic flow shear, steep outer-veil-to-opaque-core density profiles, directional ionized rose H-alpha rims meeting cool blue reflection inside each bank, and crisp dark dust lanes. Also replaced undefined reversed `smoothstep` calls and negative-base `pow` across the Starfield shaders for strict GLSL ES 3.00 portability. Downstream sections using the updated clouds: `D01 T01 §13`, `D01 T01 §14`, `D01 T02 §1`, `D01 T02 §7` (none stamped, so none reopened).

| State | Old (`d378b77`) | New (`D01 T03 §12`) |
| --- | --- | --- |
| `starfield-3` | ![Old](design-log/starfield-old/starfield-3.png) | ![New](../design/frames/starfield-3.png) |
| `starfield-38` | ![Old](design-log/starfield-old/starfield-38.png) | ![New](../design/frames/starfield-38.png) |
| `starfield-140` | ![Old](design-log/starfield-old/starfield-140.png) | ![New](../design/frames/starfield-140.png) |

Measured in headless Chromium SwiftShader (`tests/test_starfield_clouds.py` and `design/check_preview.py`):
- Reference check (`design/check_preview.py --write --savers starfield`): `3 states match, and every planted difference is caught`; full 20-state `design/check_preview.py` passes with `LIMITS` unchanged.
- Archived baseline rejection (`design/check_preview.py --frames docs/design-log/starfield-old --savers starfield`, exit 1): `starfield-3` (`>2: 54.305%`, `>8: 42.423%`, `>24: 19.032%`, `mean: 12.285`), `starfield-38` (`>2: 59.417%`, `>8: 40.730%`, `>24: 16.132%`, `mean: 11.622`), `starfield-140` (`>2: 66.548%`, `>8: 51.804%`, `>24: 27.276%`, `mean: 16.956`).
- Open sky share (`T > 0.90`): `>= 50%` and isolated star peak (post-star minus pre-star linear HDR buffer) `> 2x` pre-star cloud/sky peak across `t = 3, 38, 140` and all 60 minute-spaced frames (`t = 0..3540`).
- Cloud morphology, lighting, depth, and colour (`tests/test_starfield_clouds.py`): higher structure-tensor wisp anisotropy and edge-sharpness spread than `d378b77` cotton baseline; every qualifying cloud bank (`>= 2000` half-res pixels, ~1.5% of frame, 9 banks across `t = 3, 38, 140`) has brightest-tenth / darkest-tenth `>= 8.0`, light-facing rim along `L` brighter than shadow rim, both rose (`R > B * 1.15`, `>= 5%`) and blue (`B > R * 1.15`, `>= 5%`) inside the same bank, and dark dust lanes (`1 - T > 0.35`, `>= 20` pixels) crossing lit gas; direct `star` shader depth tests confirm `deep == 1` stars attenuate linearly with `T` (`0.02` opaque core, `0.50` translucent veil) while `deep == 0` foreground stars pass unattenuated.
- 1920 x 1080 median completed frame time (`quality = 1`, synchronized via `gl.readPixels()`): `<= 1.33x` `d378b77` baseline in the same Chromium session.
- All 17 non-Starfield reference frames: byte-exact unchanged against `d378b77`; `LIMITS` in `design/check_preview.py` unchanged (GPU hardware-vs-software re-measurement tracked in `D01 T02 §7`).
