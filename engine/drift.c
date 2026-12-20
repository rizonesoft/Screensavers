#include "drift.h"
#include "fish.h"

typedef struct {
    scene_seeds seeds;
    shoal school;
    water ocean;
    xyz glow[RAYS * 3 / 2];
    uint16_t covered[WATER];
    uint64_t image[WATER];
} dive;

static uint64_t hdr(xyz c) {
    return (uint64_t)low(c.x, 2097151) | ((uint64_t)low(c.y, 2097151) << 21) |
           ((uint64_t)low(c.z, 2097151) << 42);
}
static xyz glow_at(const xyz *p, int w, int h, int x, int y) {
    x = high(0, low((w - 1) * Q, x));
    y = high(0, low((h - 1) * Q, y));
    p += (y >> 16) * w + (x >> 16);
    int r = (x >> 16) + 1 < w, b = (y >> 16) + 1 < h ? w : 0;
    return blend(blend(p[0], p[r], x & 65535), blend(p[b], p[b + r], x & 65535), y & 65535);
}
static void bloom(xyz *p, int w, int h, int levels) {
    if (!levels || (w == 1 && h == 1)) return;
    int a = (w + 1) / 2, b = (h + 1) / 2;
    xyz *next = p + w * h;
    for (int y = 0; y < h; y += 2)
        for (int x = 0; x < w; x += 2) {
            xyz *c = p + y * w + x;
            int i = x + 1 < w, j = y + 1 < h ? w : 0;
            next[(y / 2) * a + x / 2] = gain(sum(sum(c[0], c[i]), sum(c[j], c[j + i])), Q / 4);
        }
    bloom(next, a, b, levels - 1);
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++) {
            xyz c = glow_at(next, a, b, x * Q / 2 - Q / 4, y * Q / 2 - Q / 4);
            p[y * w + x] = sum(p[y * w + x], gain(c, K(800)));
        }
}
static inline void emit(uint8_t *p, uint64_t c, int x, int y) {
    c += (ign(x, y) >> 10) * LANES;
    p[0] = c >> 6;
    p[1] = c >> 27;
    p[2] = c >> 48;
    p[3] = 255;
}
static composition sea_image(dive *n, int w, uint8_t *pixels) {
    const water *s = &n->ocean;
    int a = s->w, b = s->h;
    for (int y = 0; y < b; y++)
        for (int x = 0; x < a; x++) {
            n->image[y * a + x] = hdr(surface(s, (2 * x + 1) * Q / (2 * a), (2 * y + 1) * Q / (2 * b)));
            n->covered[y * a + x] = 0;
        }
    return (composition){pixels, n->covered, n->image, w, a};
}
static xyz bright(xyz c) { return gain(c, smooth(K(350), K(1500), high(c.x, high(c.y, c.z)))); }
static inline uint64_t grade_light(xyz c, xyz halo, int power) {
    c = gain(sum(c, halo), power);
    return (film(c.x) >> 2) | ((uint64_t)(film(c.y) >> 2) << 21) | ((uint64_t)(film(c.z) >> 2) << 42);
}
static void resolve(dive *n, int w, int h, uint8_t *pixels) {
    const water *s = &n->ocean;
    int a = s->w, b = s->h, nx = s->nx, ny = s->ny;
    for (int y = 0; y < b; y++)
        for (int x = 0; x < a; x++) {
            int i = y * a + x, k = (y / 2) * nx + x / 2;
            xyz base = unpack_hdr(n->image[i]), light = base;
            unsigned mask = n->covered[i];
            if (mask) {
                light = gain(base, 16 * Q);
                for (; mask; mask &= mask - 1) {
                    int j = __builtin_ctz(mask);
                    xyz hit = fragment_at(pixels + 4 * ((4 * y + j / 4) * w + 4 * x + j % 4));
                    light = sum(light, sum(hit, gain(base, -Q)));
                }
                light = gain(light, Q / 16);
            }
            light = bright(light);
            if (!(x & 1) && !(y & 1))
                n->glow[k] = light;
            else
                n->glow[k] = sum(n->glow[k], light);
        }
    bloom(n->glow, nx, ny, 3);
    int exposure = narrow(finish[IM_SAVER_DRIFT].exposure),
        strength = narrow(finish[IM_SAVER_DRIFT].strength);
    for (int y = 0; y < b; y++)
        for (int x = 0; x < a; x++) {
            int i = y * a + x, u = (2 * x + 1) * Q / (2 * a), v = (2 * y + 1) * Q / (2 * b);
            xyz c = unpack_hdr(n->image[i]),
                glow = glow_at(n->glow, nx, ny, x * Q / 2 - Q / 4, y * Q / 2 - Q / 4);
            xyz halo = gain(glow, strength / 4);
            n->image[i] = grade_light(c, halo, times(exposure, vignette(u, v)));
            for (unsigned mask = n->covered[i]; mask; mask &= mask - 1) {
                int j = __builtin_ctz(mask), px = 4 * x + j % 4, py = 4 * y + j / 4;
                uint8_t *p = pixels + 4 * (py * w + px);
                int power = times(exposure, vignette((2 * px + 1) * Q / (2 * w), (2 * py + 1) * Q / (2 * h)));
                emit(p, grade_light(fragment_at(p), halo, power), px, h - 1 - py);
            }
        }
    uint64_t step = ((uint64_t)a << 32) / w;
    for (int y = 0; y < h; y++) {
        int v = high(0, low((b - 1) * Q, (int)((int64_t)(2 * y + 1) * b * Q / (2 * h)) - Q / 2));
        uint64_t *lo = n->image + (v >> 16) * a, *hi = lo + ((v >> 16) + 1 < b ? a : 0);
        const uint16_t *mask = n->covered + (y / 4) * a;
        // Exact 4:1 centres share the same two columns for four samples.
        if (4 * a == w) {
            int f = (v & 65535) >> 9;
            uint64_t left = lerp_rgb(lo[0], hi[0], f);
            if (!(mask[0] & bit_at(0, y))) emit(pixels, left, 0, h - 1 - y);
            if (!(mask[0] & bit_at(1, y))) emit(pixels + 4, left, 1, h - 1 - y);
            pixels += 8;
            for (int i = 1; i < a; i++) {
                uint64_t right = lerp_rgb(lo[i], hi[i], f);
                unsigned covered =
                    ((mask[i - 1] >> ((y & 3) * 4 + 2)) & 3) | (((mask[i] >> ((y & 3) * 4)) & 3) << 2);
                for (int j = 0; j < 4; j++)
                    if (!(covered & (1u << j)))
                        emit(pixels + 4 * j, lerp_rgb(left, right, 16 + 32 * j), 4 * i - 2 + j, h - 1 - y);
                pixels += 16;
                left = right;
            }
            if (!(mask[a - 1] & bit_at(w - 2, y))) emit(pixels, left, w - 2, h - 1 - y);
            if (!(mask[a - 1] & bit_at(w - 1, y))) emit(pixels + 4, left, w - 1, h - 1 - y);
            pixels += 8;
            continue;
        }
        uint64_t left = 0, right = 0, pos = step / 2;
        int last = -1;
        for (int x = 0; x < w; x++, pos += step) {
            int u = high(0, low((a - 1) * Q, (int)(pos >> 16) - Q / 2)), i = u >> 16;
            if (i != last) {
                left = last >= 0 && i == last + 1 ? right : lerp_rgb(lo[i], hi[i], (v & 65535) >> 9);
                int r = low(a - 1, i + 1);
                right = lerp_rgb(lo[r], hi[r], (v & 65535) >> 9);
                last = i;
            }
            if (!(mask[x / 4] & bit_at(x, y)))
                emit(pixels, lerp_rgb(left, right, (u & 65535) >> 9), x, h - 1 - y);
            pixels += 4;
        }
    }
}
static int cycle(extended a, int period) {
    // Reduce the whole part first. Its magnitude fits even at UINT64_MAX.
    int64_t r = ((int64_t)(a >> 40) % period) * Q + ((a >> 24) & 65535);
    return (int)(r < 0 ? r + period * Q : r);
}
static xyz speck(const real *r, extended t) {
    return (xyz){cycle(22 * r[0] + product(t, D(90)) + sine_r(product(t, D(110)) + 9 * r[4]) / 2, 22) -
                     11 * Q,
                 cycle(12 * r[1] - product(t, mul(D(50), D(400) + r[5])), 12) - K(17500),
                 cycle(15 * r[2] + product(t, D(40)), 15) - K(15600)};
}
static void snow(const dive *n, int w, int h, extended t, composition pixels) {
    const water *s = &n->ocean;
    for (int i = 0; i < 700; i++) {
        const real *r = n->seeds.snow[i].v;
        xyz p = speck(r, t);
        screen_point a = project(s, p, w, h);
        if (!a.z || a.x < -h / 10 || a.y < -h / 10 || a.x >= 16 * w + h / 10 || a.y >= 16 * h + h / 10)
            continue;
        int d = length_q((xyz){p.x, p.y - s->eye, p.z});
        if (d <= Q) continue;
        int size = divq(h * times(184 + times(K(6), fifth(narrow(r[6]))), K(2200)), d);
        int radius = high(13, low(h * 16 / 540, size >> 13));
        int alpha = size >= K(1600) ? Q : divq(sq(size), K(2560));
        alpha = times(alpha, times(smooth(Q, K(2400), d), fall(times(d, K(160)))));
        alpha = times(alpha, K(400) + times(K(600), narrow(r[7])));
        int light = K(100) + times(focus_at(s, p, false) / 2, fall(-times(p.y, K(90))));
        int beam = shaft_at(s, a.x * 4096 / w, a.y * 4096 / h);
        int energy = times(times(alpha, light), K(550) + low(K(350), beam));
        for (int y = high(0, (a.y - radius) >> 4); y <= low(h - 1, (a.y + radius) >> 4); y++)
            for (int x = high(0, (a.x - radius) >> 4); x <= low(w - 1, (a.x + radius) >> 4); x++) {
                int dx = x * 16 + 8 - a.x, dy = y * 16 + 8 - a.y;
                int f = times(energy, Q - smooth(K(23), Q, divq(dx * dx + dy * dy, radius * radius)));
                if (!f) continue;
                compose_sample(pixels, x, y, gain((xyz){K(280), K(620), K(680)}, f), -1);
            }
    }
}
static void draw(const im_saver_config *cfg, uint8_t *pixels, dive *n, unsigned w, unsigned h, const population *live) {
    im_saver_config view = *cfg;
    view.width = w;
    view.height = h;
    water_init(&n->ocean, &view, cfg->width, cfg->height);
    if (live) {
        n->ocean.dx -= live->water_offset.x;
        n->ocean.dz -= live->water_offset.z;
    }
    composition raw = sea_image(n, cfg->width, pixels);
    fish_draw(&n->school, &n->ocean, &n->seeds, cfg, raw, live);
    snow(n, cfg->width, cfg->height, seconds(cfg->time_ms), raw);
    resolve(n, cfg->width, cfg->height, pixels);
}
size_t drift_bytes(void) { return sizeof(dive); }
bool drift_render(const im_saver_config *cfg, uint8_t *pixels) {
    canvas work = {cfg->workspace, cfg->workspace_bytes, 0, 0};
    if (!work.data || work.bytes < sizeof(dive) || (uintptr_t)work.data % _Alignof(dive) ||
        work.bytes - 1 > UINTPTR_MAX - (uintptr_t)work.data ||
        !canvas_disjoint(work, (canvas){pixels, 4u * cfg->width * cfg->height, 0, 0}) ||
        !canvas_disjoint(work, (canvas){(uint8_t *)cfg, sizeof *cfg, 0, 0}))
        return false;
    scene_init(&((dive *)cfg->workspace)->seeds, cfg->seed);
    draw(cfg, pixels, cfg->workspace, cfg->width, cfg->height, NULL);
    return true;
}

