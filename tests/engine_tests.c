/* Exits 0, or with the number of the first check that failed. */
#ifdef _WIN32
#include <impossible/base.h>
#else
#include <string.h>
#endif
#include "maths.h"
#include "noise.h"
#include "random.h"
#include "tables.h"
#include "engine.h"

/* Twice the midpoint of the enclosing integer bounds, see reference(). */
static int near(int32_t got, int64_t twice_midpoint) {
    int64_t delta = 2LL * got - twice_midpoint;
    return delta >= -8 && delta <= 8;
}

static int accurate(int32_t got, int32_t want) {
    int64_t delta = (int64_t)got * 16384 - want;
    return delta > -262144 && delta < 262144;
}

static int numeric_tests(void) {
    uint32_t state = 12345u;
    for (int i = 0; i < 2800; ++i)
        for (int j = 0; j < 6; ++j)
            if (rand_next(&state) != words[i][j]) return 11;

    uint32_t a = 0, b = UINT32_MAX;
    if (rand_next(&a) != 1013904223u || rand_next(&b) != 1012239698u ||
        rand_next(&a) != 1196435762u || rand_next(&b) != 806866057u) return 12;

    for (int i = 0; i < 1025; ++i) {
        const int64_t *r = maths[i];
        if (!near(fx_sin(r[0]), r[5])) return 13;
        if (!near(fx_cos(r[0]), r[6])) return 14;
        if (!near(fx_sqrt(r[1]), r[7])) return 15;
        if (!near(fx_exp(r[2]), r[8])) return 16;
        if (!near(fx_pow(r[3], r[4]), r[9])) return 17;
    }
    for (unsigned i = 0; i < sizeof powers / sizeof powers[0]; ++i) {
        if (!near(fx_pow(powers[i][0], powers[i][1]), powers[i][2])) return 31;
    }
    for (int i = 0; i < 10000; ++i) {
        const int32_t *r = samples[i];
        if (h1(r[0], r[1]) != (uint32_t)r[5]) return 18;
        uint32_t out[4];
        h3(r[0], r[1], r[2], r[3], r[4], out);
        for (int k = 0; k < 3; ++k)
            if (out[k] != (uint32_t)r[6+k]) return 19;
        h4(r[0], r[1], out);
        for (int k = 0; k < 4; ++k)
            if (out[k] != (uint32_t)r[9+k]) return 20;
        if (!accurate(vn(r[0], r[1]), r[13])) return 21;
        if (!accurate(fbm(r[0], r[1]), r[14])) return 22;
    }
    uint32_t invalid[3] = {1, 1, 1};
    h3(INT32_MIN, 1, 2, 0, 0, invalid);
    if (invalid[0] || invalid[1] || invalid[2]) return 23;
    invalid[0] = invalid[1] = invalid[2] = 1;
    h3(0, 0, 0, INT32_MIN, INT32_MAX, invalid);
    if (invalid[0] || invalid[1] || invalid[2]) return 24;
    if (fx_sqrt(INT32_MIN) || fx_pow(INT32_MIN, INT32_MAX) ||
        fx_pow(INT32_MAX, INT32_MIN) || fx_exp(INT32_MIN) || fx_exp(INT32_MAX)) return 25;
    return 0;
}

int school_tests(void);
int school_run(unsigned hours);
int host_tests(void);
int frame_tests(void);
int scene_tests(void);

int silk_tests(void);
int glyphfall_tests(void);
int clock_tests(void);
int starfield_tests(void);
int aurora_tests(void);
int drift_tests(void);

int im_main(void) {
#ifdef _WIN32
    if (im_has_argument(L"--school-hour")) return school_run(1);
#endif
    int error = numeric_tests();
    if (!error) error = school_tests();
    if (!error) error = host_tests();
    if (!error) error = frame_tests();
    if (!error) error = scene_tests();
    if (!error) error = silk_tests();
    if (!error) error = glyphfall_tests();
    if (!error) error = clock_tests();
    if (!error) error = starfield_tests();
    if (!error) error = aurora_tests();
    if (!error) error = drift_tests();
    if (error) return error;
    if (engine_version() != 0) return 1;
    if (!im_engine_valid_date_time(2024u, 2u, 29u, 23u, 59u, 59u)) return 2;
    if (im_engine_valid_date_time(2026u, 2u, 29u, 10u, 8u, 36u)) return 3;
    if (im_engine_valid_date_time(2026u, 13u, 1u, 0u, 0u, 0u)) return 4;

    im_saver_config cfg = {
        .saver = IM_SAVER_SILK,
        .seed = IM_SAVER_DEFAULT_SEED,
        .time_ms = 3000ULL,
        .width = 4u,
        .height = 3u,
        .colour_rgb = IM_SAVER_DEFAULT_GLYPHFALL_COLOUR,
        .hour_24 = true,
        .year = 2026u,
        .month = 12u,
        .day = 17u,
        .hour = 10u,
        .minute = 8u,
        .second = 36u
    };
    uint8_t buf_a[4u * 3u * 4u];
    uint8_t buf_b[4u * 3u * 4u];
    if (!im_engine_render(&cfg, buf_a)) return 5;
    if (!im_engine_render(&cfg, buf_b)) return 6;
    if (memcmp(buf_a, buf_b, sizeof(buf_a)) != 0) return 7;
    cfg.seed = UINT32_MAX;
    if (!im_engine_render(&cfg, buf_b) || memcmp(buf_a, buf_b, sizeof(buf_a))) return 174;
    cfg.seed = IM_SAVER_DEFAULT_SEED;

    cfg.time_ms = 38000ULL;
    if (!im_engine_render(&cfg, buf_b)) return 8;
    if (memcmp(buf_a, buf_b, sizeof(buf_a)) == 0) return 9;

    cfg.use_test_pattern = true;
    cfg.seed = UINT32_MAX;
    cfg.time_ms = UINT32_MAX;
    if (!im_engine_render(&cfg, buf_a)) return 26;
    cfg.time_ms = UINT64_MAX;
    if (!im_engine_render(&cfg, buf_b) || !memcmp(buf_a, buf_b, sizeof(buf_a))) return 27;
    cfg.width = IM_SAVER_MAX_WIDTH;
    cfg.height = IM_SAVER_MAX_HEIGHT;
    if (!im_engine_validate_config(&cfg)) return 28;
    cfg.height++;
    if (im_engine_validate_config(&cfg)) return 29;
    cfg.height = 1;
    cfg.width++;
    if (im_engine_validate_config(&cfg)) return 30;
    cfg.width = 0u;
    if (im_engine_render(&cfg, buf_b)) return 10;

    return 0;
}
