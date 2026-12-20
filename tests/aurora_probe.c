#include <math.h>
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
    static night work;
    cfg.workspace = &work;
    cfg.workspace_bytes = sizeof work;
    if (!mode) return im_engine_render(&cfg, pixels);
    static playback player;
    if (!init(&player, sizeof player, &cfg)) return 0;
    canvas out = {pixels, 4u * w * h, w, h};
    paint(&player, &cfg, out, w, h);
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
int profile(int *out, int *hits, int ms, int k, int az) {
    static night n;
    static int built = -1;
    if (ms != built) {
        im_saver_config cfg = config(960, 540, ms, 12345);
        sky s;
        aurora_at(&cfg, &s);
        build_sheets(&n, &s);
        built = ms;
    }
    crossing list[56];
    int count = intersections(list, n.sheet_z[k], k, az, seconds(ms));
    xyz col[H] = {0};
    accumulate(col, list, count);
    for (int j = 0; j < H; j++) {
        *out++ = col[j].x;
        *out++ = col[j].y;
        *out++ = col[j].z;
    }
    for (int i = 0; i < count; i++) {
        *hits++ = list[i].hit;
        *hits++ = list[i].width;
        *hits++ = list[i].light.base;
        *hits++ = list[i].light.height;
        *hits++ = list[i].light.light;
        *hits++ = list[i].light.foot;
    }
    return count;
}
int reflection(int *out, int ms, int a, int b, int jitter) {
    static night n;
    im_saver_config cfg = config(960, 540, ms, 12345);
    sky s;
    aurora_at(&cfg, &s);
    n.cs = narrow(cosine_r(s.pitch));
    n.sn = narrow(sine_r(s.pitch));
    n.lens = narrow(s.lens_x);
    ocean(&n, ms);
    source_pixel sources[7];
    slope gradient;
    int phase = (int)((cfg.time_ms % 360000) * Q / 20000);
    int count = reflected_sources(&n, a, b, jitter, phase, sources, &gradient);
    *out++ = gradient.x;
    *out++ = gradient.y;
    for (int i = 0; i < count; i++) {
        *out++ = sources[i].x;
        *out++ = sources[i].y + SHORE - MIRROR;
    }
    /* Encode a single source at a time to measure each ray's actual
       contribution independently of the coordinate report. */
    for (int i = 0; i < count; i++) {
        radiance *p = &n.mirror[sources[i].y][sources[i].x];
        *p = (radiance){8192, 0, 0};
        *out++ = water(&n, a, b, Q / 2, jitter, phase).x;
        *p = (radiance){0};
    }
    return count;
}

/* Place a single bright star exactly across a known ridge. */
void point_star(uint8_t *pixels, int x, int y, int width, int value) {
    static instance seeds[2600];
    im_saver_config cfg = config(width, 540, 0, 12345);
    sky s;
    aurora_at(&cfg, &s);
    double v = (270 - y - .5) * .56 / 270;
    double dx = (x + .5 - width / 2) * .56 / 270, dy = sin(.235) + v * cos(.235),
           dz = cos(.235) - v * sin(.235);
    seeds[0].v[0] = (real)((1 + dy / sqrt(dx * dx + dy * dy + dz * dz)) * ONE / 2);
    seeds[0].v[1] = (real)((atan2(dz, dx))*ONE / 6.283185307179586);
    seeds[0].v[2] = value * (ONE / 8);
    stars(&s, &cfg, seeds, pixels);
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

/* Feed a narrow green source through the actual row finish. Return
   ungraded light and the packed result, never a second film calculation. */
void finish_sample(int *out, int pulse) {
    static night n;
    n.cs = narrow(cosine_r(D(235)));
    n.sn = narrow(sine_r(D(235)));
    n.lens = Q;
    n.span = K(1200);
    for (int i = 0; i < W; i++)
        for (int j = 0; j < H; j++)
            n.field[i][j] = (radiance){0, i == W / 2 ? pulse : 512, 0};
    line(&n, n.lines[0], WIDTH, 0, SHORE + SEA_ROWS, 0);
    int y = times(Q - 2 * (Q / (2 * ROWS)), K(560));
    int z = n.cs - times(y, n.sn), b = divq(n.sn + times(y, n.cs), z);
    for (int i = 0; i < WIDTH; i++) {
        int u = (2 * i + 1) * Q / (2 * WIDTH);
        *out++ = scene(&n, divq(2 * u - Q, z), b, u).y;
        *out++ = (n.lines[0][i] >> 21) & 16383;
    }
}
