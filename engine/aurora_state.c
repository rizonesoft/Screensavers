#include "scene_math.h"

bool aurora_at(const im_saver_config *cfg, sky *out) {
    if (!out || !im_engine_validate_config(cfg)) return false;
    extended t = seconds(cfg->time_ms);
    *out = (sky){.pole=unit((vec){D(250),D(800),D(550)}),
                 .angle=phase_r(product(t,D(22))/10), .pitch=D(235),
                 .lens_x=D(560)*cfg->width/cfg->height, .lens_y=D(560)};
    for (int k=0; k<3; ++k) out->fold[k] = product(t,D(30+6*k));
    return true;
}

bool sky_star(const sky *s, const scene_seeds *seeds, unsigned index, vec *out) {
    if (!s || !seeds || !out || index >= 2600) return false;
    *out = sky_direction(s, seeds->sky + index);
    return true;
}

vec sky_direction(const sky *s, const instance *star) {
    const real *r = star->v;
    real y = 2*r[0]-ONE, f = mul(r[1],TAU), radius = root_r(ONE-mul(y,y));
    vec d = {mul(radius,cosine_r(f)),y,mul(radius,sine_r(f))};
    real c = cosine_r(s->angle);
    return plus(plus(scale(d,c),scale(cross(s->pole,d),sine_r(s->angle))),
                scale(s->pole,mul(dot(s->pole,d),ONE-c)));
}

bool curtain_z(const sky *state, unsigned k, real x, real *out) {
    if (!state || !out || k >= 3 || x < -13*ONE || x > 13*ONE) return false;
    extended s = state->fold[k];
    *out = D(1750+1550*k+420*k*k)
        + mul(D(550+200*k),sine_r(mul(x,D(620))+D(2300*k)+product(s,D(1700))))
        + mul(D(300),sine_r(mul(x,D(1450))-D(1100*k)-product(s,D(2900))+mul(D(800),sine_r(x/2+s))))
        + mul(D(105),sine_r(mul(x,D(3600))+product(s,D(6100))+k*ONE))
        + mul(D(34),sine_r(mul(x,D(8300))-product(s,D(9700))+mul(D(1300),sine_r(mul(x,D(2100))))));
    return true;
}
