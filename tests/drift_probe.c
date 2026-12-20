#include <math.h>
/* Expose the actual Drift kernels to the host checks only. */
#include "drift.c"
#include "sea.c"
#include "fish.c"
static dive lab;

static im_saver_config config(unsigned w, unsigned h, uint64_t ms, unsigned seed) {
    return (im_saver_config){.saver = IM_SAVER_DRIFT,
                             .width = w,
                             .height = h,
                             .seed = seed,
                             .year = 2026,
                             .month = 1,
                             .day = 1,
                             .time_ms = ms};
}

int capture(uint8_t *pixels, int w, int h, uint64_t ms, unsigned seed, int mode) {
    im_saver_config cfg = config(w, h, ms, seed);
    static dive work;
    cfg.workspace = &work;
    cfg.workspace_bytes = sizeof work;
    if (!mode) return im_engine_render(&cfg, pixels);
    static playback player;
    if (!init(&player, sizeof player, &cfg)) return 0;
    canvas out = {pixels, 4u * w * h, w, h};
    paint(&player, &cfg, out, w, h);
    return 1;
}
int setup(int ms) {
    im_saver_config cfg = config(960, 540, ms, 12345);
    scene_init(&lab.seeds, 12345);
    water_init(&lab.ocean, &cfg, 960, 540);
    water *s = &lab.ocean;
    return s->w == 240 && s->h == 135 && s->nx == 120 && s->ny == 68;
}
int geometry(int k, int cpu, int *out) {
    const fish_mesh *m = cpu ? &kinds[k].cpu : &kinds[k].full;
    if (m->faces > 3000 || (cpu && (m->count > 120 || m->faces > 120))) return -1;
    for (unsigned i = 0; i < m->faces * 3; i++) {
        if (m->indices[i] >= m->count) return -1;
        const fish_vertex *v = m->vertices + m->indices[i];
        for (int j = 0; j < 3; j++)
            *out++ = v->p[j];
        for (int j = 0; j < 3; j++)
            *out++ = v->n[j];
        *out++ = v->part;
    }
    return m->faces;
}
void field(int *out, int *rays) {
    const water *s = &lab.ocean;
    for (int i = 0; i < 128 * 128; i++) {
        *out++ = s->cell[i].x;
        *out++ = s->cell[i].z;
        *out++ = s->caustic[i];
    }
    for (int y = 0; y < s->ny; y++)
        for (int x = 0; x < s->nx; x++) {
            xyz d = look(s, (2 * x + 1) * Q / (2 * s->nx), (2 * y + 1) * Q / (2 * s->ny));
            int j = ign(x, s->ny - y - 1);
            *rays++ = d.x;
            *rays++ = d.y;
            *rays++ = d.z;
            *rays++ = j;
            *rays++ = march_ray(s, d, j);
            *rays++ = s->shafts[y * s->nx + x];
            *rays++ = s->temp[y * s->nx + x];
        }
}
void optics(int *out) {
    water *s = &lab.ocean;
    for (int j = 0; j < 64; j++) {
        xyz d = look(s, Q / 2, Q * j / 64);
        xyz a = window(s, d, (xyz){0}), b = ambient(s, (xyz){d.x, -mag(d.y), d.z});
        *out++ = d.x;
        *out++ = d.y;
        *out++ = d.z;
        *out++ = a.x;
        *out++ = a.y;
        *out++ = a.z;
        *out++ = b.x;
        *out++ = b.y;
        *out++ = b.z;
    }
}
int school_at(int ms, int *out) {
    water *s = &lab.ocean;
    shoal *pool = &lab.school;
    int n = gather(pool, s, &lab.seeds, ms, 960, 540, NULL);
    for (int i = 0; i < n; i++) {
        animal *a = pool->list + pool->order[i];
        pose o = orient(a, s, seconds(ms));
        xyz p = small(a->body.position);
        screen_point pos = project(s, p, 960, 540);
        int row[] = {a->kind,
                     a->index,
                     pos.x,
                     pos.y,
                     a->z,
                     p.x,
                     p.y,
                     p.z,
                     focus_at(s, p, true),
                     narrow(a->body.cover),
                     narrow(a->body.tone),
                     o.lit,
                     o.size,
                     o.depth,
                     o.tint,
                     o.scar,
                     o.beat,
                     o.fw.x,
                     o.fw.y,
                     o.fw.z,
                     o.against,
                     o.attenuation.y,
                     narrow(a->body.direction.x),
                     narrow(a->body.direction.y),
                     narrow(a->body.direction.z),
                     o.id,
                     narrow(a->body.id)};
        for (unsigned j = 0; j < sizeof row / sizeof *row; j++)
            *out++ = row[j];
    }
    return n;
}
void isolated(uint8_t *pixels, int k, int phase) {
    water *s = &lab.ocean;
    im_saver_config cfg = config(96, 96, 3000, 12345);
    water_init(s, &cfg, 96, 96);
    animal a = {.kind = k,
                .z = 4 * Q,
                .body = {.direction = {ONE, 0, 0},
                         .position = plus(s->view.eye, scale(s->view.forward, 4 * ONE)),
                         .beat = phase * ONE,
                         .depth = ONE,
                         .cover = ONE / 2,
                         .tone = ONE,
                         .size = 2 * ONE,
                         .bank = D(220)}};
    if (k == MANTA || k == JELLY) a.body.size = ONE;
    composition layer = sea_image(&lab, 96, pixels);
    for (int i = 0; i < 24 * 24; i++)
        lab.image[i] = pixels[0] ? hdr((xyz){Q / 10, Q / 10, Q / 10}) : 0;
    draw_one(&lab.school, &a, s, seconds(3000), 96, 96, layer);
    for (int y = 0; y < 96; y++)
        for (int x = 0; x < 96; x++) {
            uint8_t *p = pixels + 4 * (96 * y + x);
            if (layer.covered[(y / 4) * 24 + x / 4] & bit_at(x, y)) {
                xyz c = fragment_at(p);
                p[0] = film(c.x) >> 8;
                p[1] = film(c.y) >> 8;
                p[2] = film(c.z) >> 8;
            }
        }
}
void markings(int k, int *out) {
    pose a = {.kind = k, .light = {Q, Q, Q}, .attenuation = {Q, Q, Q}, .lit = Q, .tint = Q, .scar = K(800)};
    for (int i = 0; i < 100; i++) {
        xyz c = pigment(&a, 0, i * Q / 100, K(15));
        *out++ = c.x;
        *out++ = c.y;
        *out++ = c.z;
    }
    *out++ = shade(&a, 0, K(300), -K(100)).y;
    *out++ = shade(&a, 0, K(300), 0).y;
    *out++ = shade(&a, 0, K(300), K(100)).y;
    *out++ = pigment(&a, 0, K(77), K(16)).y;
    *out++ = pigment(&a, 0, K(590), K(12)).y;
    a.scar = 0;
    *out++ = pigment(&a, 0, K(590), K(12)).y;
    a.against = Q;
    *out++ = shade(&a, 0, K(300), 0).y;
    a.tint = 0;
    *out++ = pigment(&a, 0, K(300), 0).x;
}
void particles(int ms, int *out) {
    for (int i = 0; i < 700; i++) {
        const real *r = lab.seeds.snow[i].v;
        xyz p = speck(r, seconds(ms));
        screen_point a = project(&lab.ocean, p, 960, 540);
        *out++ = p.x;
        *out++ = p.y;
        *out++ = p.z;
        *out++ = a.x;
        *out++ = a.y;
        *out++ = a.z;
        *out++ = length_q((xyz){p.x, p.y - lab.ocean.eye, p.z});
        *out++ = focus_at(&lab.ocean, p, false);
        *out++ = a.x >= -54 && a.x < 960 * 16 + 54 && a.y >= -54 && a.y < 540 * 16 + 54
                     ? shaft_at(&lab.ocean, a.x * 4096 / 960, a.y * 4096 / 540)
                     : 0;
    }
}
void controls(int ms, int mode, uint8_t *pixels) {
    setup(ms);
    im_saver_config cfg = config(960, 540, ms, 12345);
    if (mode == 1)
        for (int i = 0; i < 120 * 68; i++)
            lab.ocean.temp[i] = 0;
    if (mode == 2)
        for (int i = 0; i < 128 * 128; i++)
            lab.ocean.cell[i] = (differential){0};
    composition layer = sea_image(&lab, 960, pixels);
    if (mode != 3) fish_draw(&lab.school, &lab.ocean, &lab.seeds, &cfg, layer, NULL);
    if (mode != 4) snow(&lab, 960, 540, seconds(ms), layer);
    resolve(&lab, 960, 540, pixels);
}
void stages(int *out) {
    for (int i = 0; i < 1024; i++) {
        *out++ = film(i * 128);
        *out++ = vignette(i * 64, i * 64);
        *out++ = ign(i, 0);
    }
}
void radiance(int *out) {
    water *s = &lab.ocean;
    for (int y = 0; y < s->h; y++)
        for (int x = 0; x < s->w; x++) {
            xyz c = surface(s, (2 * x + 1) * Q / (2 * s->w), (2 * y + 1) * Q / (2 * s->h));
            *out++ = c.x;
            *out++ = c.y;
            *out++ = c.z;
        }
}

