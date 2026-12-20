/* Sanitizer smoke test: draws frames of every saver through the public engine
   entry points, built with the host C library so AddressSanitizer and
   UndefinedBehaviorSanitizer can watch every read and write. CI builds it with
   tools/sanitizer_smoke.sh; any crash or sanitizer report fails the check. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "engine.h"

static const char *const NAMES[IM_SAVER_COUNT] = {
    "silk", "aurora", "drift", "starfield", "glyphfall", "clock",
};

static int draw(im_saver_id saver, uint64_t time_ms, uint32_t width, uint32_t height) {
    im_saver_config cfg;
    memset(&cfg, 0, sizeof cfg);
    cfg.saver = saver;
    cfg.seed = IM_SAVER_DEFAULT_SEED;
    cfg.time_ms = time_ms;
    cfg.width = width;
    cfg.height = height;
    cfg.colour_rgb = IM_SAVER_DEFAULT_GLYPHFALL_COLOUR;
    cfg.hour_24 = 1;
    cfg.year = 2026;
    cfg.month = 12;
    cfg.day = 21;
    cfg.hour = 10;
    cfg.minute = 9;
    cfg.second = 30;
    if (!im_engine_validate_config(&cfg)) {
        fprintf(stderr, "%s: config refused at %llu ms\n", NAMES[saver], (unsigned long long)time_ms);
        return 1;
    }
    size_t need = im_engine_workspace_bytes(&cfg);
    /* Exact-size buffers, so an overrun lands in the sanitizer's red zone. */
    void *workspace = need ? malloc(need) : NULL;
    uint8_t *pixels = malloc((size_t)width * height * 4u);
    if ((need && workspace == NULL) || pixels == NULL) {
        fprintf(stderr, "%s: out of memory\n", NAMES[saver]);
        return 1;
    }
    cfg.workspace = workspace;
    cfg.workspace_bytes = need;
    bool ok = im_engine_render(&cfg, pixels);
    free(pixels);
    free(workspace);
    if (!ok) {
        fprintf(stderr, "%s: render failed at %llu ms, %ux%u\n", NAMES[saver],
                (unsigned long long)time_ms, width, height);
        return 1;
    }
    printf("%s %ux%u at %llu ms: drawn\n", NAMES[saver], width, height, (unsigned long long)time_ms);
    return 0;
}

int main(void) {
    static const uint64_t times[] = {0u, 16u, 5000u};
    int failed = 0;
    for (int s = 0; s < IM_SAVER_COUNT; s++) {
        for (size_t t = 0; t < sizeof times / sizeof times[0]; t++) {
            failed |= draw((im_saver_id)s, times[t], 320u, 180u);
        }
        failed |= draw((im_saver_id)s, 1000u, 97u, 61u); /* odd size: edge rows and columns */
    }
    return failed;
}
