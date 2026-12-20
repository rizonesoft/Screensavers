/* Expose the actual star kernel and ray samples to the host checks only. */
#include "starfield.c"
#include "clouds.c"

static im_saver_config config(unsigned w, unsigned h, uint64_t ms, unsigned seed) {
    return (im_saver_config){.saver = IM_SAVER_STARFIELD,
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
    if (!mode) return im_engine_render(&cfg, pixels);
    static instance stars[7000];
    if (!init(stars, sizeof stars, &cfg)) return 0;
    canvas out = {pixels, 4u * w * h, w, h};
    paint(stars, &cfg, out, w, h);
    return 1;
}

int projections(int *out, int w, int h, uint64_t ms) {
    im_saver_config cfg = config(w, h, ms, 12345);
    flight f;
    if (!starfield_at(&cfg, &f)) return 0;
    real cs = cosine_r(f.roll), sn = sine_r(f.roll);
    for (int l = 0; l < 3; ++l) {
        int far = star_layers[l].far_z;
        real phase =
            (real)(((uint64_t)(f.distance >> 40) % far * ONE + ((uint64_t)f.distance & (ONE - 1))) / far);
        uint32_t seed = star_stream(cfg.seed);
        for (unsigned i = 0; i < star_layers[l].count; ++i) {
            instance temp;
            star_next(&temp, &seed);
            streak s;
            if (project(&s, &temp, &f, l, w, h, cs, sn, phase)) {
                out[0] = s.x;
                out[1] = s.y;
                out[2] = s.ex;
                out[3] = s.ey;
                out[4] = s.rad;
                out[5] = s.lum;
                out[6] = s.depth;
                out[7] = s.tint.r;
                out[8] = s.tint.g;
                out[9] = s.tint.b;
            }
            out += 10;
        }
    }
    return 1;
}

void profile(uint8_t *pixels, int length, int transmission, int far) {
    for (int i = 0; i < 129 * 65; ++i)
        pixels[4 * i + 3] = transmission;
    streak s = {64 * 256 + 128, 32 * 256 + 128, (64 - length) * 256 + 128,
                32 * 256 + 128, 4 * 256,        far ? Q : 0,
                Q / 4,          {255, 255, 255}};
    draw_star(pixels, 129, 65, &s);
}

void clouds(int *out, uint64_t ms) {
    im_saver_config cfg = config(960, 540, ms, 12345);
    flight f;
    starfield_at(&cfg, &f);
    view v = cloud_view(&f);
    for (int j = 0; j < 68; ++j)
        for (int i = 0; i < 120; ++i) {
            int x = (int)((int64_t)(2 * i + 1 - 120) * 960 * Q / (120 * 540)), y = (68 - 2 * j - 1) * Q / 68;
            haze c = cloud_ray(&v, x, y);
            out[0] = c.r;
            out[1] = c.g;
            out[2] = c.b;
            out[3] = c.t;
            out += 4;
        }
}

/* Find matched gas samples facing the source and screened by the same
   bank. Shadow is the optical depth along the three incident-light steps. */
static int reference_shadow(const view *v, xyz p) {
    /* Independently rounded Q16 cumulative positions along (-.650,.692,.314).
       Segment lengths are .180, .490 and 1.334. */
    xyz a = {p.x - 7667, p.y + 8162, p.z + 3703};
    xyz b = {p.x - 28540, p.y + 30384, p.z + 13786};
    xyz c = {p.x - 85365, p.y + 90882, p.z + 41237};
    return (int)((int64_t)density(v, a, 45875, 0) * 11796 / 65536 +
                 (int64_t)density(v, b, 0, 0) * 32113 / 65536 + (int64_t)density(v, c, 0, 0) * 87425 / 65536);
}
int lighting(int *counts, uint64_t ms) {
    im_saver_config cfg = config(960, 540, ms, 12345);
    flight f;
    starfield_at(&cfg, &f);
    view v = cloud_view(&f);
    for (int i = -40; i < 40; ++i)
        for (int j = -24; j < 24; ++j)
            for (int k = 0; k < 48; ++k) {
                xyz p = {i * Q / 3, j * Q / 3, k * Q / 3};
                int dust = 0, d = density(&v, p, Q, &dust);
                if (d <= K(70)) continue;
                int sh = reference_shadow(&v, p);
                if (shadow(&v, p) != sh) return 0;
                int light = illumination(fall(sh * 6), fall(times(sh, K(1750))));
                if (d < K(400) && sh < K(60)) counts[3] = low(counts[3], light);
                if (d < K(400) && sh > K(500)) counts[4] = high(counts[4], light);
                counts[0] += d < K(400) && sh < K(60);
                counts[1] += d < K(400) && sh > K(500);
                counts[2] += dust > K(650) && d > K(200);
            }
    return counts[0] && counts[1] && counts[2];
}

/* A controlled gradient with no stars isolates the final quantizer. */
void gradient(uint8_t *pixels) {
    view v = {0};
    v.cs = Q;
    background(pixels, &v, 960, 540);
}

/* Independently compose the three specified populations, then omit each
   in turn and count the pixels that depended on its contribution. */
void compose(uint8_t *pixels, uint64_t ms, int omit) {
    static scene_seeds all;
    scene_init(&all, 12345);
    im_saver_config cfg = config(960, 540, ms, 12345);
    flight f;
    starfield_at(&cfg, &f);
    view v = cloud_view(&f);
    background(pixels, &v, 960, 540);
    real cs = cosine_r(f.roll), sn = sine_r(f.roll);
    const unsigned counts[] = {7000, 3000, 1700}, depths[] = {70, 26, 11};
    for (int l = 0; l < 3; ++l) {
        if (l == omit) continue;
        real phase = (real)(f.distance / depths[l]) % ONE;
        for (unsigned i = 0; i < counts[l]; ++i) {
            streak s;
            if (project(&s, &all.stars[i], &f, l, 960, 540, cs, sn, phase)) draw_star(pixels, 960, 540, &s);
        }
    }
}