void fragments(int ms, int mode, int *out) {
    static uint8_t buf[960 * 540 * 4];
    setup(ms);
    im_saver_config cfg = config(960, 540, ms, 12345);
    composition layer = sea_image(&lab, 960, buf);
    if (mode == 1)
        for (int i = 0; i < 240 * 135; i++)
            lab.image[i] = 0;
    else
        fish_draw(&lab.school, &lab.ocean, &lab.seeds, &cfg, layer, NULL);
    if (mode != 2) snow(&lab, 960, 540, seconds(ms), layer);
    for (int y = 0; y < 540; y++)
        for (int x = 0; x < 960; x++) {
            if (!(layer.covered[(y / 4) * 240 + x / 4] & bit_at(x, y))) {
                out += 3;
                continue;
            }
            xyz c = fragment_at(buf + 4 * (y * 960 + x));
            *out++ = c.x;
            *out++ = c.y;
            *out++ = c.z;
        }
}

// A single bright foreground patch over black must light the surrounding water.
void halo_patch(uint8_t *buf) {
    setup(3000);
    composition layer = sea_image(&lab, 960, buf);
    for (int i = 0; i < 240 * 135; i++)
        lab.image[i] = 0;
    for (int y = 264; y < 272; y++)
        for (int x = 480; x < 488; x++)
            compose_sample(layer, x, y, (xyz){2 * Q, Q, 0}, 256);
    resolve(&lab, 960, 540, buf);
}

