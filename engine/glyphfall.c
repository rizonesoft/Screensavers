#include "glyphfall.h"
#include "maths.h"
#include "random.h"
#include "scene_math.h"
#include "rain_tables.h"
#include "signs.h"

#define Q 65536
#define F(n) ((int)(((int64_t)(n) * Q + 500) / 1000))
static inline int scale16(int x, int y) {
    return (int)(((int64_t)x * y + 32768) >> 16);
}
static inline int low(int x, int y) {
    return x < y ? x : y;
}
static inline int high(int x, int y) {
    return x > y ? x : y;
}

typedef struct {
    int salt, rows, rgb[3], lod, blend;
    int64_t x_step, y_step, x0;
    extended time;
} rain;

/* The page rounds the uniform and the rear layer multiplication to
   24 significant bits. Keep their values in Q24, rounding ties to even.
   Cell heights are at least 4, so every step is an integer. */
static uint64_t cell_height(uint64_t n, uint64_t d) {
    uint64_t step = 1ULL << (40 - __builtin_clzll(n / d));
    uint64_t divisor = d * step;
    uint64_t q = n / divisor, twice = 2 * (n % divisor);
    return (q + (twice > divisor || (twice == divisor && (q & 1)))) * step;
}

static int layer_rows(unsigned h, unsigned numerator, unsigned denominator, bool rear) {
    uint64_t unit = cell_height((uint64_t)numerator << 24, denominator);
    if (rear) unit = cell_height(unit * 9395241, 1 << 24); /* nearest Q24 to 0.56 */
    uint64_t height = (uint64_t)h << 24;
    unsigned whole = (unsigned)(height / unit);
    if (!whole) return 1;
    /* A fraction up to half a shader step rounds back to the integer
       before ceil. Every integer here has an even significand. */
    return whole + (((height % unit) << (__builtin_clz(whole) - 7)) > unit);
}

static rain rain_layer(const im_saver_config *cfg, bool rear) {
    int numerator = low(cfg->width * 37, cfg->height * 26), denominator = 26 * 37;
    numerator = high(8 * denominator, numerator);
    int rows = layer_rows(cfg->height, numerator, denominator, rear);
    if (rear) {
        numerator *= 14;
        denominator *= 25;
    }
    rain r = {.salt = rear ? 7 : 1, .rows = rows, .time = seconds(cfg->time_ms)};
    for (int i = 0; i < 3; ++i)
        r.rgb[i] = linear[(cfg->colour_rgb >> (16 - 8 * i)) & 255];
    r.y_step = ((int64_t)denominator << 32) / numerator;
    r.x_step = r.y_step * 100 / 84;
    r.x0 = rear ? (1LL << 32) * 30000 / (56 * 84 * 10) : 0;
    uint64_t ratio = r.y_step * 128;
    while (ratio >= 2ULL << 32 && r.lod < 4) {
        ratio >>= 1;
        ++r.lod;
    }
    for (int bit = 15; bit >= 0; --bit) {
        ratio = (ratio >> 1) * (ratio >> 1) >> 30;
        if (ratio >= 2ULL << 32) {
            ratio >>= 1;
            r.blend |= 1 << bit;
        }
    }
    return r;
}

static void random4(int x, int y, real *v) {
    uint32_t words[4];
    h4(x, y, words);
    for (int i = 0; i < 4; ++i)
        v[i] = (real)words[i] << 16;
}

