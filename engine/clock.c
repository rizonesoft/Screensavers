#include "clock.h"
#include "clock_light.h"
#include "maths.h"
#include "scene_math.h"
#include "clock_tables.h"

typedef struct {
    int advance, top, end, first;
} letter;
#include "clock_type.h"

#define Q 65536
#define K(n) ((int)(((int64_t)(n) * Q + 500) / 1000))
static int times(int a, int b) { return (int)(((int64_t)a * b + 32768) >> 16); }
static int ratio(int a, int b) { return (int)((int64_t)a * Q / b); }
static int smaller(int a, int b) { return a < b ? a : b; }
static int larger(int a, int b) { return a > b ? a : b; }
static int absolute(int a) { return a < 0 ? -a : a; }
static int limit(int v) { return smaller(Q, larger(0, v)); }
static int mix(int a, int b, int f) { return a + times(b - a, f); }
static int part(int x, int n) { return (int)(((int64_t)x * n + 500) / 1000); }
static void digits(char *p, int n) {
    p[0] = '0' + n / 10;
    p[1] = '0' + n % 10;
}

static bool layout(const im_saver_config *cfg, clock_face *p, bool wide) {
    if (!p || !im_engine_validate_config(cfg) || cfg->saver != IM_SAVER_CLOCK) return false;
    int w = cfg->width, h = cfg->height;

    int r = part(smaller(w, h) * Q, wide ? 262 : 249);
    extended t = seconds(cfg->time_ms);
    int x = Q / 2 + (int)(420 * sine_r(phase_r(product(t, D(77)) - D(340))) / (1000LL << 24));
    int y = Q / 2 + (int)(420 * sine_r(phase_r(product(t, D(125)) + D(340))) / (1000LL << 24));
    p->r = r;
    p->x = times(w * Q - part(r, wide ? 4330 : 2360), x) + part(r, 1180);
    int travel = h * Q - part(r, wide ? 2360 : 3170);
    /* On a near-square canvas the period can extend below the page's
       stacked box. Fit the whole trajectory, keeping the sine smooth. */
    if (!wide && !cfg->hour_24) {
        int room = h * Q - part(r, 3280);
        travel = smaller(travel, ratio(room, K(920)));
    }
    p->y = times(travel, y) + part(r, 1180);
    p->tx = p->x + (wide ? part(r, 2160) : 0);
    p->ty = p->y + (wide ? 0 : part(r, 1510));
    int ms = cfg->second * 1000 + cfg->millisecond;
    p->second = (int)((int64_t)ms * Q / 60000);
    ms += cfg->minute * 60000;
    p->minute = (int)((int64_t)ms * Q / 3600000);
    ms += (cfg->hour % 12) * 3600000;
    p->hour = (int)((int64_t)ms * Q / 43200000);
    int hour = cfg->hour;
    if (!cfg->hour_24) hour = (hour + 11) % 12 + 1;
    digits(p->time, hour);
    p->time[2] = ':';
    digits(p->time + 3, cfg->minute);
    p->time[5] = 0;
    p->period[0] = cfg->hour_24 ? 0 : cfg->hour < 12 ? 'A' : 'P';
    p->period[1] = cfg->hour_24 ? 0 : 'M';
    p->period[2] = 0;
    static const int first[] = {0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4};
    int yr = cfg->year - (cfg->month < 3);
    int weekday = (yr + yr / 4 - yr / 100 + yr / 400 + first[cfg->month - 1] + cfg->day) % 7;
    const char *day = &"SUNMONTUEWEDTHUFRISAT"[3 * weekday];
    const char *month = &"JANFEBMARAPRMAYJUNJULAUGSEPOCTNOVDEC"[3 * (cfg->month - 1)];
    for (int i = 0; i < 3; ++i)
        p->date[i] = day[i];
    p->date[3] = ' ';
    int pos = 4;
    if (cfg->day >= 10) p->date[pos++] = '0' + cfg->day / 10;
    p->date[pos++] = '0' + cfg->day % 10;
    p->date[pos++] = ' ';
    for (int i = 0; i < 3; ++i)
        p->date[pos++] = month[i];
    if (cfg->month == 9) p->date[pos++] = 'T';
    p->date[pos] = 0;
    return true;
}

