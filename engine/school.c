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

void school_init(population *p, const scene_seeds *seeds, uint32_t seed) {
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
            a->heading = direction(a->velocity, (xyz){Q, 0, 0});
        }
    }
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
        int weight = (a->kind == JACK || a->kind == BARRACUDA || a->kind == TUNA ? 3 * Q : Q) -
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
void school_step(population *p, school_grid *g) {
    uint32_t t = p->tick + 1;
    school_flow_step(p, g,
                     (xyz){tide(t, 2671) / 3 + tide(t, 1097) / 7, tide(t, 1373) / 15, tide(t, 2311) / 8});
}

void school_flow_step(population *p, school_grid *g, xyz current) {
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
        // The stronger vertical restoring force flattens the shoal.
        uint32_t phase = t + 1256u * p->fish[h.first].lane + 1884u + 41u * h.kind;
        int flow = tide(phase + (h.kind == JACK || h.kind == TUNA ? 1256 : 0), 2513);
        bool hunters = h.kind == JACK || h.kind == TUNA || h.kind == BARRACUDA;
        int level = hunters
                        ? (h.kind == JACK ? -K(760) : -K(810))
                        : (h.kind == SARDINE || h.kind == BANNER || h.distance > 20 * Q ? K(1260) : K(620));
        for (int i = h.first; i < h.first + h.count; i++) {
            agent *a = p->fish + i;
            neighbours near;
            grid_near(g, p->fish, i, &near);
            xyz social = school_social(p->fish, i, &near);
            int x = a->position.x, y = a->position.y - h.height, z = a->position.z + h.distance + 2 * Q;
            xyz v = sum(social, p->current);
            // Pressure rises near the lateral edge of a portrait
            // field of view. Inside the band only the eddy steers.
            int side = x + times(yaw, a->position.z);
            int band = -a->position.z / (hunters ? 6 : 4);
            int outside = side - low(band, high(-band, side));
            v.x += flow + flow / 2 + z / 6 - side / 12 - outside / (h.count >= 100 ? 2 : 1);
            v.y -= (y - level) * (hunters || h.kind == BANNER ? 2 : 3);
            v.z -= side / 16 + z * (hunters ? 2 : 3);
            g->velocity[i] =
                (xyz){advance(a->velocity.x, v.x, x, h.spread), advance(a->velocity.y, v.y, y, 2 * Q),
                      advance(a->velocity.z, v.z, z, 2 * Q)};
        }
    }
    // Simultaneous update. No fish sees a neighbour's future state.
    for (int j = 0; j < n; j++)
        for (int i = lanes[j].first; i < lanes[j].first + lanes[j].count; i++) {
            agent *a = p->fish + i;
            a->velocity = g->velocity[i];
            xyz v = a->velocity;
            // Pitch and yaw lag vertical drift and cross-flow. Blend a unit
            // course into seven parts of the previous body axis so a fish
            // cannot snap through a half turn when speed passes through zero.
            xyz course = {v.x, v.y / 7, v.z / 4};
            a->heading = direction(sum(gain(a->heading, 7 * Q), direction(course, a->heading)), a->heading);
            a->position = sum(a->position, (xyz){a->velocity.x / 60, a->velocity.y / 60, a->velocity.z / 60});
        }
}
