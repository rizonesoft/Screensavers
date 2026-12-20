#include "starfield.h"
#include "clouds.h"
#include "maths.h"

typedef struct {
    int x, y, ex, ey; /* head and tail, Q8 screen pixels */
    int rad, depth, lum;
    rgb tint;
} streak;

static int film(int light) {
    if (light >= 8 * Q) return 65280;
    int i = light >> 5;
    return grade[i] + ((grade[i + 1] - grade[i]) * (light & 31) >> 5);
}

static haze sky_pixel(const view *v, int i, int j, int w, int h, int nx, int ny) {
    i = high(0, low(i, nx - 1));
    j = high(0, low(j, ny - 1));
    int x = (int)((int64_t)(2 * i + 1 - nx) * w * Q / (nx * h));
    int y = (ny - 2 * j - 1) * Q / ny;
    haze c = cloud_ray(v, x, y);
    int u = (2 * i + 1 - nx) * Q / (2 * nx), a = y / 2;
    int gain = times(K(1150), Q - times(K(420), times(u, u) + times(a, a)));
    return (haze){film(times(c.r, gain)), film(times(c.g, gain)), film(times(c.b, gain)), c.t * 255 >> 8};
}
static haze lerp(haze a, haze b, int f) {
    return (haze){mix(a.r, b.r, f), mix(a.g, b.g, f), mix(a.b, b.b, f), mix(a.t, b.t, f)};
}

/* Sample the eighth-size field on a quincunx lattice. Alternate the
   column parity by row, never by frame. Reconstruct between adjacent
   samples and apply the vertical tent before bilinear enlargement.
   Keep two rows of horizontal samples and two of the filtered result.
   Adjacent strips overlap at the kernel boundary. */
static haze soften(haze a, haze b, haze c) { return lerp(b, lerp(a, c, Q / 2), K(280)); }
static void background(uint8_t *pixels, const view *v, int w, int h) {
    int nx = (w + 7) / 8, ny = (h + 7) / 8;
    enum { span = 42 };
    haze rows[4][span + 1];
    for (int base = -1; base < nx; base += span) {
        int stop = low(nx, base + span), y = 0;
        for (int j = -2; j <= ny; ++j) {
            haze *cur = rows[j & 1], *prev = rows[(j + 1) & 1], *older = rows[2], *last = rows[3];
            bool repeat = j == -1 || j >= ny - 1;
            int row = high(0, low(ny - 1, j + 1));
            int first = base - ((base + row) & 1);
            haze a = repeat ? last[0] : sky_pixel(v, first, row, w, h, nx, ny),
                 b = repeat ? a : sky_pixel(v, first + 2, row, w, h, nx, ny);
            for (int i = base; i <= stop; i++) {
                if (i > first + 1) {
                    first += 2;
                    a = b;
                    if (!repeat) b = sky_pixel(v, first + 2, row, w, h, nx, ny);
                }
                int col = i - base;
                haze point = repeat ? last[col] : (i == first ? a : lerp(a, b, Q / 2));
                if (j == -2) {
                    older[col] = last[col] = point;
                } else {
                    cur[col] = soften(older[col], last[col], point);
                    older[col] = last[col];
                    last[col] = point;
                }
            }
            if (j < 0) continue;
            int end = low(h, ((2 * j + 1) * h + ny - 1) / (2 * ny));
            for (; y < end; ++y) {
                int fy = (int)((int64_t)(2 * y + 1) * ny * Q / (2 * h)) + Q / 2 - j * Q;
                int x = high(0, ((2 * base + 1) * w + nx - 1) / (2 * nx));
                haze left = lerp(prev[0], cur[0], fy);
                for (int i = base + 1; i <= stop; ++i) {
                    haze r = lerp(prev[i - base], cur[i - base], fy);
                    int right, fx, dr, dg, db, dt;
                    if (w == nx * 8) {
                        right = low(w, i * 8 + 4);
                        fx = i ? Q / 16 : 9 * Q / 16;
                        dr = (r.r - left.r) / 8;
                        dg = (r.g - left.g) / 8;
                        db = (r.b - left.b) / 8;
                        dt = (r.t - left.t) / 8;
                    } else {
                        right = low(w, ((2 * i + 1) * w + nx - 1) / (2 * nx));
                        fx = (int)((int64_t)(2 * x + 1) * nx * Q / (2 * w)) + Q / 2 - i * Q;
                        dr = (r.r - left.r) * nx / w;
                        dg = (r.g - left.g) * nx / w;
                        db = (r.b - left.b) * nx / w;
                        dt = (r.t - left.t) * nx / w;
                    }
                    haze p = lerp(left, r, fx);
                    for (; x < right; ++x) {
                        uint8_t *to = pixels + 4 * (y * w + x);
                        int noise = (int)(((uint32_t)x * 288237619u + (uint32_t)y * 25070367u) * 53u >> 24);
                        to[0] = (p.r + noise) >> 8;
                        to[1] = (p.g + noise) >> 8;
                        to[2] = (p.b + noise) >> 8;
                        to[3] = (p.t + 128) >> 8;
                        p.r += dr;
                        p.g += dg;
                        p.b += db;
                        p.t += dt;
                    }
                    left = r;
                }
            }
        }
    }
}
static int projected(real a, real z, int h) {
    /* Retain 32 fractional bits before multiplying by screen height. */
    return (int)(((a >> 8) * (h * 128LL)) / (mul(z, D(600)) >> 8));
}
static bool project(streak *s, const instance *seed, const flight *f, int l, int w, int h, real cs, real sn,
                    real phase) {
    const real *a = seed->v;
    int far = star_layers[l].far_z;
    real z = far * (ONE - ((a[2] + phase) & (ONE - 1))) + D(120);
    if (z >= far * ONE || z <= D(120)) return false;
    real px = mul(mul(a[0] - ONE / 2, D(1472) * far), f->aspect), py = mul(a[1] - ONE / 2, D(1472) * far);
    real x = mul(px, cs) + mul(py, sn), y = mul(px, sn) - mul(py, cs);
    int cx = w * 128 + (int)(f->x * (h * 128) >> 40), cy = h * 128 - (int)(f->y * (h * 128) >> 40);
    real end = z + mul(f->speed, D(80) + mul(D(70), a[7]));
    s->ex = cx + projected(x, end, h);
    s->ey = cy + projected(y, end, h);
    s->x = cx + projected(x, z, h);
    s->y = cy + projected(y, z, h);
    int margin = 4 * h + 256;
    if (low(s->x, s->ex) > w * 256 + margin || high(s->x, s->ex) < -margin ||
        low(s->y, s->ey) > h * 256 + margin || high(s->y, s->ey) < -margin)
        return false;
    int depth = (int)(z >> 24);
    int m = (int)(a[4] >> 24), m2 = times(m, m), m3 = times(m, m2), m4 = times(m2, m2),
        mag = times(times(m4, m4), m3);
    int extra = low(K(2400), (int)((int64_t)(Q / 2 + times(K(2200), mag)) * Q / depth));
    s->rad = high(1, (int)((int64_t)h * (K(620) + mag / 2 + extra) / (1080 * 256)));
    int fade = times(Q - smooth(K(720) * far, Q * far, depth), smooth(K(120), K(700), depth));
    int gain = times((int)(star_layers[l].gain >> 24), K(1250));
    int energy = K(50) + times(K(420), m3) + 9 * mag;
    int boost = depth <= Q ? 9 * Q : low(9 * Q, Q + (int)(16LL * Q * Q / times(depth, depth)));
    s->lum = times(times(gain, fade), times(energy, boost));
    s->depth = smooth(2 * Q, 14 * Q, depth);
    s->tint = a[5] < D(160)   ? (rgb){255, 143, 71}
              : a[5] < D(340) ? (rgb){255, 214, 163}
              : a[5] < D(660) ? (rgb){219, 235, 255}
                              : (rgb){117, 168, 255};
    return true;
}

