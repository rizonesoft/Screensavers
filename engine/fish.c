#include "fish.h"

typedef struct {
    xyz fw, up, side, fog, attenuation, light;
    int beat, lit, against, phase, tail, size, tint, scar, depth, kind, id, incidence;
} pose;

static int lamp(int beam, int cover, int tone) {
    return times(times(mix(K(300), K(1150), cover), mix(K(420), K(2100), smooth(K(550), K(1100), beam))),
                 tone);
}
static pose orient(const animal *a, const water *s, extended t) {
    const swimmer *b = &a->body;
    vec f = b->direction, u = {0, ONE, 0};
    if (a->kind == MANTA) u.z = -D(950) - mul(D(180), sine_r(product(t, D(300))));
    if (a->kind == JELLY) f = (vec){ONE, 0, 0};
    vec side = unit(cross(f, u));
    u = plus(scale(cross(side, f), cosine_r(b->bank)), scale(side, sine_r(b->bank)));
    xyz p = small(b->position), rel = p;
    rel.y -= s->eye;
    int dist = high(1, length_q(rel));
    xyz v = gain(rel, divq(Q, dist));
    int sun = sat(inner(v, s->sun));
    int beam = focus_at(s, p, true), lit = lamp(beam, narrow(b->cover), narrow(b->tone));
    int strength = K(250) + times(K(850), focus_at(s, p, false));
    int depth = high(0, divq(-p.y, s->sun.y));
    xyz light = {times(K(620), fall(times(depth, K(150)))), times(K(950), fall(times(depth, K(40)))),
                 fall(times(depth, K(26)))};
    int z = high(K(200), a->z);
    int x = divq(inner(rel, s->r), z), y = divq(inner(rel, s->u), z);
    int shaft =
        shaft_at(s, Q / 2 + divq(low(s->lens, high(-s->lens, x)), s->lens) / 2, Q / 2 - divq(y, K(1200)));
    xyz fog = sum(ambient(s, v), gain((xyz){K(55), K(363), K(440)}, shaft));
    xyz fade = {fall(times(dist, K(80))), fall(times(dist, K(46))), fall(times(dist, K(38)))};
    return (pose){small(f),
                  small(u),
                  small(cross(f, u)),
                  fog,
                  fade,
                  gain(light, strength),
                  narrow(b->beat),
                  lit,
                  times(sq(sun), sun),
                  narrow(phase_r(product(t, D(1400)) + a->index * D(2100))),
                  narrow(phase_r(product(t, D(1100)) + a->index * D(2100))),
                  narrow(b->size),
                  narrow(b->tint),
                  narrow(b->scar),
                  narrow(b->depth),
                  a->kind,
                  narrow(b->id),
                  mag(inner(small(f), v))};
}
static xyz manta(const pose *a, int u, int v, int part) {
    int s = mag(u);
    if (part > 2 * Q)
        return (xyz){K(370) + times(K(170), v), -K(20) - times(K(60), sq(v)),
                     (part > 3 * Q ? 1 : -1) * (K(160) - times(K(20), v)) +
                         times(times(u, K(28)), Q - times(K(600), v))};
    if (part > Q)
        return (xyz){-K(380) - times(K(950), v), times(K(20), sinus(a->tail - 3 * v)),
                     times(times(K(11), u), Q - v)};

    int mid = times(s, (Q + s) / 2);
    int le = K(400) - times(K(600), mid) + times(K(50), fall(sq(divq(s - K(170), K(60)))));
    int te = low(le - K(15), -K(420) + times(K(110), s) +
                                 times(K(170), sinus(times(205887, s + times(K(400), times(s, Q - s))))));
    int thick = times(Q - s, K(4) + times(K(110), times(Q - s / 2, 4 * times(v, Q - v))));
    int beat = sinus(a->beat - times(K(1250), s));
    return (xyz){mix(le, te, v),
                 times(K(360), times((sq(s) + mid) / 2, beat)) + times(K(50), s) + times(part, thick),
                 times(u, Q - times(K(100), times(sq(s), Q + beat)))};
}
static xyz deform(const pose *a, const fish_vertex *v) {
    xyz p = {v->p[0] >> 8, v->p[1] >> 8, v->p[2] >> 8};
    int k = v->part >> 8;
    switch (a->kind) {
    case MANTA:
        return manta(a, p.x, p.y, k);
    case TURTLE:
        if (mag(k) == 2 * Q) {
            int span = divq(high(0, mag(p.z) - K(220)), K(580));
            p.y += times(times(K(260), span), sinus(a->beat - times(span, K(550))) - K(350));
            p.x -= times(times(K(240), span), sinus(a->beat - times(span, K(450)) + 102944));
        } else if (mag(k) == 3 * Q)
            p.y += times(K(30), sinus(a->beat + K(1400)));
        break;
    case JELLY:
        if (k == 0) {
            int con = 2 * a->beat - Q, rad = Q - times(times(K(220), con), Q - smooth(-K(60), K(250), p.y));
            p.x = times(p.x, rad);
            p.z = times(p.z, rad);
            p.y = times(p.y, Q + times(K(140), con));
        } else {
            int u = k - Q;
            p.x += times(times(K(120), u), sinus(a->phase - times(K(3200), u)));
            p.z += times(u / 10, sinus(a->tail - times(K(2800), u) + 102944));
        }
        break;
    default: {
        int amp = times(K(10) + times(K(95), sq(p.x)), kinds[a->kind].bend);
        // Restore the mean radius lost to the six inscribed chords.
        if (!k) p.z += p.z / 10;
        p.z += times(amp, sinus(a->beat - times(K(5400), p.x)));
        p.x = K(420) - p.x;
        p.y = times(p.y, a->depth);
    }
    }
    return p;
}
static xyz pigment(const pose *a, int part, int x, int y) {
    const anatomy *m = kinds + a->kind;
    xyz back = {m->back[0], m->back[1], m->back[2]}, accent = {m->accent[0], m->accent[1], m->accent[2]};
    if (a->kind == BANNER && part == 3) return blend(back, accent, smooth(K(130), K(410), y));
    if (part)
        return blend(sum(back, (xyz){K(60), K(60), K(60)}), accent,
                     part == 2 ? high(K(95), m->look[0]) : high(K(60), m->look[0] / 3));
    int eye = sq(x - K(77)) + sq(y - K(16));
    if (eye < sq(K(18))) return eye < sq(K(10)) ? (xyz){K(2), K(5), K(9)} : (xyz){Q, K(760), K(400)};
    xyz silver = {K(660) + a->tint / 6, K(740), K(800) - a->tint / 8};
    // Round the shoulder over a larger part of the deep hunters'
    // flanks. The narrow sardine retains a short silver transition.
    int shoulder = a->kind == JACK || a->kind == TUNA ? K(94) : K(58);
    xyz c = blend(silver, back, smooth(K(59) - shoulder, shoulder, y));
    c = blend(c, (xyz){K(930), K(950), K(940)}, Q - smooth(-K(96), -K(30), y));
    int line = mag(y - K(20) - times(K(26), sinus(times(x, K(3200)))));
    if (m->look[3])
        c = blend(back, accent, smooth(-K(180), K(890), sinus(x * 24 + K(300))));
    else {
        if (x > K(150) && line < K(15))
            c = blend(c, accent, times(m->look[0], Q - smooth(K(4), K(15), line)));
        if (x > K(220) && y > -K(40))
            c = gain(c, Q - times(m->look[1] / 8, smooth(K(150), K(750), sinus(46 * x + 10 * y))));
    }
    if (a->scar > K(680) && mag(x - K(340) - times(K(320), a->scar)) < K(28) &&
        mag(y - K(12) + times(K(42), a->id)) < K(8))
        c = blend(c, (xyz){K(780), K(760), K(720)}, K(280));
    return c;
}
static xyz modulate(xyz a, xyz b) { return (xyz){times(a.x, b.x), times(a.y, b.y), times(a.z, b.z)}; }
static xyz shade(const pose *a, int part, int x, int y) {
    xyz c;
    if (a->kind == MANTA) {
        int edge = smooth(K(350), K(940), mag(x) + y / 4);
        c = part > 1 ? (xyz){K(12), K(28), K(38)}
                     : blend((xyz){K(96), K(278), K(396)}, (xyz){K(6), K(22), K(32)}, edge);
        if (mag(mag(x) - K(120)) < K(50) && y > K(290) && y < K(580) &&
            mag(((y - K(280) + mag(x) / 2) % K(65)) - K(32)) < K(14))
            c = gain(c, K(420));
        if (part <= 1) c = gain(c, K(830) + times(K(230), smooth(K(180), K(810), y)));
    } else if (a->kind == TURTLE) {
        c = part ? (xyz){K(20), K(56), K(50)}
                 : blend((xyz){K(7), K(26), K(32)}, (xyz){K(21), K(48), K(43)},
                         (Q + times(sinus(x * 22), sinus(y * 44))) / 2);
        if (!part) c = blend(c, (xyz){K(230), K(326), K(208)}, Q - smooth(-K(45), -K(20), y));
        if (part == 2) c = blend(c, (xyz){K(115), K(212), K(187)}, smooth(-K(90), K(60), y));
        if (part == 1 && sq(x - K(630)) + sq(y - K(35)) < sq(K(28))) c = (xyz){K(2), K(5), K(9)};
    } else if (a->kind == JELLY) {
        int rim = high(smooth(K(235), K(410), mag(x)), Q - smooth(-K(170), -K(70), y));
        c = blend((xyz){K(96), K(380), K(630)}, (xyz){K(530), K(910), K(1150)}, sat(rim + a->beat / 6));
    } else {
        xyz alb = pigment(a, part, x, y);
        int facing = part ? K(640) : K(106) + times(K(610), smooth(-K(90), K(70), y));
        int under = part ? K(940) : mix(K(300), K(1120), smooth(-K(150), K(50), y));
        // Even outside a direct shaft, scattered skylight reaches thin fins
        // and the reflective side bands.
        int diffuse = part ? (a->kind == BANNER ? K(420) : K(330)) : (a->kind == BANNER ? K(320) : K(70));
        int brightness = times(times(high(diffuse, a->lit), under), Q - times(K(740), a->against));
        // The visible silver flank narrows when a swimmer turns into the view.
        if (!part) brightness = times(brightness, Q - times(K(360), sq(a->incidence)));
        xyz fill = {K(74), K(155), K(192)};
        c = gain(modulate(alb, sum(fill, gain(a->light, facing))), brightness);
        if (!part) {
            int reflection = times(K(32) + times(K(58), a->lit), Q - smooth(0, K(65), y));
            c = sum(c, gain(a->light, times(reflection, under)));
        }
        if (!part) {
            int glint = times(K(190), smooth(K(25), K(85), mag(y)));
            c = gain(c, Q - glint);
            int gill = x - K(212) + times(K(5580), sq(y - K(4)));
            if (mag(gill) < K(10)) c = gain(c, K(780) + times(K(220), smooth(0, K(10), mag(gill))));
            if (x < K(68) && mag(y + K(10) + times(K(300), x)) < K(3)) c = gain(c, K(400));
            if (sq(x - K(77)) + sq(y - K(16)) < sq(K(8))) c = (xyz){K(2), K(5), K(9)};
        }
        if (part) {
            int ray = part == 2 ? y * 470 : x * 370;
            c = gain(c, K(890) + times(K(110), sinus(ray)));
            if (part == 4) c = gain(c, K(640));
        }
        if (!part && x > K(230)) {
            // Scale rows have a bright trailing edge, broken at each half pitch.
            int row = (y * 104) >> 16, phase = (92 * x + (row & 1) * Q / 2) & 65535;
            int patches = times(sinus(x * 49 + a->id * 6), sinus(83 * y + x * 11));
            c = gain(c, K(952) + times(K(126), smooth(K(410), K(900), phase)) + patches / 11);
        }
        if (a->kind == BANNER) c = blend(c, a->fog, K(220));
    }
    return sum(a->fog, modulate(sum(c, gain(a->fog, -Q)), a->attenuation));
}
static int64_t edge(screen_point a, screen_point b, int x, int y) {
    return (int64_t)(b.x - a.x) * (y - a.y) - (int64_t)(b.y - a.y) * (x - a.x);
}
/* Four rotated sub-pixel samples retain narrow fins and tapering strands.
   Evaluate the edge functions once at the centre, then offset each by
   its constant derivatives. */