#include <string.h>
static reef run;
int replay(void) {
    im_saver_config cfg = config(160, 90, 0, 12345);
    static uint8_t image[160 * 90 * 4], saved[sizeof image], buffer[sizeof image];
    static population expected;
    canvas out = {image, sizeof image, 160, 90}, temp = {buffer, sizeof buffer, 160, 90};
    for (int burst = 1; burst <= 6; burst++) {
        saver loop = {0};
        if (!saver_init(&loop, drift_live_ops, &run, sizeof run, cfg, 60)) return 0;
        for (int tick = 0; tick <= 60; tick += burst) {
            unsigned us = (tick * 1000000 + 59) / 60;
            if (saver_frame(&loop, cfg, us, out, temp) != FRAME_PAINTED) return 0;
        }
        if (burst == 1) {
            expected = run.living;
            memcpy(saved, image, sizeof image);
        }
        if (run.living.tick != 60 || memcmp(&run.living, &expected, sizeof expected) ||
            memcmp(saved, image, sizeof image))
            return 0;
        if (saver_frame(&loop, cfg, 1000000, out, temp) != FRAME_WAIT) return 0;
        memset(image, 0, sizeof image);
        if (saver_frame(&loop, cfg, 3000000, out, temp) != FRAME_PAINTED ||
            memcmp(&run.living, &expected, sizeof expected) || memcmp(saved, image, sizeof image))
            return 0;
        saver_end(&loop);
    }
    return 1;
}

