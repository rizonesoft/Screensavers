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
    for (unsigned i=0; i<n; ++i)
        for (int j=0; j<8; ++j) out[i].v[j] = rounded(rand_next(&seed));
    return seed;
}

void scene_init(scene_seeds *s, uint32_t seed) {
    if (!s) return;
    for (unsigned i=0; i<2800*6+256*256; ++i) rand_next(&seed);
    seed = fill(s->sky,2600,seed);
    seed = fill(s->yellow,420,seed);
    seed = fill(s->snow,700,seed);
    fill(s->stars,7000,seed);
    fill(s->jack,7,4102);
    fill(s->sardine,140,4104);
    fill(s->barracuda,4,4106);
    fill(s->banner,48,4107);
    fill(s->tuna,5,4109);
}

bool starfield_at(const im_saver_config *cfg, flight *out) {
    if (!out || !im_engine_validate_config(cfg) || cfg->time_ms > SCENE_MAX_MS) return false;
    real t = seconds(cfg->time_ms), phase = mul(t,TAU/46);
    real aspect = cfg->width*ONE/cfg->height;
    *out = (flight){
        mul(D(5100),t)-mul(20124161712970LL,sine_r(phase)),
        D(5100)-mul(D(2500),cosine_r(phase)),
        mul(D(160),sine_r(mul(t,D(41))))+mul(t,D(6)),
        mul(aspect,sine_r(mul(t,D(83)))/10),
        mul(D(70),sine_r(mul(t,D(61))+ONE)),aspect
    };
    return true;
}
