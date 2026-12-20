#include <stddef.h>
#include "scene_math.h"
#include "random.h"

const layer star_layers[] = {{7000,70,D(700)}, {3000,26,ONE}, {1700,11,D(1200)}};
const finish_settings finish[IM_SAVER_COUNT] = {
    [IM_SAVER_STARFIELD]={D(340),D(1150)}, [IM_SAVER_DRIFT]={D(220),D(1250)},
    [IM_SAVER_AURORA]={D(300),D(1500)}, [IM_SAVER_GLYPHFALL]={D(300),D(1350)}
};

/* Round rand()/2^32 exactly as the page's Float32Array, including
   ties to even and the carry to 1. */
static real rounded(uint32_t word) {
    uint64_t step = 1;
    while (word/step >= (1u<<24)) step *= 2;
    uint64_t q = word/step, twice = 2*(word%step);
    if (twice > step || (twice == step && (q & 1))) ++q;
    return (real)(q*step)*256;
}

static uint32_t fill(instance *out, unsigned n, uint32_t seed) {
    if (!out) {
        for (unsigned i=0; i<n*8; ++i) rand_next(&seed);
        return seed;
    }
    for (unsigned i=0; i<n; ++i)
        for (int j=0; j<8; ++j) out[i].v[j] = rounded(rand_next(&seed));
    return seed;
}

/* Advance the page stream in one place, storing only requested populations. */
uint32_t sky_stream(uint32_t seed) {
    for (unsigned i=0; i<2800*6+256*256; ++i) rand_next(&seed);
    return seed;
}

static uint32_t before_stars(scene_seeds *s, uint32_t seed) {
    seed = fill(s ? s->sky : NULL, sizeof s->sky / sizeof(instance), sky_stream(seed));
    seed = fill(s ? s->yellow : NULL, sizeof s->yellow / sizeof(instance), seed);
    return fill(s ? s->snow : NULL, sizeof s->snow / sizeof(instance), seed);
}

uint32_t star_stream(uint32_t seed) {
    return before_stars(NULL, seed);
}

void star_next(instance *out, uint32_t *seed) {
    *seed = fill(out,1,*seed);
}

void scene_init(scene_seeds *s, uint32_t seed) {
    if (!s) return;
    seed = before_stars(s, seed);
    fill(s->stars,7000,seed);
    fill(s->jack,7,4102);
    fill(s->sardine,140,4104);
    fill(s->barracuda,4,4106);
    fill(s->banner,48,4107);
    fill(s->tuna,5,4109);
}

bool starfield_at(const im_saver_config *cfg, flight *out) {
    if (!out || !im_engine_validate_config(cfg)) return false;
    uint64_t ms = cfg->time_ms;
    extended t = seconds(ms);
    real phase = (real)(ms%46000)*TAU/46000;
    extended linear = (extended)(ms/10000)*51*ONE + (real)(ms%10000)*51*ONE/10000;
    real aspect = cfg->width*ONE/cfg->height;
    *out = (flight){
        linear-mul(20124161712970LL,sine_r(phase)),
        D(5100)-mul(D(2500),cosine_r(phase)),
        phase_r(mul(D(160),sine_r(product(t,D(41))))+product(t,D(6))),
        mul(aspect,sine_r(product(t,D(83)))/10),
        mul(D(70),sine_r(product(t,D(61))+ONE)),aspect
    };
    return true;
}
