"""Independent CPU Drift checks. Build in scratch with

clang -O3 -shared -fPIC -Iengine tests/drift_probe.c engine/{engine,clock_light,school,school_grid,school_touch,drift_state,fish_mesh,aurora,aurora_state,sea_state,fjord,frame,paint,maths,random,noise,silk,glyphfall,clock,starfield_state,starfield,clouds}.c -o "$scratch/drift.so"
python3 tools/check_drift.py "$scratch/drift.so"
"""

import ctypes as ct
import json
import subprocess
import sys

import numpy as np
from check_starfield import ROOT, ptr, render, smooth, strobe

Q = 65536
TIMES = (3, 38, 140, 345, 490)
SUN = np.array([np.sin(-0.3) * np.cos(0.8), np.sin(0.8), -np.cos(0.3) * np.cos(0.8)])


def page():
    # Run the original page builders without the indexer or its grid definitions.
    js = """
    const fs=require('fs'),vm=require('vm');
    const page=fs.readFileSync('design/screensavers.html','utf8');
    const section=(a,b)=>page.slice(page.indexOf(a),page.indexOf(b))
    const src='const {pow,cos,sin,sqrt,PI,exp,abs,max,min}=Math,TAU=PI*2,yellowlineSeeds=[],mesh=attrs=>attrs;'+
      section('const TILE=18,spectrum=', 'let sea,fishMesh')+
      section('function kindSeeds(', 'const WATER=')+
      ';[spectrum,spectrum.focus,KINDS.map(k=>k.mode=="fish"?makeFish(k)[0]:({manta:makeRay,turtle:makeTurtle,jelly:makeJelly})[k.mode]())]'
    console.log(JSON.stringify(vm.runInNewContext(src)))
    """
    return json.loads(subprocess.check_output(["node", "-e", js], cwd=ROOT))


def reference_silhouette(raw, k):
    """Project the original triangles for the isolated camera, including fins."""
    from PIL import Image, ImageDraw

    yaw = 0.2 * np.sin(3 * 0.037) + 0.07 * np.sin(3 * 0.083)
    pitch = 0.335 + 0.035 * np.sin(3 * 0.051 + 1)
    right = np.array([np.cos(yaw), 0, np.sin(yaw)])
    f = np.array(
        [np.sin(yaw) * np.cos(pitch), np.sin(pitch), -np.cos(yaw) * np.cos(pitch)]
    )
    up = np.cross(right, f)
    x, y, z = raw[:, :3].astype(float).T.copy()
    part = raw[:, 6]
    bank = 0.22
    size = 2
    if k == 2:
        bank = -np.arctan(0.95 + 0.18 * np.sin(0.9))
        size = 1
        u, v = x.copy(), y.copy()
        s = np.abs(u)
        le = 0.40 - 0.60 * s**1.55 + 0.05 * np.exp(-(((s - 0.17) / 0.06) ** 2))
        te = np.minimum(-0.42 + 0.11 * s + 0.17 * np.sin(np.pi * s**0.8), le - 0.015)
        x = le + (te - le) * v
        thick = 0.115 * (1 - s) ** 1.5 * (4 * v * (1 - v)) ** 0.6 * (
            1.25 - 0.6 * v
        ) + 0.004 * (1 - s)
        y = 0.36 * s**1.75 * np.sin(-1.25 * s) + 0.05 * s + part * thick
        z = u * (1 - 0.10 * s * s * (1 + np.sin(-1.25 * s)))
        tail = part == 2
        horns = part > 2
        x[tail] = -0.38 - 0.95 * v[tail]
        y[tail] = 0.02 * np.sin(3.3 - 3 * v[tail])
        z[tail] = u[tail] * 0.011 * (1 - v[tail])
        x[horns] = 0.37 + 0.17 * v[horns]
        y[horns] = -0.02 - 0.06 * v[horns] ** 2
        z[horns] = np.where(part[horns] > 3, 1, -1) * (0.16 - 0.02 * v[horns]) + u[
            horns
        ] * 0.0275 * (1 - 0.6 * v[horns])
    elif k == 4:
        size = 1
        bell = part == 0
        rad = 1 + 0.22 * (1 - smooth(-0.06, 0.25, y[bell]))
        x[bell] *= rad
        z[bell] *= rad
        y[bell] *= 0.86
        u = part[~bell] - 1
        x[~bell] += 0.12 * u * np.sin(4.2 - u * 3.2)
        z[~bell] += 0.1 * u * np.cos(3.3 - u * 2.8)
    elif k == 7:
        arm = abs(part) == 2
        span = np.maximum(0, np.abs(z[arm]) - 0.22) / 0.58
        x[arm] -= np.cos(span * 0.45) * 0.24 * span
        y[arm] += (np.sin(-span * 0.55) - 0.35) * 0.26 * span
        y[abs(part) == 3] += 0.03 * np.sin(1.4)
    else:
        z += (
            (0.01 + 0.095 * x * x)
            * [1, 0.8, 0, 1.15, 0, 0.7, 0.9, 0, 0.65][k]
            * np.sin(-5.4 * x)
        )
        x = 0.42 - x
    points = (
        np.column_stack(
            (
                x,
                y * np.cos(bank) - z * np.sin(bank),
                z * np.cos(bank) + y * np.sin(bank),
            )
        )
        * size
        + 4 * f
    )
    screen = (
        48
        + 80 * np.column_stack((points @ right, -points @ up)) / (points @ f)[:, None]
    )
    canvas = Image.new("1", (96 * 8, 96 * 8))
    draw = ImageDraw.Draw(canvas)
    for tri in screen.reshape(-1, 3, 2):
        draw.polygon((tri * 8).flatten().tolist(), fill=1)
    return np.asarray(canvas).reshape(96, 8, 96, 8).mean((1, 3)), screen


