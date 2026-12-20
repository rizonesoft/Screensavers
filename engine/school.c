#include "school.h"
#include "sea.h"
#include "maths.h"
#include "random.h"

static int signed_sample(uint32_t *s) { return (int)(rand_next(s) >> 15) - Q; }
static xyz direction(xyz v, xyz previous) {
    int peak = high(mag(v.x), high(mag(v.y), mag(v.z)));
    if (peak < Q / 128) return previous;
    if (peak < Q / 4) v = gain(v, 64 * Q);
    int speed = length_q(v);
    return (xyz){divq(v.x, speed), divq(v.y, speed), divq(v.z, speed)};
}

void school_init(population *p, school_grid *g, const scene_seeds *seeds, uint32_t seed) {
    g->count = 0;
    for (int i = 0; i < CAST; i++)
        g->present[i] = 0;
    *p = (population){.seed = seed};
    for (int j = 0; j < LANES_COUNT; j++) {
        habitat h = school_lane(j);
        for (int k = 0; k < h.count; k++) {
            agent *a = p->fish + h.first + k;
            a->lane = j;
            a->kind = h.kind;
            swimmer body;
            swimmer_at(seeds, h.kind * 60000, 0, k + (j == 1 ? h.first : 0), &body);
            a->tone = narrow(body.tone);
            a->position.x = times(signed_sample(&seed), h.spread / 2) +
                            (j % 2 || h.kind == JACK ? 1 : -1) * (h.spread / 3);
            a->position.y = h.height + times(signed_sample(&seed), K(1450));
            a->position.z = -h.distance - 2 * Q + times(signed_sample(&seed), K(1500));
            a->velocity.x = signed_sample(&seed);
            a->velocity.y = signed_sample(&seed) / 4;
            a->velocity.z = signed_sample(&seed) / 2;
            a->heading = direction((xyz){a->velocity.x < 0 ? -Q : Q, a->velocity.y, a->velocity.z},
                                   (xyz){Q, 0, 0});
        }
    }
    school_contacts(p, g, seeds);
}

xyz school_social(const agent *fish, int i, const neighbours *near) {
    const agent *a = fish + i;
    xyz cohesion = {0}, alignment = {0}, apart = {0};
    if (!near->n) return apart;
    for (int k = 0; k < near->n; k++) {
        const agent *b = fish + near->index[k];
        xyz d = {b->position.x - a->position.x, b->position.y - a->position.y, b->position.z - a->position.z};
        alignment = sum(alignment, b->heading);
        cohesion = sum(cohesion, d);
        int weight = (a->kind == JACK || a->kind == BARRACUDA || a->kind == TUNA ? 5 * Q : Q) -
                     (int)(near->distance[k] >> 16);
        if (weight > 0) apart = sum(apart, gain(d, -weight));
    }
    return sum(gain(apart, 3 * Q), sum(gain(alignment, K(650) / near->n), gain(cohesion, K(520) / near->n)));
}

/* In the approach band the outward component decays with remaining
   room. The pressure then becomes inward, without clipping position. */
static int advance(int speed, int target, int offset, int half) {
    int result = speed + (low(2 * Q, high(-2 * Q, target)) - speed) / 24;
    int room = half - mag(offset);
    int limit = times(room - K(240), K(1300));
    return offset > 0 ? low(limit, result) : high(-limit, result);
}
static int tide(uint32_t tick, uint32_t period) {
    return fx_sin((int)(((uint64_t)tick * Q / period) & 65535));
}
void school_step(population *p, school_grid *g, const scene_seeds *seeds) {
    uint32_t t = p->tick + 1;
    school_flow_step(p, g, seeds,
                     (xyz){tide(t, 2671) / 3 + tide(t, 1097) / 7, tide(t, 1373) / 15, tide(t, 2311) / 8});
}

// Opening and closing dives can sweep a whole layer through its
// neighbour. Reserve passing room along depth before the vertical
// paths cross. The nearer lane uses the front of its own four metres,
// the farther lane the back. Pressure relaxes after the handover.
static int passing_depth(const habitat *lanes, int n, int j, int minute, int step) {
    int target = 0;
    for (int k = 0; k < n; k++) {
        if (k == j) continue;
        int gap = lanes[k].distance - lanes[j].distance;
        if (mag(gap) >= 3 * Q) continue;
        int a = (lanes[j].kind + SPECIES - minute) % SPECIES;
        int b = (lanes[k].kind + SPECIES - minute) % SPECIES;
        int approach = (a == 2 || b == 2) ? sat((1080 - step) * (Q / 360)) : 0;
        int departure = (a == 0 || b == 0) ? sat((step - 2160) * (Q / 360)) : 0;
        int amount = times(high(approach, departure), (3 * Q - mag(gap)) / 2);
        if (amount > mag(target)) target = gap > 0 ? amount : -amount;
    }
    return target;
}

