#include "clock.h"
#include "clock_light.h"
#define CHECK(test, code)                                                                                    \
    do {                                                                                                     \
        if (!(test)) return code;                                                                            \
    } while (0)
static _Alignas(16) uint8_t states[2][64000];
static uint8_t images[3][192 * 144 * 4 + 2];
static bool eq(const char *a, const char *b) {
    for (int i = 0; i < 16; i++) {
        if (a[i] != b[i]) return false;
        if (!a[i]) return true;
    }
    return false;
}
static bool same(canvas a, canvas b) {
    for (unsigned i = 0; i < a.bytes; i++)
        if (a.data[i] != b.data[i]) return false;
    return true;
}
int clock_tests(void) {
    im_saver_config c = {.saver = IM_SAVER_CLOCK,
                         .width = 192,
                         .height = 144,
                         .year = 2024,
                         .month = 2,
                         .day = 29,
                         .hour = 23,
                         .minute = 59,
                         .second = 59,
                         .millisecond = 999,
                         .seed = UINT32_MAX};
    clock_face f;
    CHECK(clock_layout(&c, &f) && eq(f.date, "THU 29 FEB") && eq(f.time, "11:59") && eq(f.period, "PM") &&
              f.second >= 65534,
          201);
    c.month = 9;
    c.day = 1;
    CHECK(clock_layout(&c, &f) && eq(f.date, "SUN 1 SEPT"), 202);
    size_t size = clock_bytes(192, 144);
    saver a = {0}, b = {0};
    CHECK(size < sizeof states[0] && !clock_bytes(0, 144) && !clock_bytes(7681, 1), 203);
    CHECK(!saver_init(&a, clock_ops, states[0], size - 1, c, 60), 204);
    states[0][size] = 99;
    CHECK(saver_init(&a, clock_ops, states[0], size, c, 60) &&
              saver_init(&b, clock_ops, states[1], size, c, 60),
          205);
    canvas front = {images[0] + 1, 192 * 144 * 4, 192, 144},
           scratch = {images[1] + 1, 192 * 144 * 4, 192, 144}, ref = {images[2] + 1, 192 * 144 * 4, 192, 144};
    front.data[-1] = front.data[front.bytes] = 39;
    c.millisecond = 1000;
    CHECK(!im_engine_render(&c, front.data) && !front.data[0] && !clock_layout(&c, &f) &&
              saver_frame(&a, c, 0, front, scratch) == FRAME_INVALID,
          206);
    c.millisecond = 999;
    CHECK(saver_frame(&a, c, 0, front, scratch) == FRAME_PAINTED && clock_dial_builds(a.state) == 1, 207);
    CHECK(im_engine_render(&c, ref.data) && same(front, ref), 208);
    c.millisecond = 0;
    c.second = 0;
    c.hour = 0;
    c.minute = 0;
    c.hour_24 = true;
    c.year = 2027;
    c.month = 1;
    c.day = 1;
    CHECK(clock_layout(&c, &f) && eq(f.date, "FRI 1 JAN") && eq(f.time, "00:00") && !f.period[0] && !f.second,
          209);
    CHECK(saver_frame(&a, c, 86400000000ULL, front, scratch) == FRAME_PAINTED &&
              clock_dial_builds(a.state) == 1,
          210);
    CHECK(!same(front, ref) && im_engine_render(&c, ref.data) && same(front, ref), 211);
    CHECK(clock_dial_builds(b.state) == 0 && saver_frame(&b, c, 0, front, scratch) == FRAME_PAINTED &&
              same(front, ref),
          212);
    c.width = front.w = 150;
    CHECK(saver_frame(&a, c, 86400020000ULL, front, scratch) == FRAME_PAINTED &&
              clock_dial_builds(a.state) == 2,
          213);
    c.time_ms = 20;
    CHECK(im_engine_render(&c, ref.data), 214);
    for (unsigned i = 0; i < 4 * 150 * 144; i++)
        CHECK(front.data[i] == ref.data[i], 215);
    for (int i = 0; i < 3; i++)
        saver_cost(&a, 40000);
    CHECK(saver_frame(&a, c, 86400040000ULL, front, scratch) == FRAME_PAINTED &&
              clock_dial_builds(a.state) == 3,
          216);
    CHECK(clock_dial_builds(b.state) == 1 && states[0][size] == 99 && front.data[-1] == 39 &&
              front.data[front.bytes] == 39,
          217);
    saver_end(&a);
    saver_end(&b);
    CHECK(saver_init(&a, clock_ops, states[0], size, c, 60) && clock_dial_builds(a.state) == 0, 218);
    saver_end(&a);
    c.width = 192;
    c.use_test_pattern = true;
    CHECK(im_engine_render(&c, front.data), 219);
    c.millisecond = 1;
    CHECK(im_engine_render(&c, ref.data) && !same(front, ref), 220);
    for (int i = 2; i <= 255; i++) {
        c.use_test_pattern = 0;
        *(uint8_t *)&c.hour_24 = (uint8_t)i;
        CHECK(!im_engine_validate_config(&c), 221);
        c.hour_24 = true;
        *(uint8_t *)&c.use_test_pattern = (uint8_t)i;
        CHECK(!im_engine_validate_config(&c), 222);
    }
    c.use_test_pattern = 0;
    c.hour = 12;
    front.w = 192;
    c.time_ms = 0;
    CHECK(saver_init(&a, clock_live_ops, states[0], size, c, 60) &&
              saver_init(&b, clock_live_ops, states[1], size, c, 60),
          223);
    for (unsigned i = 0; i < 100; i++) {
        c.time_ms = i * 36000;
        c.width = front.w = ref.w = i == 50 ? 150 : 192;
        a.ops.paint(a.state, &c, front, c.width, c.height);
        clock_live_render(&c, ref.data);
        for (unsigned j = 0; j < c.width * c.height * 4; j++)
            CHECK(front.data[j] == ref.data[j], 224);
        b.ops.paint(b.state, &c, scratch, c.width, c.height);
        a.ops.paint(a.state, &c, front, c.width, c.height);
        CHECK(clock_dial_builds(a.state) == i + 1 && clock_dial_builds(b.state) == i + 1, 225);
    }
    c.still_clock = 1;
    c.time_ms = 0;
    CHECK(clock_light(&c).exposure == 65536, 226);
    c.hour = 0;
    clock_live_render(&c, front.data);
    CHECK(clock_light(&c).exposure == 32768, 226);
    for (unsigned i = 0; i < front.bytes; i++)
        CHECK(i % 4 == 3 ? front.data[i] == 255 : front.data[i] <= 128, 226);
    c.label_yyyymmdd = 20270101;
    for (unsigned i = 0; i < 24; i++)
        c.date_label[i] = 'X';
    clock_live_render(&c, ref.data);
    CHECK(same(front, ref), 227);
    c.date_label[0] = 0xd800;
    c.date_label[1] = 0;
    clock_live_render(&c, ref.data);
    CHECK(same(front, ref) && states[0][size] == 99, 228);
    saver_end(&a);
    saver_end(&b);
    return 0;
}
