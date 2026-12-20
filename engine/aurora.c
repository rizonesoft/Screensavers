#include "aurora.h"
#include "fjord.h"
#include "noise.h"
#include "maths.h"
#include "aurora_tables.h"

/* Radiance grid in ray slopes (x/z,y/z), independent of pitch.
   Four sub-rays per column, with height varying along the column. */
enum {
    W = 320,
    H = 96,
    SIDE = 64,
    BANDS = 8,
    WIDTH = 448,
    ROWS = 252,
    MIRROR = 112,
    SHORE = 180,
    SEA_ROWS = (ROWS - SHORE) / 2
};
typedef struct {
    uint16_t r, g, b;
} radiance;
typedef struct {
    int x, y;
} slope;
typedef struct {
    radiance field[W][H];
    radiance mirror[MIRROR][WIDTH];
    slope waves[SIDE][SIDE];
    xyz patches[BANDS], west, east;
    int span, cs, sn, lens;
    int sheet_z[3][26 * 64 + 2];
    xyz column[H], raw[WIDTH], halo[WIDTH + 4];
    uint64_t lines[2][WIDTH];
    sea spectrum;
} night;
static int divq(int a, int b) { return (int)((int64_t)a * Q / b); }
static int mag(int x) { return x < 0 ? -x : x; }
static int sq(int a) { return times(a, a); }
static int sat(int a) { return high(0, low(Q, a)); }
static int narrow(real a) { return (int)(a >> 24); }
static xyz sum(xyz a, xyz b) { return (xyz){a.x + b.x, a.y + b.y, a.z + b.z}; }
static xyz gain(xyz a, int b) { return (xyz){times(a.x, b), times(a.y, b), times(a.z, b)}; }
static xyz blend(xyz a, xyz b, int t) { return (xyz){mix(a.x, b.x, t), mix(a.y, b.y, t), mix(a.z, b.z, t)}; }
static xyz unpack(radiance p) { return (xyz){8 * p.r, 8 * p.g, 8 * p.b}; }
static radiance pack(xyz c) {
    return (radiance){low(65535, c.x >> 3), low(65535, c.y >> 3), low(65535, c.z >> 3)};
}
static int inv_length(int a, int b) {
    unsigned r = Q + sq(a) + sq(b);
    int shift = (15 - __builtin_clz(r)) / 2;
    return inverse_length[(r >> (6 + shift * 2)) - 1024] >> shift;
}
static int hash_time(extended t, int rate) { return (int)(uint32_t)(product(t, D(rate)) >> 24); }
static int noise(int x, int y, int u, int v) { return vn((int)((unsigned)x + u), (int)((unsigned)y + v)); }

typedef struct {
    int base, height, light, foot;
} ray;
static ray bands(int x, int k, int distance, int slope_z, extended t) {
    int live = times(
        smooth(K(220), K(740),
               noise(times(x, K(420)) + k * 13 * Q, k * 3 * Q, hash_time(t, -28), hash_time(t, 21))),
        K(450) + times(K(800), noise(times(x, K(900)), k * 7 * Q, hash_time(t, -160), hash_time(t, 50))));
    int fine = noise(x * 9, k * 5 * Q, hash_time(t, 310), hash_time(t, 170));
    int hair = noise(x * 31, k * 9 * Q, hash_time(t, -420), hash_time(t, 230));
    int silk = noise(x * 74, k * 4 * Q, hash_time(t, 500), hash_time(t, 300));
    int power = K(160) + times(K(800), sq(fine)) + times(K(620), times(sq(hair), K(400) + fine)) +
                times(K(220), times(silk, hair));
    int thick = times(divq(K(85), high(slope_z, K(150))), smooth(0, K(160), slope_z));
    thick = times(thick, times(Q + k * Q / 4, Q - smooth(7 * Q, 13 * Q, distance)));
    return (ray){K(930) + noise(times(x, K(1100)), (k + 2) * Q, hash_time(t, 50), 0) / 10,
                 K(150) + times(K(360), times(fine, K(400) + live)) + times(K(160), hair),
                 times(times(live, power), times(thick, K(5200))), times(live, fine)};
}
static xyz emission(ray r, int y) {
    int f = smooth(-K(12), K(55), y), a = high(0, y);
    int body = times(f, fall(divq(a, r.height)));
    int top = times(times(f, smooth(K(50), K(500), y)),
                    times(fall(divq(a, times(r.height, K(2100)))), Q - smooth(K(1200), K(2600), y)));
    int foot = a > K(150) ? 0 : times(times(f, fall(sq(divq(a, K(45))))), r.foot);
    return gain((xyz){times(body, K(16)) + times(foot, K(320)) + times(top, K(60)) + times(sq(top), K(130)),
                      times(body, K(620)) + times(foot, K(30)) + times(top, K(6)),
                      times(body, K(170)) + times(foot, K(175)) + times(top, K(135)) + times(sq(top), K(50))},
                r.light);
}
/* Interpolate the shared sheet at 1/64 world intervals. Bracket
   sign changes along the horizontal ray and refine each crossing. */