int living(uint8_t *out, unsigned second, int mode) {
    im_saver_config cfg = config(960, 540, second * 1000, 12345);
    if (!second && !begin_reef(&run, sizeof run, &cfg)) return 0;
    while (run.living.tick < second * 60)
        advance_reef(&run);
    if (run.living.tick != second * 60) return 0;
    population original = run.living;
    if (mode == 1) run.living.fish[250].heading = (xyz){0, Q / 2, -56756};
    if (mode == 2) run.living.water_offset.x += Q;
    paint_reef(&run, &cfg, (canvas){out, 4 * 960 * 540, 960, 540}, 960, 540);
    if (mode) run.living = original;
    return !memcmp(&run.living, &original, sizeof original);
}

/* Check the actual draw list on both sides of every handover, and
   halfway through each 12-second descent and ascent. */
int rotation(void) {
    im_saver_config cfg = config(960, 540, 0, 12345);
    if (!begin_reef(&run, sizeof run, &cfg)) return 0;
    const int moments[] = {0, 1, 6000, 12000, 38000, 48000, 54000, 59999};
    int visible = 0;
    for (int minute = 0; minute <= 9; minute++)
        for (int k = 0; k < 8; k++) {
            if (minute == 9 && k > 1) break;
            unsigned ms = minute * 60000 + moments[k];
            population before = run.living;
            while (run.living.tick < ms * 60 / 1000)
                advance_reef(&run);
            if (!setup(ms)) return 0;
            shoal *pool = &lab.school;
            int count = gather(pool, &lab.ocean, &lab.seeds, ms, 960, 540, &run.living);
            bool seen[SPECIES][250] = {0};
            for (int i = 0; i < count; i++) {
                animal *a = pool->list + i;
                int slot = (a->kind + 9 - minute) % 9;
                if (slot > 2 || a->index < 0 || a->index >= 250 || seen[a->kind][a->index]) return 0;
                seen[a->kind][a->index] = true;
                visible |= 1 << a->kind;
                swimmer expected;
                if (!swimmer_at(&lab.seeds, ms, slot, a->index, &expected)) return 0;
                if (a->body.size != expected.size || a->body.scar != expected.scar ||
                    a->body.id != expected.id)
                    return 0;
                if (a->kind == MANTA || a->kind == JELLY || a->kind == TURTLE) {
                    if (memcmp(&expected, &a->body, sizeof expected)) return 0;
                }
            }
            int first = 0;
            for (int j = 0; j < LANES_COUNT; j++) {
                habitat h = school_lane(j);
                int slot = (h.kind + 9 - minute) % 9;
                if (slot > 2) continue;
                company group;
                if (!company_at(ms, slot, &group)) return 0;
                int age = moments[k] + (2 - slot) * 60000;
                double q = fmin(1, fmin(age, 180000 - age) / 12000.);
                int drop = (int)(26 * Q * (1 - q * q * (3 - 2 * q)));
                for (int i = 0; i < h.count; i++) {
                    int index = i + (j == 1 ? 120 : 0);
                    agent *a = &run.living.fish[h.first + i];
                    if (minute && !k && slot < 2) {
                        agent prev = before.fish[h.first + i];
                        xyz v = a->velocity, correction = run.grid.correction[h.first + i];
                        if (length_q(correction) > Q / 4) return 0;
                        if (before.tick + 1 != run.living.tick || a->tone != prev.tone ||
                            a->position.x - prev.position.x != v.x / 60 + correction.x ||
                            a->position.y - prev.position.y != v.y / 60 + correction.y ||
                            a->position.z - prev.position.z != v.z / 60 + correction.z ||
                            inner(a->heading, prev.heading) < K(980))
                            return 0;
                    }
                    swimmer body = {0};
                    school_place(&run.living, &group, index, &body);
                    xyz p = small(body.position), dir = small(body.direction);
                    if (p.x != a->position.x || p.z != a->position.z || mag(p.y + drop - a->position.y) > 1 ||
                        memcmp(&dir, &a->heading, sizeof dir) || narrow(body.tone) != a->tone)
                        return 0;
                    screen_point pt = project(&lab.ocean, p, 960, 540);
                    if (pt.z && pt.x >= 0 && pt.x < 16 * 960 && pt.y >= 0 && pt.y < 16 * 540 &&
                        !seen[h.kind][index])
                        return 0;
                }
                first += h.count;
            }
            if ((minute == 0 && first != 257) || (minute == 8 && first != 262)) return 0;
        }
    return visible == (1 << SPECIES) - 1;
}

