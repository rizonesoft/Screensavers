#include "noise.h"
#include "random.h"

#define UNIT 16777216LL

/* Keep eight extra fractional bits through all five octave transforms.
   After four doublings the coordinate magnitude stays below 750000. */
static int32_t cell(int64_t x) {
    return (int32_t)(x / UNIT - (x % UNIT < 0));
}

static int64_t fade(int64_t t) {
    int64_t cubic = (t * t / UNIT) * t / UNIT;
    return cubic * ((6 * t - 15 * UNIT) * t / UNIT + 10 * UNIT) / UNIT;
}

static int64_t mix(int64_t a, int64_t b, int64_t t) {
    return a + (b - a) * t / UNIT;
}

static int64_t value(int64_t x, int64_t y) {
    int32_t i = cell(x), j = cell(y);
    int64_t u = fade(x - i * UNIT), v = fade(y - j * UNIT);
    return mix(mix(h1(i, j), h1(i+1, j), u),
               mix(h1(i, j+1), h1(i+1, j+1), u), v);
}

int32_t vn(int32_t x, int32_t y) {
    return (int32_t)((value(x * 256LL, y * 256LL) + 128) / 256);
}

int32_t fbm(int32_t x, int32_t y) {
    int64_t a = x * 256LL, b = y * 256LL, sum = 0;
    for (int k = 0; k < 5; ++k) {
        sum += value(a, b) / (2 << k);
        int64_t next = (16 * a - 12 * b + 173 * UNIT) / 10;
        b = (12 * a + 16 * b + 173 * UNIT) / 10;
        a = next;
    }
    return (int32_t)((sum + 128) / 256);
}
