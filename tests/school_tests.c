#include "school.h"
#include "sea.h"
#include "random.h"
#include "fish.h"
#ifdef _WIN32
#include <impossible/base.h>
#else
#include <string.h>
#include <stdio.h>
#endif

static scene_seeds streams;
static population current, copy;
static school_grid grid;
_Static_assert(sizeof(population) == 32 + FISH_COUNT * 48, "State snapshots must have no padding");

static int64_t distance2(xyz v, xyz w) {
    int64_t x = v.x - w.x, y = v.y - w.y, z = v.z - w.z;
    return x * x + y * y + z * z;
}

/* Exhaustive oracle. Rank independently by repeatedly removing the
   smallest visible key, with the lower index winning a tie. */
static bool oracle(int i, int n) {
    agent *f = current.fish;
    neighbours found;
    grid_near(&grid, f, i, &found);
    int64_t distances[FISH_COUNT];
    for (int j = 0; j < n; j++) {
        xyz p = f[i].position, v = f[j].position, h = f[i].heading;
        int64_t dot = (int64_t)(v.x - p.x) * h.x + (int64_t)(v.y - p.y) * h.y + (int64_t)(v.z - p.z) * h.z;
        int64_t r = distance2(p, v);
        int limit = f[i].kind == TUNA || f[i].kind == BARRACUDA || f[i].kind == JACK ? 25 : 4;
        // tan(30 degrees)^2 = 1/3. Measure perpendicular distance
        // by the cross product, independent of the grid cosine test.
        int64_t x = v.x - p.x, y = v.y - p.y, z = v.z - p.z;
        int64_t a = y * h.z - z * h.y, b = z * h.x - x * h.z, c = x * h.y - y * h.x;
        __int128 side = (__int128)a * a + (__int128)b * b + (__int128)c * c;
        bool visible = dot >= 0 || (__int128)dot * dot <= 3 * side;
        distances[j] =
            (i != j && f[i].kind == f[j].kind && r <= limit * (int64_t)Q * Q && visible) ? r : INT64_MAX;
    }
    for (int k = 0; k < 7; k++) {
        int best = 0;
        for (int j = 1; j < n; j++)
            if (distances[j] < distances[best]) best = j;
        if (distances[best] == INT64_MAX) return found.n == k;
        if (found.n <= k || found.index[k] != best || found.distance[k] != distances[best]) return false;
        distances[best] = INT64_MAX;
    }
    return found.n == 7;
}
static bool neighbourhoods(void) {
    uint32_t r = 817;
    agent *f = current.fish;
    scene_init(&streams, 5);
    school_init(&current, &streams, 5);
    grid_start(&grid);
    for (int i = 0; i < 257; i++)
        grid_add(&grid, f, i);
    if (!oracle(42, 257)) return false;
    for (int test = 0; test < 1000; test++) {
        grid_start(&grid);
        int n = 1 + (int)(rand_next(&r) % 92);
        int spread = test % 2 ? 15 : 2;
        for (int i = 0; i < n; i++) {
            f[i] = (agent){.kind = (int)(rand_next(&r) >> 30),
                           .heading = {(int)(rand_next(&r) >> 15) - Q, (int)(rand_next(&r) >> 15) - Q,
                                       (int)(rand_next(&r) >> 15) - Q}};
            f[i].position.x = ((int)(rand_next(&r) >> 15) - Q) * spread;
            f[i].position.y = (int)(rand_next(&r) >> 14) - 12 * Q;
            f[i].position.z = ((int)(rand_next(&r) >> 15) - Q) * spread - 16 * Q;
            grid_add(&grid, f, i);
        }
        for (int i = 0; i < n; i++)
            if (!oracle(i, n)) return false;
    }
    grid_start(&grid);
    for (int i = 0; i < FISH_COUNT; i++) {
        f[i] = (agent){.heading = {Q, 0, 0}, .position = {i ? 2 * Q : 0, -10 * Q, -12 * Q}};
        if (i == 1) f[i].position.x = -1;
        if (i == 2) f[i].kind = JACK;
        if (i == 3) f[i].position.x = 2 * Q + 1;
        if (i == 4) f[i].position.x = 16 * Q;
        grid_add(&grid, f, i);
    }
    neighbours near;
    grid_near(&grid, f, 0, &near);
    if (near.examined >= FISH_COUNT || !oracle(0, FISH_COUNT) || near.index[0] != 5) return false;
    xyz before = school_social(f, 0, &near);
    f[1].heading = f[2].heading = f[12].heading = (xyz){0, Q, 0};
    grid_near(&grid, f, 0, &near);
    xyz after = school_social(f, 0, &near);
    if (distance2(before, after)) return false;
    f[5].heading = (xyz){0, Q, 0};
    if (school_social(f, 0, &near).y <= before.y) return false;
    near.n = 1;
    f[5].heading = (xyz){0, Q, 0};
    if (school_social(f, 0, &near).x <= 0) return false;
    f[5].position.x = Q / 2;
    near.distance[0] = (int64_t)Q * Q / 4;
    if (school_social(f, 0, &near).x >= 0) return false;
    return true;
}
static bool connected(const agent *f, int n, int distance) {
    int queue[140] = {0}, size = 1;
    bool added[140] = {true};
    for (int i = 0; i < size; i++)
        for (int j = 1; j < n; j++) {
            if (added[j]) continue;
            if (distance2(f[queue[i]].position, f[j].position) <= (int64_t)distance * distance) {
                queue[size++] = j;
                added[j] = true;
            }
        }
    return size == n;
}
static int assemble(void) {
    for (unsigned seed = 0; seed < 100; seed++) {
        scene_init(&streams, seed);
        school_init(&current, &streams, seed);
        unsigned reached = 0;
        // Keep advancing through the rotation, including the first
        // scheduled minute of each newly introduced kind.
        for (int minute = 0; minute < SPECIES; minute++) {
            bool together = false;
            for (int t = 1; t <= 3600; t++) {
                school_step(&current, &grid);
                if (together || t % 60 || t == 3600) continue;
                together = true;
                for (int j = 0; j < LANES_COUNT; j++) {
                    habitat h = school_lane(j);
                    if ((h.kind + SPECIES - minute) % SPECIES > 2) continue;
                    if (connected(current.fish + h.first, h.count, 2 * h.length))
                        reached |= 1u << j;
                    else
                        together = false;
                }
            }
            if (!together) return 71;
        }
        if (reached != (1u << LANES_COUNT) - 1) return 71;
    }
    return 0;
}
static bool turns(void) {
    for (int axis = 0; axis < 3; axis++)
        for (int sign = -1; sign <= 1; sign += 2) {
            school_init(&current, &streams, 12345);
            habitat h = school_lane(0);
            agent *a = current.fish;
            int bound = axis ? 2 * Q : h.spread;
            xyz origin = {0, h.height, -h.distance - 2 * Q};
            a->position = origin;
            a->velocity = (xyz){0};
            if (!axis) {
                a->position.x += sign * (bound - Q / 2);
                a->velocity.x = sign * Q;
            }
            if (axis == 1) {
                a->position.y += sign * (bound - Q / 2);
                a->velocity.y = sign * Q;
            }
            if (axis == 2) {
                a->position.z += sign * (bound - Q / 2);
                a->velocity.z = sign * Q;
            }
            bool inward = false;
            for (int t = 0; t < 240; t++) {
                school_step(&current, &grid);
                xyz p = a->position, v = a->velocity;
                int offset = axis == 0 ? p.x : axis == 1 ? p.y - origin.y : p.z - origin.z;
                if (mag(offset) >= bound) return false;
                if (sign * (axis == 0 ? v.x : axis == 1 ? v.y : v.z) < 0) {
                    inward = true;
                    break;
                }
            }
            if (!inward) return false;
        }
    return true;
}
static bool light_order(void) {
    company group;
    if (!company_at(0, 0, &group)) return false;
    for (int i = 0; i < 120; i++)
        current.fish[i].position = (xyz){10 * Q, -10 * Q, -27 * Q};
    for (int swap = 0; swap < 2; swap++) {
        current.fish[swap].position = (xyz){0, -9 * Q, -27 * Q};
        current.fish[1 - swap].position = (xyz){0, -10 * Q, -27 * Q};
        swimmer top = {0}, bottom = {0};
        school_place(&current, &group, swap, &top);
        school_place(&current, &group, 1 - swap, &bottom);
        if (top.cover <= bottom.cover) return false;
    }
    return true;
}
int school_tests(void) {
    if (!light_order()) return 82;
    if (!neighbourhoods()) return 70;
    uint32_t seeds[] = {0, UINT32_MAX, 0xa53520bc, 12345};
    xyz previous = {0};
    for (unsigned i = 0; i < 4; i++) {
        scene_init(&streams, seeds[i]);
        school_init(&current, &streams, seeds[i]);
        school_init(&copy, &streams, seeds[i]);
        if (memcmp(&current, &copy, sizeof copy)) return 72;
        xyz start = current.fish[0].position;
        for (int j = 0; j < 60; j++) {
            school_step(&current, &grid);
            for (int k = 0; k < 257; k++)
                if (inner(current.fish[k].heading, copy.fish[k].heading) < K(980)) return 81;
            school_step(&copy, &grid);
        }
        if (memcmp(&current, &copy, sizeof copy) || !distance2(start, current.fish[0].position) ||
            !distance2(previous, current.fish[0].position))
            return 73;
        previous = current.fish[0].position;
    }
    school_flow_step(&current, &grid, (xyz){Q / 3, 0, 0});
    school_flow_step(&copy, &grid, (xyz){-Q / 3, 0, 0});
    int response = 0;
    for (int i = 0; i < 257; i++)
        response += current.fish[i].position.x - copy.fish[i].position.x;
    if (current.water_offset.x <= copy.water_offset.x || response <= 0) return 74;
    if (!turns()) return 75;
    return 0;
}

