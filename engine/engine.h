#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define IM_SAVER_MAX_WIDTH 7680u
#define IM_SAVER_MAX_HEIGHT 4320u
#define IM_SAVER_DEFAULT_SEED 12345u
#define IM_SAVER_DEFAULT_GLYPHFALL_COLOUR 0x248CFFu

typedef enum im_saver_id {
    IM_SAVER_SILK = 0,
    IM_SAVER_AURORA = 1,
    IM_SAVER_DRIFT = 2,
    IM_SAVER_STARFIELD = 3,
    IM_SAVER_GLYPHFALL = 4,
    IM_SAVER_CLOCK = 5,
    IM_SAVER_COUNT = 6
} im_saver_id;

typedef struct im_saver_config {
    im_saver_id saver;
    uint32_t seed;
    uint64_t time_ms;
    uint32_t width;
    uint32_t height;
    uint32_t colour_rgb;
    uint8_t hour_24; /* Settings flags accept only bytes 0 and 1. */
    uint16_t year;
    uint8_t month;
    uint8_t day;
    uint8_t hour;
    uint8_t minute;
    uint8_t second;
    uint8_t use_test_pattern;
    uint16_t millisecond; /* Fraction of wall-clock second, independent of time_ms. */
    /* Single-frame host storage, separate from config and pixels, aligned
       for uint64_t. Live painters use their own instance storage. */
    void *workspace;
    size_t workspace_bytes;
    /* Optional host date, uppercase UTF-16, NUL terminated. The day tag
       prevents an old label surviving midnight or a system clock edit. */
    uint32_t label_yyyymmdd;
    uint16_t date_label[24];
    uint8_t still_clock;
} im_saver_config;

int32_t engine_version(void);
bool im_engine_valid_date_time(uint16_t year, uint8_t month, uint8_t day,
                               uint8_t hour, uint8_t minute, uint8_t second);
bool im_engine_validate_config(const im_saver_config *cfg);
/* Before rendering, supply this many writable bytes in cfg->workspace.
   A zero result needs no storage. Nothing is retained across requests. */
size_t im_engine_workspace_bytes(const im_saver_config *cfg);
/* The tightly packed RGBA destination must be separate from cfg and workspace. */
bool im_engine_render(const im_saver_config *cfg, uint8_t *rgba_pixels);