bool clock_layout(const im_saver_config *cfg, clock_face *p) {
    return cfg && layout(cfg, p, 4 * cfg->width > 5 * cfg->height);
}

typedef struct {
    int r, g, b, a;
} colour;
static colour rgb24(int n) { return (colour){n >> 16, (n >> 8) & 255, n & 255, 255}; }
static colour blend(colour a, colour b, int f) {
    return (colour){mix(a.r, b.r, f), mix(a.g, b.g, f), mix(a.b, b.b, f), mix(a.a, b.a, f)};
}
static colour gradient(const int *stops, int count, int f, int bias) {
    int v = limit(f) * count, i = smaller(count - 1, v >> 16);
    colour a = rgb24(stops[i]), b = rgb24(stops[i + 1]);
    int t = v - i * Q;
    return (colour){a.r + (((b.r - a.r) * t + bias + Q / 2) >> 16),
                    a.g + (((b.g - a.g) * t + bias + Q / 2) >> 16),
                    a.b + (((b.b - a.b) * t + bias + Q / 2) >> 16), 255};
}
static colour read_pixel(const uint8_t *p) { return (colour){p[0], p[1], p[2], p[3]}; }
static void write_pixel(uint8_t *p, colour c) {
    p[0] = c.r;
    p[1] = c.g;
    p[2] = c.b;
    p[3] = c.a;
}
static void over(uint8_t *p, colour c, int amount) { write_pixel(p, blend(read_pixel(p), c, limit(amount))); }

static int grain_bias(int x, int y, bool field) {
    /* Stratify the page grain across both axes so shallow ramps
       receive both signs of sub-step dither in every short run. */
    int phase = (x + 5 * y) % 22;
    if (field && (phase == 0 || phase == 11)) return phase ? 40000 : -40000;
    return (grain[(y & 255) * 256 + (x & 255)] - 128) * 256;
}

static void field(const clock_face *f, int w, int h, uint8_t *out) {
    int r = f->r, s = smaller(w, h) * Q;
    int x1 = f->x - part(r, 870), y1 = f->y + part(r, 900), x2 = f->x + part(r, 740),
        y2 = f->y - part(r, 600);
    int64_t dx1 = (1LL << 44) / part(s, 930), dx2 = (1LL << 44) / part(s, 910);
    for (int y = 0; y < h; y++) {
        int a = ratio(y * Q + Q / 2 - y1, part(s, 940)), b = ratio(y * Q + Q / 2 - y2, part(s, 900));
        int64_t ax = (Q / 2 - x1) * dx1 / Q, bx = (Q / 2 - x2) * dx2 / Q;
        int64_t yy = (int64_t)a * a, zz = (int64_t)b * b;
        for (int x = 0; x < w; x++, out += 4, ax += dx1, bx += dx2) {
            int64_t u = ax >> 12, v = bx >> 12;
            int i = (yy + u * u) >= (1LL << 32) ? 4096 : (int)((yy + u * u) >> 20);
            int j = (zz + v * v) >= (1LL << 32) ? 4096 : (int)((zz + v * v) >> 20);
            int c = times(falloff[i], K(330)), d = times(falloff[j], K(490));
            int bias = grain_bias(x, y, true);
            int col[3] = {3, 7, 13}, warm[3] = {136, 64, 29}, cool[3] = {39, 84, 128};
            for (int k = 0; k < 3; k++) {
                int q = mix(col[k] * Q, warm[k] * Q, c);
                q = mix(q, cool[k] * Q, d);
                out[k] = (q + 32768 + bias) >> 16;
            }
            out[3] = 255;
        }
    }
}

