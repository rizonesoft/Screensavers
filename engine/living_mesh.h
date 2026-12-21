#pragma once
#include <stdint.h>
#include "scene.h"
/* The living Drift's geometry (design/SPEC.md "The living sea life"), rebuilt by tools/living_mesh.mjs.
   Signed Q8.24 page attributes: position, normal, part and the point's place on its sheet.
   The ray carries (u, v, part) in p alone, and the painter shapes it, as it shapes the turtle's
   flippers (parts 3 and 4, signed by side, p[0] = 1 on the upper skin and -1 on the lower, q = along and
   across), the jellyfish's arms (part 2, p[0] = arm number)
   and its tentacles (part 3, p = angle, length and seed). */
typedef struct {
    int p[3], n[3], part, q[2];
} living_vertex;
typedef struct {
    const living_vertex *vertices;
    const uint16_t *indices;
    unsigned count, faces;
    const uint16_t *adjacent; /* reduced mesh alone: the face across each edge, 65535 for none */
} living_mesh;
/* Q16: the kind's colours and marks from KINDS, then the living fish's eye (along, up, radius),
   swim (wander, milling, pectoral spread, tail stiffness), greatest half depth and room between hunters. */
typedef struct {
    living_mesh full, cpu;
    int back[3], accent[3], look[4];
    int eye[3], swim[4], deep, room;
} living_anatomy;
extern const living_anatomy living_kinds[SPECIES];
