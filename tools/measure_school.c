/* Host-only driver. Link against the same freestanding engine objects
   and tests/school_tests.c used by engine-tests.exe. */
#define _POSIX_C_SOURCE 200809L
#include "school.h"
#include <time.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int school_tests(void);
int school_run(unsigned hours);
int school_assembly(void);
static population p;
static scene_seeds streams;
static school_grid g;
static int64_t cpu(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_THREAD_CPUTIME_ID, &ts)) exit(5);
    return ts.tv_sec * 1000000000LL + ts.tv_nsec;
}
static int compare(const void *a, const void *b) {
    int64_t x = *(const int64_t *)a, y = *(const int64_t *)b;
    return (x > y) - (x < y);
}
static bool within(int64_t *samples) {
    qsort(samples, 21, sizeof(*samples), compare);
    return samples[10] < 500000LL * 120;
}
static int measure(int count) {
    int64_t samples[21];
    for (int i = 0; i < 21; i++)
        samples[i] = 500000LL * 120;
    if (within(samples)) return 1;
    for (int i = 0; i < 300; i++)
        school_step(&p, &g, &streams);
    for (int i = 0; i < 21; i++) {
        int64_t start = cpu();
        for (int j = 0; j < 120; j++)
            school_step(&p, &g, &streams);
        samples[i] = cpu() - start;
    }
    bool ok = within(samples);
    printf("%d fish, median %.3f us per step over 21 batches of 120\n", count, samples[10] / 120000.);
    return !ok;
}
int main(int argc, char **argv) {
    if (argc == 2 && !strcmp(argv[1], "hour")) return school_run(1);
    if (argc == 2 && !strcmp(argv[1], "soak")) return school_run(10);
    if (argc != 1) return 2;
    int rc = school_tests();
    if (rc) return rc;
    rc = school_assembly();
    if (rc) return rc;
    puts("1000 grids, 100 seeds across all seven lanes and nine minutes, steering and current checks passed");
    scene_init(&streams, 12345);
    school_init(&p, &g, &streams, 12345);
    if (measure(257)) return 3;
    while (p.tick < 8 * 3600)
        school_step(&p, &g, &streams);
    return measure(262);
}