static rain_cell evaluate(const rain *l, int x, int y) {
    real a[4], b[4], grp[4], s[4];
    random4(x, l->salt, a);
    random4(x, l->salt + 31, b);
    int duration = l->rows + 23 + (int)(22 * a[3] >> 40);
    real speed = mul(6 * ONE + 8 * a[1], l->salt == 7 ? D(620) : ONE);
    extended phase = a[0] * duration + product(l->time, speed);
    uint64_t head = (uint64_t)(phase >> 40);
    int64_t r = (int64_t)head - y, cyc = r / duration - (r % duration < 0);
    int age = (int)(r - duration * cyc);
    random4((int)((uint64_t)cyc * 7 + l->salt), x, grp);
    random4(x + 17 * l->salt, y + 17 * l->salt, s);
    int span = 12 + (int)((mul(grp[3], D(730)) + mul(a[2], D(270))) * low(l->rows, 39) >> 40);
    int tip = (int)((phase & (ONE - 1)) >> 24), rem = (span - age) * Q - tip;
    real change = mul(b[0], s[1]);
    uint64_t turn = (uint64_t)(product(l->time + 9 * s[3], 9 * mul(mul(change, change), change)) >> 40);
    uint32_t pick[4];
    h4((int)(y + (uint64_t)cyc * 13 + l->salt), (int)(x * 3 + turn), pick);
    rain_cell c = {
        .head = head, .sign = (int)(pick[0] >> 18), .turn = turn, .tip = tip, .age = age, .span = span};
    if (rem < 0 || (age > 3 && s[2] < D(66))) return c;
    c.visible = true;
    int energy =
        (int)(mul(mul(D(780) + mul(D(220), b[1]), D(770) + mul(D(230), s[1])), D(720) + mul(D(280), grp[1])) >>
              24);
    int body = scale16(scale16(low(Q, rem / 5), energy), F(400) + scale16(F(600), fx_sqrt(rem / span)));
    int hot = age == 1 ? fx_exp(-tip * 7 / 2) : 0;
    int white = age == 1 ? F(300) + scale16(F(450), hot) : s[3] > D(950) ? F(160) : F(20);
    body = scale16(body, Q + scale16(F(1200), hot));
    for (int j = 0; j < 3; ++j) {
        int light = age == 0 ? F(930) + scale16(F(2170), l->rgb[j])
                             : scale16(l->rgb[j] + scale16(Q - l->rgb[j], white), body);
        c.light[j] = l->salt == 7 ? scale16(F(85), light) : light;
    }
    return c;
}

bool glyphfall_cell(const im_saver_config *cfg, bool rear, unsigned x, unsigned y, rain_cell *out) {
    if (!out || !im_engine_validate_config(cfg) || cfg->saver != IM_SAVER_GLYPHFALL || x > IM_SAVER_MAX_WIDTH ||
        y > IM_SAVER_MAX_HEIGHT)
        return false;
    rain l = rain_layer(cfg, rear);
    *out = evaluate(&l, x, y);
    return true;
}

static int texel(int level, int u, int v) {
    int side = 1024 >> level;
    u &= side - 1;
    v &= side - 1;
    int block = (1048576 - side * side) / 48 + (v >> 3) * (side >> 3) + (u >> 3);
    return sign_ink[64 * sign_tiles[block] + (v & 7) * 8 + (u & 7)];
}

static int sample(int level, int x, int y) {
    int u = (x >> (level + 6)) - 512, v = (y >> (level + 6)) - 512;
    int s = u >> 10, t = v >> 10, a = u & 1023, b = v & 1023;
    int top = texel(level, s, t) * (1024 - a) + texel(level, s + 1, t) * a;
    int bottom = texel(level, s, t + 1) * (1024 - a) + texel(level, s + 1, t + 1) * a;
    return ((1024 - b) * top + b * bottom + 2048) >> 12;
}

static int coverage(const rain *l, int k, unsigned x, unsigned y) {
    int u = (((k & 7) * Q + Q / 2) + ((int)(x >> 16) - Q / 2) * 84 / 102) * 128;
    int v = ((k >> 3) * Q + high(F(10), low(F(990), Q / 2 + ((int)(y >> 16) - Q / 2) * 100 / 102))) * 128;
    int a = sample(l->lod, u, v), b = sample(l->lod + 1, u, v);
    return (a + scale16(b - a, l->blend)) * 257 >> 8;
}

typedef struct {
    int c[3];
} light;
/* RGB channels occupy three 21-bit lanes. Q16 in the scene and Q13
   while adding 64 weighted samples, whose peak input is below 3.4. */
#define RGB_UNIT (1ULL | (1ULL << 21) | (1ULL << 42))
static uint64_t pack(light c) {
    return c.c[0] | ((uint64_t)c.c[1] << 21) | ((uint64_t)c.c[2] << 42);
}
static light unpack(uint64_t v) {
    return (light){{(int)(v & 2097151), (int)((v >> 21) & 2097151), (int)(v >> 42)}};
}