int details(void) {
    pose a = {.kind = MANTA, .attenuation = {Q, Q, Q}};
    int gill = shade(&a, 0, K(120), K(380)).y;
    int wing = shade(&a, 0, K(120), K(350)).y;
    if (gill * 2 >= wing) return 0;
    a.kind = TURTLE;
    if (shade(&a, 2, 0, 0).y <= shade(&a, 1, 0, 0).y) return 0;
    a.kind = BANNER;
    if (shade(&a, 0, K(45), 0).y <= shade(&a, 0, K(190), 0).y) return 0;
    if (shade(&a, 3, K(280), K(420)).y < K(15)) return 0;
    a.kind = JACK;
    a.lit = Q;
    a.light = (xyz){Q, Q, Q};
    if (pigment(&a, 0, K(720), K(85)).y <= kinds[JACK].back[1]) return 0;
    a.kind = YELLOWLINE;
    return shade(&a, 2, 0, 0).y > 0;
}

// Compare the two real meshes with the protective volumes using the
// painter's own bends, bank and world transform across the beat cycle.
int containment(void) {
    if (!setup(18000)) return -1;
    for (int kind = 0; kind < SPECIES; kind++) {
        unsigned ms = kind * 60000 + 18000;
        company group;
        company_at(ms, 0, &group);
        if (kind == MANTA) ms = 18000;
        for (int sample = 0; sample < 1024; sample++) {
            unsigned index = kind == MANTA ? 0 : sample % group.count;
            animal a = {.kind = kind, .index = index, .z = 12 * Q};
            if (!swimmer_at(&lab.seeds, ms, kind == MANTA ? 2 : 0, index, &a.body)) return -2;
            if (kind != JELLY && kind != MANTA && kind != TURTLE) {
                a.body.depth = mul(kind == JACK     ? D(1320)
                                   : kind == BANNER ? D(1120)
                                   : kind == TUNA   ? D(1020)
                                                    : D(950),
                                   D(1090));
                a.body.direction = unit((vec){ONE, (sample % 5 - 2) * ONE / 3, (sample % 7 - 3) * ONE / 4});
            }
            a.body.beat = sample * (kind == JELLY ? ONE : TAU) / 1024;
            hull b = {.kind = kind};
            school_body(&b, &a.body);
            pose o = orient(&a, &lab.ocean, seconds(ms + sample * 97));
            for (int cpu = 0; cpu < 2; cpu++) {
                const fish_mesh *mesh = cpu ? &kinds[kind].cpu : &kinds[kind].full;
                for (unsigned i = 0; i < mesh->count; i++) {
                    const fish_vertex *v = mesh->vertices + i;
                    int part = mag(v->part >> 8);
                    if (kind == MANTA) {
                        // The outer pectoral fins are excluded, the
                        // central disc, horns and tail are protected.
                        if (part == Q && mag(v->p[0] >> 8) > K(350)) continue;
                    } else if (kind == TURTLE) {
                        if (part >= 2 * Q) continue;
                    } else if (kind != JELLY && part)
                        continue;
                    xyz p = deform(&o, v);
                    xyz local = sum(gain(o.fw, p.x), sum(gain(o.up, p.y), gain(o.side, p.z)));
                    xyz point = sum(small(a.body.position), gain(local, o.size));
                    int k = 0;
                    for (; k < 3; k++) {
                        int64_t x = point.x - b.center[k].x, y = point.y - b.center[k].y,
                                z = point.z - b.center[k].z;
                        if (x * x + y * y + z * z <= (int64_t)b.radius[k] * b.radius[k]) break;
                    }
                    if (k == 3) return (kind + 1) * 10000000 + sample * 10000 + i;
                }
            }
        }
    }
    return 0;
}
