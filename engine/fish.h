#pragma once
#include "sea.h"
#include "school.h"
#include "fish_mesh.h"
typedef struct {
    swimmer body;
    int z, kind, index;
} animal;
typedef struct {
    int x, y, z;
} screen_point;
typedef struct {
    animal list[420];
    int order[420];
    screen_point projected[120];
    int8_t facing[256];
    int first[64], next[120];
} shoal;
static inline screen_point project(const water *s, xyz p, int w, int h) {
    p.y -= s->eye;
    int z = inner(p, s->f);
    if (z < K(200)) return (screen_point){0, 0, 0};
    // Sixteen subpixels, bounded before edge products.
    int64_t den = ((int64_t)z * s->lens) >> 16;
    int64_t x = (int64_t)inner(p, s->r) * w * 8 / (den ? den : 1);
    int64_t y = (int64_t)inner(p, s->u) * h * 8 / times(z, K(600));
    return (screen_point){w * 8 + (int)(x < -500000  ? -500000
                                        : x > 500000 ? 500000
                                                     : x),
                          h * 8 - (int)(y < -500000  ? -500000
                                        : y > 500000 ? 500000
                                                     : y),
                          z};
}
void fish_draw(shoal *pool, const water *s, const scene_seeds *seeds, const im_saver_config *cfg,
               composition pixels, const population *live);
