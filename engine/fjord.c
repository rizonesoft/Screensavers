#include "fjord.h"

#ifndef FJORD_BAKE
#include "fjord_data.h"

facet fjord(int horizontal, int vertical) {
    /* Floor the coordinate including its positive centre offset. */
    if (horizontal < -8 * Q || horizontal > 8 * Q) return (facet){0};
    int a = horizontal < 0 ? -horizontal : horizontal;
    int scale = 2 * Q + a;
    int col = (int)(((int64_t)scale * (LAND_X / 2) + (int64_t)horizontal * 1400) / scale);
    if (vertical < 0 || vertical > 2 * Q) return (facet){0};
    int row = vertical * 900 / (Q + 2 * vertical);
    if ((unsigned)col >= LAND_X || (unsigned)row >= LAND_Y) return (facet){0};
    return ranges[row * LAND_X + col];
}
#else
/* Immutable geometry, in world coordinates. Only the terrain bake
   needs the full 2048-square working field. Store directional diffuse
   responses and optical depth, never lit colours or a camera image. */
#include "noise.h"
#include "maths.h"
#include "random.h"

typedef struct {
    int h, flow, talus, ao;
} material;
static material base[192 * 192];
static int peaks[2048 * 2048];
static int sat(int x) { return high(0, low(Q, x)); }
static int mag(int x) { return x < 0 ? -x : x; }
static int square(int x) { return times(x, x); }
static int divq(int a, int b) { return (int)((int64_t)a * Q / b); }
static material edge(int x, int y) { return base[192 * high(0, low(191, y)) + high(0, low(191, x))]; }
static material blend(material a, material b, int t) {
    return (material){mix(a.h, b.h, t), mix(a.flow, b.flow, t), mix(a.talus, b.talus, t), mix(a.ao, b.ao, t)};
}
/* The detailed texel centres map to exact binary fractions in
   the base grid. Differentiate before rounding back to Q16. */
