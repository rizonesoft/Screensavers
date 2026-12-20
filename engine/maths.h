#pragma once
#include <stdint.h>

/* Signed Q16.16 in and out, absolute error <= 4/65536.
   Angles are turns. Invalid inputs return zero. */
#define FX_ONE 65536
int32_t fx_sin(int32_t turns);
int32_t fx_cos(int32_t turns);
int32_t fx_sqrt(int32_t x);                 /* x >= 0 */
int32_t fx_exp(int32_t x);                  /* -10 <= x <= 10 */
/* [0,1] raised to (0,12], or base >= 1/4 raised to [-2,0). */
int32_t fx_pow(int32_t base, int32_t power);