static int sheet(const int *z, int x) {
    int u = x + 13 * Q;
    return mix(z[u >> 10], z[(u >> 10) + 1], (u & 1023) << 6);
}
typedef struct {
    int hit, width;
    ray light;
} crossing;
static int intersections(crossing *out, const int *z, int k, int az, extended t) {
    int count = 0;
    int length = fx_sqrt(Q + sq(az));
    int start_z = divq(K(800), length), prev = start_z, end = divq(13 * Q, length);
    int ga = prev - sheet(z, times(prev, az));
    for (int i = 1; i <= 56; i++) {
        int next = start_z + (end - start_z) * i / 56;
        int gb = next - sheet(z, times(next, az));
        if ((ga < 0) != (gb < 0)) {
            int a = prev, b = next, l = ga, r = gb;
            for (int j = 0; j < 5; j++) {
                int m = (a + b) / 2, g = m - sheet(z, times(m, az));
                if ((g < 0) == (l < 0)) {
                    a = m;
                    l = g;
                } else {
                    b = m;
                    r = g;
                }
            }
            int hit = mix(a, b, divq(l, l - r));
            int slope_z = divq(mag(r - l), times(b - a, length));
            out[count++] = (crossing){hit, b - a, bands(times(hit, az), k, times(length, hit), slope_z, t)};
        }
        prev = next;
        ga = gb;
    }
    return count;
}
static void accumulate(xyz *col, const crossing *hits, int count) {
    for (int i = 0; i < count; i++) {
        int hit = hits[i].hit;
        ray s = hits[i].light;
        if (s.light) {
            int start = high(0, (s.base - K(12)) * H / hit);

            for (int j = start; j < H; j++) {
                int y = hit * (2 * j + 1) / (2 * H) - s.base;
                col[j] = sum(col[j], emission(s, y));
            }
        }
    }
}
static void build_sheets(night *n, const sky *s) {
    int(*z)[26 * 64 + 2] = n->sheet_z;
    for (int k = 0; k < 3; k++) {
        for (int i = 0; i <= 26 * 64; i += 2) {
            real h;
            curtain_z(s, k, (i - 13 * 64) * (ONE / 64), &h);
            z[k][i] = narrow(h);
        }
        /* Half-step cubic samples preserve the steepest high-frequency folds. */
        for (int i = 1; i < 26 * 64; i += 2) {
            int a = z[k][i - 1] + z[k][i + 1];
            z[k][i] = i == 1 || i == 26 * 64 - 1 ? a / 2 : (9 * a - z[k][i - 3] - z[k][i + 3]) / 16;
        }
        z[k][26 * 64 + 1] = z[k][26 * 64];
    }
}
static void curtains(night *n, const sky *s, extended t) {
    build_sheets(n, s);
    crossing hits[56];
    for (int i = 0; i < W; i++) {
        xyz *col = n->column;
        for (int j = 0; j < H; j++)
            col[j] = (xyz){0};
        for (int b = 0; b < 4; b++) {
            int az = (8 * i + 2 * b + 1 - 4 * W) * n->span / (4 * W);
            for (int k = 0; k < 3; k++)
                accumulate(col, hits, intersections(hits, n->sheet_z[k], k, az, t));
        }
        int az = (2 * i + 1 - W) * n->span / W, len = fx_sqrt(Q + sq(az));
        for (int j = 0; j < H; j++) {
            int tn = divq((2 * j + 1) * Q / (2 * H), len);
            int blue = fall(sq(5 * (tn - K(220))));
            xyz c = sum(gain(col[j], Q / 4), gain((xyz){98, 852, 852}, blue));
            n->field[i][j] = pack(c);
        }
    }
}
static xyz glow_at(const night *n, int a, int b) {
    if (mag(a) > n->span || b < 0) return (xyz){0};
    int x = high(0, low((W - 1) * Q - 1, (int)((int64_t)(a + n->span) * W * Q / (2 * n->span)) - Q / 2));
    int y = high(0, low((H - 1) * Q - 1, b * H - Q / 2));
    const radiance *p = &n->field[x >> 16][y >> 16];
    const radiance *q = &n->field[(x >> 16) + 1][y >> 16];
    return blend(blend(unpack(p[0]), unpack(p[1]), y & 65535), blend(unpack(q[0]), unpack(q[1]), y & 65535),
                 x & 65535);
}
static xyz patch(const night *n, int u, int v) {
    xyz total = {0};
    for (int i = -3; i <= 3; i++)
        for (int j = -3; j <= 3; j++) {
            int x = times(2 * sat(u + i * Q / 24) - Q, n->lens),
                y = times(K(560), 2 * sat(v + j * Q / 24) - Q);
            int z = n->cs - times(n->sn, y);
            total = sum(total, glow_at(n, divq(x, z), divq(n->sn + times(n->cs, y), z)));
        }
    return gain(total, Q / 49);
}
static void lighting(night *n) {
    for (int i = 0; i < BANDS; i++)
        n->patches[i] = gain(patch(n, i * Q / (BANDS - 1), K(520)), K(42));
    n->west =
        sum(gain(sum(blend(patch(n, K(280), K(620)), patch(n, Q / 2, Q / 2), K(450)), (xyz){262, 1049, 1180}),
                 K(740)),
            (xyz){229, 590, 1180});
    n->east = gain(sum(sum(gain(patch(n, K(750), K(580)), K(600)), gain(patch(n, K(600), K(700)), K(300))),
                       (xyz){197, 524, 1049}),
                   K(860));
}
static xyz horizon(const night *n, int u) {
    int x = low(Q * (BANDS - 1) - 1, sat(u) * (BANDS - 1));
    return blend(n->patches[x >> 16], n->patches[(x >> 16) + 1], x & 65535);
}
static xyz scene(const night *n, int a, int b, int u) {
    facet g = fjord(a, b);
    int y = times(b, inv_length(a, b));
    xyz ground = {0};
    if (g.air) {
        int depth = (g.air - 1) * Q / 254;
        xyz haze = sum(blend((xyz){157, 623, 1212}, (xyz){360, 1147, 2490}, depth), horizon(n, u));
        xyz rock = sum(gain(n->west, g.west * 128), gain(n->east, g.east * 128));
        ground = blend(rock, haze, sat(times(depth, K(840)) + times(K(240), fall(38 * high(y, 0)))));
        if (g.coverage == 4) return ground;
    }
    xyz dome = blend((xyz){210, 819, 1343}, (xyz){39, 105, 426}, smooth(0, K(550), y));
    return blend(sum(dome, glow_at(n, a, b)), ground, g.coverage * Q / 4);
}
/* The periodic sea is shared by all seven reflection rays.
   Each spectral component fits inside the 64-square Nyquist limit. */
