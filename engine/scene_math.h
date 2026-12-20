#pragma once
#include "scene.h"

/* Products need 80 fractional bits. Only multiply and shift wide values,
   leaving no compiler division helper in the freestanding image. */
static inline real mul(real a, real b) {
    return (real)(((__int128)a*b) >> 40);
}

/* Decimal design parameters in thousandths, rounded to nearest. */
#define D(n) (((real)(n)*ONE + ((real)(n) < 0 ? -500 : 500))/1000)

static inline extended seconds(uint64_t ms) {
    return (extended)(ms/1000)*ONE + (real)(ms%1000)*ONE/1000;
}

/* Split before multiplying. Absolute time spans 95 bits at UINT64_MAX.
   The largest design multiplier is below 13. No 128-bit divide is needed. */
static inline extended product(extended a, real b) {
    return (a >> 40)*b + mul((real)(a & (ONE-1)),b);
}

static inline real phase_r(extended x) {
    if (x >= -TAU && x <= TAU) return (real)x;
    unsigned __int128 magnitude = x < 0 ? -(unsigned __int128)x : (unsigned __int128)x;
    uint64_t r = (uint64_t)(magnitude >> 64) % TAU;
    for (int bits=48; bits>=0; bits-=16)
        r = ((r<<16) | (uint16_t)(magnitude>>bits)) % TAU;
    return x < 0 ? -(real)r : (real)r;
}

static inline real sine_r(extended angle) {
    real a = phase_r(angle);
    if (a > TAU/2) a -= TAU;
    if (a < -TAU/2) a += TAU;
    if (a > TAU/4) a = TAU/2-a;
    if (a < -TAU/4) a = -TAU/2-a;
    real square = mul(a,a), term = a, sum = a;
    for (int i = 2; i <= 16; i += 2) {
        term = -mul(term,square)/(i*(i+1));
        sum += term;
    }
    return sum;
}

static inline real cosine_r(extended a) { return sine_r(a+TAU/4); }
static inline vec plus(vec a, vec b) { return (vec){a.x+b.x,a.y+b.y,a.z+b.z}; }
static inline vec scale(vec a, real b) { return (vec){mul(a.x,b),mul(a.y,b),mul(a.z,b)}; }
static inline real dot(vec a, vec b) { return mul(a.x,b.x)+mul(a.y,b.y)+mul(a.z,b.z); }
static inline vec cross(vec a, vec b) {
    return (vec){mul(a.y,b.z)-mul(a.z,b.y),mul(a.z,b.x)-mul(a.x,b.z),mul(a.x,b.y)-mul(a.y,b.x)};
}

/* All vector lengths and square roots here are below 32. */
static inline real root_r(real x) {
    real r = 0;
    for (real bit = 16*ONE; bit; bit >>= 1) {
        real trial = r+bit;
        if (mul(trial,trial) <= x) r = trial;
    }
    return x <= 0 ? 0 : r;
}

static inline vec unit(vec a) {
    real norm = root_r(dot(a,a));
    if (!norm) return (vec){0};
    /* Q22 intermediate per limb keeps normalization within 64 bits. */
    real factor = ((1LL<<62)/norm);
    real remainder = (1LL<<62)%norm;
    return scale(a,(factor<<18)+(remainder<<18)/norm);
}
