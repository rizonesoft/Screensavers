#include "fish.h"

static xyz minus(xyz a, xyz b) { return (xyz){a.x - b.x, a.y - b.y, a.z - b.z}; }
static xyz reverse(xyz a) { return (xyz){-a.x, -a.y, -a.z}; }
static int64_t norm2(xyz d) { return (int64_t)d.x * d.x + (int64_t)d.y * d.y + (int64_t)d.z * d.z; }
static bool inside(xyz d, int r) { return norm2(d) < (int64_t)r * r; }

// Radii in thousandths of individual length. Each third of the trunk
// includes the largest radial excursion relative to its moving midpoint.
void school_body(hull *b, const swimmer *form) {
    static const int radii[SPECIES][3] = {{174, 193, 183}, {219, 237, 205}, {590, 438, 350},
                                          {152, 164, 167}, {550, 498, 564}, {152, 160, 167},
                                          {328, 340, 242}, {482, 410, 244}, {259, 265, 185}};
    static const int along[3] = {K(147), K(442), K(736)};
    int size = narrow(form->size), beat = narrow(form->beat);
    xyz fw = small(form->direction), side = {0};
    if (b->kind != MANTA && b->kind != TURTLE && b->kind != JELLY) {
        xyz axis = {-fw.z, 0, fw.x};
        int horizontal = length_q(axis);
        if (horizontal < K(50)) {
            axis = gain(axis, 64 * Q);
            horizontal = length_q(axis);
        }
        axis = gain(axis, divq(Q, horizontal));
        xyz down = {times(fw.y, axis.z), times(fw.z, axis.x) - times(fw.x, axis.z), -times(fw.y, axis.x)};
        int bank = narrow(form->bank);
        side = sum(gain(axis, sinus(bank + 102944)), gain(down, sinus(bank)));
    }
    b->origin = small(form->position);
    b->reach = 0;
    for (int k = 0; k < 3; k++) {
        int x = along[k], z = 0;
        switch (b->kind) {
        case MANTA:
            x = (int[]){K(95), -K(540), -K(1070)}[k];
            break;
        case JELLY:
            x = (int[]){K(55), -K(570), -K(1230)}[k];
            break;
        case TURTLE:
            x = (int[]){0, -K(295), K(520)}[k];
            break;
        default:
            z = times(times(K(10) + times(K(95), sq(x)), kinds[b->kind].bend),
                      sinus(beat - times(K(5400), x)));
            x = K(420) - x;
        }
        b->center[k] = sum(b->origin, gain(sum(gain(fw, x), gain(side, z)), size));
        b->radius[k] = times(size, K(radii[b->kind][k])) + 4;
        b->reach = high(b->reach, times(size, mag(x) + 2 * sq(z)) + b->radius[k] + 128);
    }
}

static void collect(population *p, school_grid *g, const scene_seeds *seeds) {
    uint64_t ms = (uint64_t)p->tick * 1000 / 60;
    int n = 0;
    for (unsigned slot = 0; slot < 3; slot++) {
        company c;
        company_at(ms, slot, &c);
        int drop = school_drop(c.age), vertical = 60 * (drop - school_drop(c.age + ONE / 60));
        for (unsigned i = 0; i < c.count; i++) {
            hull *b = g->bodies + n;
            b->kind = c.kind;
            swimmer form;
            if (c.kind == MANTA || c.kind == JELLY || c.kind == TURTLE) {
                b->id = FISH_COUNT + (c.kind == MANTA ? 0 : c.kind == TURTLE ? 1 : 2 + (int)i);
                swimmer_at(seeds, ms, slot, i, &form);
                swimmer next;
                b->velocity = (xyz){0};
                // At the minute edge the visitor moves one slot
                // earlier. Slot zero leaves the cast altogether.
                unsigned shift = ms % 60000 >= 59983;
                if (slot >= shift && swimmer_at(seeds, ms + 17, slot - shift, i, &next))
                    b->velocity = gain(minus(small(next.position), small(form.position)), 59 * Q);
            } else {
                static const int lane[SPECIES] = {0, 2, 0, 3, 0, 4, 5, 0, 6};
                int j = lane[c.kind] + (c.kind == YELLOWLINE && i >= 120);
                int index = i - (j == 1 ? 120 : 0);
                b->id = school_lane(j).first + index;
                agent *a = p->fish + b->id;
                b->velocity = a->velocity;
                b->velocity.y += vertical;
                const real u = ONE / Q;
                form.direction = (vec){a->heading.x * u, a->heading.y * u, a->heading.z * u};
                form.position = (vec){a->position.x * u, (a->position.y - drop) * u, a->position.z * u};
                school_form(j, seeds, index, ms, &form);
            }
            school_body(b, &form);
            if (b->id < FISH_COUNT) g->correction[b->id] = (xyz){0};
            // The entire prior sphere as well as the new one must lie
            // inside the broad phase, including during a scheduled dive.
            if (!p->tick || g->present[b->id] != p->tick) {
                for (int k = 0; k < 3; k++)
                    g->prior[b->id][k] = b->center[k];
            } else {
                for (int k = 0; k < 3; k++) {
                    xyz d = minus(g->prior[b->id][k], b->origin);
                    b->reach = high(b->reach, length_q(d) + b->radius[k] + 256);
                }
            }

            n++;
        }
    }
    if (g->count != n)
        for (int i = 0; i < n; i++)
            g->order[i] = i;
    g->count = n;
}