static xyz course[3600];
static bool repeated(int t) {
    for (int j = 9; j < t; j++) {
        int k = 0;
        while (k < 10 && distance2(course[j - k], course[t - k]) <= 655LL * 655)
            k++;
        if (k == 10) return true;
    }
    return false;
}

/* Use the narrowest of the three compositions. All have the same
   vertical field and optical centre, so its visible centres also
   lie within the square and landscape viewports. */
static bool observe(unsigned ms, int *absent) {
    im_saver_config cfg = {.width = 540,
                           .height = 960,
                           .year = 2026,
                           .month = 1,
                           .day = 1,
                           .saver = IM_SAVER_DRIFT,
                           .time_ms = ms};
    camera view;
    if (!drift_at(&cfg, &view)) return false;
    static water s;
    s.eye = narrow(view.eye.y);
    s.f = small(view.forward);
    s.r = small(view.right);
    s.u = small(view.up);
    s.lens = narrow(view.lens_x);
    for (int j = 0; j < LANES_COUNT; j++) {
        habitat h = school_lane(j);
        int slot = (h.kind + SPECIES - (int)(ms / 60000) % SPECIES) % SPECIES;
        int age = (int)(ms % 60000) + (2 - slot) * 60000;
        if (slot > 2 || age < 12000 || age >= 168000) {
            absent[j] = 0;
            continue;
        }
        absent[j]++;
        for (int i = h.first; i < h.first + h.count; i++) {
            screen_point pt = project(&s, current.fish[i].position, 540, 960);
            if (pt.z > 0 && pt.x >= 0 && pt.x < 16 * 540 && pt.y >= 0 && pt.y < 16 * 960) {
                absent[j] = 0;
                break;
            }
        }
        if (absent[j] > 480) return false;
    }
    return true;
}

