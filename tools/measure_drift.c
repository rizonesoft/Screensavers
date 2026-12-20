/* Single-thread host measurement including the frame loop and enlargement.
   Link with the freestanding engine objects compiled at -O3. */
#define _POSIX_C_SOURCE 200809L
#include "drift.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static uint8_t pixels[1920 * 1080 * 4], reduced[sizeof pixels];
static int compare_cost(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }

static int64_t now_ns(clockid_t id) {
    struct timespec ts;
    if (clock_gettime(id, &ts)) exit(3);
    return ts.tv_sec * 1000000000LL + ts.tv_nsec;
}

static double median_us(const int *samples) { return ((int64_t)samples[59] + samples[60]) / 2.0; }
static int in_budget(const int *samples, unsigned hz) {
    return median_us(samples) <= (hz == 60 ? 16670.0 : 1000000.0 / hz);
}
int main(int argc, char **argv) {
    int boundary[120];
    for (int i = 0; i < 120; i++)
        boundary[i] = i < 60 ? 16666 : 16674;
    if (median_us(boundary) != 16670 || !in_budget(boundary, 60)) return 5;
    boundary[60]++;
    if (in_budget(boundary, 60)) return 5;
    saver s = {0};
    unsigned hz = argc > 1 ? (unsigned)atoi(argv[1]) : 60;
    if (hz < 1 || hz > 60) return 1;
    im_saver_config cfg = {.width = 1920,
                           .height = 1080,
                           .seed = IM_SAVER_DEFAULT_SEED,
                           .year = 2026,
                           .month = 1,
                           .day = 1,
                           .saver = IM_SAVER_DRIFT,
                           .colour_rgb = 0x248cff};
    void *state = malloc(drift_ops.bytes);
    int64_t cold = now_ns(CLOCK_MONOTONIC);
    if (!saver_init(&s, drift_ops, state, drift_ops.bytes, cfg, hz)) return 1;
    canvas full = {pixels, sizeof pixels, 1920, 1080}, scratch = {reduced, sizeof reduced, 1920, 1080};
    int costs[120], cpu[120];
    unsigned levels[5] = {0};
    uint32_t previous = 0;
    for (unsigned i = 0; i < 180; ++i) {
        int64_t start = now_ns(CLOCK_MONOTONIC);
        int64_t cpu_start = now_ns(CLOCK_THREAD_CPUTIME_ID);
        frame_result frame = saver_frame(&s, cfg, (i * 1000000ULL + hz - 1) / hz, full, scratch);
        if (frame != FRAME_PAINTED || s.elapsed_us != (i * 1000000ULL + hz - 1) / hz || s.level > 4) return 2;
        int64_t cpu_delta = now_ns(CLOCK_THREAD_CPUTIME_ID) - cpu_start;
        int us = (int)((now_ns(CLOCK_MONOTONIC) - start + 999) / 1000);
        if (!i) {
            cold = now_ns(CLOCK_MONOTONIC) - cold;
            printf("cold %lld us\n", (long long)(cold / 1000));
        }
        // Check motion after stopping the timer, including frames after scale changes.
        uint32_t sample = 0;
        for (size_t j = 0; j < sizeof pixels; j += 4096)
            sample = sample * 31u + pixels[j + 1];
        if (i && previous == sample) return 4;
        previous = sample;
        unsigned level = s.level;
        saver_cost(&s, us);
        if (s.level != level) printf("frame %u, %d us, level %u to %u\n", i, us, level, s.level);
        if (i >= 60) {
            costs[i - 60] = us;
            cpu[i - 60] = (int)((cpu_delta + 999) / 1000);
            ++levels[level];
        }
    }
    qsort(costs, 120, sizeof *costs, compare_cost);
    printf("1080p median %.1f us, p95 %d us, final level %u\n", median_us(costs), costs[114], s.level);
    qsort(cpu, 120, sizeof *cpu, compare_cost);
    printf("thread CPU median %.1f us, p95 %d us, measured frames by level %u %u %u %u %u\n", median_us(cpu),
           cpu[114], levels[0], levels[1], levels[2], levels[3], levels[4]);
    saver_end(&s);
    free(state);
    return cold > 100000000 || !in_budget(costs, hz);
}
