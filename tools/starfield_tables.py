"""Bake the page's periodic RGBA8 noise at 96 cubed, then box filter to 32 cubed."""

from pathlib import Path

import numpy as np


def noise(p, m, salt):
    t = p * m
    base = np.floor(t).astype(np.int32)
    f = t - base
    f = f * f * (3 - 2 * f)
    total = 0
    for k in range(8):
        offset = np.array([k & 1, (k >> 1) & 1, k >> 2])[:, None, None]
        a, b, c = ((base + offset) % m + salt).astype(np.uint32) * 1664525 + 1013904223
        for i in range(2):
            if i:
                a ^= a >> 16
                b ^= b >> 16
                c ^= c >> 16
            a += b * c
            b += c * a
            c += a * b
        total += np.where(offset, f, 1 - f).prod(axis=0) * (a >> 8) / 2**24
    return total


def ridge(*args):
    return (1 - abs(2 * noise(*args) - 1)) ** 2


def layer(z):
    y, x = np.indices((96, 96))
    p = (np.array([x, y, x * 0 + z]) + 0.5) / 96
    w = np.array([noise(p, 3, s) - 0.5 for s in (1, 2, 3)])
    q = p + w * 0.14
    body = (
        0.52 * noise(q, 3, 5)
        + 0.28 * ridge(q, 6, 6)
        + 0.13 * noise(q, 12, 7)
        + 0.07 * ridge(q, 24, 8)
    )
    flow = (
        0.55 * noise(p + w * 0.22, 5, 11)
        + 0.30 * ridge(p + w * 0.18, 10, 12)
        + 0.15 * noise(p, 20, 13)
    )
    wisp = (
        0.58 * ridge(p + w * 0.26, 8, 17)
        + 0.28 * ridge(p, 16, 18)
        + 0.14 * noise(p, 32, 19)
    )
    dust = 0.62 * ridge(p - w * 0.18, 7, 23) + 0.38 * ridge(p, 15, 24)
    return np.rint(np.stack([body, flow, wisp, dust], axis=-1) * 255)


def emit(f, name, values):
    f.write(f"static const uint16_t {name}[] = {{\n")
    for start in range(0, len(values), 16):
        f.write("    " + ",".join(map(str, values[start : start + 16])) + ",\n")
    f.write("};\n")


def ray_steps():
    # The radial envelope and integration intervals are shared by every ray.
    q = 65536

    def smooth(a, b, t):
        f = max(0, min(q, (t - a) * q // (b - a)))
        return (f * f // q) * (3 * q - 2 * f) // q

    t = round(3.425 * q)
    while t < 24 * q:
        step = round(0.35 * q) + t * round(0.043 * q) // q
        fade = smooth(round(3.2 * q), 8 * q, t) * (q - smooth(15 * q, 24 * q, t)) // q
        yield t, step, fade, q * q // (t * t // q)
        t += step


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1] / "engine"
    banner = "/* Regenerate with python3 tools/starfield_tables.py */\n"
    volume = np.stack([layer(i) for i in range(96)])
    # Project onto the periodic piecewise-linear basis used by the sampler.
    # A box filter alone flattens peaks twice during trilinear reconstruction.
    x = (np.arange(96) + 0.5) / 3 - 0.5
    basis = np.maximum(0, 1 - abs((x[:, None] - np.arange(32) + 16) % 32 - 16))
    project = np.linalg.solve(basis.T @ basis, basis.T)
    voxels = volume
    for _ in range(3):
        voxels = np.einsum("ji,iklc->kljc", project, voxels, optimize=True)
    mean = volume.reshape(32, 3, 32, 3, 32, 3, 4).mean(axis=(1, 3, 5))
    voxels = np.clip(mean + (voxels - mean) * [0.85, 1.1, 0.5, 1], 0, 255)
    # Store a local linear approximation for the warp and erosion lookups.
    # Gradients are per half cell. These fields would vanish under a second blur.
    blocks = volume.reshape(32, 3, 32, 3, 32, 3, 4)
    components = [mean]
    for axis in (5, 3, 1):
        planes = np.moveaxis(blocks, axis, 0)
        other = tuple(i for i, n in enumerate(planes[0].shape) if n == 3)
        components.append(128 + (planes[2] - planes[0]).mean(other) * 0.75)
    moments = np.clip(np.stack(components, axis=-2), 0, 255)
    # A bit for each octant which could reach the minimum body density.
    # Multilinear interpolation reaches its extrema at the corners.
    base = np.rint(voxels) @ [0.68, 0.32, 0, 0]
    occupied = np.zeros((32, 32, 32), dtype=np.uint8)
    for octant in range(8):
        peak = base
        for axis, bit in enumerate((4, 2, 1)):
            neighbor = np.roll(peak, -1, axis)
            edge = neighbor if octant & bit else peak
            peak = np.maximum(edge, (peak + neighbor) * 0.5)
        occupied |= ((peak >= 126) << octant).astype(np.uint8)
    with (root / "cloud_volume.h").open("w") as f:
        # Separate channels into 16 bit lanes for the trilinear sampler.
        f.write(banner + "static const uint64_t volume[] = {\n")
        packed = np.rint(voxels[..., [0, 2, 1, 3]]).astype("<u2")
        for row in np.ascontiguousarray(packed).view("<u8").reshape(-1, 4):
            f.write("    " + ",".join(f"0x{v:016x}ULL" for v in row) + ",\n")
        f.write("};\n")
        f.write("static const uint8_t occupied[] = {\n")
        for row in occupied.reshape(-1, 16):
            f.write("    " + ",".join(map(str, row)) + ",\n")
        f.write("};\n")
        f.write("static const uint32_t moments[] = {\n")
        for row in np.rint(moments).astype("u1").view("<u4").reshape(-1, 8):
            f.write("    " + ",".join(f"0x{v:08x}" for v in row) + ",\n")
        f.write("};\n")
    with (root / "starfield_tables.h").open("w") as f:
        f.write(banner)
        f.write(
            "static const struct { int distance, step, fade, inner; } march[] = {\n"
        )
        for entry in ray_steps():
            f.write("    {" + ",".join(map(str, entry)) + "},\n")
        f.write("};\n")
        passage = np.clip((np.sqrt(np.arange(2177) / 64) - 2.2) / 3.6, 0, 1)
        emit(
            f, "room_curve", np.rint(65535 * passage**2 * (3 - 2 * passage)).astype(int)
        )
        emit(
            f,
            "wave_curve",
            np.rint(32767 * (1 + np.sin(np.arange(2048) * np.pi / 1024))).astype(int),
        )
        emit(f, "decay", np.rint(65535 * np.exp(-np.arange(2561) / 256)).astype(int))
        x = np.arange(16385) / 2048
        film = x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14)
        inverse = np.interp(np.arange(256) / 255, np.minimum(1, film) ** (1 / 2.2), x)
        emit(f, "linear", np.rint(inverse * 8192).astype(int).clip(0, 65535))
        emit(f, "grade", np.rint(65280 * np.minimum(1, film) ** (1 / 2.2)).astype(int))
