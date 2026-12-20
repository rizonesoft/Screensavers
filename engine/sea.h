#pragma once
#include "ocean.h"
enum { MAP = 128, RAYS = 960 * 540, WATER = 1920 * 1080 };
typedef struct {
    int x, z, xx, zz, xz;
} differential;
typedef struct {
    camera view;
    xyz f, r, u, sun, air;
    int lens, eye, dx, dz, phase, drift;
    int w, h, nx, ny;
    sea spectrum;
    differential cell[MAP * MAP], component[MAP];
    int caustic[MAP * MAP], soft[MAP * MAP / 4];
    int shafts[RAYS], temp[RAYS];
} water;
static inline xyz small(vec p) { return (xyz){narrow(p.x), narrow(p.y), narrow(p.z)}; }
static inline int inner(xyz a, xyz b) { return times(a.x, b.x) + times(a.y, b.y) + times(a.z, b.z); }
static inline int fifth(int x) { return times(sq(sq(x)), x); }
static inline int sinus(int angle) {
    return 2 * ((int)wave_curve[((int64_t)angle * 326 >> 16) & 2047] - 32767);
}
static inline int length_q(xyz d) {
    unsigned r = high(1, inner(d, d));
    int shift = (31 - __builtin_clz(r)) / 2;
    int mantissa = shift >= 5 ? r >> (2 * shift - 10) : r << (10 - 2 * shift);
    return (int)(((int64_t)r * inverse_length[mantissa - 1024]) >> (8 + shift));
}
void water_init(water *s, const im_saver_config *cfg, int w, int h);
int focus_at(const water *s, xyz p, bool soft);
int shaft_at(const water *s, int u, int v);
xyz ambient(const water *s, xyz d);
xyz surface(const water *s, int u, int v);

/* The borrowed output doubles as RGB9 storage for full-resolution
   fragments until the common bloom and grade. One bit per pixel
   distinguishes covered samples from interpolated water. */
typedef struct {
    uint8_t *data;
    uint16_t *covered;
    uint64_t *sea;
    int width, cols;
} composition;
static inline unsigned bit_at(int x, int y) { return 1u << ((y & 3) * 4 + (x & 3)); }
static inline xyz unpack_hdr(uint64_t c) { return (xyz){c & 2097151, (c >> 21) & 2097151, c >> 42}; }
static inline xyz fragment_at(const uint8_t *p) {
    uint32_t c;
    __builtin_memcpy(&c, p, 4);
    int e = c >> 27;
    return (xyz){(c & 511) << e, ((c >> 9) & 511) << e, ((c >> 18) & 511) << e};
}
static inline void compose_sample(composition layer, int x, int y, xyz colour, int alpha) {
    int i = (y / 4) * layer.cols + x / 4;
    unsigned bit = bit_at(x, y);
    uint8_t *p = layer.data + 4 * (y * layer.width + x);
    if (alpha != 256) {
        xyz base = (layer.covered[i] & bit) ? fragment_at(p) : unpack_hdr(layer.sea[i]);
        colour = alpha < 0 ? sum(base, colour) : blend(base, colour, alpha * 256);
    }
    int e = high(0, 23 - __builtin_clz((unsigned)(colour.x | colour.y | colour.z | 1)));
    uint32_t word = ((uint32_t)e << 27) | (colour.x >> e) | ((colour.y >> e) << 9) | ((colour.z >> e) << 18);
    __builtin_memcpy(p, &word, 4);
    layer.covered[i] |= bit;
}