static int angle(int x, int y) {
    int a = absolute(x), b = absolute(y);
    int t = a >= b ? octant[4096 * b / larger(1, a)] : Q / 4 - octant[4096 * a / b];
    if (x < 0) t = Q / 2 - t;
    return y < 0 ? Q - t : t;
}
static int edge(int distance, int r) { return limit(Q / 2 + times(distance, r)); }
static int stroke(int offset, int half, int r) {
    int width = times(half * 2, r);
    int d = times(absolute(offset), r);
    return width < Q ? times(width, limit(Q - d)) : limit(Q / 2 + width / 2 - d);
}
static int rect(int x, int y, int width, int height, int r) {
    return times(stroke(x, width, r), stroke(y, height, r));
}
/* A rational quadratic spans each quarter of the circular stroke.
   Sample the resulting chords on the four-point rotated coverage grid. */
static int chord_y(int radius, int t, int n) {
    int b = 2 * t * (n - t) * 46341;
    int a = t * t * Q, c = (n - t) * (n - t) * Q;
    return (int)((int64_t)radius * (a + b) / (a + b + c));
}
static int circle_coverage(int px, int py, int radius, int dist) {
    if (dist < radius - Q) return 15;
    if (dist > radius + Q) return 0;
    int n = larger(1, (fx_sqrt(radius * 2) + Q - 1) >> 16);
    int hits = 0;
    static const int off[] = {-1, 3, -3, 1};
    for (int j = 0; j < 4; j++) {
        int x = absolute(px + off[j] * 8192), y = absolute(py + (2 * j - 3) * 8192);
        int lo = 0, hi = n;
        while (hi - lo > 1) {
            int t = (lo + hi) / 2;
            if ((int64_t)y * chord_y(radius, n - t, n) > (int64_t)x * chord_y(radius, t, n))
                lo = t;
            else
                hi = t;
        }
        int x0 = chord_y(radius, n - lo, n), x1 = chord_y(radius, n - hi, n);
        int y0 = chord_y(radius, lo, n), y1 = chord_y(radius, hi, n);
        if ((int64_t)(x - x0) * (y1 - y0) + (int64_t)(y - y0) * (x0 - x1) <= 0) hits |= 1 << j;
    }
    return hits;
}
static colour dial(int ix, int iy, int n, int r, illumination sun) {
    int x = ratio(ix * Q + Q / 2 - n * Q / 2, r), y = ratio(iy * Q + Q / 2 - n * Q / 2, r);
    int d2 = times(x, x) + times(y, y);
    if (d2 > K(1100)) return (colour){0};
    int d = fx_sqrt(d2), t = angle(x, y);
    /* Intersect the ray from the offset gradient origin with the rim. */
    int ox = sun.live ? -times(sun.x, K(422)) : K(220);
    int oy = sun.live ? -times(sun.y, K(422)) : K(360);
    int u = x + ox, v = y + oy, dot = times(u, ox) + times(v, oy);
    int g = ratio(fx_sqrt(times(dot, dot) + times(K(822), times(u, u) + times(v, v))) - dot, K(822));
    static const int blues[] = {0x254560, 0x122a40, 0x08131e, 0x02060d};
    int bias = grain_bias(ix, iy, false);
    colour c = gradient(blues, 3, g, bias);
    if (d < K(940)) {
        int k = (t - Q * 3 / 4) * 490;
        int ray = (k + Q / 2) >> 16;
        int count = smaller(245, Q / larger(1, times(r, d) * 6 / 490));
        for (int l = ray - count; l <= ray + count; l++) {
            int dist = times(d, absolute(k - l * Q)) * 840LL / 65536;
            int amount = times(stroke(dist, K(1), r), edge(K(936) - d, r));
            c = blend(c, rgb24((l & 1) ? 0 : 0xb9deff), times(amount, (l & 1) ? 6168 : 2313));
        }
    }
    static const int copper[] = {0xf7d1a0, 0x703921, 0xffe7bd, 0x7f4127, 0xeeb983,
                                 0x604130, 0xeec397, 0x542717, 0xffdcb3, 0xf7d1a0};
    // The first harmonic of the nine copper stops peaks 0.023 turns
    // after their origin. Align it with the moving upper-left light.
    int origin = sun.live ? sun.phase + K(602) : 2295;
    colour metal = gradient(copper, 9, (t - origin) & 65535, bias);
    if (sun.live && d > K(770)) {
        int incidence = times(x, sun.x) + times(y, sun.y);
        metal = blend(metal, rgb24(0xffebca), times(K(520), limit(incidence)));
    }
    int px = ix * Q + Q / 2 - n * Q / 2, py = iy * Q + Q / 2 - n * Q / 2, dist = times(d, r);
    colour face = c;
    int mask = circle_coverage(px, py, r, dist), metal_mask = 0, black = 0;
    static const int rings[][2] = {{978, 46}, {1006, 6}, {951, 9}, {940, 5}, {790, 0}};
    for (int i = 0; i < 5; i++) {
        int radius = part(r, rings[i][0]), half = i == 4 ? r / 800 : part(r, rings[i][1]) / 2;
        if (absolute(dist - radius) > half + Q) continue;
        int bits =
            circle_coverage(px, py, radius + half, dist) & ~circle_coverage(px, py, radius - half, dist);
        if (i == 2)
            black = bits;
        else
            metal_mask |= bits;
    }
    metal_mask &= ~black;
    int m = __builtin_popcount(metal_mask), b = __builtin_popcount(black);
    int f = __builtin_popcount(mask & ~(metal_mask | black));
    int opacity = (m + b + f) * Q / 4;
    if (b + f) c = blend(c, rgb24(0x150d09), ratio(b, b + f));
    if (m) c = blend(c, metal, ratio(m, m + b + f));
    /* Resolve subpixel gaps between samples with the continuous
       radial coverage of thin rings. Keep the grain inside the rim. */
    if (absolute(dist - part(r, 790)) < r / 800 + Q) {
        int hair = stroke(d - K(790), Q / 800, r);
        c = blend(c, blend(face, metal, hair), Q / 5);
    }
    if (absolute(dist - part(r, 1009)) < Q) {
        opacity = mix(opacity, edge(K(1009) - d, r), Q / 7);
        if (!m) c = metal;
    }
    if (absolute(dist - part(r, 955)) < Q) {
        c = blend(c, blend(rgb24(0x150d09), metal, edge(d - K(955), r)), Q / 8);
    }
    // Integrate the moving copper bands by radial distance rather
    // than quantizing their coverage to four sample locations.
    if (sun.live && r >= 24 * Q) {
        if (absolute(dist - part(r, 790)) < r / 800 + Q) {
            int half = larger(Q / 800, ratio(K(360), r));
            c = blend(face, metal, times(K(740), stroke(d - K(790), half, r)));
        }
        if (d > K(985)) {
            int inner = edge(K(1001) - d, r);
            int outer = edge(K(1009) - d, r) - edge(K(1003) - d, r);
            opacity = limit(inner + outer);
            c = metal;
        }
    }
    if (d > K(750) && d < K(920)) {
        int tick = (((t + Q / 4) & 65535) * 60 + Q / 2) >> 16;
        int a = (tick * Q + 30) / 60;
        int sn = fx_sin(a), cs = fx_cos(a);
        int across = times(x, cs) + times(y, sn), along = times(x, sn) - times(y, cs);
        if (tick % 5) {
            int amt = rect(across, along - 57901, K(3), 1081, r);
            c = blend(c, rgb24(0xcbad8b), amt);
        } else {
            static const int gold[] = {0x965a39, 0xfff2d1, 0xdfae77};
            if (tick % 60 == 0) across += across < 0 ? K(26) : -K(26);
            int amt = rect(across, along - K(836), K(14), K(58), r);
            c = blend(c, gradient(gold, 2, ratio(across, K(30)) + Q / 2, 0), amt);
        }
    }
    return blend((colour){0}, c, opacity);
}

