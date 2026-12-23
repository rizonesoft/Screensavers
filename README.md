<picture>
  <source media="(prefers-color-scheme: dark)" srcset="identity/banner-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="identity/banner-light.png">
  <img alt="Impossible Screensavers. Six living scenes: Silk, Aurora, Drift, Starfield, Glyphfall and Clock. Beside the name, a small picture of each and the program's icon." src="identity/banner-light.png" width="100%">
</picture>

# Screensavers

Six screensavers for Windows, each to be its own `.scr` file, and later one program for Impossible OS. Built on Impossible SDK. Status: started, no release yet.

## The six

Silk, Aurora, Drift, Starfield, Glyphfall and Clock. Their design is in [`design/`](design/SPEC.md): open [`design/screensavers.html`](design/screensavers.html) in a browser to see them move. All six have CPU painters. The Windows program is still in development.

## Build

Clone Impossible SDK beside this folder at the commit in `sdk.json`, then run this in Windows or WSL:

```
python ../SDK/tools/app_build.py .
```

`engine/` has no window and calls no Windows function. `src/` is the program around it.

## License

GPL-3.0-only. See [LICENSE](LICENSE).