typedef struct {
    int key;
    rain_cell cell;
} slot;
typedef struct {
    rain layers[2];
    slot cells[2][16];
    uint64_t *hdr;
    uint8_t *lit;
    int w, h;
} source;

static light shade(source *src, int x, int y) {
    if (src->hdr) return unpack(src->hdr[y * src->w + x]);
    light c = {{13, 33, 105}};
    for (int i = 0; i < 2; ++i) {
        const rain *l = src->layers + i;
        int64_t u = l->x0 + ((2 * x + 1) * l->x_step >> 1), v = (2 * y + 1) * l->y_step >> 1;
        int col = (int)(u >> 32), row = (int)(v >> 32), key = row * 4096 + col + 1;
        slot *s = &src->cells[i][(row & 3) * 4 + (col & 3)];
        if (s->key != key) {
            s->key = key;
            s->cell = evaluate(l, col, row);
        }
        if (s->cell.visible) {
            int ink = coverage(l, s->cell.sign, (unsigned)u, (unsigned)v);
            for (int j = 0; j < 3; ++j)
                c.c[j] += scale16(ink, s->cell.light[j]);
        }
    }
    return c;
}

/* On singleton axes the pyramid occupies nearly one texel per pixel.
   Use a shared exponent in that case so every level fits in the target. */
typedef struct {
    uint8_t *data;
    int w, h;
    bool thin;
} plane;
static void store_pixel(plane p, int x, int y, uint64_t bits) {
    if (p.thin) {
        light c = unpack(bits);
        int peak = high(c.c[0], high(c.c[1], c.c[2]));
        int e = 23 - __builtin_clz((unsigned)peak | 511u);
        unsigned word = (unsigned)e << 27;
        for (int j = 0; j < 3; ++j)
            word |= (unsigned)(c.c[j] >> e) << (9 * j);
        __builtin_memcpy(p.data + 4 * (y * p.w + x), &word, 4);
    } else
        __builtin_memcpy(p.data + 8 * (y * p.w + x), &bits, 8);
}
static uint64_t fetch(plane p, int x, int y) {
    if (p.thin) {
        unsigned word;
        __builtin_memcpy(&word, p.data + 4 * (y * p.w + x), 4);
        light c;
        for (int j = 0; j < 3; ++j)
            c.c[j] = (int)(((word >> (9 * j)) & 511) << (word >> 27));
        return pack(c);
    }
    uint64_t bits;
    __builtin_memcpy(&bits, p.data + 8 * (y * p.w + x), 8);
    return bits;
}
static light get(plane p, int x, int y) {
    return unpack(fetch(p, x, y));
}

static inline int coord(int i, int in, int out) {
    return (int)(((2 * i + 1) * (int64_t)in * 32768) / out) - 32768;
}

static light filtered(source *src, plane p, int u, int v) {
    int x = high(0, low(u >> 16, p.w - 1)), y = high(0, low(v >> 16, p.h - 1));
    int right = high(0, low((u >> 16) + 1, p.w - 1)), bottom = high(0, low((v >> 16) + 1, p.h - 1));
    int a = u & 65535, b = v & 65535;
    light tl = src ? shade(src, x, y) : get(p, x, y);
    light tr = src ? shade(src, right, y) : get(p, right, y);
    light bl = src ? shade(src, x, bottom) : get(p, x, bottom);
    light br = src ? shade(src, right, bottom) : get(p, right, bottom);
    for (int j = 0; j < 3; ++j) {
        int l = tl.c[j] + scale16(bl.c[j] - tl.c[j], b);
        int r = tr.c[j] + scale16(br.c[j] - tr.c[j], b);
        tl.c[j] = l + scale16(r - l, a);
    }
    return tl;
}

static uint64_t linear_sum(const uint8_t *row, int dx) {
    uint64_t n;
    __builtin_memcpy(&n, row + dx * 8, 8);
    return (n >> 3) & (32767 * RGB_UNIT);
}