typedef struct {
    unsigned builds;
    int r, light;
    uint8_t pixels[];
} dial_cache;
typedef struct {
    size_t capacity;
    dial_cache *cache;
} clock_state;

static int diameter(int r) { return (part(r, 2240) + Q - 1) >> 16; }
size_t clock_bytes(unsigned w, unsigned h) {
    if (!w || !h || w > IM_SAVER_MAX_WIDTH || h > IM_SAVER_MAX_HEIGHT) return 0;
    int n = diameter(part(smaller(w, h) * Q, 262));
    return sizeof(clock_state) + sizeof(dial_cache) + 4 * n * n;
}
unsigned clock_dial_builds(const void *state) { return ((const clock_state *)state)->cache->builds; }

static colour sample_dial(const dial_cache *cache, int i, int j, int n, int r, illumination sun) {
    if (i < 0 || j < 0 || i >= n || j >= n) return (colour){0};
    return cache ? read_pixel(cache->pixels + 4 * (j * n + i)) : dial(i, j, n, r, sun);
}
static void place(const clock_face *f, int w, int h, uint8_t *out, dial_cache *cache, illumination sun) {
    int r = f->r, n = diameter(r);
    int key = sun.live ? sun.phase : -1;
    if (cache && (cache->r != r || cache->light != key)) {
        cache->light = key;
        cache->r = r;
        cache->builds++;
        for (int y = 0; y < n; y++)
            for (int x = 0; x < n; x++)
                write_pixel(cache->pixels + 4 * (y * n + x), dial(x, y, n, r, sun));
    }
    int left = f->x - n * Q / 2, top = f->y - n * Q / 2;
    int first = larger(0, left >> 16), last = smaller(w, (left >> 16) + n + 2);
    for (int y = larger(0, top >> 16); y < smaller(h, (top >> 16) + n + 2); y++) {
        int v = (y * Q - top + 2048) & ~4095, j = v >> 16;
        colour a = {0};
        for (int x = first; x < last; x++) {
            int u = (x * Q - left + 2048) & ~4095, i = u >> 16;
            if (x == first)
                a = blend(sample_dial(cache, i, j, n, r, sun), sample_dial(cache, i, j + 1, n, r, sun),
                          v & 65535);
            colour b = blend(sample_dial(cache, i + 1, j, n, r, sun),
                             sample_dial(cache, i + 1, j + 1, n, r, sun), v & 65535);
            colour c = blend(a, b, u & 65535);
            a = b;
            if (!c.a) continue;
            uint8_t *p = out + 4 * (y * w + x);
            int remain = 255 - c.a;
            p[0] = c.r + (p[0] * remain + 127) / 255;
            p[1] = c.g + (p[1] * remain + 127) / 255;
            p[2] = c.b + (p[2] * remain + 127) / 255;
        }
    }
}

