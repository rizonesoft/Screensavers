/* Standalone host probes linked with the ordinary engine objects. */
#include "glyphfall.h"
#include <stdlib.h>
#include <string.h>
#include <time.h>

static im_saver_config config(unsigned w, unsigned h, uint32_t colour) {
    return (im_saver_config){.saver = IM_SAVER_GLYPHFALL,
                             .width = w,
                             .height = h,
                             .colour_rgb = colour,
                             .year = 2026,
                             .month = 12,
                             .day = 20};
}

int cells(unsigned w, unsigned h, int rear, unsigned cols, unsigned rows, unsigned ms, unsigned colour, int *out) {
    im_saver_config cfg = config(w, h, colour);
    cfg.time_ms = ms;
    for (unsigned y = 0; y < rows; ++y) {
        for (unsigned x = 0; x < cols; ++x) {
            rain_cell c;
            if (!glyphfall_cell(&cfg, rear, x, y, &c)) return 0;
            *out++ = c.sign;
            *out++ = c.age;
            *out++ = c.span;
            *out++ = c.visible;
            *out++ = (int)c.head;
            *out++ = (int)c.turn;
            *out++ = c.tip;
            for (int k = 0; k < 3; ++k)
                *out++ = c.light[k];
        }
    }
    return 1;
}

int playback_at(unsigned w, unsigned h, unsigned ms, unsigned colour, uint8_t *pixels) {
    size_t bytes = glyphfall_bytes(w, h);
    if (!bytes || ms > 140000) return 0;
    im_saver_config cfg = config(w, h, colour);
    void *state = malloc(bytes);
    size_t n = 4 * w * h;
    uint8_t *tmp = malloc(n);
    saver s = {0};
    canvas scratch = {tmp, n, w, h}, target = {pixels, n, w, h};
    int ok = state && tmp && saver_init(&s, glyphfall_ops, state, bytes, cfg, 60);
    im_saver_config tiny = config(1, 1, colour);
    for (unsigned t = 0; t < ms && ok; t += 100)
        ok = saver_frame(&s, tiny, t * 1000, (canvas){pixels, 4, 1, 1}, scratch) != FRAME_INVALID;
    if (ok) ok = saver_frame(&s, cfg, ms * 1000, target, scratch) == FRAME_PAINTED;
    saver_end(&s);
    free(tmp);
    free(state);
    return ok;
}

int boundary(unsigned w, unsigned h, uint8_t *pixels) {
    im_saver_config cfg = config(w, h, 0xffffff);
    cfg.seed = UINT32_MAX;
    cfg.time_ms = UINT64_MAX;
    return im_engine_render(&cfg, pixels);
}

/* Same absolute times and sizes in the two measurements. The test also
   checks every output byte before allowing the next frame. */
int replay(unsigned w, unsigned h, unsigned n, uint8_t *out, double *ms) {
    im_saver_config cfg = config(w, h, IM_SAVER_DEFAULT_GLYPHFALL_COLOUR);
    size_t bytes = glyphfall_bytes(w, h), len = w * h * 4;
    void *state = malloc(bytes);
    uint8_t *tmp = malloc(len);
    saver s = {0};
    int ok = tmp && state && saver_init(&s, glyphfall_ops, state, bytes, cfg, 60);
    clock_t live = 0, full = 0;
    for (unsigned i = 0; i < n && ok; ++i) {
        uint64_t us = (1000000ULL * i + 59) / 60;
        uint8_t *data = out + i * len;
        memset(data, i & 255, len);
        clock_t start = clock();
        ok = saver_frame(&s, cfg, us, (canvas){data, len, w, h}, (canvas){tmp, len, w, h}) == FRAME_PAINTED;
        live += clock() - start;
        cfg.time_ms = us / 1000;
        start = clock();
        ok = ok && im_engine_render(&cfg, tmp);
        full += clock() - start;
        if (memcmp(data, tmp, len)) ok = 0;
    }
    ms[0] = 1000. * live / CLOCKS_PER_SEC;
    ms[1] = 1000. * full / CLOCKS_PER_SEC;
    free(tmp);
    saver_end(&s);
    free(state);
    return ok;
}