def meshes(lib, models):
    silhouettes = []
    for k, attrs in enumerate(models):
        raw = np.column_stack(
            [np.array(v, np.float32).reshape(-1, d) for v, d in attrs]
        )
        if k == 2:
            raw = np.column_stack((raw, np.zeros_like(raw), raw[:, 2]))
        vertices = np.zeros((9000, 7), np.int32)
        n = lib.geometry(k, 0, ptr(vertices))
        assert n * 3 == len(raw)
        assert np.max(np.abs(vertices[: n * 3] / 2**24 - raw)) <= 0.5 / 2**24
        parts = set(vertices[: n * 3, -1] >> 24)
        n = lib.geometry(k, 1, ptr(vertices))
        assert 0 < n <= 120 and set(vertices[: 3 * n, -1] >> 24) == parts
        if k == 4:
            assert np.count_nonzero(vertices[: 3 * n, -1] == 2**25) >= 8
        # Same camera and 40 pixels per two world units. The manta and
        # jelly have two-unit templates. The turtle spans beyond its shell.
        shots = []
        for phase in (0, 1):
            a = np.zeros((96, 96, 4), np.uint8)
            lib.isolated(ptr(a), k, phase)
            shots.append(a)
        mask = shots[0][:, :, 1] > 0
        y, x = np.where(mask)
        assert x.min() > 0 and x.max() < 95 and y.min() > 0 and y.max() < 95
        # Test the projected anatomy, including the full-height pennant and
        # the extended flippers. Subpixel coverage can light an extra edge pixel.
        reference, points = reference_silhouette(raw, k)
        edges = np.array([x.min(), y.min(), x.max() + 1, y.max() + 1])
        page_bounds = np.r_[points.min(axis=0), points.max(axis=0)]
        overlap = np.minimum(mask, reference).sum() / np.maximum(mask, reference).sum()
        assert np.max(abs(edges - page_bounds)) <= (3 if k in (2, 7) else 1.5), (
            k,
            edges,
            page_bounds,
        )
        assert overlap >= (0.72 if k in (2, 4) else 0.79), (k, overlap)
        assert np.count_nonzero(shots[0] != shots[1]) > 5
        silhouettes.append(mask)
        if k == 4:
            b = np.full_like(a, 50)
            lib.isolated(ptr(b), k, 0)
            assert (
                np.count_nonzero((b[:, :, 1] > shots[0][:, :, 1]) & mask) > len(y) // 2
            )
        if k in (2, 4, 7):
            continue
        marks = np.zeros(308, np.int32)
        lib.markings(k, ptr(marks))
        belly, side, back, eye, scar, clear, against, tint = marks[300:] / Q
        assert eye < 0.01 and belly < side and against < side and scar != clear
        if k == 6:
            assert (np.diff(marks[:300:3] > Q / 2)).sum() >= 6
        else:
            assert back < side and tint != marks[90] / Q
    assert all(
        np.count_nonzero(a != b) > 12
        for i, a in enumerate(silhouettes)
        for b in silhouettes[:i]
    )
    print("Nine page meshes, CPU silhouettes, parts, markings and beats passed")