static int width_of(const char *text, const letter *face, int size) {
    int units = 0;
    for (int i = 0; text[i]; i++)
        units += face[(unsigned char)text[i]].advance;
    return (int)((int64_t)units * size / 2048);
}
static void label(uint8_t *out, int w, int h, int x, int y, int size, const char *text, bool small, int ink) {
    const letter *face = small ? face600 : face300;
    int em = small ? 256 : 1024;
    int glyph_size = size;
    /* Selenium middle baseline, quarter-pixel glyph origins and
       pixel-aligned capitals. Integrate eight scan lines per pixel. */
    int left = x - width_of(text, face, size) / 2 + (small ? Q / 3 : 0),
        baseline = (y + times(size, 18080) + Q / 2) & ~65535;
    if (small && size >= Q)
        size = (int)(((int64_t)((times((size + Q / 2) & ~65535, K(700)) + Q / 2) >> 16) * Q * 10) / 7);
    for (int i = 0; text[i]; i++) {
        letter g = face[(unsigned char)text[i]];
        int origin = (left + 8192) & ~16383;
        int base = baseline;
        int fitted = size;
        if (!small && g.end > em / 100 && g.top < -em * 2 / 3) {
            int overshoot = (int64_t)g.end * size / em;
            base -= smaller(Q / 4, times(size, 250));
            /* Fit rounded digits to a one-pixel overshoot at text
               sizes, fading the hint out for large display type. */
            int hint = times(limit(2 * overshoot - 3 * Q), limit((256 * Q - size) / 64));
            int adjust = times(hint, overshoot - Q);
            fitted -= adjust * 3;
            base -= adjust;
        }
        int top = base + (int64_t)g.top * fitted / em, bottom = base + (int64_t)g.end * fitted / em;
        int begin = larger(0, (left - size / 8) >> 16), end = smaller(w, ((left + size * 9 / 8) >> 16) + 1);
        for (int row = larger(0, top >> 16); row < h && row * Q < bottom; row++) {
            int coverage[64];
            for (int start = begin; start < end; start += 64) {
                int count = smaller(64, end - start);
                for (int p = 0; p < count; p++)
                    coverage[p] = 0;
                for (int j = 0; j < 8; j++) {
                    int sy = (int)(((int64_t)(row * Q + 4096 + j * 8192 - base) * em) / fitted);
                    if (sy < g.top || sy >= g.end) continue;
                    int index = g.first + sy - g.top;
                    for (unsigned k = ink_rows[index]; k < ink_rows[index + 1]; k += 2) {
                        int a = origin + (int64_t)ink_edges[k] * glyph_size / (em * 16);
                        int b = origin + (int64_t)ink_edges[k + 1] * glyph_size / (em * 16);
                        for (int p = larger(start, a >> 16); p < start + count && p * Q < b; p++)
                            coverage[p - start] += smaller((p + 1) * Q, b) - larger(p * Q, a);
                    }
                }
                for (int p = 0; p < count; p++)
                    if (coverage[p]) {
                        int a = coverage[p] / 8;
                        /* Contrast correction for light text on a dark field. */
                        a += times(times(a, Q - a), small ? K(440) : K(200));
                        over(out + 4 * (row * w + start + p), rgb24(ink), a);
                    }
            }
        }
        left += (int64_t)g.advance * glyph_size / 2048;
    }
}