int school_run(unsigned hours) {
    int absent[LANES_COUNT] = {0};
    scene_init(&streams, 12345);
    school_init(&current, &streams, 12345);
    for (unsigned t = 1; t <= hours * 216000; t++) {
        school_step(&current, &grid);
        unsigned ms = (uint64_t)t * 1000 / 60;
        if (!observe(ms, absent)) return 76;
        int count = 0;
        xyz centre = {0};
        for (int j = 0; j < LANES_COUNT; j++) {
            habitat h = school_lane(j);
            if ((h.kind + SPECIES - (int)(ms / 60000) % SPECIES) % SPECIES > 2) continue;
            for (int i = h.first; i < h.first + h.count; i++) {
                agent *a = current.fish + i;
                xyz p = a->position;
                int norm = inner(a->heading, a->heading);
                if (a->kind != h.kind || a->lane != j || norm < 64000 || norm > 67000 ||
                    mag(p.x) >= h.spread || mag(p.y - h.height) >= 2 * Q || p.z >= -h.distance ||
                    p.z <= -h.distance - 4 * Q || mag(a->velocity.x) > 2 * Q || mag(a->velocity.y) > 2 * Q ||
                    mag(a->velocity.z) > 2 * Q)
                    return 77;
                centre = sum(centre, p);
                count++;
            }
        }
        if (!count) return 78;
        if (t <= 216000 && !(t % 60)) {
            int second = t / 60 - 1;
            course[second] = (xyz){centre.x / count, centre.y / count, centre.z / count};
            if (repeated(second)) return 79;
        }
    }
    if (hours == 1) {
        static char text[2 * sizeof(population) + 1];
        const unsigned char *bytes = (const unsigned char *)&current;
        const char *digits = "0123456789abcdef";
        for (unsigned i = 0; i < sizeof current; i++) {
            text[2 * i] = digits[bytes[i] >> 4];
            text[2 * i + 1] = digits[bytes[i] & 15];
        }
#ifdef _WIN32
        if (!im_print(text)) return 80;
#else
        if (fputs(text, stdout) < 0) return 80;
#endif
    }
    return 0;
}
int school_assembly(void) { return assemble(); }
