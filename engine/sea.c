#include "sea.h"
#include "sea_tables.h"

/* Each integer wave vector visits only 128 distinct phases on this lattice.
   Build its derivatives once, then accumulate by periodic phase index. */
static void build_map(water *s, uint64_t ms) {
    sea_at(ms, false, &s->spectrum);
    for (int k = 0; k < 46; k++) {
        wave w = s->spectrum.waves[k];
        int a = narrow(w.amplitude), x = narrow(TAU * w.kx / 18), z = narrow(TAU * w.kz / 18);
        int phase = (int)(((w.phase + TAU) * 2048 + TAU / 2) / TAU) + (w.kx + w.kz) * 8;
        for (int i = 0; i < MAP; i++) {
            int j = phase + i * 16;
            int g = times(a, 2 * ((int)wave_curve[(j + 512) & 2047] - 32767));
            int h = times(narrow(s->spectrum.focus), times(a, 2 * (32767 - (int)wave_curve[j & 2047])));
            s->component[i] = (differential){times(x, g), times(z, g), times(sq(x), h), times(sq(z), h),
                                             times(times(x, z), h)};
        }
        for (int y = 0; y < MAP; y++) {
            differential *row = s->cell + y * MAP;
            for (int i = 0, j = y * w.kz; i < MAP; i++, j += w.kx) {
                differential v = s->component[j & 127];
                if (!k)
                    row[i] = v;
                else {
                    row[i].x += v.x;
                    row[i].z += v.z;
                    row[i].xx += v.xx;
                    row[i].zz += v.zz;
                    row[i].xz += v.xz;
                }
            }
        }
    }
    for (int i = 0; i < MAP * MAP; i++) {
        differential v = s->cell[i];
        int det = times(Q - v.xx, Q - v.zz) - sq(v.xz);
        s->caustic[i] = low(6 * Q, divq(Q, mag(det) + K(130)));
    }
    for (int j = 0; j < 64; j++)
        for (int i = 0; i < 64; i++) {
            const int *p = s->caustic + 256 * j + 2 * i;
            s->soft[j * 64 + i] = (p[0] + p[1] + p[128] + p[129]) / 4;
        }
}
static inline int sample(const int *p, int n, int x, int z) {
    int i = (x >> 16) & (n - 1), j = (z >> 16) & (n - 1), r = (i + 1) & (n - 1), b = (j + 1) & (n - 1);
    return mix(mix(p[j * n + i], p[j * n + r], x & 65535), mix(p[b * n + i], p[b * n + r], x & 65535),
               z & 65535);
}
int focus_at(const water *s, xyz p, bool soft) {
    int x = p.x - times(p.y, divq(s->sun.x, s->sun.y)), z = p.z - times(p.y, divq(s->sun.z, s->sun.y));
    int n = soft ? 64 : 128;
    return sample(soft ? s->soft : s->caustic, n, x * n / 12 - Q / 2, z * n / 12 - Q / 2);
}
static xyz look(const water *s, int u, int v) {
    int x = times(2 * u - Q, s->lens), y = times(Q - 2 * v, K(600));
    // Normalize wide lenses before squaring.
    int m = high(1, mag(x) / (80 * Q) + 1);
    xyz d = sum(s->f, sum(gain(s->r, x), gain(s->u, y)));
    if (m == 1) return gain(d, inv_length(x, y));
    d = (xyz){d.x / m, d.y / m, d.z / m};
    return gain(d, divq(Q, length_q(d)));
}
static int march_ray(const water *s, xyz d, int jitter) {
    int end = d.y > K(10) ? low(38 * Q, divq(-s->eye, d.y)) : 38 * Q, ds = end / 12;
    int power = 0;
    int sx = divq(s->sun.x, s->sun.y), sz = divq(s->sun.z, s->sun.y);
    int ax = times(d.x - times(sx, d.y), 128 * Q / 12), az = times(d.z - times(sz, d.y), 128 * Q / 12);
    int x = times(ds, jitter), u = times(ax, x) - times(sx, s->eye) * 128 / 12 - Q / 2,
        v = times(az, x) - times(sz, s->eye) * 128 / 12 - Q / 2;
    int du = times(ax, ds), dv = times(az, ds);
    for (int i = 0; i < 12; i++, x += ds, u += du, v += dv) {
        int c = sample(s->caustic, 128, u, v);
        int depth = high(0, -s->eye - times(x, d.y));
        int fade = fall(times(x, K(75)) + times(depth, K(85)));
        power += times(scatter[c >> 8], times(fade, smooth(0, K(1200), depth + K(300))));
    }
    int m = sat(inner(d, s->sun)), m4 = sq(sq(m));
    int ph = K(35) + times(K(300), m4) + times(K(800), times(sq(sq(m4)), sq(m)));
    return times(times(power, ds), times(ph, K(85)));
}
static int filter(const int *p, int stride, int i, int n) {
    return (p[0] * 3 + p[i ? -stride : 0] + p[i + 1 < n ? stride : 0]) / 5;
}
static int fetch(const int *p, int w, int h, int x, int y) {
    x = low((w - 1) * Q, high(0, x));
    y = low((h - 1) * Q, high(0, y));
    p += (y >> 16) * w + (x >> 16);
    int a = (x >> 16) + 1 < w, b = (y >> 16) + 1 < h ? w : 0;
    return mix(mix(p[0], p[a], x & 65535), mix(p[b], p[b + a], x & 65535), y & 65535);
}
void water_init(water *s, const im_saver_config *cfg, int w, int h) {
    drift_at(cfg, &s->view);
    s->eye = narrow(s->view.eye.y);
    s->lens = narrow(s->view.lens_x);
    s->sun = small(s->view.sun);
    s->air = small(s->view.sun_air);
    s->f = small(s->view.forward);
    s->r = small(s->view.right);
    s->u = small(s->view.up);
    int t = (int)(cfg->time_ms % 360000) * (int64_t)Q / 1000;
    s->dx = t / 4;
    s->dz = t / 10;
    s->phase = t / 2;
    s->drift = t * 9 / 10;
    build_map(s, cfg->time_ms);
    s->w = (w + 3) / 4;
    s->h = (h + 3) / 4;
    int nx = s->nx = (w + 7) / 8, ny = s->ny = (h + 7) / 8;
    for (int y = 0; y < ny; y++)
        for (int x = 0; x < nx; x++)
            s->shafts[y * nx + x] = march_ray(
                s, look(s, (2 * x + 1) * Q / (2 * nx), (2 * y + 1) * Q / (2 * ny)), ign(x, ny - 1 - y));
    for (int i = 0; i < nx * ny; i++)
        s->temp[i] = filter(s->shafts + i, 1, i % nx, nx);
    for (int i = 0; i < nx * ny; i++)
        s->shafts[i] = filter(s->temp + i, nx, i / nx, ny);
    // Gather along the projected sunlight. Neighbours on this line
    // sample the same caustics at different distances below the surface.
    int z = inner(s->f, s->sun);
    int sx = (int)((int64_t)(Q + divq(divq(inner(s->r, s->sun), z), s->lens)) * nx / 2) - Q / 2;
    int sy = (Q - divq(divq(inner(s->u, s->sun), z), K(600))) * ny / 2 - Q / 2;
    for (int y = 0; y < ny; y++)
        for (int x = 0; x < nx; x++) {
            int u = x * Q, v = y * Q, dx = (u - sx) / 16, dy = (v - sy) / 16;
            int c = s->shafts[y * nx + x] * 4;
            for (int k = 1; k <= 3; k++) {
                c += (4 - k) * (fetch(s->shafts, nx, ny, u + k * dx, v + k * dy) +
                                fetch(s->shafts, nx, ny, u - k * dx, v - k * dy));
            }
            s->temp[y * nx + x] = c / 16;
        }
}
int shaft_at(const water *s, int u, int v) {
    return fetch(s->temp, s->nx, s->ny, u * s->nx - Q / 2, v * s->ny - Q / 2);
}
xyz ambient(const water *s, xyz d) {
    int u = (d.y + Q) / 2, m = sat(inner(d, s->sun));
    xyz c = blend((xyz){39, K(5), K(26)}, (xyz){K(1), K(26), K(75)}, smooth(K(280), K(780), u));
    c = blend(c, (xyz){K(4), K(85), K(135)}, smooth(K(620), K(1020), u));
    return sum(c, gain((xyz){K(20), K(220), K(260)},
                       times(K(160), fifth(m)) + times(K(340), times(sq(fifth(sq(m))), times(fifth(m), m)))));
}
static xyz slope(const water *s, int x, int z) {
    int u = (int)((int64_t)x * 128 / 18 - Q / 2), v = (int)((int64_t)z * 128 / 18 - Q / 2);
    int i = (u >> 16) & 127, j = (v >> 16) & 127, r = (i + 1) & 127, b = (j + 1) & 127;
    differential a = s->cell[j * 128 + i], c = s->cell[j * 128 + r], d = s->cell[b * 128 + i],
                 e = s->cell[b * 128 + r];
    return (xyz){mix(mix(a.x, c.x, u & 65535), mix(d.x, e.x, u & 65535), v & 65535), 0,
                 mix(mix(a.z, c.z, u & 65535), mix(d.z, e.z, u & 65535), v & 65535)};
}
static xyz gradient(const water *s, int x, int z) {
    int a = times(K(800), x) - times(K(600), z), b = times(K(600), x) + times(K(800), z);
    xyz g = slope(s, x + s->dx, z + s->dz);
    xyz h = sum(gain(slope(s, times(K(2700), a) + s->phase, times(K(2700), b) + 3 * Q), K(620)),
                gain(slope(s, times(K(310), a), times(K(310), b)), K(550)));
    xyz l = slope(s, times(K(6300), z) - s->drift, times(K(6300), x));
    return sum(g, (xyz){times(K(800), h.x) + times(K(600), h.z) + times(K(340), l.z), 0,
                        times(K(800), h.z) - times(K(600), h.x) + times(K(340), l.x)});
}
/* Power 500 amplifies even one sub-step of cosine error. Normalize the
   refracted ray and use its chord distance from the sun in Q24. */