static int hand_distance(int x, int y, int length, int width) {
    int f = y > K(20) ? ratio(length - y, length - K(20)) : ratio(y + K(170), K(190));
    return smaller(smaller(length - y, y + K(170)), times(width, f) - absolute(x));
}

static void hand(const clock_face *p, int w, int h, uint8_t *out, int a, int length, int width, bool sweep,
                 illumination sun) {
    int sn = fx_sin(a), cs = fx_cos(a), r = p->r;
    colour dark = rgb24(0x804c30), light = rgb24(0xffeed0);
    colour left = blend(dark, light, (Q + fx_cos(a - sun.phase - Q / 8)) / 2);
    colour right = blend(dark, light, (Q + fx_cos(a - sun.phase + 3 * Q / 8)) / 2);
    int x0 = p->x - times(sn, r / 4), x1 = p->x + times(sn, r);
    int y0 = p->y + times(cs, r / 4), y1 = p->y - times(cs, r);
    int margin = r / 7 + Q;
    int first = larger(0, (smaller(x0, x1) - margin) >> 16),
        last = smaller(w, 1 + ((larger(x0, x1) + margin) >> 16));
    int shiftx = sweep ? K(14) : K(12), shifty = sweep ? K(30) : K(26);
    if (sun.live) {
        shiftx = -times(sun.x, sweep ? K(33) : K(29));
        shifty = -times(sun.y, sweep ? K(33) : K(29));
    }
    int du = times(shiftx, cs) + times(shifty, sn), dv = times(shiftx, sn) - times(shifty, cs);
    for (int y = larger(0, (smaller(y0, y1) - margin) >> 16);
         y < smaller(h, 1 + ((larger(y0, y1) + margin) >> 16)); y++) {
        int dy = ratio(y * Q + Q / 2 - p->y, r);
        for (int x = first; x < last; x++) {
            int dx = ratio(x * Q + Q / 2 - p->x, r);
            int u = times(dx, cs) + times(dy, sn), v = times(dx, sn) - times(dy, cs);
            if (absolute(u) > K(140)) continue;
            uint8_t *dst = out + 4 * (y * w + x);
            int d = sweep ? smaller(width - absolute(u - du), K(545) - absolute(v - dv - K(336)))
                          : hand_distance(u - du, v - dv, length, width);
            int shadow = limit(Q / 2 + times(d, sweep ? 20 * Q : 14 * Q));
            if (shadow) over(dst, rgb24(0), times(shadow, sweep ? K(180) : K(670)));
            if (sweep) {
                int cover = rect(u, v - K(336), width, K(545), r);
                cover = times(cover, K(925));
                over(dst, rgb24(0xff9451), cover);
                if (absolute(v + K(205)) < K(60)) {
                    int rad = fx_sqrt(times(u, u) + times(v + K(205), v + K(205)));
                    over(dst, rgb24(0xff9451), times(K(925), edge(K(32) - rad, r)));
                    over(dst, rgb24(0x112030), edge(K(18) - rad, r));
                }
            } else {
                /* Clip each facet to its own side of the centre line.
                   Their combined coverage vanishes at the tapered tip. */
                int span = hand_distance(0, v, length, width);
                if (span <= 0) continue;
                int l = edge(-u, r) - edge(-u - span, r);
                int hright = edge(u, r) - edge(u - span, r);
                /* Account for the longer central chord of a diagonal through a pixel. */
                int gain = times(ratio(Q, larger(absolute(sn), absolute(cs))) - Q, Q - l - hright);
                l += times(l, gain);
                hright += times(hright, gain);
                if (l + hright) {
                    over(dst, rgb24(0xc98a5c), l + hright);
                    over(dst, left, l);
                    over(dst, right, hright);
                }
            }
        }
    }
}

