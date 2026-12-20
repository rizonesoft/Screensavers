#pragma once
#include "engine.h"

/* Q16 turns clockwise from the upper left, screen direction, and
   display-channel gains. The fixture uses the approved fixed shading. */
typedef struct {
    int phase, x, y, exposure, figures, reflection;
    bool live;
} illumination;

illumination clock_light(const im_saver_config *cfg);