// Closest approach over the next three quarters of a second. Ignore
// receding pairs. Both members choose opposite sides even on axis.
xyz school_avoid(const hull *a, const hull *b) {
    xyz v = minus(a->velocity, b->velocity), d = minus(b->origin, a->origin);
    int speed = inner(v, v), dot = inner(v, d);
    if (speed < 4 || dot <= 0) return (xyz){0};
    int t = dot >= speed * 3 / 4 ? K(750) : divq(dot, speed);
    xyz aim = minus(d, gain(v, t));
    if (!inside(aim, a->reach + b->reach)) return (xyz){0};
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++) {
            xyz gap = minus(b->center[j], a->center[i]);
            int approach = inner(gap, v);
            if (approach <= 0) continue;
            int when = approach >= speed * 3 / 4 ? K(750) : divq(approach, speed);
            xyz miss = minus(gap, gain(v, when));
            if (!inside(miss, a->radius[i] + b->radius[j])) continue;
            xyz steer = reverse(miss);
            int norm = length_q(steer);
            if (norm < K(40) || approach >= speed * 3 / 4) {
                steer = mag(v.x) > mag(v.y) ? (xyz){-v.z, 0, v.x} : (xyz){0, -v.z, v.y};
                norm = length_q(steer);
            }
            return gain(steer, divq(K(750), norm));
        }
    return (xyz){0};
}

static int bounded(int x, int mid, int span) { return high(mid - span + 8, low(mid + span - 8, x)); }
static xyz permitted(const population *p, const hull *b, xyz delta) {
    if (b->id >= FISH_COUNT) return (xyz){0};
    const agent *a = p->fish + b->id;
    habitat h = school_lane(a->lane);
    xyz old = a->position, v = sum(old, delta);
    return minus((xyz){bounded(v.x, 0, h.spread), bounded(v.y, h.height, 2 * Q),
                       bounded(v.z, -h.distance - 2 * Q, 2 * Q)},
                 old);
}
static void move(population *p, school_grid *g, hull *b, xyz delta) {
    agent *a = p->fish + b->id;
    delta = permitted(p, b, delta);
    a->position = sum(a->position, delta);
    g->correction[b->id] = sum(g->correction[b->id], delta);
    b->origin = sum(b->origin, delta);
    for (int k = 0; k < 3; k++)
        b->center[k] = sum(b->center[k], delta);
}

static bool separate(population *p, school_grid *g, hull *a, hull *b, int pass) {
    if (a->id >= FISH_COUNT && b->id >= FISH_COUNT) return false;
    int depth = 0;
    xyz normal = {0};
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++) {
            xyz d = minus(a->center[i], b->center[j]);
            int r = a->radius[i] + b->radius[j];
            if (r <= depth) continue;
            // Test the entire relative centre segment. If its nearest
            // point is interior, a correction at the endpoint contributes
            // only that fraction of its size at the time of approach.
            int fraction = Q;
            int64_t excess = norm2(d) - (int64_t)r * r;
            if (excess >= 0) {
                if (!p->tick) continue;
                xyz start = minus(g->prior[a->id][i], g->prior[b->id][j]);
                xyz v = minus(d, start);
                int64_t vv = norm2(v);
                // A chord can cut into the sphere only if its squared
                // length exceeds the endpoint's squared clearance.
                if (excess >= vv) continue;
                int64_t slope = (int64_t)d.x * v.x + (int64_t)d.y * v.y + (int64_t)d.z * v.z;
                if (slope <= 0 || slope >= vv || (__int128)excess * vv >= (__int128)slope * slope) continue;
                fraction = high(1, Q - (int)(slope * Q / vv));
                d = sum(start, gain(v, fraction));
            }
            if (depth && !inside(d, r - depth)) continue;
            int len = length_q(d);
            depth = high(1, divq(r - len, high(Q / 8, fraction)));
            normal = len < K(10) ? (xyz){0, Q, 0} : gain(d, divq(Q, len));
        }
    if (!depth) return false;
    // When opposing lane walls absorb the normal impulse, separate
    // in their tangent plane. Near a saddle between adjacent spheres
    // the contact normals alternate. Prefer their common lateral axis.
    if (pass >= 8) {
        xyz free = minus(permitted(p, a, normal), permitted(p, b, reverse(normal)));
        int room = inner(free, normal);
        if (room < Q / 2) {
            if (mag(normal.y) > K(700)) {
                xyz along = minus(a->center[0], a->center[2]);
                if (a->id >= FISH_COUNT) along = minus(b->center[0], b->center[2]);
                xyz across = {-along.z, 0, along.x};
                if (inner(minus(g->prior[a->id][1], g->prior[b->id][1]), across) < 0)
                    across = reverse(across);
                if (length_q(across) > K(100)) free = across;
            }
            if (length_q(free) < K(10)) free = mag(normal.x) > K(700) ? (xyz){0, 0, Q} : (xyz){Q, 0, 0};
            normal = gain(free, divq(Q, length_q(free)));
            depth = low(K(30), high(K(8), 4 * depth));
        }
    }
    int amount = depth + K(9);
    if (a->id < FISH_COUNT && b->id < FISH_COUNT) amount /= 2;
    xyz shift = gain(normal, amount);
    if (a->id < FISH_COUNT) move(p, g, a, shift);
    if (b->id < FISH_COUNT) move(p, g, b, reverse(shift));
    return true;
}