/* Map an entire civil date or use the English fixture. No untrusted
   index reaches a font table. Glyph indices above 127 are private. */
static bool local_date(const im_saver_config *cfg, char *out) {
    if (cfg->label_yyyymmdd != (uint32_t)cfg->year * 10000 + cfg->month * 100 + cfg->day) return false;
    bool letters = false, digits_seen = false;
    for (int i = 0; i < 24; i++) {
        unsigned c = cfg->date_label[i];
        if (!c) {
            out[i] = 0;
            return letters && digits_seen;
        }
        if (c >= 128) {
            unsigned k = 0;
            while (k < sizeof date_extra / sizeof *date_extra && date_extra[k] != c)
                k++;
            if (k == sizeof date_extra / sizeof *date_extra) return false;
            c = 128 + k;
        }
        if (!face600[c].advance) return false;
        letters |= c >= 'A';
        digits_seen |= c >= '0' && c <= '9';
        out[i] = (char)c;
    }
    return false;
}

static void glass(const clock_face *f, uint8_t *out, int w, int h, illumination sun) {
    // Broad off-axis reflection of a window in convex glass.
    int r = f->r;
    for (int y = larger(0, (f->y - r) >> 16); y < h && y * Q < f->y + r; y++) {
        int dy = ratio(y * Q + Q / 2 - f->y, r);
        for (int x = larger(0, (f->x - r) >> 16); x < w && x * Q < f->x + r; x++) {
            int dx = ratio(x * Q + Q / 2 - f->x, r);
            int rr = times(dx, dx) + times(dy, dy);
            if (rr >= K(888)) continue;
            int toward = times(dx, sun.x) + times(dy, sun.y);
            int arc = limit(3 * (toward + rr / 4 - K(330)));
            int amount = times(sun.reflection, times(arc, limit(10 * (K(888) - rr))));
            if (amount) over(out + 4 * (y * w + x), rgb24(0xd5eaff), amount);
        }
    }
}

