#pragma once
#include "engine.h"
#include <stddef.h>

/* Tightly packed RGBA8, origin at top left. bytes describes actual storage.
   Destination alpha is opaque. Sprite alpha is straight. */
typedef struct {
    uint8_t *data;
    size_t bytes;
    uint32_t w, h;
} canvas;

typedef struct { uint8_t r, g, b; } rgb;
typedef struct { int32_t x, y; } point;

bool canvas_valid(canvas c);
bool canvas_disjoint(canvas a, canvas b);
bool add_line(canvas c, point start, point end, rgb color);
bool soft_disc(canvas c, point center, int32_t radius, rgb color);
bool glow(canvas c, point center, int32_t radius, rgb color);
bool sprite(canvas c, point origin, canvas source);
bool fade(canvas c, uint8_t amount);
bool enlarge(canvas dst, canvas src);
