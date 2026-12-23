# Identity

The program's icon, copied from [rizonesoft/ImpossibleIcons](https://github.com/rizonesoft/ImpossibleIcons) (`icons/color/256/screensavers.png` and `64/screensavers.png`). Change it there, never here; the desktop shortcuts are made from these copies.

The banners and the social preview are copies from [rizonesoft/ImpossibleBrand](https://github.com/rizonesoft/ImpossibleBrand), folder `identity/programs/screensavers/`. Brand's `docs/program-banners.md` says how they are drawn. Never edit a copy: ask Brand to draw it again when a scene changes.

| File | Used for |
| --- | --- |
| `banner-light.png` | `README.md`, light |
| `banner-dark.png` | `README.md`, dark |
| `social-preview.png` | GitHub settings, by hand |

`icon/` and `png/` hold the same icon for the website, from Impossible Icons.

[`site/copies.json`](../site/copies.json) names the owner's commit and the digest of each copy, with those of the site kit in `tools/common/`. `python3 tools/copies.py` compares them and `python3 tools/drift.py` asks the owners.