static uint64_t middle(const uint8_t *p) {
    return linear_sum(p, -2) + linear_sum(p, 3) + 3 * (linear_sum(p, -1) + linear_sum(p, 2)) +
           6 * (linear_sum(p, 0) + linear_sum(p, 1));
}

static uint64_t outer(const uint8_t *p) {
    return 2 * (linear_sum(p, -1) + linear_sum(p, 2)) + 3 * (linear_sum(p, 0) + linear_sum(p, 1));
}

static light box(plane in, int x, int y) {
    int pitch = in.w * 8;
    const uint8_t *p = in.data + 2 * y * pitch + 16 * x;
    uint64_t sum = middle(p) + middle(p + pitch) + outer(p - pitch) + outer(p + 2 * pitch) +
                   linear_sum(p - 2 * pitch, 0) + linear_sum(p - 2 * pitch, 1) + linear_sum(p + 3 * pitch, 0) +
                   linear_sum(p + 3 * pitch, 1);
    return unpack(sum);
}

/* At an exact 2:1 reduction each tap is centred on four texels. Combine
   those weights into six rows with a common denominator of 64. */
static light reduce2(source *src, plane in, int x, int y) {
    static const int weights[3][6] = {{0, 0, 1, 1, 0, 0}, {0, 2, 3, 3, 2, 0}, {1, 3, 6, 6, 3, 1}};
    uint64_t sum = 0;
    for (int j = 0; j < 6; ++j) {
        int d = low(j, 5 - j), row = high(0, low(2 * y + j - 2, in.h - 1));
        for (int i = 2 - d; i < 4 + d; ++i) {
            int col = high(0, low(2 * x + i - 2, in.w - 1));
            uint64_t c = src ? pack(shade(src, col, row)) : fetch(in, col, row);
            sum += weights[d][i] * ((c >> 3) & (32767 * RGB_UNIT));
        }
    }
    light result = unpack(sum);
    for (int j = 0; j < 3; ++j)
        result.c[j] *= 2;
    return result;
}

/* Interpolation and the separable 1:2:1 up filter share four texels
   along either axis. Preserve the weights for uneven pyramid levels. */
static light tent(light a, light b, light c, light d, int f) {
    for (int k = 0; k < 3; ++k)
        a.c[k] = (a.c[k] + 2 * b.c[k] + c.c[k] + scale16(c.c[k] + d.c[k] - a.c[k] - b.c[k], f) + 2) >> 2;
    return a;
}

static light vertical(plane in, int x, int v) {
    int y = v >> 16;
    return tent(get(in, x, high(y - 1, 0)), get(in, x, high(y, 0)), get(in, x, low(y + 1, in.h - 1)),
                get(in, x, low(y + 2, in.h - 1)), v & 65535);
}

static void spread(plane in, plane out) {
    for (int y = 0; y < out.h; ++y) {
        int v = coord(y, in.h, out.h), previous = -1;
        light a = vertical(in, 0, v), b = a, c = a, d = vertical(in, low(1, in.w - 1), v);
        for (int x = 0; x < out.w; ++x) {
            int u = coord(x, in.w, out.w), col = u >> 16;
            if (col != previous) {
                a = b;
                b = c;
                c = d;
                d = vertical(in, low(col + 2, in.w - 1), v);
                previous = col;
            }
            light add = tent(a, b, c, d, u & 65535), sum = get(out, x, y);
            for (int k = 0; k < 3; ++k)
                sum.c[k] += scale16(add.c[k], F(800));
            store_pixel(out, x, y, pack(sum));
        }
    }
}

