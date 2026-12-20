#pragma once
#include "light.h"
/* Columns index x/(z + |x|/2), rows index y/(z+2y). The whole height
   field ends by |x/z| = 10/1.4, y/z = 2.18/1.4. */
enum { LAND_X = 2240, LAND_Y = 352 };
typedef struct {
    uint8_t west, east, air, coverage;
} facet;
facet fjord(int horizontal, int vertical);
