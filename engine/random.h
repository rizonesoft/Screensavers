#pragma once
#include <stdint.h>

/* Caller owns the LCG state. Hash channels are unsigned fractions in Q0.24.
   Nonpositive wrap periods produce three zero channels. */
uint32_t rand_next(uint32_t *state);
uint32_t h1(int32_t x, int32_t y);
void h3(int32_t x, int32_t y, int32_t z, int32_t period, int32_t salt, uint32_t out[3]);
void h4(int32_t x, int32_t y, uint32_t out[4]);