static void bloom(source *src, plane in, plane out) {
    static const int dx[9] = {0, -1, 1, -1, 1, -2, 2, 0, 0}, dy[9] = {0, -1, -1, 1, 1, 0, 0, -2, 2};
    uint8_t *flags = src ? src->lit : NULL;
    if (flags) in.data = (uint8_t *)src->hdr;
    for (int y = 0; y < out.h; ++y) {
        int v = coord(y, in.h, out.h);
        for (int x = 0; x < out.w; ++x) {
            if (flags && !flags[y * out.w + x]) {
                store_pixel(out, x, y, 0);
                continue;
            }
            int u = coord(x, in.w, out.w);
            light sum = {{0}};
            if ((!src || flags) && x && y && x + 1 < out.w && y + 1 < out.h && in.w == 2 * out.w &&
                in.h == 2 * out.h) {
                sum = box(in, x, y);
                for (int j = 0; j < 3; ++j)
                    sum.c[j] *= 2;
            } else if (in.w == 2 * out.w && in.h == 2 * out.h)
                sum = reduce2(src, in, x, y);
            else
                for (int i = 0; i < 9; ++i) {
                    int a = dx[i], b = dy[i];
                    int weight = i == 0 ? 4 : i < 5 ? 2 : 1;
                    light c = filtered(src, in, u + a * Q, v + b * Q);
                    for (int j = 0; j < 3; ++j)
                        sum.c[j] += weight * c.c[j];
                }
            int factor = Q;
            if (src) {
                int peak = high(sum.c[0], high(sum.c[1], sum.c[2])) / 16;
                int t = low(Q, high(0, (peak - F(350)) * 100 / 115));
                factor = scale16(scale16(t, t), 3 * Q - 2 * t);
            }
            light c = {{0}};
            for (int j = 0; j < 3; ++j)
                c.c[j] += scale16((sum.c[j] + 8) / 16, factor);
            store_pixel(out, x, y, pack(c));
        }
    }
}

static light interpolate(plane p, int x, int v) {
    light a = get(p, x, high(0, v >> 16)), b = get(p, x, low(p.h - 1, (v >> 16) + 1));
    for (int j = 0; j < 3; ++j)
        a.c[j] += scale16(b.c[j] - a.c[j], v & 65535);
    return a;
}

static inline uint64_t vertical_quarter(plane p, int x, int y) {
    int j = (2 * y - 1) >> 2, f = (2 * y - 1) & 3;
    uint64_t a = (fetch(p, x, high(j, 0)) + 4 * RGB_UNIT) >> 3;
    uint64_t b = (fetch(p, x, low(p.h - 1, j + 1)) + 4 * RGB_UNIT) >> 3;
    return (a & (131071 * RGB_UNIT)) * (4 - f) + (b & (131071 * RGB_UNIT)) * f;
}

static inline uint8_t tone_map(int val, int n) {
    unsigned tone = val < 4096 ? grade[val] : bright[low(16384, (val + 16) >> 5)];
    return (tone + n) >> 8;
}

static void grade_pixel(light c, light glow, int strength, int exposure, int fx, int yy, int n, uint8_t *dst) {
    int scale = scale16(exposure, Q - scale16(F(420), scale16(fx, fx) + yy));
    for (int j = 0; j < 3; ++j) {
        int val = scale16(c.c[j] + scale16(strength, glow.c[j]), scale);
        dst[j] = tone_map(val, n);
    }
    dst[3] = 255;
}

static void composite(source *src, uint8_t *out, plane p, int strength, int exposure) {
    int w = src->w, h = src->h;
    uint64_t dx = ((1ULL << 47) + w - 1) / w;
    for (int y = h - 1; y >= 0; --y) {
        int v = coord(y, p.h, h);
        int fy = coord(y, 1, h), yy = scale16(fy, fy);
        uint32_t seed = (uint32_t)(h - 1 - y) * 25070368u + 156654016u;
        if (p.w * 2 == w && p.h * 2 == h) {
            uint64_t right = vertical_quarter(p, p.w - 1, y);
            for (int x = w - 2; x >= 0; x -= 2) {
                uint64_t centre = vertical_quarter(p, x / 2, y);
                uint64_t left = x ? vertical_quarter(p, x / 2 - 1, y) : centre;
                for (int i = 1; i >= 0; --i) {
                    uint64_t combined = 3 * centre + (i ? right : left);
                    light glow = unpack(((combined + RGB_UNIT) >> 1) & (1048575 * RGB_UNIT));
                    int n = (int)((uint64_t)((x + i) * 288237664u + seed) * 3472288u >> 40) & 255;
                    light c = src->hdr ? unpack(src->hdr[y * w + x + i]) : shade(src, x + i, y);
                    grade_pixel(c, glow, strength, exposure, (int)(((2 * (x + i) + 1) * dx) >> 32) - 32768, yy,
                                n, out + 4 * (y * w + x + i));
                }
                right = centre;
            }
        } else {
            int prev = p.w - 1;
            light left = interpolate(p, prev, v), right = left;
            for (int x = w - 1; x >= 0; --x) {
                int u = coord(x, p.w, w);
                if ((u >> 16) != prev) {
                    prev = u >> 16;
                    right = left;
                    left = prev < 0 ? right : interpolate(p, prev, v);
                }
                light glow;
                for (int j = 0; j < 3; ++j)
                    glow.c[j] = left.c[j] + scale16(right.c[j] - left.c[j], u & 65535);
                int n = (int)((uint64_t)(x * 288237664u + seed) * 3472288u >> 40) & 255;
                grade_pixel(shade(src, x, y), glow, strength, exposure, coord(x, 1, w), yy, n,
                            out + 4 * (y * w + x));
            }
        }
    }
}