static int length8(int dx, int dy) {
    uint64_t n = (uint64_t)((int64_t)dx * dx + (int64_t)dy * dy);
    if (!n) return 0;
    uint64_t r = 1ULL << ((64 - __builtin_clzll(n) + 1) / 2);
    for (int i = 0; i < 5; ++i)
        r = (r + n / r) / 2;
    return (int)r;
}
static void add(uint8_t *p, int value, int white, rgb tint) {
    int colors[] = {tint.r, tint.g, tint.b};
    for (int k = 0; k < 3; ++k) {
        int channel = mix(colors[k], 255, white);
        int light = linear[p[k]] * 8 + times(value, channel * 257);
        p[k] = (film(light) + 128) >> 8;
    }
}
/* Approximate the bloom pyramid by a radial falloff at each luminous
   head. Integrate only the part of the core above the bright-pass knee. */
static void bloom(uint8_t *pixels, int w, int h, const streak *s, int64_t flux) {
    if (flux < 4 * Q) return;
    int cx = (s->x + 128) >> 8, cy = (s->y + 128) >> 8;
    int power = flux > 4800LL * Q ? 200 * Q : (int)(flux / 24);
    int radius = low(40, 4 + (fx_sqrt(power) >> 13));
    for (int y = high(0, cy - radius); y <= low(h - 1, cy + radius); ++y)
        for (int x = high(0, cx - radius); x <= low(w - 1, cx + radius); ++x) {
            int dx = x - cx, dy = y - cy, rr = dx * dx + dy * dy;
            if (rr > radius * radius) continue;
            int light = power * 3 / (18 + rr) - power * 3 / (18 + radius * radius);
            if (light > 12) add(pixels + 4 * (w * y + x), light, K(350), s->tint);
        }
}
static void draw_star(uint8_t *pixels, int w, int h, const streak *s) {
    int dx = s->x - s->ex, dy = s->y - s->ey, len = length8(dx, dy), rad = s->rad;
    int ax = len ? (int)((int64_t)dx * Q / len) : Q, ay = len ? (int)((int64_t)dy * Q / len) : 0;
    int64_t atten = Q + (int64_t)K(55) * len / rad;
    int lum = (int)((int64_t)s->lum * Q / atten);
    int taper = smooth(rad, 6 * rad, len);
    int extent = rad * 3;
    int left = high(0, (low(s->x, s->ex) - extent + 127) >> 8),
        right = low(w - 1, (high(s->x, s->ex) + extent - 128) >> 8);
    int top = high(0, (low(s->y, s->ey) - extent + 127) >> 8),
        bottom = low(h - 1, (high(s->y, s->ey) + extent - 128) >> 8);
    if (left > right || top > bottom) return;
    int64_t flux = 0;
    for (int y = top; y <= bottom; ++y) {
        int ty = y * 256 + 128 - s->ey;
        int start = left, stop = right;
        if ((dy > extent || dy < -extent) && right - left > 32) {
            int mid = (int)((int64_t)ty * dx / dy);
            int range = (int)((int64_t)extent * (len + 1) / (dy < 0 ? -dy : dy)) + 256;
            start = high(start, (s->ex + mid - range) >> 8);
            stop = low(stop, (s->ex + mid + range) >> 8);
        }
        for (int x = start; x <= stop; ++x) {
            int tx = x * 256 + 128 - s->ex;
            int at = high(0, low(len, times(tx, ax) + times(ty, ay)));
            int k = len > 2 ? (int)((int64_t)at * Q / len) : Q;
            int radius = high(1, times(rad, mix(K(450), Q, k)));
            int rx = tx - times(at, ax), ry = ty - times(at, ay);
            int64_t dist = (int64_t)rx * rx + (int64_t)ry * ry;
            if (dist > 9LL * rad * rad) continue;
            int core = fall((int)(dist * Q / (radius * radius)));
            int tail = mix(Q, times(times(k, k), mix(K(350), Q, k)), taper);
            uint8_t *to = pixels + 4 * (y * w + x);
            int visibility = mix(Q, (to[3] * Q + 127) / 255, s->depth);
            int energy = times(times(lum, visibility), tail);
            int white = times(K(550), times(core, times(k, k)));
            int vignette =
                Q - times(K(420), times((2 * x + 1 - w) * Q / (2 * w), (2 * x + 1 - w) * Q / (2 * w)) +
                                      times((2 * y + 1 - h) * Q / (2 * h), (2 * y + 1 - h) * Q / (2 * h)));
            int light = times(energy, core);
            flux += times(low(light, 60 * Q), smooth(Q, 6 * Q, light));
            add(to, times(light, times(K(1150), vignette)), white, s->tint);
        }
    }
    bloom(pixels, w, h, s, flux);
}