static int sample_height(int u, int v) {
    int i = u >> 16, j = v >> 16;
    int a = edge(i, j).h, b = edge(i + 1, j).h, c = edge(i, j + 1).h, d = edge(i + 1, j + 1).h;
    int f = (u & 65535) >> 10, g = (v & 65535) >> 10;
    return (a * (64 - f) + b * f) * (64 - g) + (c * (64 - f) + d * f) * g;
}
static material eroded(int x, int z) {
    int u = (x + 10 * Q) * 192 / 20 - Q / 2, v = (z - K(1400)) * 192 / 14 - Q / 2;
    int i = u >> 16, j = v >> 16;
    return blend(blend(edge(i, j), edge(i + 1, j), u & 65535),
                 blend(edge(i, j + 1), edge(i + 1, j + 1), u & 65535), v & 65535);
}
static int stratum(int x, int y, int z) {
    int fault =
        ((times(x, K(550)) + times(z, K(320)) + vn(times(x, K(800)), times(z, K(800))) / 2) >> 16) * K(650);
    return times(y, K(9500)) + times(x, K(2400)) - times(z, K(1400)) + fault +
           times(K(1100), fbm(times(x, K(1300)), times(z, K(1300))));
}
static int ridge(int u, int v) { return Q - mag(2 * vn(u, v) - Q); }
static int treeline(int y) { return times(smooth(K(24), K(50), y), Q - smooth(K(90), K(280), y)); }
static int canopy(int x, int y, int z) {
    return fbm(x * 9 / 2, z * 9 / 2) + times(K(280), Q - smooth(K(40), K(260), y));
}
static int jitter(int x, int z, int offset) {
    return (int)(h1((x * Q + offset) / Q, (z * Q + offset) / Q) >> 8);
}
static int detail(int x, int z) {
    material b = eroded(x, z);
    int y = b.h, mask = smooth(-K(40), K(70), y);
    if (!mask) return y;
    /* Preserve low-slope azimuth through normalization. */
    int tx = (x + 10 * Q) * 192 / 20 - Q / 2, tz = (z - K(1400)) * 192 / 14 - Q / 2;
    int dx = (sample_height(tx + Q, tz) - sample_height(tx - Q, tz)) * 3 / 160;
    int dz = (sample_height(tx, tz + Q) - sample_height(tx, tz - Q)) * 3 / 112;
    int len = fx_sqrt(square(dx) + square(dz)), sl = len / 16;
    int a = sl > K(20) ? divq(dx, len) : Q, c = sl > K(20) ? divq(dz, len) : 0;
    int u = times(times(z, a) - times(x, c), K(6200)), v = times(times(x, a) + times(z, c), K(1800));
    int rib = square(ridge(u + times(K(1400), fbm(times(x, K(2100)), times(z, K(2100)))), v));
    int fine = ridge(times(u, K(2400)) + K(3700), times(v, K(2400)) + K(3700));
    int crag =
        times(K(34), ridge(x * 19 / 2, z * 19 / 2)) + times(K(14), ridge(x * 22 + K(700), z * 22 + K(700)));
    int bed = times(K(16), smooth(Q / 4, 3 * Q / 4, vn(times(stratum(x, y, z), K(1400)), Q / 2)));
    int shore = times(smooth(-K(20), K(10), y), Q - smooth(K(20), K(60), y));
    int rock = times(times(shore, square(vn(x * 18, z * 18))), K(28));
    y += times(times(mask, Q - times(K(550), b.talus)),
               times(rib - K(420), K(38)) + times(fine - Q / 2, K(14)) +
                   times(smooth(K(450), K(1150), sl), crag - K(18)) + bed) +
         rock;
    int tree = times(treeline(y), Q - smooth(K(550), K(850), sl));
    if (tree) tree = times(tree, smooth(K(280), K(650), canopy(x, y, z)));
    if (tree > K(20)) {
        int i = x * 15 >> 16, j = z * 15 >> 16;
        int r = (x * 15 & 65535) - Q / 2 - times(jitter(i, j, K(1700)) - Q / 2, K(520));
        int s = (z * 15 & 65535) - Q / 2 - times(jitter(i, j, K(9300)) - Q / 2, K(520));
        int spike = square(sat(Q - times(K(2700), fx_sqrt(square(r) + square(s)))));
        y += times(times(tree, spike), times(K(55), K(650) + times(K(550), jitter(i, j, K(4100)))));
    }
    return low(K(2200), y);
}
static int height(int x, int z) {
    if (mag(x) > 10 * Q || z < K(1400) || z > K(15400)) return -K(200);
    int u = high(0, low(2047 * Q - 1, (x + 10 * Q) * 512 / 5 - Q / 2));
    int v = high(0, low(2047 * Q - 1, (z - K(1400)) * 1024 / 7 - Q / 2));
    const int *p = peaks + (v >> 16) * 2048 + (u >> 16);
    return mix(mix(p[0], p[1], u & 65535), mix(p[2048], p[2049], u & 65535), v & 65535);
}
static xyz normal(int x, int y, int z) {
    int n = fx_sqrt(square(x) + square(y) + square(z));
    return (xyz){divq(x, n), divq(y, n), divq(z, n)};
}
static int shade(xyz p, xyz n, xyz light, int ao) {
    int sh = Q;
    for (int i = 0, s = K(80); i < 14 && s <= K(4200); ++i, s = times(s, K(1280))) {
        int d =
            p.y + times(n.y, K(16)) + times(light.y, s) -
            height(p.x + times(n.x, K(16)) + times(light.x, s), p.z + times(n.z, K(16)) + times(light.z, s));
        sh = low(sh, high(K(120), divq(d, times(s, K(220)))));
        if (sh == K(120)) break;
    }
    int dotp = high(0, times(n.x, light.x) + times(n.y, light.y) + times(n.z, light.z));
    return times(times(times(dotp, sh), K(860)) + times(K(140), square(ao)), K(420) + times(K(580), ao));
}
static facet trace(int horizontal, int vertical) {
    xyz d = normal(horizontal, vertical, Q);
    if (d.y > K(480)) return (facet){0};
    int t = K(1400), prev = t;
    for (int i = 0; i < 320 && t <= K(15400); ++i) {
        int gap = K(20) + times(d.y, t) - height(times(d.x, t), times(d.z, t));
        if (gap >= 0) {
            prev = t;
            t += high(360, times(gap, K(260)));
            continue;
        }
        for (int j = 0; j < 6; j++) {
            int m = (t + prev) / 2;
            if (K(20) + times(d.y, m) < height(times(d.x, m), times(d.z, m)))
                t = m;
            else
                prev = m;
        }
        int x = times(d.x, t), y = K(20) + times(d.y, t), z = times(d.z, t), e = K(10);
        xyz p = {x, y, z},
            n = normal(height(x - e, z) - height(x + e, z), 2 * e, height(x, z - e) - height(x, z + e));
        material b = eroded(x, z);
        int st = stratum(x, y, z), bed = smooth(K(200), K(800), vn(times(st, K(1400)), Q / 2));
        int crack = smooth(K(40), K(180), mag(vn(x * 22 + z * 14, y * 16) - Q / 2));
        int rock = times(K(42) + times(K(68), bed) + times(K(28), vn(times(st, K(3800)), x / 2)) +
                             times(K(20), vn(x * 38, z * 38)),
                         K(660) + times(K(340), crack));
        rock = mix(rock, K(60) + times(K(26), vn(x * 65, z * 65)), times(K(600), b.talus));
        rock = times(rock, mix(K(380), Q, smooth(K(4), K(45), y)));
        int lee = high(0, (4 * n.x - 3 * n.z) / 5);
        int line =
            K(160) + times(K(110), fbm(x * 13 / 2, z * 13 / 2) - Q / 2) - times(K(130), b.flow) - lee / 10;
        int snow = times(times(smooth(K(643), K(800), n.y), smooth(line - K(30), line + K(50), y)),
                         smooth(K(22), K(52), y));
        int trees = times(times(treeline(y), smooth(K(260), K(620), canopy(x, y, z))),
                          times(smooth(K(580), K(820), n.y), Q - times(K(450), snow)));
        int alb =
            mix(mix(rock, K(480), snow), K(18) + times(K(16), vn(x * 110, z * 110)), times(trees, K(920)));
        alb = times(alb, mix(K(1350), Q, snow));
        int l = shade(p, n, normal(-K(350), K(620), -K(550)), b.ao),
            r = shade(p, n, normal(K(750), K(320), -K(250)), b.ao);
        int air = Q - fx_exp(-times(high(0, t - K(1600)), K(135)));
        return (facet){low(255, times(alb, l) >> 7), low(255, times(alb, r) >> 7), 1 + times(254, air), 4};
    }
    return (facet){0};
}
#endif
