#pragma once
#include "scene.h"
#include "light.h"

/* Metres and seconds in Q16. Lane order and individual indices match
   the design tables. Offstage lanes retain their own state. */
enum { LANES_COUNT = 7, FISH_COUNT = 454, NEAREST = 7, BOX_X = 22, BOX_Y = 9, BOX_Z = 18 };
typedef struct {
    xyz position, velocity, heading;
    int tone, kind, lane;
} agent;
typedef struct {
    int first, count, kind, spread, height, distance, length;
} habitat;
typedef struct {
    uint32_t tick, seed;
    xyz current, water_offset;
    agent fish[FISH_COUNT];
} population;
typedef struct {
    int16_t head[BOX_X * BOX_Y * BOX_Z], next[FISH_COUNT];
    xyz velocity[FISH_COUNT];
} school_grid;
typedef struct {
    int n, examined, index[NEAREST];
    int64_t distance[NEAREST];
} neighbours;

habitat school_lane(int lane);
void school_init(population *p, const scene_seeds *seeds, uint32_t seed);
void school_step(population *p, school_grid *g);
/* Advance with a supplied flow in metres per second, at most 0.5 per axis. */
void school_flow_step(population *p, school_grid *g, xyz current);
bool school_swimmer(const population *live, const scene_seeds *seeds, uint64_t ms,
                    unsigned slot, unsigned index, swimmer *out);
void school_place(const population *p, const company *group, unsigned index, swimmer *body);
void grid_start(school_grid *g);
void grid_add(school_grid *g, const agent *fish, int i);
void grid_near(const school_grid *g, const agent *fish, int i, neighbours *out);
xyz school_social(const agent *fish, int i, const neighbours *near);
