#include "school.h"

/* Two metre cells with a one-cell border around the inhabited sea.
   Head zero marks the end, so slot zero is stored as one. */
static int cell(int x, int origin, int count) {
    int i = (x >> 17) + origin;
    return i < 1 ? 1 : (i >= count - 1 ? count - 2 : i);
}
static int box(xyz v) {
    return cell(v.x, 11, BOX_X) + BOX_X * (cell(v.y, 9, BOX_Y) + BOX_Y * cell(v.z, 17, BOX_Z));
}
void grid_start(school_grid *g) {
    for (unsigned i = 0; i < BOX_X * BOX_Y * BOX_Z; i++)
        g->head[i] = 0;
}
void grid_add(school_grid *g, const agent *fish, int i) {
    int c = box(fish[i].position);
    g->next[i] = g->head[c];
    g->head[c] = i + 1;
}
void grid_near(const school_grid *g, const agent *fish, int i, neighbours *out) {
    const agent *a = fish + i;
    xyz v = a->position, f = a->heading;
    int center = box(v);
    int64_t norm = (int64_t)f.x * f.x + (int64_t)f.y * f.y + (int64_t)f.z * f.z;
    // Distance occupies at most 37 bits at five metres. The low
    // nine bits break ties by identity. Compare one complete key.
    _Static_assert(FISH_COUNT <= 512, "Neighbour identity needs nine bits");
    uint64_t keys[NEAREST];
    for (int k = 0; k < NEAREST; k++)
        keys[k] = UINT64_MAX;
    out->n = out->examined = 0;
    int reach = (a->kind == JACK || a->kind == TUNA || a->kind == BARRACUDA) ? 5 : 2;
    int span = (reach + 1) / 2;
    int cx = center % BOX_X, cy = center / BOX_X % BOX_Y, cz = center / (BOX_X * BOX_Y);
    for (int z = high(-span, -cz); z <= low(span, BOX_Z - 1 - cz); z++)
        for (int y = high(-span, -cy); y <= low(span, BOX_Y - 1 - cy); y++) {
            int c = center + BOX_X * (y + BOX_Y * z);
            int start = span == 1 ? -1 : high(-span, 1 - cx),
                stop = span == 1 ? 1 : low(span, BOX_X - 2 - cx);
            if (span == 1 && !(g->head[c - 1] | g->head[c] | g->head[c + 1])) continue;
            for (int x = start; x <= stop; x++)
                for (int j = g->head[c + x] - 1; j >= 0; j = g->next[j] - 1) {
                    out->examined++;
                    if (i == j || a->kind != fish[j].kind) continue;
                    xyz w = fish[j].position;
                    int64_t dx = w.x - v.x, dy = w.y - v.y, dz = w.z - v.z;
                    int64_t r = dx * dx + dy * dy + dz * dz;
                    if (r > (int64_t)reach * reach * Q * Q) continue;
                    uint64_t key = ((uint64_t)r << 9) | j;
                    if (key >= keys[NEAREST - 1]) continue;
                    // Blind cone extends 30 degrees either side of directly aft.
                    int64_t dot = dx * f.x + dy * f.y + dz * f.z;
                    if (dot < 0 && (__int128)dot * dot * 4 > (__int128)3 * r * norm) continue;
                    for (int k = 0; k < NEAREST; k++) {
                        uint64_t old = keys[k];
                        keys[k] = key < old ? key : old;
                        key = key < old ? old : key;
                    }
                }
        }
    for (int k = 0; k < NEAREST && keys[k] != UINT64_MAX; k++) {
        out->distance[k] = keys[k] >> 9;
        out->index[k] = keys[k] & 511;
        out->n++;
    }
}
