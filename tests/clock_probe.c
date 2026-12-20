/* The host checker inspects the actual layout and field without exposing
   instrumentation or a heap allocator in the engine. */
#include "clock.c"
#include <stdlib.h>
#include <string.h>

static im_saver_config config(int w, int h, uint64_t ms, int date, int wall, int twelve) {
    return (im_saver_config){.saver = IM_SAVER_CLOCK,
                             .width = w,
                             .height = h,
                             .time_ms = ms,
                             .seed = UINT32_MAX,
                             .year = date / 10000,
                             .month = date / 100 % 100,
                             .day = date % 100,
                             .hour = wall / 3600000,
                             .minute = wall / 60000 % 60,
                             .second = wall / 1000 % 60,
                             .millisecond = wall % 1000,
                             .hour_24 = !twelve};
}

int inspect(int w, int h, uint64_t ms, int date, int wall, int twelve, clock_face *p, int *widths) {
    im_saver_config cfg = config(w, h, ms, date, wall, twelve);
    if (!clock_layout(&cfg, p)) return 0;
    widths[0] = width_of(p->date, face600, part(p->r, 133));
    widths[1] = width_of(p->time, face300, part(p->r, 590));
    widths[2] = width_of(p->period, face600, part(p->r, 105));
    return 1;
}

int capture(int w, int h, uint64_t ms, int date, int wall, int twelve, uint8_t *out, int mode) {
    im_saver_config cfg = config(w, h, ms, date, wall, twelve);
    clock_face f;
    if (!clock_layout(&cfg, &f)) return 0;
    if (mode == 1)
        field(&f, w, h, out);
    else if (mode == 2) {
        size_t n = clock_bytes(w, h);
        unsigned char *memory = malloc(n + 1);
        if (!memory) return 0;
        memory[n] = 17;
        if (!clock_ops.init(memory, n, &cfg)) {
            free(memory);
            return 0;
        }
        clock_ops.paint(memory, &cfg, (canvas){out, 4 * w * h, w, h}, w, h);
        clock_ops.end(memory);
        int ok = memory[n] == 17;
        free(memory);
        return ok;
    } else
        return im_engine_render(&cfg, out);
    return 1;
}

int soak(int w, int h, unsigned *counts) {
    size_t bytes = clock_bytes(w, h);
    uint8_t *state = malloc(bytes), *pixels = malloc(4 * w * h);
    im_saver_config c = config(w, h, 0, 20261217, 36000000, 1);
    int ok = state && pixels && clock_ops.init(state, bytes, &c);
    if (ok) {
        for (int i = 0; i < 3600; i++) {
            c.time_ms = i * 1000;
            c.minute = i / 60;
            c.second = i % 60;
            clock_ops.paint(state, &c, (canvas){pixels, 4 * w * h, w, h}, w, h);
            for (int j = 0; j < w * h; j++) {
                const uint8_t *p = pixels + 4 * j;
                int luma = 54 * p[0] + 183 * p[1] + 19 * p[2];
                counts[j] += luma >= 230 * 256;
                counts[j + w * h] += luma >= 128 * 256;
            }
        }
        ok = clock_dial_builds(state) == 1;
        clock_ops.end(state);
    }
    free(pixels);
    free(state);
    return ok;
}

/* Compare the label region painted by the real live path against a
   background and an independent calendar's expected strings. */
int minutes(const char *date, const char *labels, int twelve) {
    enum { W = 320, H = 180 };
    im_saver_config cfg = config(W, H, 0, 20261217, 0, twelve);
    size_t n = clock_bytes(W, H);
    uint8_t *mem = malloc(n), *a = malloc(W * H * 4), *b = malloc(W * H * 4);
    int ok = mem && a && b && clock_ops.init(mem, n, &cfg);
    if (ok) {
        for (int i = 0; i < 1440 && ok; i++) {
            clock_face f;
            cfg.hour = i / 60;
            cfg.minute = i % 60;
            cfg.time_ms = i * 60000;
            if (!clock_layout(&cfg, &f)) {
                ok = 0;
                break;
            }
            clock_ops.paint(mem, &cfg, (canvas){a, 4 * W * H, W, H}, W, H);
            field(&f, W, H, b);
            label(b, W, H, f.tx, f.ty - part(f.r, 314), part(f.r, 133), date, true, 0xebcfab);
            label(b, W, H, f.tx, f.ty + part(f.r, 110), part(f.r, 590), labels + i * 9, false, 0xfff0d5);
            if (twelve)
                label(b, W, H, f.tx, f.ty + part(f.r, 535), part(f.r, 105), labels + i * 9 + 6, true,
                      0xfff0d5);
            int start = (f.tx - f.r) >> 16;
            int lit = 0;
            for (int y = 0; y < H; y++)
                for (int x = start; x < W; x++) {
                    int index = (y * W + x) * 4;
                    if (memcmp(a + index, b + index, 4)) ok = 0;
                    if (a[index] > 128) {
                        lit++;
                        if (x == start || x == W - 1 || y == 0 || y == H - 1 || x * Q > f.tx + f.r) ok = 0;
                    }
                }
            if (!lit) ok = 0;
        }
        clock_ops.end(mem);
    }
    free(a);
    free(b);
    free(mem);
    return ok;
}

