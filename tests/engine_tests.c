/* Exits 0, or with the number of the first check that failed. */
#include <impossible/base.h>
#include "engine.h"

int im_main(void) {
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

    cfg.time_ms = 38000ULL;
    if (!im_engine_render(&cfg, buf_b)) return 8;
    if (memcmp(buf_a, buf_b, sizeof(buf_a)) == 0) return 9;

    cfg.width = 0u;
    if (im_engine_render(&cfg, buf_b)) return 10;

    return 0;
}
