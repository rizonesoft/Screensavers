"""Compare bake_fjord's signed Q16 field with the page's actual peaks shader."""

import subprocess
import sys
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright


def main():
    indices = np.random.default_rng(15).choice(2048**2, 10000, replace=False)
    with sync_playwright() as play:
        browser = play.chromium.launch(
            channel="chromium",
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
        )
        page = browser.new_page(
            viewport={"width": 128, "height": 72}, reduced_motion="reduce"
        )
        page.goto(Path("design/screensavers.html").resolve().as_uri())
        data = page.evaluate(
            """idx => {
            frame = () => {};
            stage.hidden = false; largest = [7680,4320]; quality = 1; active = 1; time = 3;
            paint(stage.firstChild, 1);
            gl.bindFramebuffer(gl.FRAMEBUFFER, peaks.fb);
            let p = new Float32Array(2048*2048*4);
            gl.readPixels(0,0,2048,2048,gl.RGBA,gl.FLOAT,p);
            if (gl.getError()) throw Error('height readback');
            return [Array.from(peaksData.fdata), idx.map(i=>p[i*4]*2.5-.3)];
        }""",
            indices.tolist(),
        )
        browser.close()
    base = np.frombuffer(
        subprocess.check_output(["node", "tools/peaks.js"]), dtype="<i4"
    )
    errors = (
        abs(base / 65536 - np.array(data[0]).astype(np.float16).astype(float))
        .reshape(-1, 4)
        .max(axis=0)
    )
    assert errors.max() <= 1 / 65536, errors
    delta = abs(np.fromfile(sys.argv[1], dtype="<i4")[indices] / 65536 - data[1])
    print(
        "base max",
        errors,
        "detailed signed height max",
        delta.max(),
        "over limit",
        (delta > 0.025).sum(),
    )
    assert delta.max() <= 0.025


if __name__ == "__main__":
    main()
