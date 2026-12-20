#pragma once
#include "light.h"
#include "aurora_tables.h"
static inline int divq(int a, int b) { return (int)((int64_t)a * Q / b); }
static inline int mag(int x) { return x < 0 ? -x : x; }
static inline int sq(int a) { return times(a, a); }
static inline int sat(int a) { return high(0, low(Q, a)); }
static inline int narrow(real a) { return (int)(a >> 24); }
static inline xyz sum(xyz a, xyz b) { return (xyz){a.x + b.x, a.y + b.y, a.z + b.z}; }
static inline xyz gain(xyz a, int b) { return (xyz){times(a.x, b), times(a.y, b), times(a.z, b)}; }
static inline xyz blend(xyz a, xyz b, int t) {
    return (xyz){mix(a.x, b.x, t), mix(a.y, b.y, t), mix(a.z, b.z, t)};
}
static inline int inv_length(int a, int b) {
    unsigned r = Q + sq(a) + sq(b);
    int shift = (15 - __builtin_clz(r)) / 2;
    return inverse_length[(r >> (6 + shift * 2)) - 1024] >> shift;
}
static inline int ign(int x, int y) {
    unsigned phase = (unsigned)(2 * x + 1) * 1125928u + (unsigned)(2 * y + 1) * 97931u;
    return (int)(((uint64_t)(phase & 33554431u) * 3472289u) >> 25) & 65535;
}
static inline int vignette(int u, int v) { return Q - times(K(420), sq(u - Q / 2) + sq(v - Q / 2)); }
/* Three 14-bit sub-step colours in 21-bit lanes, leaving room for
   seven bits of bilinear weights. The high lane ends at bit 62. */
#define LANES (1ULL + (1ULL << 21) + (1ULL << 42))
static inline uint64_t lerp_rgb(uint64_t a, uint64_t b, unsigned f) {
    return ((a * 128 + (b - a) * f) >> 7) & (16383 * LANES);
}
