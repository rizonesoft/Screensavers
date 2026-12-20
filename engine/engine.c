#include "drift.h"
#include "aurora.h"
#include "starfield.h"
#include "clock.h"
#include "glyphfall.h"
#include "silk.h"
#include "engine.h"
#include <stddef.h>

int32_t engine_version(void) {
    return 0;
}

static bool is_leap_year(uint16_t year) {
    if ((year % 400u) == 0u) return true;
    if ((year % 100u) == 0u) return false;
    return (year % 4u) == 0u;
}

bool im_engine_valid_date_time(uint16_t year, uint8_t month, uint8_t day,
                               uint8_t hour, uint8_t minute, uint8_t second) {
    static const uint8_t days_in_month[12] = {
        31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31
    };
    if (year < 1u || year > 9999u) return false;
    if (month < 1u || month > 12u) return false;
    uint8_t max_day = days_in_month[month - 1u];
    if (month == 2u && is_leap_year(year)) max_day = 29u;
    if (day < 1u || day > max_day) return false;
    if (hour > 23u || minute > 59u || second > 59u) return false;
    return true;
}

bool im_engine_validate_config(const im_saver_config *cfg) {
    if (cfg == NULL || cfg->millisecond > 999 || cfg->hour_24 > 1 || cfg->use_test_pattern > 1) return false;
    if ((unsigned)cfg->saver >= (unsigned)IM_SAVER_COUNT) return false;
    if (cfg->width < 1u || cfg->width > IM_SAVER_MAX_WIDTH) return false;
    if (cfg->height < 1u || cfg->height > IM_SAVER_MAX_HEIGHT) return false;
    if ((cfg->colour_rgb & 0xFF000000u) != 0u) return false;
    if (!im_engine_valid_date_time(cfg->year, cfg->month, cfg->day,
                                   cfg->hour, cfg->minute, cfg->second)) {
        return false;
    }
    return true;
}

static uint32_t mix32(uint32_t h, uint32_t v) {
    h ^= v;
    h *= 0x01000193u;
    return h;
}

/* Explicit deterministic reference-harness painter. No floats,
   no OS calls; every input field contributes to the output pixels. */
static bool render_test_pattern(const im_saver_config *cfg, uint8_t *rgba_pixels) {
    uint32_t h = 0x811c9dc5u;
    h = mix32(h, (uint32_t)cfg->saver);
    h = mix32(h, cfg->seed);
    h = mix32(h, (uint32_t)(cfg->time_ms & 0xFFFFFFFFu));
    h = mix32(h, (uint32_t)(cfg->time_ms >> 32));
    h = mix32(h, cfg->width);
    h = mix32(h, cfg->height);
    h = mix32(h, cfg->colour_rgb);
    h = mix32(h, cfg->hour_24 ? 1u : 0u);
    h = mix32(h, (uint32_t)cfg->year);
    h = mix32(h, (uint32_t)cfg->month);
    h = mix32(h, (uint32_t)cfg->day);
    h = mix32(h, (uint32_t)cfg->hour);
    h = mix32(h, (uint32_t)cfg->minute);
    h = mix32(h, (uint32_t)cfg->second);
    if (cfg->millisecond) h = mix32(h, cfg->millisecond);

    /* Finalize so every input bit (including high seed bits) affects all output channels. */
    h ^= h >> 16;
    h *= 0x85ebca6bu;
    h ^= h >> 13;
    h *= 0xc2b2ae35u;
    h ^= h >> 16;

    uint32_t hr = h & 0xFFu;
    uint32_t hg = (h >> 8) & 0xFFu;
    uint32_t hb = (h >> 16) & 0xFFu;

    size_t idx = 0;
    for (uint32_t y = 0; y < cfg->height; y++) {
        uint32_t y5 = y * 5u;
        uint32_t y11 = y * 11u;
        uint32_t y17 = y * 17u;
        for (uint32_t x = 0; x < cfg->width; x++) {
            rgba_pixels[idx + 0u] = (uint8_t)((x * 3u + y5 + hr) & 0xFFu);
            rgba_pixels[idx + 1u] = (uint8_t)((x * 7u + y11 + hg) & 0xFFu);
            rgba_pixels[idx + 2u] = (uint8_t)((x * 13u + y17 + hb) & 0xFFu);
            rgba_pixels[idx + 3u] = 0xFFu;
            idx += 4u;
        }
    }
    return true;
}

size_t im_engine_workspace_bytes(const im_saver_config *cfg) {
    if (cfg && cfg->saver == IM_SAVER_DRIFT && !cfg->use_test_pattern) return drift_bytes();
    return cfg && cfg->saver == IM_SAVER_AURORA && !cfg->use_test_pattern ? aurora_bytes() : 0;
}

bool im_engine_render(const im_saver_config *cfg, uint8_t *rgba_pixels) {
    if (!im_engine_validate_config(cfg) || rgba_pixels == NULL) return false;
    canvas output = {rgba_pixels, 4u * cfg->width * cfg->height, cfg->width, cfg->height};
    if (!canvas_valid(output) ||
        !canvas_disjoint(output, (canvas){(uint8_t *)cfg, sizeof *cfg, 0, 0})) return false;
    if (cfg->use_test_pattern) return render_test_pattern(cfg, rgba_pixels);
    switch (cfg->saver) {
        case IM_SAVER_SILK:
            silk_render(cfg,rgba_pixels);
            return true;
        case IM_SAVER_GLYPHFALL:
            glyphfall_render(cfg,rgba_pixels);
            return true;
        case IM_SAVER_CLOCK:
            clock_render(cfg, rgba_pixels);
            return true;
        case IM_SAVER_STARFIELD:
            starfield_render(cfg, rgba_pixels);
            return true;
        case IM_SAVER_AURORA:
            return aurora_render(cfg, rgba_pixels);
        case IM_SAVER_DRIFT:
            return drift_render(cfg, rgba_pixels);
        default:
            return false;
    }
}