static inline unsigned coverage(int64_t value, int dx, int dy) {
    int a = 6 * dx + 2 * dy, b = 2 * dx - 6 * dy;
    return (value >= a) | ((value >= b) << 1) | ((value >= -a) << 2) | ((value >= -b) << 3);
}
static void triangle(const shoal *pool, const pose *pose_data, int face, int w, int h, composition pixels) {
    const fish_mesh *m = &kinds[pose_data->kind].cpu;
    const uint16_t *ix = m->indices + face * 3;
    screen_point a = pool->projected[ix[0]], b = pool->projected[ix[1]], c = pool->projected[ix[2]];
    // Internal edges share one centre sample. Only contour edges
    // need multisampling. This prevents seams between opaque faces.
    const uint8_t *adj = m->adjacent + 3 * face;
    int8_t facing = pool->facing[face];
    bool aa = pool->facing[adj[0]] != facing, ab = pool->facing[adj[1]] != facing,
         ac = pool->facing[adj[2]] != facing;
    bool solid = !aa && !ab && !ac;
    int border = solid ? 8 : 2;
    int x0 = high(0, (low(a.x, low(b.x, c.x)) + border - 1) >> 4),
        x1 = low(w - 1, (high(a.x, high(b.x, c.x)) - border) >> 4);
    int y0 = high(0, (low(a.y, low(b.y, c.y)) + border - 1) >> 4),
        y1 = low(h - 1, (high(a.y, high(b.y, c.y)) - border) >> 4);
    if (x1 < x0 || y1 < y0) return;
    int64_t area = edge(a, b, c.x, c.y);

    int sign = area < 0 ? -1 : 1;
    area *= sign;
    const fish_vertex *v = m->vertices + ix[0], *p = m->vertices + ix[1], *q = m->vertices + ix[2];
    int part = v->part >> 24;

    int base = pose_data->kind == JELLY              ? 75
               : kinds[pose_data->kind].bend && part ? (part == 4 ? 105 : 214)
                                                     : 256;
    for (int y = y0; y <= y1; y++)
        for (int x = x0; x <= x1; x++) {
            int64_t i = sign * edge(c, a, x * 16 + 8, y * 16 + 8),
                    j = sign * edge(a, b, x * 16 + 8, y * 16 + 8);
            int64_t k0 = area - i - j;
            int alpha = base;
            if (solid) {
                if ((i | j | k0) < 0) continue;
            } else {
                if ((!aa && k0 < 0) || (!ab && i < 0) || (!ac && j < 0)) continue;
                unsigned mask = 15;
                if (ab) mask &= coverage(i, c.y - a.y, a.x - c.x);
                if (ac) mask &= coverage(j, a.y - b.y, b.x - a.x);
                if (aa) mask &= coverage(k0, b.y - c.y, c.x - b.x);
                if (!mask) continue;
                static const uint8_t samples[] = {0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4};
                alpha = (base * samples[mask]) >> 2;
                if (i < 0) i = 0;
                if (j < 0) j = 0;
            }
            int64_t normal = i + j > area ? i + j : area;
            int u = (int)(i * Q / normal), t = (int)(j * Q / normal);
            int l = (v->p[0] >> 8) + times((p->p[0] - v->p[0]) >> 8, u) + times((q->p[0] - v->p[0]) >> 8, t);
            int r = (v->p[1] >> 8) + times((p->p[1] - v->p[1]) >> 8, u) + times((q->p[1] - v->p[1]) >> 8, t);
            xyz col = shade(pose_data, part, l, r);
            compose_sample(pixels, x, y, col, alpha);
        }
}
static void draw_one(shoal *pool, const animal *a, const water *s, extended t, int w, int h,
                     composition pixels) {
    pose o = orient(a, s, t);
    const fish_mesh *m = &kinds[a->kind].cpu;
    xyz center = small(a->body.position);
    for (unsigned i = 0; i < m->count; i++) {
        xyz p = deform(&o, m->vertices + i);
        xyz local = sum(gain(o.fw, p.x), sum(gain(o.up, p.y), gain(o.side, p.z)));
        pool->projected[i] = project(s, sum(center, gain(local, o.size)), w, h);
    }
    // Taper the manta tail to a subpixel ribbon in screen space.
    if (a->kind == MANTA) {
        for (unsigned i = 0; i < m->count; i++) {
            const fish_vertex *v = m->vertices + i;
            if (v->part == 2 << 24 && pool->projected[i].z) {
                pool->projected[i].y += (v->p[0] > 0 ? 1 : -1) * (7 - (v->p[1] >> 22));
            }
        }
    }
    pool->facing[255] = 0;
    for (int i = 0; i < 64; i++)
        pool->first[i] = -1;
    for (unsigned i = 0; i < m->faces; i++) {
        const uint16_t *ix = m->indices + 3 * i;
        int x = pool->projected[ix[0]].z, y = pool->projected[ix[1]].z, z = pool->projected[ix[2]].z;
        pool->facing[i] = 0;
        if (!x || !y || !z) continue;
        screen_point tip = pool->projected[ix[2]];
        int64_t area = edge(pool->projected[ix[0]], pool->projected[ix[1]], tip.x, tip.y);
        pool->facing[i] = (area > 0) - (area < 0);
        if (!area || (area > 0 && m->vertices[ix[0]].part == 0 && kinds[a->kind].bend)) continue;
        int bucket = low(63, high(0, 32 + (x + y + z - 3 * a->z) * 16 / (3 * o.size)));
        pool->next[i] = pool->first[bucket];
        pool->first[bucket] = i;
    }
    for (int i = 63; i >= 0; i--)
        for (int j = pool->first[i]; j >= 0; j = pool->next[j])
            triangle(pool, &o, j, w, h, pixels);
}
static int gather(shoal *pool, const water *s, const scene_seeds *seeds, uint64_t ms, int w, int h, const population *live) {
    int count = 0;
    for (unsigned slot = 0; slot < 3; slot++) {
        company group;
        company_at(ms, slot, &group);
        for (unsigned i = 0; i < group.count; i++) {
            animal a = {.kind = group.kind, .index = i};
            school_swimmer(live, seeds, ms, slot, i, &a.body);
            screen_point p = project(s, small(a.body.position), w, h);
            if (!p.z) continue;
            int margin = high(16, divq(narrow(a.body.size), high(Q / 2, p.z / 2)) * h / 4096);
            if (p.x < -margin || p.x > w * 16 + margin || p.y < -margin || p.y > h * 16 + margin) continue;
            a.z = p.z;
            int j = count;
            pool->list[count] = a;
            while (j && pool->list[pool->order[j - 1]].z < a.z) {
                pool->order[j] = pool->order[j - 1];
                j--;
            }
            pool->order[j] = count++;
        }
    }
    return count;
}
void fish_draw(shoal *pool, const water *s, const scene_seeds *seeds, const im_saver_config *cfg,
               composition pixels, const population *live) {
    int n = gather(pool, s, seeds, cfg->time_ms, cfg->width, cfg->height, live);
    for (int i = 0; i < n; i++)
        draw_one(pool, pool->list + pool->order[i], s, seconds(cfg->time_ms), cfg->width, cfg->height,
                 pixels);
}
