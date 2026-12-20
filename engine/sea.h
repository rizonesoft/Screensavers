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