static void ocean(night *n, uint64_t ms) {
    sea_at(ms, true, &n->spectrum);
    for (int i = 0; i < SIDE; i++)
        for (int j = 0; j < SIDE; j++)
            n->waves[i][j] = (slope){0};
    for (int k = 0; k < 46; k++) {
        wave w = n->spectrum.waves[k];
        int p = (int)(w.phase * 2048 / TAU);
        int m = narrow(mul(TAU / 18, w.amplitude));
        int dx = m * w.kx, dy = m * w.kz;
        for (int i = 0; i < SIDE; i++) {
            int a = p + 2048 / 4 + (2048 / SIDE) * i * w.kz;
            for (int j = 0; j < SIDE; j++, a += 2048 / SIDE * w.kx) {
                int c = ((int)wave_curve[a & 2047] - 32767) * 2;
                n->waves[i][j].x += times(c, dx);
                n->waves[i][j].y += times(c, dy);
            }
        }
    }
}
static slope interpolate(slope a, slope b, int f) { return (slope){mix(a.x, b.x, f), mix(a.y, b.y, f)}; }
static slope wave_at(const night *n, int x, int y) {
    unsigned u = (unsigned)((int64_t)x * SIDE / 18), v = (unsigned)((int64_t)y * SIDE / 18);
    unsigned i = (u >> 16) % SIDE, j = (v >> 16) % SIDE, k = (i + 1) % SIDE, m = (j + 1) % SIDE;
    return interpolate(interpolate(n->waves[j][i], n->waves[j][k], u & 65535),
                       interpolate(n->waves[m][i], n->waves[m][k], u & 65535), v & 65535);
}
static int ign(int x, int y) {
    unsigned phase = (unsigned)(2 * x + 1) * 1125928u + (unsigned)(2 * y + 1) * 97931u;
    return (int)(((uint64_t)(phase & 33554431u) * 3472289u) >> 25) & 65535;
}
typedef struct {
    int x, y;
} source_pixel;
static int reflected_sources(const night *n, int a, int b, int jitter, int phase, source_pixel *sources,
                             slope *gradient) {
    int inv = inv_length(a, b);
    int dy = times(b, inv), d = low(14 * Q, divq(K(20), high(1, -dy)));
    int z = times(inv, d), x = times(z, a);
    slope h = wave_at(n, x * 90, z * 90 + phase), i = wave_at(n, z * 27 + 3 * Q, x * 27 + 3 * Q),
          j = wave_at(n, x * 71 / 10, z * 71 / 10);
    int amp = times(K(170), mix(K(450), Q, divq(Q, Q + times(K(1100), d))));
    int gx = times(times(amp, K(450)), h.x / 2 + times(K(600), i.x) + times(K(350), j.x));
    int gy = times(amp, h.y / 2 + times(K(600), i.y) + times(K(350), j.y));
    *gradient = (slope){gx, gy};
    int count = 0;
    for (int r = -3; r <= 3; r++) {
        int f = (r * Q + jitter - Q / 2) / 3;
        int sx = gx + times(f, K(4)), sy = gy + times(f, K(30));
        int t = divq(2 * (b - times(a, sx) - sy), Q + sq(sx) + sq(sy));
        int rz = high(Q / 2, Q + times(t, sy));
        int ra = a + times(t, sx), rb = mag(b - t) + divq(K(2), inv);
        /* Project the reflected direction into the already lit fjord.
           Stars, bloom and display grading are applied only after this pass. */
        int depth = times(rz, n->cs) + times(rb, n->sn);
        int width = high(1, times(depth, n->lens));
        int col = high(0, low(WIDTH - 1, WIDTH / 2 + (int)((int64_t)ra * (WIDTH / 2) / width)));
        int ry = times(rb, n->cs) - times(rz, n->sn);
        int row = high(0, low(MIRROR - 1, ROWS / 2 - (int)((int64_t)ry * (ROWS / 2) / times(depth, K(560))) -
                                              (SHORE - MIRROR)));
        sources[count++] = (source_pixel){col, row};
    }
    return count;
}
static xyz water(const night *n, int a, int b, int u, int jitter, int phase) {
    source_pixel sources[7];
    slope gradient;
    int count = reflected_sources(n, a, b, jitter, phase, sources, &gradient);
    int gy = gradient.y, dy = times(b, inv_length(a, b));
    xyz c = {0};
    for (int i = 0; i < count; i++)
        c = sum(c, unpack(n->mirror[sources[i].y][sources[i].x]));
    int edge = Q - sat(-dy + gy / 4);
    int fresnel = K(100) + times(K(900), fresnel_curve[edge >> 6]);
    c = sum(gain(c, times(fresnel, K(920)) / 7), (xyz){39, 210, 341});
    return blend(c, sum((xyz){197, 754, 1180}, horizon(n, u)), times(K(550), fall(-dy * 60)));
}
static int clamp_x(int a) { return high(-12 * Q, low(12 * Q, a)); }
static int vignette(int u, int v) { return Q - times(K(420), sq(u - Q / 2) + sq(v - Q / 2)); }
/* Three 14-bit sub-step colours in 21-bit lanes, leaving room for
   seven bits of bilinear weights. The high lane ends at bit 62. */
