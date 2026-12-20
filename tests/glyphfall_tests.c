#include "glyphfall.h"

#define CHECK(expr, code)                                                                                      \
    do {                                                                                                       \
        if (!(expr)) return code;                                                                              \
    } while (0)
#define WIDTH 112
#define HEIGHT 63
#define N (WIDTH * HEIGHT)
static _Alignas(16) uint8_t states[2][N * 17];
static uint8_t outputs[4][N * 4 + 2];

static canvas target(unsigned i, unsigned w, unsigned h) {
    outputs[i][0] = outputs[i][4 * w * h + 1] = 201;
    return (canvas){outputs[i] + 1, 4 * w * h, w, h};
}

static bool matches(canvas actual, im_saver_config cfg) {
    canvas ref = target(3, cfg.width, cfg.height);
    if (!im_engine_render(&cfg, ref.data)) return false;
    for (unsigned i = 0; i < ref.bytes; ++i)
        if (ref.data[i] != actual.data[i]) return false;
    return ref.data[-1] == 201 && ref.data[ref.bytes] == 201 && actual.data[-1] == 201 &&
           actual.data[actual.bytes] == 201;
}

int glyphfall_tests(void) {
    im_saver_config cfg = {.saver = IM_SAVER_GLYPHFALL,
                           .width = WIDTH,
                           .height = HEIGHT,
                           .year = 2026,
                           .month = 12,
                           .day = 17,
                           .colour_rgb = IM_SAVER_DEFAULT_GLYPHFALL_COLOUR};
    saver a = {0}, b = {0};
    size_t bytes = glyphfall_bytes(WIDTH, HEIGHT);
    CHECK(bytes > 0 && bytes < sizeof states[0] && !glyphfall_bytes(0, 1), 188);
    CHECK(!saver_init(&a, glyphfall_ops, states[0], bytes - 1, cfg, 60), 189);
    states[0][bytes] = 211;
    CHECK(saver_init(&a, glyphfall_ops, states[0], bytes, cfg, 60), 190);
    CHECK(saver_init(&b, glyphfall_ops, states[1], bytes, cfg, 60), 191);
    canvas scratch = target(2, WIDTH, HEIGHT);
    for (unsigned i = 0; i < 90; ++i) {
        uint64_t us = (i * 1000000ULL + 59) / 60;
        cfg.time_ms = us / 1000;
        cfg.width = i >= 40 && i < 62 ? 79 : WIDTH;
        cfg.height = i >= 40 && i < 62 ? 53 : HEIGHT;
        cfg.colour_rgb = i < 20 || i > 72 ? IM_SAVER_DEFAULT_GLYPHFALL_COLOUR
                         : i < 30         ? 0
                         : i < 45         ? 0xffffff
                                          : i * 174391;
        canvas output = target(i % 2, cfg.width, cfg.height);
        for (unsigned j = 0; j < output.bytes; ++j)
            output.data[j] = (uint8_t)(i + j);
        CHECK(saver_frame(&a, cfg, us, output, scratch) == FRAME_PAINTED && matches(output, cfg), 192);
        if (i % 4 == 0) {
            cfg.colour_rgb = 0x3ddc84;
            CHECK(saver_frame(&b, cfg, us, output, scratch) == FRAME_PAINTED && matches(output, cfg), 193);
        }
    }
    CHECK(states[0][bytes] == 211, 194);
    for (unsigned j = 0; j < 3; ++j)
        saver_cost(&a, 100000);
    canvas output = target(0, WIDTH, HEIGHT), reference = target(1, WIDTH, HEIGHT);
    CHECK(saver_frame(&a, cfg, 1500000, output, scratch) == FRAME_PAINTED && a.level == 1, 195);
    cfg.time_ms = 1500;
    cfg.width = (WIDTH * 85 + 99) / 100;
    cfg.height = (HEIGHT * 85 + 99) / 100;
    canvas small = target(3, cfg.width, cfg.height);
    CHECK(im_engine_render(&cfg, small.data) && enlarge(reference, small), 196);
    for (unsigned i = 0; i < output.bytes; ++i)
        CHECK(reference.data[i] == output.data[i], 197);
    saver_end(&a);
    saver_end(&b);
    rain_cell cell;
    /* Page uniform rounding puts 602 / unit just above 37. */
    cfg.width = 1024;
    cfg.height = 602;
    cfg.time_ms = 3000;
    CHECK(glyphfall_cell(&cfg, false, 0, 0, &cell) && cell.head == 52 && cell.age == 52, 200);
    cfg.time_ms = UINT64_MAX;
    CHECK(glyphfall_cell(&cfg, true, 0, 0, &cell) && cell.sign < 64 && cell.age >= 0, 198);
    cfg.colour_rgb = 0x1000000;
    output.data[0] = 71;
    CHECK(!im_engine_render(&cfg, output.data) && output.data[0] == 71 &&
              !glyphfall_cell(&cfg, false, 0, 0, &cell),
          199);
    return 0;
}
