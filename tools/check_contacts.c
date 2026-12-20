/* Independent host check. Order by the leftmost sphere, unrelated to
   the production origin bounds. Test every sphere pair in that sweep. */
#include "school.h"
#include "sea.h"
#include <stdio.h>
#include <stdlib.h>
static scene_seeds streams;
static population p;
static school_grid g;
static int order[CAST], n;
static hull prior[CAST];
static unsigned when[CAST];
static int delta(int x, int y, int z) { return mag(x) + mag(y) + mag(z); }
static int check(void) {
    int left[CAST], right[CAST], extent[CAST];
    if (n != g.count) {
        n = g.count;
        for (int i = 0; i < n; i++)
            order[i] = i;
    }
    for (int i = 0; i < n; i++) {
        int k = order[i];
        hull *a = g.bodies + k;
        left[k] = INT32_MAX;
        right[k] = INT32_MIN;
        extent[k] = 0;
        for (int j = 0; j < 3; j++) {
            int radius = a->radius[j];
            xyz c = a->center[j], o = c;
            if (p.tick && when[a->id] == p.tick) o = prior[a->id].center[j];
            left[k] = low(left[k], low(c.x, o.x) - radius);
            right[k] = high(right[k], high(c.x, o.x) + radius);
            extent[k] = high(extent[k],
                             radius + high(delta(c.x - a->origin.x, c.y - a->origin.y, c.z - a->origin.z),
                                           delta(o.x - a->origin.x, o.y - a->origin.y, o.z - a->origin.z)));
        }
        int t = i;
        while (t && left[order[t - 1]] > left[k]) {
            order[t] = order[t - 1];
            t--;
        }
        order[t] = k;
    }
    for (int i = 0; i < n; i++) {
        hull *a = g.bodies + order[i];
        for (int j = i + 1; j < n && left[order[j]] < right[order[i]]; j++) {
            hull *b = g.bodies + order[j];
            int reach = extent[order[i]] + extent[order[j]];
            if (mag(a->origin.z - b->origin.z) > reach || mag(a->origin.y - b->origin.y) > reach) continue;
            for (int u = 0; u < 3; u++)
                for (int v = 0; v < 3; v++) {
                    long long r = a->radius[u] + b->radius[v], x = a->center[u].x - b->center[v].x,
                              y = a->center[u].y - b->center[v].y, z = a->center[u].z - b->center[v].z;
                    if (p.tick && when[a->id] == p.tick && when[b->id] == p.tick) {
                        xyz m = prior[a->id].center[u], l = prior[b->id].center[v];
                        long long dx = x - m.x + l.x, dy = y - m.y + l.y, dz = z - m.z + l.z;
                        long long dot = x * dx + y * dy + z * dz, len = dx * dx + dy * dy + dz * dz;
                        long long limit = r - low(a->radius[u], b->radius[v]) / 25;
                        if (dot > 0 && dot < len &&
                            (__int128)(x * x + y * y + z * z - limit * limit) * len < (__int128)dot * dot) {
                            fprintf(stderr, "sweep seed %u tick %u %d.%d %d.%d gap %.5f limit %lld\n", p.seed,
                                    p.tick, a->id, u, b->id, v,
                                    x * x + y * y + z * z - (double)dot * dot / len, limit);
                            return 1;
                        }
                    }
                    if (x * x + y * y + z * z < r * r) {
                        fprintf(stderr,
                                "seed %u tick %u overlap %d.%d kind %d at %d %d %d and %d.%d kind %d at %d "
                                "%d %d: %lld %lld %lld r %lld\n",
                                p.seed, p.tick, a->id, u, a->kind, a->origin.x, a->origin.y, a->origin.z,
                                b->id, v, b->kind, b->origin.x, b->origin.y, b->origin.z, x, y, z, r);
                        return 1;
                    }
                }
        }
    }
    for (int i = 0; i < n; i++) {
        hull *a = g.bodies + i;
        prior[a->id] = *a;
        when[a->id] = p.tick + 1;
    }
    return 0;
}
int main(int argc, char **argv) {
    if (argc != 3 && argc != 4) return 2;
    int hours = argc == 4 ? atoi(argv[3]) : 1;
    if (hours != 1 && hours != 10) return 2;
    unsigned first = atoi(argv[1]), end = atoi(argv[2]);
    for (unsigned seed = first; seed < end; seed++) {
        scene_init(&streams, seed);
        school_init(&p, &g, &streams, seed);
        for (int i = 0; i < CAST; i++)
            when[i] = 0;
        if (check()) return 1;
        for (int i = 0; i < 216000 * hours; i++) {
            school_step(&p, &g, &streams);
            if (check()) return 1;
        }
        printf("seed %u passed %d steps\n", seed, hours * 216000);
        fflush(stdout);
    }
    return first >= end;
}
