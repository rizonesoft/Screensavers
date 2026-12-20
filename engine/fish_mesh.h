#pragma once
#include "scene.h"
/* Signed Q8.24 page attributes. The ray has only (u,v,part). */
typedef struct {
    int p[3], n[3], part;
} fish_vertex;
typedef struct {
    const fish_vertex *vertices;
    const uint16_t *indices;
    unsigned count, faces;
    const uint8_t *adjacent;
} fish_mesh;
typedef struct {
    fish_mesh full, cpu;
    int back[3], accent[3], look[4], bend;
} anatomy;
extern const anatomy kinds[SPECIES];
