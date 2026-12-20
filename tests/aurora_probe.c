/* Expose the actual Aurora kernels to the host checks only. */
#include "aurora.c"

static im_saver_config config(unsigned w, unsigned h, uint64_t ms, unsigned seed) {
    return (im_saver_config){.saver = IM_SAVER_AURORA,
                             .width = w,
                             .height = h,
                             .seed = seed,
                             .year = 2026,
                             .month = 1,
                             .day = 1,
                             .time_ms = ms};
}

int capture(uint8_t *pixels, int w, int h, uint64_t ms, unsigned seed, int mode) {
    im_saver_config cfg = config(w, h, ms, seed);
    if (!mode) return im_engine_render(&cfg, pixels);
    static instance stars[2600];
    if (!init(stars, sizeof stars, &cfg)) return 0;
    canvas out = {pixels, 4u * w * h, w, h};
    paint(stars, &cfg, out, w, h);
    return 1;
}

/* Recompose without one physical term. The full reconstruction must
   first match the native painter byte for byte. */
void compose(uint8_t *pixels, int ms, int omit) {
    im_saver_config cfg = config(960, 540, ms, 12345);
    sky s;
    aurora_at(&cfg, &s);
    night n;
    n.cs = narrow(cosine_r(s.pitch));
    n.sn = narrow(sine_r(s.pitch));
    n.lens = narrow(s.lens_x);
    n.span = n.lens * 6 / 5;
    extended t = seconds(ms);
    curtains(&n, &s, t);
    lighting(&n);
    ocean(&n, ms);
    if (omit == 1)
        for (int i = 0; i < SIDE; i++)
            for (int j = 0; j < SIDE; j++)
                n.waves[i][j] = (slope){0};
    if (omit == 2) {
        n.west = n.east = (xyz){0};
        for (int i = 0; i < BANDS; i++)
            n.patches[i] = (xyz){0};
    }
    if (omit == 3)
        for (int i = 0; i < W; i++)
            for (int j = 0; j < H; j++)
                n.field[i][j] = (radiance){0};
    landscape(&n, 960, 540, pixels, ms);
    if (omit != 4) stars(&s, &cfg, NULL, pixels);
}
void profile(int *out, int ms, int k, int az) {
    im_saver_config cfg = config(960, 540, ms, 12345);
    sky s;
    aurora_at(&cfg, &s);
    int z[26 * 64 + 2];
    for (int i = 0; i <= 26 * 64; i++) {
        real h;
        curtain_z(&s, k, (i - 13 * 64) * (ONE / 64), &h);
        z[i] = narrow(h);
    }
    z[26 * 64 + 1] = z[26 * 64];
    xyz col[H] = {0};
    crossings(col, z, k, az, seconds(ms));
    for (int j = 0; j < H; j++) {
        *out++ = col[j].x;
        *out++ = col[j].y;
        *out++ = col[j].z;
    }
}
void components(int *out) {
    for (int i = 0; i < 3; i++) {
        xyz c = emission((ray){Q, Q / 2, Q, Q}, (int[]){K(25), K(200), K(1200)}[i]);
        *out++ = c.x;
        *out++ = c.y;
        *out++ = c.z;
    }
    for (int i = 0; i < 4; i++)
        *out++ = bands(0, 0, 2 * Q, (int[]){0, K(150), Q, 2 * Q}[i], seconds(38000)).light;
    for (int i = 0; i < 4; i++)
        *out++ = bands(0, 0, (int[]){7 * Q, 9 * Q, 11 * Q, 13 * Q}[i], Q, seconds(38000)).light;
}
