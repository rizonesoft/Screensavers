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
    int n = gather(pool, s, &lab.seeds, ms, 960, 540);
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
    if (mode != 3) fish_draw(&lab.school, &lab.ocean, &lab.seeds, &cfg, layer);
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
        fish_draw(&lab.school, &lab.ocean, &lab.seeds, &cfg, layer);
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
