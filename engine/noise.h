#pragma once
#include <stdint.h>

/* Signed Q16.16 coordinates and results. Absolute error below 1/4096. */
int32_t vn(int32_t x, int32_t y);
int32_t fbm(int32_t x, int32_t y);
