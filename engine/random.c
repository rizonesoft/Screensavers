#include "random.h"

/* Integer operations in screensavers.html wrap modulo 2^32. */
static uint32_t advance(uint32_t x) {
    return 1664525u * x + 1013904223u;
}

uint32_t rand_next(uint32_t *state) {
    *state = advance(*state);
    return *state;
}

static uint32_t scramble(uint32_t n) {
    n ^= n >> 15;
    n *= 2246822519u;
    return n ^ (n >> 13);
}

uint32_t h1(int32_t x, int32_t y) {
    uint32_t n = (uint32_t)x * 1597334677u ^ (uint32_t)y * 3812015801u;
    return scramble(n * 1597334677u) >> 8;
}

static uint32_t wrapped(int32_t x, int32_t period, int32_t salt) {
    int32_t r = x % period;
    return advance((uint32_t)(r < 0 ? r + period : r) + (uint32_t)salt);
}

void h3(int32_t x, int32_t y, int32_t z, int32_t period, int32_t salt, uint32_t out[3]) {
    if (period <= 0) {
        out[0] = out[1] = out[2] = 0;
        return;
    }
    uint32_t a = wrapped(x, period, salt);
    uint32_t b = wrapped(y, period, salt);
    uint32_t c = wrapped(z, period, salt);
    a += b * c;
    b += c * a;
    c += a * b;
    a ^= a >> 16;
    b ^= b >> 16;
    c ^= c >> 16;
    a += b * c;
    b += c * a;
    c += a * b;
    out[0] = a >> 8;
    out[1] = b >> 8;
    out[2] = c >> 8;
}

static uint32_t mixer(uint32_t n) {
    n = scramble(n) * 3266489917u;
    return n ^ (n >> 16);
}

void h4(int32_t x, int32_t y, uint32_t out[4]) {
    uint32_t n = mixer((uint32_t)x * 1597334677u ^ mixer((uint32_t)y * 3812015801u));
    out[0] = n >> 8;
    for (uint32_t k = 1; k < 4; ++k) out[k] = mixer(n + k) >> 8;
}