static void draw(const im_saver_config *cfg, uint8_t *out, dial_cache *cache, bool wide, illumination sun) {
    clock_face f;
    if (!layout(cfg, &f, wide)) return;
    int w = cfg->width, h = cfg->height, r = f.r;
    field(&f, w, h, out);
    place(&f, w, h, out, cache, sun);
    char localized[24];
    const char *date = sun.live && local_date(cfg, localized) ? localized : f.date;
    int size = part(r, 133), span = width_of(date, face600, size);
    if (span > part(r, 1760)) size = times(size, ratio(part(r, 1760), span));
    colour figure = blend(rgb24(0), rgb24(0xfff0d5), sun.figures);
    int ink = (figure.r << 16) | (figure.g << 8) | figure.b;
    label(out, w, h, f.tx, f.ty - part(r, 314), size, date, true, 0xebcfab);
    label(out, w, h, f.tx, f.ty + part(r, 110), part(r, 590), f.time, false, ink);
    if (!cfg->hour_24)
        label(out, w, h, f.tx, f.ty + part(r, sun.live ? 463 : 535), part(r, sun.live ? 133 : 105), f.period,
              true, 0xfff0d5);
    hand(&f, w, h, out, f.hour, K(520), K(52), false, sun);
    hand(&f, w, h, out, f.minute, K(800), K(38), false, sun);
    hand(&f, w, h, out, f.second, K(881), K(4), true, sun);
    int m = part(r, 54) + Q;
    for (int y = larger(0, (f.y - m) >> 16); y < h && y * Q < f.y + m; y++)
        for (int x = larger(0, (f.x - m) >> 16); x < w && x * Q < f.x + m; x++) {
            int dx = ratio(x * Q + Q / 2 - f.x, r), dy = ratio(y * Q + Q / 2 - f.y, r);
            int d = fx_sqrt(times(dx, dx) + times(dy, dy));
            over(out + 4 * (y * w + x), rgb24(0xf4c391), edge(K(54) - d, r));
            over(out + 4 * (y * w + x), rgb24(0x10131b), edge(K(28) - d, r));
        }
    if (sun.reflection) glass(&f, out, w, h, sun);
    if (sun.exposure != Q) {
        for (int i = 0; i < w * h; i++)
            for (int channel = 0; channel < 3; channel++)
                out[i * 4 + channel] = times(out[i * 4 + channel], sun.exposure);
    }
}
static const illumination fixture = {.exposure = Q, .figures = Q};
void clock_live_render(const im_saver_config *cfg, uint8_t *pixels) {
    draw(cfg, pixels, NULL, 4 * cfg->width > 5 * cfg->height, clock_light(cfg));
}
void clock_render(const im_saver_config *cfg, uint8_t *pixels) {
    draw(cfg, pixels, NULL, 4 * cfg->width > 5 * cfg->height, fixture);
}
static bool init(void *state, size_t capacity, const im_saver_config *cfg) {
    clock_state *s = state;
    if (cfg->saver != IM_SAVER_CLOCK || capacity < clock_bytes(cfg->width, cfg->height)) return false;
    s->capacity = capacity;
    s->cache = (dial_cache *)(s + 1);
    s->cache->r = 0;
    s->cache->builds = 0;
    return true;
}
static void paint_with(const void *state, const im_saver_config *cfg, canvas target, unsigned display_w,
                       unsigned display_h, illumination sun) {
    const clock_state *s = state;
    if (cfg->use_test_pattern)
        im_engine_render(cfg, target.data);
    else
        draw(cfg, target.data, clock_bytes(cfg->width, cfg->height) <= s->capacity ? s->cache : NULL,
             4 * display_w > 5 * display_h, sun);
}
static void paint(const void *state, const im_saver_config *cfg, canvas target, unsigned w, unsigned h) {
    paint_with(state, cfg, target, w, h, fixture);
}
static void paint_live(const void *state, const im_saver_config *cfg, canvas target, unsigned w, unsigned h) {
    paint_with(state, cfg, target, w, h, clock_light(cfg));
}
static void idle(void *state) { (void)state; }
const saver_ops clock_ops = {sizeof(clock_state), _Alignof(clock_state), init, idle, paint, idle};
const saver_ops clock_live_ops = {sizeof(clock_state), _Alignof(clock_state), init, idle, paint_live, idle};