#define LANES (1ULL + (1ULL << 21) + (1ULL << 42))
static uint64_t lerp_rgb(uint64_t a, uint64_t b, unsigned f) {
    return ((a * 128 + (b - a) * f) >> 7) & (16383 * LANES);
}
static void line(night *n, uint64_t *row, int count, int j, int rows, int phase) {
    /* Below the waterline, take seven rays per wider footprint. */
    bool sea_pixel = j >= SHORE;
    int v = sea_pixel ? (SHORE + 2 * (j - SHORE) + 1) * Q / ROWS : (2 * j + 1) * Q / (2 * ROWS),
        y = times(Q - 2 * v, K(560));
    int z = n->cs - times(y, n->sn), b = divq(n->sn + times(y, n->cs), z);
    xyz *raw = n->raw, *halo = n->halo;
    for (int i = 0; i < WIDTH + 4; i++)
        halo[i] = (xyz){0};
    int exposure = narrow(finish[IM_SAVER_AURORA].exposure);
    int strength = narrow(finish[IM_SAVER_AURORA].strength);
    if (sea_pixel) count /= 2;
    for (int i = 0; i < count; i++) {
        int u = (2 * i + 1) * Q / (2 * count);
        int a = clamp_x(divq(times(2 * u - Q, n->lens), z));
        xyz c = sea_pixel ? water(n, a, b, u, ign(i, rows - 1 - j), phase) : scene(n, a, b, u);
        if (j >= SHORE - MIRROR && j < SHORE) n->mirror[j - (SHORE - MIRROR)][i] = pack(c);
        int l = high(c.x, high(c.y, c.z));
        raw[i] = gain(c, times(exposure, vignette(u, v)));
        /* A tent across the narrow rays spreads the bright pass before
           film mapping. The reflection cache keeps ungraded radiance. */
        if (l > K(350)) {
            xyz bright = gain(raw[i], times(strength, smooth(K(350), K(1500), l)));
            for (int o = 0; o <= 4; o++)
                halo[i + o] = sum(halo[i + o], gain(bright, (3 - mag(o - 2)) * Q / 9));
        }
    }
    for (int i = 0; i < count; i++) {
        xyz c = sum(raw[i], halo[i + 2]);
        row[sea_pixel ? 2 * i : i] = (uint64_t)(film(c.x) >> 2) | ((uint64_t)(film(c.y) >> 2) << 21) |
                                     ((uint64_t)(film(c.z) >> 2) << 42);
    }
    if (sea_pixel) {
        row[2 * count - 1] = row[2 * count - 2];
        for (int i = 2 * count - 2; i >= 2; i -= 2) {
            row[i - 1] = lerp_rgb(row[i - 2], row[i], 32);
            row[i] = lerp_rgb(row[i - 2], row[i], 96);
        }
    }
}
static void landscape(night *n, int w, int h, uint8_t *pixels, uint64_t ms) {
    uint64_t(*rows)[WIDTH] = n->lines;
    int nx = WIDTH, ny = SHORE + SEA_ROWS;
    int phase = (int)((ms % 360000) * Q / 20000);
    int last = -1;
    uint64_t step = ((uint64_t)nx << 32) / w;
    for (int y = 0; y < h; y++) {
        int v = (int)((int64_t)(2 * y + 1) * ROWS * Q / (2 * h));
        if (v >= SHORE * Q) v = SHORE * Q + (v - SHORE * Q) / 2;
        v = high(0, low((ny - 1) * Q - 1, v - Q / 2));
        int j = v >> 16;
        while (last < j + 1) {
            ++last;
            line(n, rows[last & 1], nx, last, ny, phase);
        }
        uint64_t *lo = rows[j & 1], *hi = rows[(j + 1) & 1];
        int pos = -1;
        uint64_t left = 0, right = 0;
        uint64_t coordinate = step / 2;
        for (int x = 0; x < w; x++, coordinate += step) {
            int u = high(0, low((nx - 1) * Q - 1, (int)(coordinate >> 16) - Q / 2));
            int i = u >> 16;
            if (i != pos) {
                left = i == pos + 1 && pos >= 0 ? right : lerp_rgb(lo[i], hi[i], (v & 65535) >> 9);
                right = lerp_rgb(lo[i + 1], hi[i + 1], (v & 65535) >> 9);
                pos = i;
            }
            uint64_t c = lerp_rgb(left, right, (u & 65535) >> 9) + (ign(x, h - 1 - y) >> 10) * LANES;
            *pixels++ = c >> 6;
            *pixels++ = c >> 27;
            *pixels++ = c >> 48;
            *pixels++ = 255;
        }
    }
}
/* Ground is composited over each star fragment, including mixed
   shoreline and ridge cells. The lower hemisphere reflects no stars. */
