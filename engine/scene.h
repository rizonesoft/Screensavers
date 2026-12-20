#pragma once
#include "engine.h"

/* Signed Q24.40. Angles in radians. Time is absolute uint64 milliseconds.
   Flight distance and curtain time retain 40 fractional bits in wider storage.
   Tables and state belong to the caller. No pointers are retained. */
typedef int64_t real;
#define ONE (1LL << 40)
#define TAU 6908435304715LL
typedef __int128 extended;
typedef struct { real x,y,z; } vec;
typedef struct { real v[8]; } instance;
enum species { YELLOWLINE, JACK, MANTA, SARDINE, JELLY, BARRACUDA, BANNER, TURTLE, TUNA, SPECIES };
typedef struct {
    instance sky[2600], yellow[420], snow[700], stars[7000];
    instance jack[7], sardine[140], barracuda[4], banner[48], tuna[5];
} scene_seeds;
typedef struct { unsigned count, far_z; real gain; } layer;
typedef struct { real strength, exposure; } finish_settings;
typedef struct { extended distance; real speed, roll, x, y, aspect; } flight;
typedef struct { int kx,kz; real k, amplitude, speed, phase; } wave;
typedef struct { wave waves[46]; real focus; } sea;
typedef struct { vec eye, forward, right, up, sun, sun_air; real lens_x,lens_y; } camera;
typedef struct { enum species kind; unsigned count; real age; } company;
typedef struct {
    vec position, direction;
    real beat, size, depth, bank, tint, scar, cover, tone, id;
} swimmer;
typedef struct { vec pole; real angle, pitch, lens_x, lens_y; extended fold[3]; } sky;

extern const layer star_layers[3]; /* Each starts at index zero in stars. */
extern const finish_settings finish[IM_SAVER_COUNT];
/* Stream the same stars when stateless rendering has no seed storage. */
uint32_t sky_stream(uint32_t seed);
vec sky_direction(const sky *s, const instance *star);
uint32_t star_stream(uint32_t seed);
void star_next(instance *out, uint32_t *seed);
void scene_init(scene_seeds *seeds, uint32_t seed);
bool starfield_at(const im_saver_config *cfg, flight *out);
bool sea_at(uint64_t ms, bool aurora, sea *out);
real drift_yaw(uint64_t ms);
bool drift_at(const im_saver_config *cfg, camera *out);
bool company_at(uint64_t ms, unsigned slot, company *out);
bool swimmer_at(const scene_seeds *seeds, uint64_t ms, unsigned slot, unsigned index, swimmer *out);
bool aurora_at(const im_saver_config *cfg, sky *out);
/* Pass an unmodified result of aurora_at and the matching scene seeds. */
bool sky_star(const sky *state, const scene_seeds *seeds, unsigned index, vec *out);
bool curtain_z(const sky *state, unsigned k, real x, real *out);
