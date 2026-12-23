/* The film of site/film.mjs from a native build of the same sources: site_native <saver> <seed> <width> <height> <frames> <rate> <colour> <24 hours>
   With 0 frames it draws the one picture of site/stills.mjs, at the moment <rate> in milliseconds. */
#include "../src/host.h"
#include <impossible/base.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

void *im_alloc(size_t bytes) { return calloc(1, bytes); }
void im_free(void *memory) { free(memory); }

static void wall(im_saver_config *cfg, double ms) {
    double now = 36000 + ms;
    cfg->year = 2026;
    cfg->month = 12;
    cfg->day = 17;
    cfg->hour = 10;
    cfg->minute = (uint8_t)(8 + floor(now / 60000));
    cfg->second = (uint8_t)((unsigned)floor(now / 1000) % 60);
    cfg->millisecond = (uint16_t)((unsigned)floor(ms) % 1000);
}

int main(int count, char **given) {
    unsigned a[8];
    if (count != 9) return 2;
    for (int i = 0; i < 8; ++i) a[i] = (unsigned)strtoul(given[i + 1], nullptr, 10);
    im_saver_config cfg = {.saver = (im_saver_id)a[0], .seed = a[1], .width = a[2], .height = a[3], .colour_rgb = a[6], .hour_24 = a[7] != 0};
    size_t bytes = (size_t)a[2] * a[3] * 4;
    wall(&cfg, 0);
    if (!a[4]) {
        cfg.time_ms = a[5];
        cfg.workspace_bytes = im_engine_workspace_bytes(&cfg);
        cfg.workspace = im_alloc(cfg.workspace_bytes + 1);
        uint8_t *picture = im_alloc(bytes);
        return !(im_engine_render(&cfg, picture) && fwrite(picture, 1, bytes, stdout) == bytes);
    }
    static player shown;
    if (!player_open(&shown, cfg, 60)) return 3;
    for (unsigned i = 0; i < a[4]; ++i) {
        double ms = i * 1000.0 / a[5];
        wall(&cfg, ms);
        if (player_tick(&shown, cfg, (uint64_t)floor(ms * 1000)) == FRAME_INVALID) return 4;
        if (fwrite(shown.output.data, 1, bytes, stdout) != bytes) return 5;
    }
    return 0;
}