typedef struct {
    dive *work;
    dive storage;
} playback;
static bool init(void *state, size_t capacity, const im_saver_config *cfg) {
    if (capacity < sizeof(playback) || cfg->saver != IM_SAVER_DRIFT) return false;
    playback *s = state;
    s->work = &s->storage;
    scene_init(&s->storage.seeds, cfg->seed);
    return true;
}
static void paint(const void *state, const im_saver_config *cfg, canvas target, unsigned w, unsigned h) {
    const playback *s = state;
    if (cfg->use_test_pattern)
        im_engine_render(cfg, target.data);
    else
        draw(cfg, target.data, s->work, w, h, NULL);
}
static void idle(void *state) { (void)state; }
const saver_ops drift_ops = {sizeof(playback), _Alignof(playback), init, idle, paint, idle};

/* Keep reference paints cheap to seek. Only continuous playback owns
   the population, which advances at 60 Hz independently of painting. */
typedef struct {
    playback reference;
    population living;
    school_grid grid;
} reef;

static bool begin_reef(void *state, size_t capacity, const im_saver_config *cfg) {
    reef *r = state;
    if (capacity < sizeof *r || !init(&r->reference, sizeof r->reference, cfg)) return false;
    school_init(&r->living, &r->grid, &r->reference.storage.seeds, cfg->seed);
    return true;
}
static void advance_reef(void *state) {
    reef *r = state;
    school_step(&r->living, &r->grid, &r->reference.storage.seeds);
}
static void paint_reef(const void *state, const im_saver_config *cfg, canvas target, unsigned w, unsigned h) {
    const reef *r = state;
    im_saver_config sample = *cfg;
    sample.time_ms = (uint64_t)r->living.tick * 1000 / 60;
    if (cfg->use_test_pattern)
        im_engine_render(cfg, target.data);
    else
        draw(&sample, target.data, r->reference.work, w, h, &r->living);
}
const saver_ops drift_live_ops = {sizeof(reef), _Alignof(reef), begin_reef, advance_reef, paint_reef, idle};
