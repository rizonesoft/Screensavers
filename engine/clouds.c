#include "clouds.h"
#include "cloud_volume.h"
#include "maths.h"
#include "noise.h"

static uint64_t blend(uint64_t a, uint64_t b, unsigned f) {
    return (((a << 8) + (b - a) * f + 0x0080008000800080ULL) >> 8) & 0x00ff00ff00ff00ffULL;
}
static uint64_t plane(unsigned x, unsigned y, unsigned z, unsigned u, unsigned v) {
    unsigned i = z + y, j = z + ((y + 32) & 992), nx = (x + 1) & 31;
    return blend(blend(volume[i + x], volume[i + nx], u), blend(volume[j + x], volume[j + nx], u), v);
}
static uint64_t sample(int x, int y, int z) {
    unsigned i = (x - 1024) & 65535, j = (y - 1024) & 65535, k = (z - 1024) & 65535;
    unsigned a = i >> 11, b = (j >> 11) * 32, c = (k >> 11) * 1024, u = (i >> 3) & 255, v = (j >> 3) & 255;
    return blend(plane(a, b, c, u, v), plane(a, b, (c + 1024) & 31744, u, v), (k >> 3) & 255);
}
/* Each voxel stores its average followed by three first moments. */
static uint64_t lanes(unsigned i) {
    uint64_t n = moments[i];
    return (n & 0xff00ffu) | ((n & 0xff00ff00u) << 24);
}
static uint64_t affine(int x, int y, int z) {
    unsigned i = (x & 65535) >> 11, j = (y & 65535) >> 11, k = (z & 65535) >> 11;
    unsigned id = ((k * 32 + j) * 32 + i) * 4;
    int u = ((x & 2047) >> 5) - 32, v = ((y & 2047) >> 5) - 32, w = ((z & 2047) >> 5) - 32;
    uint64_t bias = 0x0080008000800080ULL;
    uint64_t value = (lanes(id) << 5) + (lanes(id + 1) - bias) * u + (lanes(id + 2) - bias) * v +
                     (lanes(id + 3) - bias) * w + 0x2010201020102010ULL;
    uint64_t over = (value & 0x4000400040004000ULL) >> 14;
    uint64_t valid = (value & 0x2000200020002000ULL) >> 13;
    return (((value >> 5) & (valid * 255)) | (over * 255)) & 0x00ff00ff00ff00ffULL;
}
static int flow(int x, int y, int z) {
    unsigned i = (x & 65535) >> 11, j = (y & 65535) >> 11, k = (z & 65535) >> 11;
    const uint32_t *p = moments + ((k * 32 + j) * 32 + i) * 4;
    int u = ((x & 2047) >> 5) - 32, v = ((y & 2047) >> 5) - 32, w = ((z & 2047) >> 5) - 32;
    int a = (p[0] >> 8) & 255, b = (p[1] >> 8) & 255, c = (p[2] >> 8) & 255, d = (p[3] >> 8) & 255;
    return high(0, low(255, a + (((b - 128) * u + (c - 128) * v + (d - 128) * w + 16) >> 5))) * 257;
}
static int green(uint64_t a) { return ((a >> 32) & 255) * 257; }
static int wave_sine(int turns) { return 2 * ((int)wave_curve[((turns + 16) >> 5) & 2047] - 32767); }
static inline __attribute__((always_inline)) int density(const view *v, xyz p, int fine, int *dust) {
    /* The transverse passage is always empty within this inner ellipse. */
    int ex = times(p.x, K(620));
    int radial = times(ex, ex) + times(p.y, p.y);
    if (radial < Q) return 0;
    int x = times(p.x, K(58)) + times(p.y, K(34)), y = times(p.y, K(108)) - times(p.x, K(22));
    int z = (int)((int64_t)v->origin * 76 / 1000) + times(p.z, K(76));
    unsigned i = (x - 1024) & 65535, j = (y - 1024) & 65535, k = (z - 1024) & 65535;
    unsigned cell = (k >> 11) * 1024 + (j >> 11) * 32 + (i >> 11);
    unsigned bit = ((k >> 8) & 4) + ((j >> 9) & 2) + ((i >> 10) & 1);
    if (!(occupied[cell] & (1u << bit))) return 0;
    uint64_t a = sample(x, y, z);
    int r = (a & 255) * 257, g = green(a), b = ((a >> 16) & 255) * 257;
    if (r * 68 + g * 32 <= 50 * Q) return 0;
    int cover =
        flow(times(p.x, K(24)) + K(370) + (g - Q / 2) / 21, times(p.y, K(24)) + K(110) + (b - Q / 2) / 21,
             (int)((int64_t)v->origin * 24 / 1000) + times(p.z, K(24)) + K(630) + (r - Q / 2) / 21);
    if (cover <= K(400) && r * 68 + g * 32 <= 82 * Q) return 0;
    int room = Q;
    if (radial < 48 * Q) {
        int dx = p.x - times(K(1100), wave_sine(v->a + times(p.z, 1669)));
        int dy = p.y - times(K(800), wave_sine(v->b + times(p.z, 2190)));
        dx = times(dx, K(620));
        int len = times(dx, dx) + times(dy, dy);
        if (len < K(4840)) return 0;
        room = len >= K(33640) ? Q : room_curve[len >> 10];
    }
    int d = mix(r, g, K(320)) - K(820) + times(times(smooth(K(400), K(680), cover), room), K(320));
    if (d <= 0) return 0;
    if (fine) {
        uint64_t detail =
            affine(times(x, K(2350)) + times(g - Q / 2, K(180)), times(y, K(2350)) + times(b - Q / 2, K(180)),
                   times(z, K(2350)) + times(r - Q / 2, K(180)));
        int erode = times(Q - ((detail >> 16) & 255) * 257, K(220)) + times(Q - green(detail), K(100));
        d -= times(times(erode, fine), Q - times(smooth(0, K(280), d), K(720)));
        if (d <= 0) return 0;
        if (dust) *dust = low(Q, times((int)((a >> 48) + (detail >> 48)) * 257, K(550)));
    }
    return low(K(2400), times(K(1450), times(K(320), smooth(0, K(140), d)) +
                                           times(K(1650), smooth(K(100), K(400), d))));
}