static void render(source *src, uint8_t *out) {
    int w = src->w, h = src->h;
    int strength = (int)((finish[IM_SAVER_GLYPHFALL].strength + (1 << 23)) >> 24);
    int exposure = (int)((finish[IM_SAVER_GLYPHFALL].exposure + (1 << 23)) >> 24);
    uint8_t tiny[256];
    plane levels[6], from = {NULL, w, h, false};
    /* Below 64 pixels the minimum one-texel levels can outgrow
       the target, e.g. 17 eight-byte texels on a 2 by 16 canvas. */
    uint8_t *work = w * h < 64 ? tiny : out;
    int off = 0;
    bool thin = w == 1 || h == 1;
    for (int k = 0; k < 6; ++k) {
        plane p = {work + off, high(1, w >> (k + 1)), high(1, h >> (k + 1)), thin};
        levels[k] = p;
        bloom(k == 0 ? src : NULL, from, p);
        from = p;
        off += (thin ? 4 : 8) * p.w * p.h;
    }
    for (int k = 5; k > 0; --k)
        spread(levels[k], levels[k - 1]);
    /* Descending scan consumes the last half-resolution neighbour before
       its storage becomes a final output pixel. Clamp the first row. */
    composite(src, out, levels[0], strength, exposure);
}

static void prepare(source *s, const im_saver_config *cfg) {
    s->layers[0] = rain_layer(cfg, false);
    s->layers[1] = rain_layer(cfg, true);
    s->w = cfg->width;
    s->h = cfg->height;
    s->hdr = NULL;
    s->lit = NULL;
}

void glyphfall_render(const im_saver_config *cfg, uint8_t *out) {
    source src;
    prepare(&src, cfg);
    for (int i = 0; i < 2; ++i)
        for (int j = 0; j < 16; ++j)
            src.cells[i][j].key = 0;
    render(&src, out);
}

/* Keep the moving light separate from the shape. An unchanged sign
   still cools and contributes to its neighbours' bloom at each tick. */
typedef struct {
    int w, h;
    uint64_t hdr[];
} cache;

typedef struct {
    size_t capacity;
    cache *work;
} playback;

static int count_cells(const rain *l, int w, int h) {
    return (int)(((l->x0 + ((2 * w - 1) * l->x_step >> 1)) >> 32) + 1) *
           (int)((((2 * h - 1) * l->y_step >> 1) >> 32) + 1);
}

size_t glyphfall_bytes(unsigned w, unsigned h) {
    if (!w || !h || w > IM_SAVER_MAX_WIDTH || h > IM_SAVER_MAX_HEIGHT) return 0;
    im_saver_config cfg = {.width = w, .height = h};
    rain a = rain_layer(&cfg, false), b = rain_layer(&cfg, true);
    return sizeof(playback) + sizeof(cache) + w * h * (sizeof(uint64_t) + 2 * sizeof(uint16_t)) +
           count_cells(&a, w, h) + count_cells(&b, w, h);
}