def table(p, x, z):
    i, j = np.floor(x).astype(int), np.floor(z).astype(int)
    u, v = x - i, z - j

    def at(a, b):
        return p[b % len(p), a % p.shape[1]]

    return ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) + (
        (1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)
    ) * v


def water(lib, spectrum, focal, t):
    a = np.empty((128, 128, 3), np.int32)
    rays = np.empty((68, 120, 7), np.int32)
    lib.field(ptr(a), ptr(rays))
    gx, gz, c = (a / Q).transpose(2, 0, 1)
    z, x = (np.indices(c.shape) + 0.5) / 128
    xx = zz = xz = dx = dz = 0
    for w in spectrum:
        k, l = w["kx"], w["kz"]
        phase = 2 * np.pi * (k * x + l * z) + w["p"] + w["w"] * t
        k *= 2 * np.pi / 18
        l *= 2 * np.pi / 18
        g = w["a"] * np.cos(phase)
        dx += k * g
        dz += l * g
        h = -focal * w["a"] * np.sin(phase)
        xx += k * k * h
        zz += l * l * h
        xz += k * l * h
    expected = np.minimum(6, 1 / (np.abs((1 - xx) * (1 - zz) - xz * xz) + 0.13))
    assert np.max(abs(gx - dx) + abs(gz - dz)) < 0.004
    assert np.mean(abs(c - expected)) < 0.04
    eye = -12 + 0.4 * np.sin(t * 0.19)
    x, y, z, jitter, power, blur, shafts = (rays / Q).transpose(2, 0, 1)
    ds = np.minimum(38, -eye / np.maximum(0.01, y)) / 12
    energy = 0
    for i in range(12):
        r = ds * (i + jitter)
        depth = -eye - r * y
        u = (r * x + depth * SUN[0] / SUN[1]) * 128 / 12 - 0.5
        v = (r * z + depth * SUN[2] / SUN[1]) * 128 / 12 - 0.5
        beam = table(c, u, v)
        energy += (
            np.maximum(0, beam - 0.34) ** 1.55
            * np.exp(-r * 0.075 - depth * 0.085)
            * smooth(0, 1.2, depth + 0.3)
            * ds
        )
    m = np.clip(SUN[0] * x + SUN[1] * y + SUN[2] * z, 0, 1)
    ref = energy * (0.035 + 0.30 * m**4 + 0.8 * m**18) * 0.085
    assert np.mean(abs(power - ref)) < 0.001 and np.max(abs(power - ref)) < 0.025
    assert blur[m > 0.98].mean() > 3 * blur[m < 0.5].mean()
    assert np.std(np.diff(blur, axis=1)) < np.std(np.diff(power, axis=1)) / 2
    filt = power
    for axis in (1, 0):
        padded = np.pad(filt, ((2, 2), (2, 2)), mode="edge")
        filt = (
            sum(
                weight * np.roll(padded, i - 1, axis)[2:-2, 2:-2]
                for i, weight in enumerate((1, 3, 1))
            )
            / 5
        )
    assert np.max(abs(filt - blur)) < 2 / Q
    # Compare the radial gather against the page's independent sun projection.
    yaw = 0.2 * np.sin(0.037 * t) + 0.07 * np.sin(0.083 * t)
    pitch = 0.335 + 0.035 * np.sin(0.051 * t + 1)
    right = np.array([np.cos(yaw), 0, np.sin(yaw)])
    forward = np.array(
        [np.sin(yaw) * np.cos(pitch), np.sin(pitch), -np.cos(yaw) * np.cos(pitch)]
    )
    sx = 59.5 + 60 * (SUN @ right) / ((SUN @ forward) * 0.6 * 16 / 9)
    sy = 33.5 - 34 * (SUN @ np.cross(right, forward)) / ((SUN @ forward) * 0.6)
    v, u = np.indices(blur.shape)
    radial = (
        sum(
            (4 - abs(i))
            * table(
                blur,
                np.clip(u + i * (u - sx) / 16, 0, 119),
                np.clip(v + i * (v - sy) / 16, 0, 67),
            )
            for i in range(-3, 4)
        )
        / 16
    )
    assert np.max(abs(radial - shafts)) < 0.0005
    assert np.mean(abs(shafts - blur)) > 0.001
    o = np.zeros((64, 9), np.int32)
    lib.optics(ptr(o))
    d, win, mirror = np.split(o / Q, 3, axis=1)
    ci = np.maximum(0, d[:, 1])
    k = 1 - 1.7769 * (1 - ci**2)
    assert np.max(abs(win[k < -0.1] - 1.15 * mirror[k < -0.1])) < 0.0001
    ct = np.sqrt(np.maximum(k, 0))
    keep = k > 0
    ray = 1.333 * d[keep]
    ray[:, 1] = ct[keep]
    ray /= np.linalg.norm(ray, axis=1, keepdims=True)
    air = SUN * 1.333
    air[1] = np.sqrt(1 - (np.cos(0.8) * 1.333) ** 2)
    m = np.clip(ray @ air, 0, 1)
    sky = (
        np.array([0.50, 0.74, 0.86]) - ct[keep, None] ** 0.6 * [0.43, 0.46, 0.30]
    ) * 0.5
    sky += np.outer(30 * m**500 + 3.6 * m**60 + 0.5 * m**9, [1, 0.97, 0.86])
    a, b = ci[keep], ct[keep]
    fresnel = 0.5 * (
        ((1.333 * a - b) / (1.333 * a + b)) ** 2
        + ((a - 1.333 * b) / (a + 1.333 * b)) ** 2
    )
    f = smooth(-0.1, 0.34, k[keep]) * (1 - fresnel)
    ref = 1.15 * mirror[keep] * (1 - f[:, None]) + np.minimum(sky, 22) * f[:, None]
    assert ((f > 0) & (f < 0.85)).sum() >= 2 and np.max(abs(win[keep] - ref)) < 0.012
    return c, shafts