view cloud_view(const flight *f) {
    extended pos = product(f->distance, D(160));
    /* The volume scales repeat every 10000 units. Keep the winding
       passage phases independent of that wrap, including after long seeks. */
    uint64_t whole = (uint64_t)(pos >> 40);
    int origin = (int)(whole % 10000) * Q + (int)((pos >> 24) & 65535);
    return (view){origin,
                  (int)(phase_r(product(pos, D(160))) * Q / TAU),
                  (int)(phase_r(product(pos, D(210)) + ONE) * Q / TAU),
                  (int)(cosine_r(f->roll) >> 24),
                  (int)(sine_r(f->roll) >> 24),
                  (int)(f->x >> 24),
                  (int)(f->y >> 24)};
}
static int shadow(const view *v, xyz p) {
    int sh = 0;
    static const int steps[] = {K(180), K(490), K(1334)};
    for (int j = 0; j < 3; ++j) {
        int step = steps[j];
        p.x -= times(step, K(650));
        p.y += times(step, K(692));
        p.z += times(step, K(314));
        sh += times(density(v, p, j == 0 ? K(700) : 0, 0), step);
    }
    return sh;
}
static xyz point_at(xyz rd, int s) { return (xyz){times(rd.x, s), times(rd.y, s), times(rd.z, s)}; }
static xyz direction(int x, int y) {
    int a = times(x, K(600)), b = times(y, K(600)), c = Q;
    while (high(high(a, -a), high(b, -b)) > 64 * Q) {
        a /= 2;
        b /= 2;
        c /= 2;
    }
    int norm = fx_sqrt(times(a, a) + times(b, b) + times(c, c));
    return (xyz){(int)((int64_t)a * Q / norm), (int)((int64_t)b * Q / norm), (int)((int64_t)c * Q / norm)};
}
/* A slightly wider rim accounts for the filtered wisp field. */
static int illumination(int rim, int deep) {
    return times(K(2750), rim) + times(K(1350), times(rim, rim)) + times(K(70), deep);
}
haze cloud_ray(const view *v, int u, int y) {
    int a = u - v->hx, b = y - v->hy;
    int x = times(a, v->cs) - times(b, v->sn);
    y = times(a, v->sn) + times(b, v->cs);
    xyz rd = direction(x, y);
    int mu = high(0, times(rd.y, K(692)) - times(rd.x, K(650)) + times(rd.z, K(314)));
    int m2 = times(mu, mu), m5 = times(times(m2, m2), mu);
    int ph = K(450) + times(times(m2, mu), K(950)) + times(times(m5, m5), K(650));
    haze h = {0, 0, 0, Q};
    int transverse = times(rd.x, K(620));
    int radial = times(transverse, transverse) + times(rd.y, rd.y);
    int t = K(3400);
    for (int i = 0; i < 36 && t < 24 * Q && h.t > K(12); ++i) {
        int step = K(350) + times(t, K(43));
        xyz p = point_at(rd, t);
        int dust = 0;
        int d = times(times(radial, times(t, t)) < Q ? 0 : density(v, p, Q, &dust),
                      times(smooth(K(3200), 8 * Q, t), Q - smooth(15 * Q, 24 * Q, t)));
        if (d > K(4)) {
            int sh = shadow(v, p), rim = fall(sh * 6), deep = fall(times(sh, K(1750)));
            int sun = illumination(rim, deep);
            int powder = Q - times(K(700), fall(5 * d));
            int lane = times(smooth(K(560), K(840), dust), smooth(K(70), K(360), d));
            int local = green(sample(times(p.x, K(160)) + K(190), times(p.y, K(160)) + K(430),
                                     (int)((int64_t)v->origin * 160 / 1000) + times(p.z, K(160)) + K(710)));
            int rose = smooth(K(180), K(660),
                              times(rim, K(640)) + times(local - K(440), K(920)) +
                                  times(smooth(K(100), K(450), d), K(350)));
            int blue = times(times(Q - rose, smooth(K(20), K(280), d)), K(30) + times(K(950), deep));
            int light = times(times(times(sun, powder), ph), K(380));
            int absorbed = times(h.t, Q - fall(times(times(d, step), K(2150))));
            int gain = times(times(absorbed, Q - times(lane, K(940))), fall(times(t, K(58))));
            int cool = times(blue, K(170)), shade = times(K(350) + times(K(300), d), K(160));
            h.r += times(gain, times(mix(K(220), Q, rose), light) + times(cool, K(220)) +
                                   times(shade, mix(164, 590, rose)));
            h.g += times(gain, times(mix(K(640), K(380), rose), light) + times(cool, K(640)) +
                                   times(shade, mix(492, 197, rose)));
            h.b +=
                times(gain, times(mix(Q, K(560), rose), light) + cool + times(shade, mix(1573, 721, rose)));
            h.t -= absorbed;
        }
        t += step;
    }
    int band = times(y + times(x, K(340)), K(1200));
    if (band > -4 * Q && band < 4 * Q)
        band = times(fall(times(band, band)), K(400) + fbm(times(x, K(2300)), times(y, K(2300))));
    else
        band = 0;
    h.r += times(h.t, 66 + times(band, 393));
    h.g += times(h.t, 105 + times(band, 524));
    h.b += times(h.t, 393 + times(band, 1311));
    return h;
}