static bool init(void *state, size_t capacity, const im_saver_config *cfg) {
    playback *s = state;
    if (cfg->saver != IM_SAVER_GLYPHFALL || capacity < glyphfall_bytes(cfg->width, cfg->height)) return false;
    s->capacity = capacity;
    s->work = (cache *)(s + 1);
    s->work->w = 0;
    return true;
}

/* Walk complete cells, clipping their final pixel to the canvas. */
static void illuminate(source *src, int k, uint16_t *ink, uint8_t *signs, bool valid) {
    const rain *l = src->layers + k;
    int w = src->w, h = src->h;
    for (int top = 0; top < h;) {
        int64_t v = (2 * top + 1) * l->y_step >> 1;
        int row = (int)(v >> 32), bottom = top + 1;
        while (bottom < h && ((2 * bottom + 1) * l->y_step >> 33) == row)
            ++bottom;
        for (int left = 0; left < w; ++signs) {
            int64_t u = l->x0 + ((2 * left + 1) * l->x_step >> 1);
            int col = (int)(u >> 32), right = left + 1;
            while (right < w && (l->x0 + ((2 * right + 1) * l->x_step >> 1)) >> 32 == col)
                ++right;
            rain_cell cell = evaluate(l, col, row);
            if (cell.visible && (!valid || *signs != cell.sign)) {
                for (int y = top; y < bottom; ++y) {
                    unsigned a = (unsigned)u, b = (unsigned)(v + (y - top) * l->y_step);
                    for (int x = left; x < right; ++x, a += (unsigned)l->x_step)
                        ink[y * w + x] = (uint16_t)coverage(l, cell.sign, a, b);
                }
            }
            *signs = cell.visible ? cell.sign : 255;
            /* A normalized filter of dark samples cannot cross 0.35.
               The two bounds plus the 0.0016 background stay below it.
               Include every neighbour reached by the six-texel kernel. */
            if (src->lit && cell.visible &&
                high(cell.light[0], high(cell.light[1], cell.light[2])) > (k ? F(85) : F(263))) {
                int start = high(0, left / 2 - 1), stop = low(w / 2, (right + 1) / 2 + 1);
                for (int y = high(0, top / 2 - 1); y < low(h / 2, (bottom + 1) / 2 + 1); ++y)
                    for (int x = start; x < stop; ++x)
                        src->lit[y * (w / 2) + x] = 1;
            }
            if (cell.visible || !k) {
                for (int y = top; y < bottom; ++y) {
                    for (int x = left; x < right; ++x) {
                        int i = y * w + x;
                        int alpha = cell.visible ? ink[i] : 0;
                        light c;
                        for (int j = 0; j < 3; ++j)
                            c.c[j] = scale16(alpha, cell.light[j]);
                        src->hdr[i] = pack(c) + (k ? src->hdr[i] : pack((light){{13, 33, 105}}));
                    }
                }
            }
            left = right;
        }
        top = bottom;
    }
}

static void paint(const void *state, const im_saver_config *cfg, canvas target,
                  unsigned display_w, unsigned display_h) {
    (void)display_w;
    (void)display_h;
    const playback *s = state;
    if (cfg->use_test_pattern || glyphfall_bytes(cfg->width, cfg->height) > s->capacity) {
        im_engine_render(cfg, target.data);
        return;
    }
    cache *work = s->work;
    source src;
    prepare(&src, cfg);
    src.hdr = work->hdr;
    int n = src.w * src.h;
    uint16_t *ink = (uint16_t *)(work->hdr + n);
    uint8_t *signs = (uint8_t *)(ink + 2 * n);
    if (!(src.w % 2 || src.h % 2) && n >= 32) {
        src.lit = target.data + 2 * n;
        for (int i = 0; i < n / 4; ++i)
            src.lit[i] = 0;
    }
    bool valid = work->w == src.w && work->h == src.h;
    illuminate(&src, 0, ink, signs, valid);
    illuminate(&src, 1, ink + n, signs + count_cells(&src.layers[0], src.w, src.h), valid);
    work->w = src.w;
    work->h = src.h;
    render(&src, target.data);
}

static void idle(void *state) {
    (void)state;
}
const saver_ops glyphfall_ops = {sizeof(playback), _Alignof(playback), init, idle, paint, idle};