void school_flow_step(population *p, school_grid *g, const scene_seeds *seeds, xyz current) {
    uint32_t t = ++p->tick;
    int minute = (t / 3600) % SPECIES;
    p->current = current;
    p->water_offset.x += p->current.x / 60;
    p->water_offset.z += p->current.z / 60;
    int yaw = narrow(drift_yaw((uint64_t)t * 1000 / 60));
    grid_start(g);
    habitat lanes[LANES_COUNT];
    int n = 0;
    for (int j = 0; j < LANES_COUNT; j++) {
        habitat h = school_lane(j);
        if ((h.kind + SPECIES - minute) % SPECIES > 2) continue;
        lanes[n++] = h;
        for (int i = h.first; i < h.first + h.count; i++)
            grid_add(g, p->fish, i);
    }
    for (int j = 0; j < n; j++) {
        habitat h = lanes[j];
        // Adjacent lanes feel opposite phases of the horizontal eddy.
        // Each fish favours a slightly different depth in the shoal.
        uint32_t phase = t + 1256u * p->fish[h.first].lane + 1884u + 41u * h.kind;
        int flow = tide(phase + (h.kind == JACK || h.kind == TUNA ? 1256 : 0), 2513);
        bool hunters = h.kind == JACK || h.kind == TUNA || h.kind == BARRACUDA;
        int passing = passing_depth(lanes, n, j, minute, t % 3600);
        int level = hunters
                        ? (h.kind == JACK ? -K(180) : -K(650))
                        : (h.kind == SARDINE || h.kind == BANNER || h.distance > 20 * Q ? K(1040) : K(440));
        for (int i = h.first; i < h.first + h.count; i++) {
            agent *a = p->fish + i;
            neighbours near;
            grid_near(g, p->fish, i, &near);
            xyz social = school_social(p->fish, i, &near);
            int x = a->position.x, y = a->position.y - h.height, z = a->position.z + h.distance + 2 * Q;
            // Only forecasts made on the preceding tick still apply.
            // Returning lanes last saw a different cast six minutes ago.
            xyz v = sum(social, p->current);
            if (g->present[i] == t) v = sum(v, p->avoidance[i]);
            // Pressure rises near the lateral edge of a portrait
            // field of view. Inside the band only the eddy steers.
            int side = x + times(yaw, a->position.z);
            int band = -a->position.z / (hunters ? 6 : 4);
            int outside = side - low(band, high(-band, side));
            v.x += flow + flow / 2 + z / 6 - side / 12 - outside / (h.count >= 100 ? 2 : 1);
            int preference = (int)(((i + p->seed) * 2654435769u) >> 15) - Q;
            v.y -= 2 * (y - level) - preference * 2 / 3;
            if (h.kind == YELLOWLINE) v.x += h.distance > 20 * Q ? -K(450) : K(450);
            v.z -= side / 16 + z * (hunters ? 2 : 3);
            v.z += passing * (hunters ? 2 : 3) + times(passing - z, 4 * mag(passing));
            g->velocity[i] =
                (xyz){advance(a->velocity.x, v.x, x, h.spread), advance(a->velocity.y, v.y, y, 2 * Q),
                      advance(a->velocity.z, v.z, z, 2 * Q)};
        }
    }
    // Simultaneous update. No fish sees a neighbour's future state.
    for (int j = 0; j < n; j++) {
        habitat h = lanes[j];
        xyz mean = {0};
        if (h.count < 10) {
            for (int i = h.first; i < h.first + h.count; i++)
                mean = sum(mean, g->velocity[i]);
            mean = direction((xyz){mean.x, 0, mean.z / 3}, p->fish[h.first].heading);
        }
        for (int i = lanes[j].first; i < lanes[j].first + lanes[j].count; i++) {
            agent *a = p->fish + i;
            a->velocity = g->velocity[i];
            xyz v = a->velocity;
            // Pitch and yaw lag vertical drift and cross-flow. Blend a unit
            // course into seven parts of the previous body axis so a fish
            // cannot snap through a half turn when speed passes through zero.
            xyz course = {v.x, v.y / 4, v.z / 3};
            if (h.count < 10) course = sum(course, gain(mean, K(1700)));
            // When the current reverses, yaw through the turn. Diving
            // through vertical would flip the bank and the tail axis.
            int horizontal = high(mag(course.x), mag(course.z));
            course.y = low(horizontal / 3, high(-horizontal / 3, course.y));
            if (inner(course, a->heading) < 0) {
                int turn = a->lane % 2 ? Q : -Q;
                course = sum(course, gain((xyz){-a->heading.z, 0, a->heading.x}, turn));
            }
            xyz next = sum(gain(a->heading, 7 * Q), direction(course, a->heading));
            int pitch = high(mag(next.x), mag(next.z)) / 2;
            next.y = low(pitch, high(-pitch, next.y));
            a->heading = direction(next, a->heading);
            a->position = sum(a->position, (xyz){a->velocity.x / 60, a->velocity.y / 60, a->velocity.z / 60});
        }
    }
    school_contacts(p, g, seeds);
}