static int power24(int x, int y) { return (int)(((int64_t)x * y) >> 24); }
static int sunlight(xyz ray, xyz sun) {
    int x = ray.x - sun.x, y = ray.y - sun.y, z = ray.z - sun.z;
    int m = high(0, (1 << 24) - (int)(((int64_t)x * x + (int64_t)y * y + (int64_t)z * z) >> 9));
    int m2 = power24(m, m), m4 = power24(m2, m2), m5 = power24(m4, m);
    int m10 = power24(m5, m5), m20 = power24(m10, m10), m50 = power24(power24(m20, m20), m10);
    int m100 = power24(m50, m50), m200 = power24(m100, m100);
    return (30 * power24(power24(m200, m200), m100) + times(K(3600), power24(m50, m10)) +
            power24(m4, m5) / 2) >>
           8;
}
static xyz window(const water *s, xyz d, xyz g) {
    xyz n = gain((xyz){g.x, -Q, g.z}, inv_length(g.x, g.z));
    n = gain(n, Q + (Q - inner(n, n) + 1) / 2);
    int ci = sat((int)((32768 - (int64_t)d.x * n.x - (int64_t)d.y * n.y - (int64_t)d.z * n.z) >> 16));
    xyz reflected = sum(d, gain(n, 2 * ci));
    reflected.y = -mag(reflected.y);
    xyz c = sum(gain(ambient(s, reflected), K(1150)), gain((xyz){0, K(35), K(50)}, high(0, g.x + g.z)));
    int j = low(4095, ci >> 4), f = (ci - 16 * j) * 4096;
    int open = mix(transmission[j].open, transmission[j + 1].open, f);
    if (!open) return c;
    int ct = mix(transmission[j].ct, transmission[j + 1].ct, f);
    xyz ray = sum(gain(d, K(1333)), gain(n, times(K(1333), ci) - ct));
    ray = gain(ray, Q + (Q - inner(ray, ray)) / 2);
    int shine = sunlight(ray, s->air);
    int blue = transmission[sat(ray.y) >> 4].sky;
    xyz sky = sum(blend((xyz){K(250), K(370), K(430)}, (xyz){K(35), K(140), K(280)}, blue),
                  gain((xyz){Q, K(970), K(860)}, shine));
    return blend(c, (xyz){low(22 * Q, sky.x), low(22 * Q, sky.y), low(22 * Q, sky.z)}, open);
}
xyz surface(const water *s, int u, int v) {
    xyz d = look(s, u, v), c = ambient(s, d);
    if (d.y > K(15)) {
        int x = divq(-s->eye, d.y);
        // A grazing ray covers many ripples. Integrate unresolved slopes
        // towards their zero mean instead of aliasing individual crests.
        xyz g = gradient(s, times(d.x, x), times(d.z, x));
        if (d.y < K(390)) g = gain(g, smooth(K(70), K(390), d.y));
        xyz a = window(s, d, g);
        // Grazing glints can be narrower than a reduced pixel. Integrate
        // three points along the elongated surface footprint at the critical angle.
        if (d.y > K(280) && d.y < K(880) && mag(d.y - times(d.x, g.x) - times(d.z, g.z) - K(690)) < K(140)) {
            int delta = low(4 * Q, divq(times(x, K(300)), s->h * d.y));
            xyz far = gradient(s, times(d.x, x + delta), times(d.z, x + delta));
            xyz near = gradient(s, times(d.x, x - delta), times(d.z, x - delta));
            // Preserve a narrow crest where the ray resolves it.
            // Only the longest grazing footprints need equal weighting.
            int spread = mix(K(240), Q / 2, Q - smooth(K(380), K(760), d.y));
            a = blend(a, blend(window(s, d, near), window(s, d, far), Q / 2), spread);
        }
        int f = smooth(K(15), K(100), d.y);
        c.x = mix(c.x, a.x, times(f, fall(times(x, K(150)))));
        c.y = mix(c.y, a.y, times(f, fall(times(x, K(40)))));
        c.z = mix(c.z, a.z, times(f, fall(times(x, K(26)))));
    }
    return sum(c, gain((xyz){K(100), K(660), K(800)}, shaft_at(s, u, v)));
}