// Insertion sort is linear on nearly ordered frames. Recheck every
// displaced body, including bodies moved by a neighbour's correction.
void school_resolve(population *p, school_grid *g) {
    int *left = g->left, *dirty = g->dirty;
    int n = g->count;
    for (int i = 0; i < n; i++)
        dirty[i] = 0;
    for (int pass = 0; pass < 96; pass++) {
        bool changed = false;
        for (int i = 0; i < n; i++) {
            int id = g->order[i];
            hull *b = g->bodies + id;
            left[id] = b->origin.x - b->reach;
            int k = i;
            while (k && left[g->order[k - 1]] > left[id]) {
                g->order[k] = g->order[k - 1];
                k--;
            }
            g->order[k] = id;
        }
        int edge = INT32_MIN;
        for (int i = 0; i < n; i++) {
            int id = g->order[i];
            hull *a = g->bodies + id;
            edge = high(edge, a->origin.x + a->reach);
            g->right[i] = edge;
            if (dirty[id] < pass) continue;
            for (int j = i + 1; j < n; j++) {
                int k = g->order[j];
                if (left[k] > a->origin.x + a->reach) break;
                hull *b = g->bodies + k;
                if (inside(minus(a->origin, b->origin), a->reach + b->reach) && separate(p, g, a, b, pass)) {
                    dirty[id] = dirty[k] = pass + 1;
                    changed = true;
                }
            }
            if (!pass) continue;
            for (int j = i - 1; j >= 0; j--) {
                int k = g->order[j];
                if (g->right[j] < left[id]) break;
                if (dirty[k] >= pass) continue;
                hull *b = g->bodies + k;
                if (inside(minus(a->origin, b->origin), a->reach + b->reach) && separate(p, g, a, b, pass)) {
                    dirty[id] = dirty[k] = pass + 1;
                    changed = true;
                }
            }
        }
        if (!changed) break;
    }
}

void school_contacts(population *p, school_grid *g, const scene_seeds *seeds) {
    collect(p, g, seeds);
    school_resolve(p, g);
    school_predict(p, g);
}

void school_predict(population *p, school_grid *g) {
    int n = g->count;
    // Scan all kinds in both directions, including behind the blind
    // cone. Stagger observations over 10 ticks. A 45 tick horizon leaves
    // at least 35 ticks of warning and steering persists between scans.
    for (int i = 0; i < n; i++) {
        hull *a = g->bodies + i;
        for (int k = 0; k < 3; k++)
            g->prior[a->id][k] = a->center[k];
        g->present[a->id] = p->tick + 1;
        if (a->id >= FISH_COUNT || (p->tick % 3600 && (p->tick + a->id) % 10)) continue;
        xyz turn = {0};
        for (int j = 0; j < n; j++) {
            hull *b = g->bodies + j;
            int r = a->reach + b->reach;
            if (mag(a->origin.z - b->origin.z) > r + mag(a->velocity.z - b->velocity.z) ||
                mag(a->origin.x - b->origin.x) > r + mag(a->velocity.x - b->velocity.x) ||
                mag(a->origin.y - b->origin.y) > r + mag(a->velocity.y - b->velocity.y))
                continue;
            turn = sum(turn, school_avoid(a, b));
        }
        p->avoidance[a->id] = turn;
    }
}
