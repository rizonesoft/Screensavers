#pragma once
#include "light.h"
typedef struct {
    int origin, a, b, cs, sn, hx, hy;
} view;
view cloud_view(const flight *f);
haze cloud_ray(const view *v, int u, int y);
