#include "starfield.h"
#include "scene.h"
#define CHECK(expr, code)                                                                                    \
    do {                                                                                                     \
        if (!(expr)) return code;                                                                            \
    } while (0)
static instance seeds[2][7001];
static uint8_t frames[4][257 * 137 * 4 + 2];
static bool equal(canvas a, canvas b) {
    for (unsigned i = 0; i < a.bytes; ++i)
        if (a.data[i] != b.data[i]) return false;
    return true;
}
int starfield_tests(void) {
    im_saver_config cfg = {.width = 257,
                           .height = 137,
                           .saver = IM_SAVER_STARFIELD,
                           .seed = 12345,
                           .year = 2026,
                           .month = 1,
                           .day = 1};
    saver a = {0}, b = {0};
    size_t size = starfield_ops.bytes;
    CHECK(size == 7000 * sizeof(instance) && !saver_init(&a, starfield_ops, seeds[0], size - 1, cfg, 60),
          221);
    seeds[0][7000].v[0] = 773;
    CHECK(saver_init(&a, starfield_ops, seeds[0], size, cfg, 60), 222);
    cfg.seed = UINT32_MAX;
    CHECK(saver_init(&b, starfield_ops, seeds[1], size, cfg, 60), 223);
    canvas output = {frames[0] + 1, 257 * 137 * 4, 257, 137}, scratch = output, ref = output, other = output;
    scratch.data = frames[1] + 1;
    ref.data = frames[2] + 1;
    other.data = frames[3] + 1;
    output.data[-1] = output.data[output.bytes] = 44;
    CHECK(saver_frame(&b, cfg, 0, other, scratch) == FRAME_PAINTED, 224);
    cfg.seed = 12345;
    CHECK(saver_frame(&a, cfg, 0, output, scratch) == FRAME_PAINTED && !equal(other, output), 225);
    CHECK(im_engine_render(&cfg, ref.data) && equal(output, ref), 226);
    cfg.use_test_pattern = 1;
    CHECK(im_engine_render(&cfg, ref.data) && !equal(output, ref), 227);
    cfg.time_ms = 50;
    CHECK(saver_frame(&a, cfg, 50000, output, scratch) == FRAME_PAINTED && im_engine_render(&cfg, ref.data) &&
              equal(output, ref),
          228);
    cfg.use_test_pattern = 0;
    CHECK(output.data[-1] == 44 && output.data[output.bytes] == 44, 229);
    cfg.width = ref.w = output.w = 127;
    cfg.height = ref.h = output.h = 73;
    output.bytes = ref.bytes = 127 * 73 * 4;
    cfg.time_ms = 150;
    CHECK(saver_frame(&a, cfg, 150000, output, scratch) == FRAME_PAINTED &&
              im_engine_render(&cfg, ref.data) && equal(output, ref),
          230);
    for (int i = 0; i < 12; ++i)
        saver_cost(&a, 30000);
    CHECK(a.level == 4 && saver_frame(&a, cfg, 200000, output, scratch) == FRAME_PAINTED, 231);
    cfg.time_ms = 200;
    cfg.width = 64;
    cfg.height = 37;
    canvas small = {other.data, 64 * 37 * 4, 64, 37};
    CHECK(im_engine_render(&cfg, other.data) && enlarge(ref, small) && equal(output, ref), 232);
    saver_end(&a);
    saver_end(&b);
    CHECK(!a.state && !b.state && seeds[0][7000].v[0] == 773, 233);
    /* A long near-layer streak at the minimum Q8 radius once overflowed
       the attenuation denominator before it could be clipped. */
    cfg.width = 5966;
    cfg.height = 1;
    cfg.seed = 2574182657u;
    cfg.time_ms = 0;
    CHECK(im_engine_render(&cfg, frames[0]), 236);
    CHECK(saver_init(&a, starfield_ops, seeds[0], size, cfg, 60), 237);
    canvas narrow = {frames[1], 5966 * 4, 5966, 1};
    CHECK(saver_frame(&a, cfg, 0, narrow, other) == FRAME_PAINTED &&
              equal(narrow, (canvas){frames[0], 5966 * 4, 5966, 1}),
          238);
    saver_end(&a);
    return 0;
}
