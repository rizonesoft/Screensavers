#include "drift.h"
#define CHECK(expr, code)                                                                                    \
    do {                                                                                                     \
        if (!(expr)) return code;                                                                            \
    } while (0)
static _Alignas(16) uint8_t seeds[2][36 * 1024 * 1024], work[36 * 1024 * 1024];
static uint8_t frames[4][257 * 137 * 4 + 2];
static bool equal(canvas a, canvas b) {
    for (unsigned i = 0; i < a.bytes; ++i)
        if (a.data[i] != b.data[i]) return false;
    return true;
}
int drift_tests(void) {
    im_saver_config cfg = {.width = 257,
                           .height = 137,
                           .saver = IM_SAVER_DRIFT,
                           .seed = 12345,
                           .year = 2026,
                           .month = 1,
                           .day = 1};
    saver a = {0}, b = {0};
    size_t size = drift_ops.bytes;
    size_t need = im_engine_workspace_bytes(&cfg);
    CHECK(need && need < sizeof work && !im_engine_render(&cfg, frames[0]), 236);
    cfg.workspace = work;
    cfg.workspace_bytes = need - 1;
    CHECK(!im_engine_render(&cfg, frames[0]), 237);
    cfg.workspace_bytes = need;
    cfg.workspace = work + 1;
    CHECK(!im_engine_render(&cfg, frames[0]), 238);
    cfg.workspace = work;
    CHECK(!im_engine_render(&cfg, work), 239);
    work[need] = 78;
    im_saver_config *overlap = (im_saver_config *)seeds[0];
    *overlap = cfg;
    CHECK(!im_engine_render(overlap, seeds[0]), 240);
    overlap->use_test_pattern = 1;
    CHECK(!im_engine_render(overlap, seeds[0] + 1), 240);
    CHECK(!im_engine_render(&cfg, (uint8_t *)(UINTPTR_MAX - 4)), 240);
    CHECK(size < sizeof seeds[0] && !saver_init(&a, drift_ops, seeds[0], size - 1, cfg, 60), 241);
    seeds[0][size] = 73;
    CHECK(saver_init(&a, drift_ops, seeds[0], size, cfg, 60), 242);
    cfg.seed = UINT32_MAX;
    CHECK(saver_init(&b, drift_ops, seeds[1], size, cfg, 30), 243);
    canvas output = {frames[0] + 1, 257 * 137 * 4, 257, 137}, scratch = output, ref = output, other = output;
    scratch.data = frames[1] + 1;
    ref.data = frames[2] + 1;
    other.data = frames[3] + 1;
    output.data[-1] = output.data[output.bytes] = 44;
    CHECK(saver_frame(&b, cfg, 0, other, scratch) == FRAME_PAINTED, 244);
    cfg.seed = 12345;
    CHECK(saver_frame(&a, cfg, 0, output, scratch) == FRAME_PAINTED && !equal(other, output), 245);
    CHECK(im_engine_render(&cfg, ref.data) && equal(output, ref), 246);
    cfg.use_test_pattern = 1;
    CHECK(im_engine_render(&cfg, ref.data) && !equal(output, ref), 247);
    cfg.time_ms = 50;
    CHECK(saver_frame(&a, cfg, 50000, output, scratch) == FRAME_PAINTED && im_engine_render(&cfg, ref.data) &&
              equal(output, ref),
          248);
    cfg.use_test_pattern = 0;
    CHECK(output.data[-1] == 44 && output.data[output.bytes] == 44, 249);
    cfg.width = ref.w = output.w = 127;
    cfg.height = ref.h = output.h = 73;
    output.bytes = ref.bytes = 127 * 73 * 4;
    cfg.time_ms = 150;
    canvas invalid = output;
    invalid.bytes--;
    CHECK(saver_frame(&a, cfg, 150000, invalid, scratch) == FRAME_INVALID && a.last_us == 50000, 235);
    CHECK(saver_frame(&a, cfg, 150000, output, scratch) == FRAME_PAINTED &&
              im_engine_render(&cfg, ref.data) && equal(output, ref),
          250);
    for (int i = 0; i < 12; ++i)
        saver_cost(&a, 30000);
    CHECK(a.level == 4 && saver_frame(&a, cfg, 200000, output, scratch) == FRAME_PAINTED, 251);
    cfg.time_ms = 200;
    cfg.width = 64;
    cfg.height = 37;
    canvas small = {other.data, 64 * 37 * 4, 64, 37};
    CHECK(im_engine_render(&cfg, other.data) && enlarge(ref, small) && !equal(output, ref), 252);
    drift_ops.paint(a.state, &cfg, small, 127, 73);
    CHECK(enlarge(ref, small) && equal(output, ref), 254);
    saver_end(&a);
    saver_end(&b);
    CHECK(!a.state && !b.state && seeds[0][size] == 73 && work[need] == 78, 253);
    return 0;
}
