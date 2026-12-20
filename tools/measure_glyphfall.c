/* Single-thread host measurement including the frame loop and enlargement.
   Link with the freestanding engine objects compiled at -O3. */
#define _POSIX_C_SOURCE 200809L
#include "glyphfall.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static uint8_t pixels[1920 * 1080 * 4], reduced[sizeof pixels];
static int compare_cost(const void *a, const void *b) {
    return *(const int *)a - *(const int *)b;
}

static int64_t elapsed_ns(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts)) exit(3);
    return ts.tv_sec * 1000000000LL + ts.tv_nsec;
}

int main(int argc, char **argv) {
    saver s = {0};
    unsigned hz = argc > 1 ? (unsigned)atoi(argv[1]) : 60;
    if (hz < 1 || hz > 60) return 1;
    im_saver_config cfg = {.width = 1920,
                           .height = 1080,
                           .year = 2026,
                           .month = 1,
                           .day = 1,
                           .saver = IM_SAVER_GLYPHFALL,
                           .colour_rgb = 0x248cff};
    void *state = malloc(glyphfall_bytes(1920, 1080));
    if (!saver_init(&s, glyphfall_ops, state, glyphfall_bytes(1920, 1080), cfg, hz)) return 1;
    canvas full = {pixels, sizeof pixels, 1920, 1080}, scratch = {reduced, sizeof reduced, 1920, 1080};
    int costs[61];
    for (unsigned i = 0; i < 90; ++i) {
        int64_t start = elapsed_ns();
        frame_result frame = saver_frame(&s, cfg, (i * 1000000ULL + hz - 1) / hz, full, scratch);
        if (frame != FRAME_PAINTED) return 2;
        int us = (int)((elapsed_ns() - start + 999) / 1000);
        unsigned level = s.level;
        saver_cost(&s, us);
        if (s.level != level) printf("frame %u, %d us, level %u to %u\n", i, us, level, s.level);
        if (i >= 29) costs[i - 29] = us;
    }
    qsort(costs, 61, sizeof *costs, compare_cost);
    printf("1080p median %d us, p95 %d us, final level %u\n", costs[30], costs[57], s.level);
    saver_end(&s);
    free(state);
    return costs[30] >= 1000000 / (int)hz;
}