static int sky_coverage(const sky *s, int w, int h, int px, int py) {
    int x = (int)((int64_t)(2 * px + 1 - w) * narrow(s->lens_x) / w);
    int y = (h - 2 * py - 1) * K(560) / h;
    int sn = narrow(sine_r(s->pitch)), cs = narrow(cosine_r(s->pitch));
    int z = cs - times(y, sn), b = divq(sn + times(y, cs), z);
    return b < 0 ? 0 : 4 - fjord(divq(x, z), b).coverage;
}
static void stars(const sky *s, const im_saver_config *cfg, const instance *stars, uint8_t *pixels) {
    int w = cfg->width, h = cfg->height;
    real cs = cosine_r(s->pitch), sn = sine_r(s->pitch);
    uint32_t seed = stars ? 0 : sky_stream(cfg->seed);
    extended t = seconds(cfg->time_ms);
    for (int i = 0; i < 2600; i++) {
        instance temp;
        if (!stars) star_next(&temp, &seed);
        const instance *star = stars ? stars + i : &temp;
        vec d = sky_direction(s, star);
        real z = mul(d.z, cs) + mul(d.y, sn), y = mul(d.y, cs) - mul(d.z, sn);
        if (d.y <= 0 || z <= 0 || d.z <= 0 || d.x > mul(z, s->lens_x) || d.x < -mul(z, s->lens_x) ||
            y > mul(z, s->lens_y) || y < -mul(z, s->lens_y))
            continue;
        int cx = w * 128 + (int)(d.x * w * 128 / mul(z, s->lens_x)),
            cy = h * 128 - (int)(y * h * 128 / mul(z, s->lens_y));
        const real *r = star->v;
        int value = narrow(r[2]), m = times(value, sq(sq(sq(value))));
        int size = Q + times(K(1500) + times(K(2600), m), high(K(550), h * Q / 1080));
        int radius = size >> 9, reach = (radius + 255) >> 8;
        int energy = times(low(Q, h * Q / 800), K(50) + times(K(220), sq(value)) + times(K(2200), m));
        int twinkle = narrow(sine_r(product(t, 2 * ONE + 3 * r[4]) + 60 * r[5]));
        energy = times(energy, times(smooth(0, K(220), narrow(d.y)),
                                     Q - times(K(220), times(twinkle, Q - narrow(d.y)))));
        energy = times(energy,
                       times(narrow(finish[IM_SAVER_AURORA].exposure), vignette(cx * 256 / w, cy * 256 / h)));
        int tint[3] = {r[6] < D(600) ? Q : K(680),
                       r[6] < D(200)   ? K(800)
                       : r[6] < D(600) ? Q
                                       : K(810),
                       r[6] < D(200) ? K(620) : Q};
        for (int py = high(0, (cy >> 8) - reach); py <= low(h - 1, (cy >> 8) + reach); py++)
            for (int px = high(0, (cx >> 8) - reach); px <= low(w - 1, (cx >> 8) + reach); px++) {
                int dx = px * 256 + 128 - cx, dy = py * 256 + 128 - cy;
                if (mag(dx) > radius || mag(dy) > radius) continue;
                int power = times(energy, fall(times(K(3200), divq(dx * dx + dy * dy, radius * radius))));
                power = power * sky_coverage(s, w, h, px, py) / 4;
                if (!power) continue;
                uint8_t *p = pixels + 4 * (py * w + px);
                for (int k = 0; k < 3; k++)
                    p[k] = (film(8 * linear[p[k]] + times(power, tint[k])) + 128) >> 8;
            }
    }
}
static void draw(const im_saver_config *cfg, uint8_t *pixels, const instance *seeds, night *n, unsigned w,
                 unsigned h) {
    im_saver_config display = *cfg;
    display.width = w;
    display.height = h;
    sky s;
    if (!aurora_at(&display, &s)) return;
    n->cs = narrow(cosine_r(s.pitch));
    n->sn = narrow(sine_r(s.pitch));
    n->lens = narrow(s.lens_x);
    n->span = high(64, low(4 * Q, n->lens * 6 / 5));
    extended t = seconds(cfg->time_ms);
    curtains(n, &s, t);
    lighting(n);
    ocean(n, cfg->time_ms);
    landscape(n, cfg->width, cfg->height, pixels, cfg->time_ms);
    stars(&s, cfg, seeds, pixels);
}
size_t aurora_bytes(void) { return sizeof(night); }
bool aurora_render(const im_saver_config *cfg, uint8_t *pixels) {
    canvas work = {cfg->workspace, cfg->workspace_bytes, 0, 0};
    if (!work.data || work.bytes < sizeof(night) || (uintptr_t)work.data % _Alignof(night) ||
        work.bytes - 1 > UINTPTR_MAX - (uintptr_t)work.data ||
        !canvas_disjoint(work, (canvas){pixels, 4u * cfg->width * cfg->height, 0, 0}) ||
        !canvas_disjoint(work, (canvas){(uint8_t *)cfg, sizeof *cfg, 0, 0}))
        return false;
    draw(cfg, pixels, 0, cfg->workspace, cfg->width, cfg->height);
    return true;
}

typedef struct {
    instance seeds[2600];
    night *work;
    night storage;
} playback;
static bool init(void *state, size_t capacity, const im_saver_config *cfg) {
    if (capacity < sizeof(playback) || cfg->saver != IM_SAVER_AURORA) return false;
    playback *s = state;
    s->work = &s->storage;
    uint32_t seed = sky_stream(cfg->seed);
    for (int i = 0; i < 2600; ++i)
        star_next(s->seeds + i, &seed);
    return true;
}
static void paint(const void *state, const im_saver_config *cfg, canvas target, unsigned w, unsigned h) {
    const playback *s = state;
    if (cfg->use_test_pattern)
        im_engine_render(cfg, target.data);
    else
        draw(cfg, target.data, s->seeds, s->work, w, h);
}
static void idle(void *state) { (void)state; }
const saver_ops aurora_ops = {sizeof(playback), _Alignof(playback), init, idle, paint, idle};