def school(lib, t, c):
    a = np.zeros((420, 27), np.int32)
    n = lib.school_at(t * 1000, ptr(a))
    a = a[:n]
    assert (np.diff(a[:, 4]) <= 0).all()
    assert len(set(map(tuple, a[:, :2]))) == n
    assert np.array_equal(
        np.bincount(a[:, 0], minlength=9),
        {
            3: [250, 7, 0, 0, 0, 0, 0, 0, 0],
            38: [247, 7, 1, 0, 0, 0, 0, 0, 0],
            140: [0, 0, 0, 140, 3, 0, 0, 0, 0],
            345: [0, 0, 0, 0, 0, 4, 48, 1, 0],
            490: [237, 7, 0, 0, 0, 0, 0, 0, 5],
        }[t],
    )
    # Reproject absolute §13 state with the design's camera and 60% lens.
    p = a[:, 5:8] / Q
    eye = -12 + 0.4 * np.sin(0.19 * t)
    v = p - [0, eye, 0]
    yaw = 0.2 * np.sin(0.037 * t) + 0.07 * np.sin(0.083 * t)
    pitch = 0.335 + 0.035 * np.sin(0.051 * t + 1)
    r = np.array([np.cos(yaw), 0, np.sin(yaw)])
    f = np.array(
        [np.sin(yaw) * np.cos(pitch), np.sin(pitch), -np.cos(yaw) * np.cos(pitch)]
    )
    z = v @ f
    assert np.max(abs(a[:, 2] / 16 - (480 + 450 * (v @ r) / z))) < 0.15
    assert np.max(abs(a[:, 3] / 16 - (270 - 450 * (v @ np.cross(r, f)) / z))) < 0.15
    assert np.max(abs(a[:, 4] / Q - z)) < 0.002
    assert np.max(abs(np.linalg.norm(a[:, 17:20] / Q, axis=1) - 1)) < 0.0001
    moving = a[:, 0] != 4
    assert np.array_equal(a[moving, 17:20], a[moving, 22:25])
    assert np.array_equal(a[:, 25], a[:, 26])
    assert not np.array_equal(a[moving, 25], a[moving, 14])
    distance = np.linalg.norm(v, axis=1)
    assert np.max(abs(a[:, 21] / Q - np.exp(-0.046 * distance))) < 0.005
    assert np.max(abs(a[:, 20] / Q - np.maximum(0, v @ SUN / distance) ** 3)) < 0.003
    caustic = c.reshape(64, 2, 64, 2).mean((1, 3))
    uv = (p[:, [0, 2]] - p[:, 1:2] * SUN[[0, 2]] / SUN[1]) * 64 / 12 - 0.5
    focus = table(caustic, *uv.T)
    assert np.mean(abs(a[:, 8] / Q - focus)) < 0.004
    beam, cover, tone, lit = (a[:, 8:12] / Q).T
    assert (
        np.max(
            abs(
                lit
                - (0.30 + 0.85 * cover)
                * (0.42 + 1.68 * smooth(0.55, 1.10, beam))
                * tone
            )
        )
        < 0.001
    )
    if t == 3:
        visible = (
            (a[:, 0] == 0)
            & (a[:, 2] >= 0)
            & (a[:, 2] < 960 * 16)
            & (a[:, 3] >= 0)
            & (a[:, 3] < 540 * 16)
        )
        values = np.sort(lit[visible])
        assert len(values) == 250
        ratio = values[-25:].mean() / values[:25].mean()
        assert ratio >= 4
        assert all(
            np.ptp(a[visible, i] / Q) > bound
            for i, bound in zip(
                (8, 9, 10, 12, 13, 14, 15, 16),
                (0.8, 0.5, 0.45, 0.15, 0.12, 0.95, 0.95, 5),
            )
        )
        print(f"250 visible yellowlines, linear light ratio {ratio:.3f}")


