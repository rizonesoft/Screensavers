#pragma once
#include "scene_math.h"
#include "starfield_tables.h"

/* Q16 linear light and distances. */
#define Q 65536
#define K(n) ((int)(((int64_t)(n) * Q + 500) / 1000))
static inline int times(int a, int b) { return (int)(((int64_t)a * b) >> 16); }
static inline int low(int a, int b) { return a < b ? a : b; }
static inline int high(int a, int b) { return a > b ? a : b; }
static inline int mix(int a, int b, int f) { return a + times(b - a, f); }
static inline int smooth(int a, int b, int x) {
    if (x <= a) return 0;
    if (x >= b) return Q;
    int f = (int)((int64_t)(x - a) * Q / (b - a));
    return times(times(f, f), 3 * Q - 2 * f);
}
static inline int fall(int x) { return x >= 10 * Q ? 0 : decay[x >> 8]; }
typedef struct {
    int x, y, z;
} xyz;
typedef struct {
    int r, g, b, t;
} haze;
static inline int film(int light) {
    if (light >= 8 * Q) return 65280;
    int i = light >> 5;
    return grade[i] + ((grade[i + 1] - grade[i]) * (light & 31) >> 5);
}
