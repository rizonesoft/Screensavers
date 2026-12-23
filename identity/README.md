# Identity

The program's icon, copied from [rizonesoft/ImpossibleIcons](https://github.com/rizonesoft/ImpossibleIcons) (`icons/color/256/screensavers.png` and `64/screensavers.png`) at commit 0955ca2f959534021e39f6d0b4b67bca10ff3b79. Change it there, never here; the desktop shortcuts are made from these copies.

The banners and the social preview are copies from [rizonesoft/ImpossibleBrand](https://github.com/rizonesoft/ImpossibleBrand) at commit 56f92653eeea5dfea6bc304ca1e73db1418d3d8c, folder `identity/programs/screensavers/`. Brand's `docs/program-banners.md` says how they are drawn. Never edit a copy: ask Brand to draw it again when a scene changes, then take the files, the commit and the digests together. `tests/test_readme.py` compares them.

| File | Used for | SHA-256 |
| --- | --- | --- |
| `banner-light.png` | `README.md`, light | `7dc84311e81181b914b5380645ef10cc98503d73dfdac595b180796a4138f1e5` |
| `banner-dark.png` | `README.md`, dark | `900ae7bd3afdd9db7e543828344f468043dc8bf9dfab99a7ab4119ba777c83e1` |
| `social-preview.png` | GitHub settings, by hand | `bf141010521335dc18472836ca320d9136ed157eafc7e73e4171e19729a9b04b` |

`icon/` and `png/` hold the same icon for the website, from [rizonesoft/ImpossibleIcons](https://github.com/rizonesoft/ImpossibleIcons). `site/copies.json` names the commit and the digest of each, with those of the site kit in `tools/common/`.
