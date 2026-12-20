#include "maths.h"

#define Q30 1073741824LL

static int32_t sine(uint32_t phase) {
    /* Fold into the first quadrant, then evaluate through degree 11. */
    uint32_t offset = phase & 16383u;
    if (phase & 16384u) offset = 16384u - offset;
    int64_t x = offset * 6746518852LL / FX_ONE;
    int64_t square = x * x / Q30;
    int64_t term = x, sum = x;
    for (int i = 2; i <= 10; i += 2) {
        term = -term * square / (Q30 * i * (i+1));
        sum += term;
    }
    int32_t magnitude = (int32_t)((sum + 8192) / 16384);
    return phase & 32768u ? -magnitude : magnitude;
}

int32_t fx_sin(int32_t turns) {
    return sine((uint32_t)turns);
}

int32_t fx_cos(int32_t turns) {
    return sine((uint32_t)turns + 16384u);
}

/* Both callers have radicands <= 2^60. */
static int64_t root(int64_t n) {
    int64_t result = 0;
    for (int64_t bit = Q30; bit; bit /= 2) {
        int64_t trial = result + bit;
        if (trial * trial <= n) result = trial;
    }
    return result;
}

int32_t fx_sqrt(int32_t x) {
    return x < 0 ? 0 : (int32_t)root((int64_t)x * FX_ONE);
}

int32_t fx_pow(int32_t base, int32_t power) {
    if (power == 0 || power < -2 * FX_ONE || power > 12 * FX_ONE) return 0;
    if (power > 0 && (base < 0 || base > FX_ONE)) return 0;
    if (power < 0 && base < FX_ONE / 4) return 0;
    /* Keep factors in [0,1]. For small bases invert only the final
       result, which is at least 1/16 before inversion. */
    int invert = power < 0 && base < FX_ONE;
    int64_t factor = base * 16384LL, result = Q30;
    if (power < 0) {
        power = -power;
        if (!invert) factor = Q30 * Q30 / factor;
    }
    for (int i = 0; i < power / FX_ONE; ++i) result = result * factor / Q30;
    /* Successive square roots supply powers 1/2, 1/4, ... */
    for (int mask = FX_ONE / 2; mask && (power & (2 * mask - 1)); mask /= 2) {
        factor = root(factor * Q30);
        if (power & mask) result = result * factor / Q30;
    }
    if (invert) result = Q30 * Q30 / result;
    return (int32_t)((result + 8192) / 16384);
}

int32_t fx_exp(int32_t x) {
    if (x < -10 * FX_ONE || x > 10 * FX_ONE) return 0;
    /* x = k ln(2) + r. Round k to keep |r| below 0.347 in Q31. */
    const int64_t unit = 2147483648LL, ln2 = 1488522236LL;
    int64_t scaled = x * 32768LL;
    int k = (int)((scaled + (x < 0 ? -ln2 : ln2) / 2) / ln2);
    int64_t r = scaled - k * ln2;
    int64_t sum = unit;
    for (int i = 10; i > 0; --i) sum = unit + sum * r / (unit * i);
    return (int32_t)((sum + (1LL << (14-k))) >> (15-k));
}