def particles(lib, t, raw):
    data = np.zeros((700, 9), np.int32)
    lib.particles(1000 * t, ptr(data))
    state = 12345
    random = []
    skip = 2800 * 6 + 256**2 + 8 * (2600 + 420)
    for i in range(skip + 700 * 8):
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
        if i >= skip:
            random.append(state / 2**32)
    r = np.array(random, np.float32).astype(float).reshape(-1, 8)
    move = np.column_stack(
        (
            0.09 * t + 0.5 * np.sin(0.11 * t + 9 * r[:, 4]),
            -0.05 * t * (0.4 + r[:, 5]),
            np.full(700, 0.04 * t),
        )
    )
    expected = (r[:, :3] * [22, 12, 15] + move) % [22, 12, 15] - [11, 17.5, 15.6]
    assert np.max(abs(data[:, :3] / Q - expected)) < 0.00004
    other = np.zeros_like(raw)
    lib.controls(t * 1000, 4, ptr(other))
    y, x = np.where((raw != other).any(axis=2))
    assert len(y) > 80
    # On a black linear layer even a contribution below display resolution
    # is observable. Recompute all 700 footprints and accumulate in order.
    samples = np.full((540, 960, 3), -1, np.int32)
    lib.fragments(1000 * t, 1, ptr(samples))
    expected_pixels = np.full_like(samples, -1)

    def quant(n):
        return (n * Q + 500) // 1000

    def mul(x, y):
        return x * y >> 16

    def decay(x):
        return round(65535 * np.exp(-(x >> 8) / 256))

    def ramp(a, b, x):
        u = min(Q, max(0, (x - a) * Q // (b - a)))
        return mul(mul(u, u), 3 * Q - 2 * u)

    for row, randoms in zip(data.tolist(), r):
        _, py, _, cx, cy, z, d, focus, shaft = row
        if (
            not z
            or d <= Q
            or cx < -54
            or cx >= 960 * 16 + 54
            or cy < -54
            or cy >= 540 * 16 + 54
        ):
            continue
        size, variation = [int(a * Q) for a in randoms[6:]]
        size = (
            540
            * mul(
                184 + mul(quant(6), mul(mul(mul(size, size), mul(size, size)), size)),
                quant(2200),
            )
            * Q
            // d
        )
        radius = max(13, min(16, size >> 13))
        alpha = Q if size >= quant(1600) else mul(size, size) * Q // quant(2560)
        alpha = mul(alpha, mul(ramp(Q, quant(2400), d), decay(mul(d, quant(160)))))
        alpha = mul(alpha, quant(400) + mul(quant(600), variation))
        light = quant(100) + mul(focus // 2, decay(-mul(py, quant(90))))
        energy = mul(mul(alpha, light), quant(550) + min(quant(350), shaft))
        for y in range(max(0, (cy - radius) // 16), min(540, (cy + radius) // 16 + 1)):
            for x in range(
                max(0, (cx - radius) // 16), min(960, (cx + radius) // 16 + 1)
            ):
                dist = (x * 16 + 8 - cx) ** 2 + (y * 16 + 8 - cy) ** 2
                f = mul(energy, Q - ramp(quant(23), Q, dist * Q // (radius * radius)))
                if not f:
                    continue
                rgb = np.maximum(expected_pixels[y, x], 0) + [
                    mul(quant(j), f) for j in (280, 620, 680)
                ]
                shift = max(0, int(max(rgb)).bit_length() - 9)
                expected_pixels[y, x] = (rgb >> shift) << shift
    np.testing.assert_array_equal(samples, expected_pixels)
    return data[:, :3]


def finishing(lib, t):
    values = np.zeros((1024, 3), np.int32)
    lib.stages(ptr(values))
    x = np.arange(1024) / 512
    film = lambda x: (
        np.clip((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)
        ** (1 / 2.2)
        * 255
    )
    assert np.max(abs(values[:, 0] / 256 - film(x))) < 0.01
    assert np.max(abs(values[:, 1] / Q - (1 - 0.84 * (x / 2 - 0.5) ** 2))) < 0.0001
    assert (
        values[:, 2].min() >= 0
        and values[:, 2].max() < Q
        and np.ptp(values[:, 2]) > 65000
    )
    lib.setup(t * 1000)
    light = np.zeros((135, 240, 3), np.int32)
    lib.radiance(ptr(light))
    raw = render(lib, 960, 540, t * 1000)
    foreground = np.full((540, 960, 3), -1, np.int32)
    lib.fragments(1000 * t, 0, ptr(foreground))
    mask = foreground[:, :, 0] >= 0
    assert mask.sum() > 5000
    c = light / Q
    y, x = np.indices(c.shape[:2])
    v = 1 - 0.42 * (((y + 0.5) / 135 - 0.5) ** 2 + ((x + 0.5) / 240 - 0.5) ** 2)
    # Reconstruct the linear four-level bloom independently.
    scene = c.repeat(4, axis=0).repeat(4, axis=1)
    scene[mask] = foreground[mask] / Q
    down = scene.reshape(135, 4, 240, 4, 3).mean((1, 3))
    glow = down * smooth(0.35, 1.5, down.max(2))[:, :, None]
    glow = (
        np.pad(glow, ((0, 1), (0, 0), (0, 0))).reshape(68, 2, 120, 2, 3).sum((1, 3)) / 4
    )

    def up(image, h, w, scale=2):
        y, x = (np.indices((h, w)) + 0.5) / scale - 0.5
        x = np.clip(x, 0, image.shape[1] - 1)
        y = np.clip(y, 0, image.shape[0] - 1)
        i, j = x.astype(int), y.astype(int)
        a, b = (x - i)[:, :, None], (y - j)[:, :, None]
        ii, jj = (
            np.minimum(i + 1, image.shape[1] - 1),
            np.minimum(j + 1, image.shape[0] - 1),
        )
        return (image[j, i] * (1 - a) + image[j, ii] * a) * (1 - b) + (
            image[jj, i] * (1 - a) + image[jj, ii] * a
        ) * b

    levels = [glow]
    for _ in range(3):
        a = levels[-1]
        h, w = a.shape[:2]
        a = np.pad(a, ((0, h % 2), (0, w % 2), (0, 0)), mode="edge")
        levels.append(a.reshape(len(a) // 2, 2, a.shape[1] // 2, 2, 3).mean((1, 3)))
    for i in (2, 1, 0):
        levels[i] += 0.8 * up(levels[i + 1], *levels[i].shape[:2])
    glow = up(levels[0], 135, 240)

    def error(strength=0.22, exposure=1.25, vignette=v[:, :, None]):
        graded = film((c + glow * strength) * exposure * vignette)
        return np.abs(up(graded, 540, 960, 4) - raw[:, :, :3])[~mask].mean()

    y, x = np.where(mask)
    intensity = scene[y, x] + glow[y // 4, x // 4] * 0.22
    vig = 1 - 0.42 * (((x + 0.5) / 960 - 0.5) ** 2 + ((y + 0.5) / 540 - 0.5) ** 2)
    values = film(intensity * 1.25 * vig[:, None])
    phase = ((2 * x + 1) * 1125928 + (2 * (539 - y) + 1) * 97931) & 33554431
    noise = (((phase * 3472289) >> 25) & 65535) / 65536
    expected = np.floor(values + noise[:, None])
    delta = abs(raw[y, x, :3] - expected)
    assert delta.mean() < 0.08 and delta.max() <= 2, (delta.mean(), delta.max())
    assert np.mean(abs(raw[y, x, :3] - np.rint(values))) > 0.16
    assert np.mean(abs(raw[y, x, :3] - film(scene[y, x]))) > 1

    # Compare the quarter-size image at display centres, allowing sub-step dither.
    assert (
        error() < 0.6
        and min(error(0), error(exposure=1), error(vignette=1)) > error() + 0.25
    )


def transitions(lib):
    moments = json.loads(
        subprocess.check_output(
            ["node", "tools/scene_reference.mjs", "--transitions"], cwd=ROOT
        )
    )
    assert [r[0] for r in moments] == [
        minute * 60000 + dt for minute in range(1, 10) for dt in (-1, 0, 1)
    ]
    total = 0
    for ms, rows in moments:
        assert lib.setup(ms)
        got = np.zeros((420, 27), np.int32)
        n = lib.school_at(ms, ptr(got))
        got = got[:n]
        actual = {tuple(r[:2]): r for r in got}
        expected = {}
        for kind, index, x, y, z, px, py, depth, size in rows:
            # The painter retains a full body margin for partially visible fins.
            margin = max(1, 2 * size * 540 / depth)
            if (
                depth >= 0.2
                and -margin <= px <= 960 + margin
                and -margin <= py <= 540 + margin
            ):
                expected[kind, index] = (x, y, z, px, py, depth)
        assert len(actual) == n and actual.keys() == expected.keys(), (
            ms,
            actual.keys() ^ expected.keys(),
        )
        for key, (x, y, z, px, py, depth) in expected.items():
            a = actual[key]
            assert max(abs(a[5:8] / Q - [x, y, z])) < 0.0001, (
                ms,
                key,
                a[5:8] / Q,
                [x, y, z],
            )
            assert abs(a[4] / Q - depth) < 0.002
            assert max(abs(a[2:4] / 16 - [px, py])) < 0.15, (
                ms,
                key,
                a[2:4] / 16,
                [px, py],
            )
        total += n
    print(
        total, "individual swimmer projections verified across nine minute boundaries"
    )


def motion(lib):
    transitions(lib)
    for ms in (59000, 38000, 140000, 345000, 490000):
        frames = np.stack(
            [render(lib, 320, 180, ms + round(i * 1000 / 60)) for i in range(121)]
        )
        assert not strobe(frames)[0]
        assert np.all(np.any(np.diff(frames, axis=0), axis=(1, 2, 3)))
    for minute in range(1, 10):
        a, b = [
            render(lib, 320, 180, minute * 60000 + dt)[:, :, :3].astype(float)
            for dt in (-1, 1)
        ]
        assert np.mean(abs(a - b)) < 1
    frames = np.stack(
        [render(lib, 320, 180, t * 1000)[:, :, :3] for t in range(0, 540, 15)]
    )
    assert not np.any((frames.mean(3) > 180).all(0))
    print(
        "Motion across all minute boundaries, strobe and stationary highlights passed"
    )


def main(lib):
    spectrum, focal, models = page()
    meshes(lib, models)
    patch = np.empty((540, 960, 4), np.uint8)
    lib.halo_patch(ptr(patch))
    halo = patch[264:272, 488:492, :3].mean((0, 1))
    assert halo[0] > halo[1] > 10 and halo[2] == 0, halo
    previous = None
    for t in TIMES:
        assert lib.setup(t * 1000)
        c, blur = water(lib, spectrum, focal, t)
        school(lib, t, c)
        raw = render(lib, 960, 540, t * 1000)
        assert np.array_equal(raw, render(lib, 960, 540, t * 1000, live=True))
        pos = particles(lib, t, raw)
        if previous is not None:
            assert np.all(np.any(pos != previous[0], axis=1))
            assert np.mean(abs(blur - previous[1])) > 0.01
        previous = pos, blur
        for mode, n in enumerate((0, 250000, 50000, 5000)):
            other = np.zeros_like(raw)
            lib.controls(t * 1000, mode, ptr(other))
            count = np.count_nonzero((raw != other).any(2))
            assert count > n if mode else count == 0
    for i, (w, h) in enumerate(
        ((1, 1), (1, 4320), (7680, 1), (7680, 2), (127, 73), (601, 997), (7680, 4320))
    ):
        for seed in (0, 0xFFFFFFFF):
            ms = 2**64 - 1 - i if seed else 38000
            assert np.array_equal(
                render(lib, w, h, ms, seed), render(lib, w, h, ms, seed, True)
            )
    for t in TIMES:
        finishing(lib, t)
    motion(lib)
    print("Drift wave, window, shaft, school, speck and finish checks passed")


if __name__ == "__main__":
    main(ct.CDLL(sys.argv[1]))