void bias_range(int field, int *lo, int *hi) {
    *lo = Q;
    *hi = -Q;
    for (int y = 0; y < 256; y++)
        for (int x = 0; x < 256; x++) {
            int bias = grain_bias(x, y, field);
            *lo = smaller(*lo, bias);
            *hi = larger(*hi, bias);
        }
}

int scaled(int w, int h, unsigned char *dst) {
    im_saver_config cfg = config(w, h, 0, 20261217, 36516000, 0);
    size_t n = clock_bytes(w, h);
    unsigned char *state = malloc(n), *tmp = malloc(4 * w * h);
    canvas front = {dst, 4 * w * h, w, h}, scratch = {tmp, 4 * w * h, w, h};
    saver s = {0};
    int ok = tmp && state && saver_init(&s, clock_ops, state, n, cfg, 60) &&
             saver_frame(&s, cfg, 0, front, scratch) == FRAME_PAINTED;
    for (int i = 0; i < 3; i++)
        saver_cost(&s, 40000);
    ok = ok && saver_frame(&s, cfg, 20000, front, scratch) == FRAME_PAINTED && s.level == 1;
    saver_end(&s);
    free(state);
    free(tmp);
    return ok;
}

void digits_image(uint8_t *pixels, int semibold) {
    for (int i = 0; i < 10; ++i) {
        char value[2] = {(char)('0' + i), 0};
        label(pixels, 1000, 128, (50 + i * 100) * Q, 64 * Q, 96 * Q, value, semibold, 0xffffff);
    }
}

/* Use the same painter with one optical contribution removed at a
   time. Return layout and light so the host can check actual pixels. */
int live_clock(int w, int h, uint64_t ms, int wall, int mode, uint16_t *text, uint8_t *out, int *info) {
    im_saver_config cfg = config(w, h, ms, 20261217, wall, mode == 5);
    cfg.still_clock = mode == 4;
    cfg.label_yyyymmdd = mode == 6 ? 20261216 : 20261217;
    if (text) memcpy(cfg.date_label, text, sizeof cfg.date_label);
    clock_face f;
    if (!clock_layout(&cfg, &f)) return 0;
    illumination sun = clock_light(&cfg);
    if (mode == 1) sun.exposure = Q;
    if (mode == 2) sun.reflection = 0;
    if (mode == 3) sun.figures = Q;
    int data[] = {f.x, f.y, f.r, f.tx, f.ty, sun.x, sun.y, sun.exposure, sun.figures};
    memcpy(info, data, sizeof data);
    if (mode == 0 || mode >= 4)
        clock_live_render(&cfg, out);
    else
        draw(&cfg, out, NULL, 4 * w > 5 * h, sun);
    return 1;
}

void optical_sample(unsigned ms, uint8_t *pixels, int *ring) {
    im_saver_config cfg = config(256, 256, ms, 20261217, 36516000, 0);
    illumination sun = clock_light(&cfg);
    clock_face f = {.x = 128 * Q, .y = 128 * Q, .r = 112 * Q};
    memset(pixels, 120, 256 * 256 * 4);
    hand(&f, 256, 256, pixels, 0, K(800), K(38), false, sun);
    for (int j = 0; j < 128; j++) {
        int a = j * Q / 128;
        int x = 128 + times(fx_cos(a), 110), y = 128 + times(fx_sin(a), 110);
        colour c = dial(x, y, 257, f.r, sun);
        ring[j] = c.r + c.g + c.b;
    }
}