static void draw(const im_saver_config *cfg, uint8_t *pixels, const instance *stars) {
    flight f;
    if (!starfield_at(cfg, &f)) return;
    int w = cfg->width, h = cfg->height;
    view v = cloud_view(&f);
    background(pixels, &v, w, h);
    real cs = cosine_r(f.roll), sn = sine_r(f.roll);
    uint32_t first = stars ? 0 : star_stream(cfg->seed);
    for (int l = 0; l < 3; ++l) {
        int far = star_layers[l].far_z;
        real phase =
            (real)(((uint64_t)(f.distance >> 40) % far * ONE + ((uint64_t)f.distance & (ONE - 1))) / far);
        uint32_t seed = first;
        for (unsigned i = 0; i < star_layers[l].count; ++i) {
            instance temp;
            if (!stars) star_next(&temp, &seed);
            streak s;
            if (project(&s, stars ? stars + i : &temp, &f, l, w, h, cs, sn, phase))
                draw_star(pixels, w, h, &s);
        }
    }
    for (int i = 0; i < w * h; ++i)
        pixels[4 * i + 3] = 255;
}
void starfield_render(const im_saver_config *cfg, uint8_t *pixels) { draw(cfg, pixels, 0); }
static bool init(void *state, size_t capacity, const im_saver_config *cfg) {
    if (capacity < 7000 * sizeof(instance) || cfg->saver != IM_SAVER_STARFIELD) return false;
    uint32_t seed = star_stream(cfg->seed);
    for (int i = 0; i < 7000; ++i)
        star_next((instance *)state + i, &seed);
    return true;
}
static void paint(const void *state, const im_saver_config *cfg, canvas target, unsigned w, unsigned h) {
    (void)w;
    (void)h;
    if (cfg->use_test_pattern)
        im_engine_render(cfg, target.data);
    else
        draw(cfg, target.data, state);
}
static void idle(void *state) { (void)state; }
const saver_ops starfield_ops = {7000 * sizeof(instance), _Alignof(instance), init, idle, paint, idle};
