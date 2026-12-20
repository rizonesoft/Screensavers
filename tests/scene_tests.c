#include "scene.h"
#include "scene_vectors.h"

#define COUNT(a) (sizeof(a)/sizeof((a)[0]))
#define TEST(expr,code) do { if (!(expr)) return code; } while (0)
#define XYZ(v) (v).x,(v).y,(v).z

static scene_seeds seeds, other;
static im_saver_config cfg = {.width=960,.height=540,.year=2026,.month=12,.day=17};

static bool close_to(real a, real b) {
    return a > b-ONE/4096 && a < b+ONE/4096;
}

static bool same_angle(real a, real b) {
    real delta = a%TAU - b%TAU;
    return close_to(delta%TAU,0) || close_to(delta%TAU,TAU) || close_to(delta%TAU,-TAU);
}

static bool matches(const real *values, const real *expected, unsigned n) {
    for (unsigned i=0; i<n; ++i)
        if (!close_to(values[i],expected[i])) return false;
    return true;
}

static uint32_t next_word(uint32_t *s) {
    *s = (uint32_t)(1664525ULL * *s + 1013904223);
    return *s;
}

/* Independent binary32 rounding by bit significance. */
static bool stream(uint32_t *s, const instance *v, unsigned n) {
    for (unsigned i=0; i<n; ++i) {
        for (int j=0; j<8; ++j) {
            uint64_t x = next_word(s);
            unsigned bits = 0;
            for (uint64_t t=x; t; t>>=1) ++bits;
            if (bits > 24) {
                unsigned shift = bits-24;
                x = ((x+(1u<<(shift-1))-1+((x>>shift)&1))>>shift)<<shift;
            }
            if (v[i].v[j] != (real)x*256) return false;
        }
    }
    return true;
}

static int seed_tests(void) {
    scene_init(&seeds,12345);
    scene_init(&other,0);
    uint32_t state = 12345;
    for (int i=0; i<82336; ++i) next_word(&state);
    TEST(stream(&state,seeds.sky,2600) && stream(&state,seeds.yellow,420) &&
         stream(&state,seeds.snow,700) && stream(&state,seeds.stars,7000), 130);
    TEST(seeds.stars[0].v[0] != other.stars[0].v[0],131);
    state = 4102;
    TEST(stream(&state,seeds.jack,7),154);
    state = 4104;
    TEST(stream(&state,seeds.sardine,140),155);
    state = 4106;
    TEST(stream(&state,seeds.barracuda,4),156);
    state = 4107;
    TEST(stream(&state,seeds.banner,48),157);
    state = 4109;
    TEST(stream(&state,seeds.tuna,5),158);
    scene_init(&other,12345);
    const unsigned counts[] = {7000,3000,1700}, distances[] = {70,26,11};
    const real gains[] = {ONE*7/10, ONE, ONE*6/5};
    for (int k=0; k<3; ++k) {
        TEST(star_layers[k].count == counts[k] && star_layers[k].far_z == distances[k] &&
             close_to(star_layers[k].gain,gains[k]),132);
        for (unsigned i=0; i<counts[k]; ++i)
            for (int j=0; j<8; ++j) TEST(seeds.stars[i].v[j] == other.stars[i].v[j],133);
    }
    const int effects[][3] = {{IM_SAVER_STARFIELD,34,115},{IM_SAVER_DRIFT,22,125},
                              {IM_SAVER_AURORA,30,150},{IM_SAVER_GLYPHFALL,30,135}};
    for (unsigned i=0; i<COUNT(effects); ++i) {
        finish_settings f = finish[effects[i][0]];
        TEST(close_to(f.strength,effects[i][1]*ONE/100) && close_to(f.exposure,effects[i][2]*ONE/100),134);
    }
    return 0;
}

static int view_tests(void) {
    sky s;
    flight f;
    camera c;
    for (unsigned i=0; i<COUNT(cameras); ++i) {
        const real *r = cameras[i];
        cfg.time_ms=r[0]; cfg.width=r[1]; cfg.height=r[2];
        TEST(starfield_at(&cfg,&f) && drift_at(&cfg,&c) && aurora_at(&cfg,&s),135);
        real fields[] = {f.distance,f.speed,f.roll,f.x,f.y,f.aspect,
                        XYZ(c.eye),XYZ(c.forward),XYZ(c.right),XYZ(c.up),XYZ(c.sun),XYZ(c.sun_air),
                        c.lens_x,c.lens_y,s.pitch,s.lens_x,s.lens_y,s.angle};
        TEST(matches(fields,r+3,2) && same_angle(f.roll,r[5]) &&
             matches(fields+3,r+6,COUNT(fields)-4) && same_angle(s.angle,r[32]),136);
    }
    for (unsigned i=0; i<COUNT(folds); ++i) {
        const real *r = folds[i];
        real z;
        cfg.time_ms = r[0];
        TEST(aurora_at(&cfg,&s) && curtain_z(&s,r[1],r[2],&z),137);
        TEST(close_to(s.fold[r[1]],r[3]) && close_to(z,r[4]),138);
    }
    TEST(COUNT(rotations) == COUNT(cameras) && COUNT(rotations) >= 20,172);
    for (unsigned k=0; k<COUNT(rotations); ++k) {
        const real *matrix = rotations[k]+1;
        cfg.time_ms = rotations[k][0];
        TEST(aurora_at(&cfg,&s),139);
        TEST(close_to(s.pole.x,274193278466) && close_to(s.pole.y,877418491092) &&
             close_to(s.pole.z,603225212626),140);
        for (unsigned i=0; i<2600; ++i) {
            vec p;
            TEST(sky_star(&s,&seeds,i,&p),141);
            real values[] = {XYZ(p)};
            for (unsigned j=0; j<3; ++j) {
                extended expected = 0;
                for (unsigned l=0; l<3; ++l)
                    expected += (extended)sky_vectors[i][l]*matrix[3*l+j];
                TEST(close_to(values[j],expected/ONE),142);
            }
        }
    }
    return 0;
}

static int sea_tests(void) {
    static sea state;
    TEST(COUNT(water) >= 20*46 && COUNT(water)%46 == 0,173);
    for (unsigned i=0; i<COUNT(water); i+=46) {
        for (int k=0; k<2; ++k) {
            TEST(sea_at(water[i][0],k,&state),143);
            for (int j=0; j<46; ++j) {
                const real *r = water[i+j];
                wave a=state.waves[j];
                TEST(a.kx == r[1] && a.kz == r[2] && close_to(a.k,r[3]) &&
                     close_to(a.amplitude,r[4]) && close_to(a.speed,r[5]) &&
                     close_to(state.focus,r[6]) && same_angle(a.phase,r[7+k]),144);
            }
        }
    }
    return 0;
}

static int drift_tests(void) {
    company group;
    swimmer fish;
    for (unsigned i=0; i<COUNT(groups); ++i) {
        const real *r=groups[i];
        TEST(company_at(r[0],r[1],&group) && group.kind == r[2] &&
             close_to(group.age,r[3]) && group.count == r[4],145);
        TEST(!swimmer_at(&seeds,r[0],r[1],group.count,&fish),146);
    }
    for (unsigned i=0; i<COUNT(swimmers); ++i) {
        const real *r=swimmers[i];
        TEST(swimmer_at(&seeds,r[0],r[1],r[2],&fish),147);
        real values[] = {XYZ(fish.position),XYZ(fish.direction),fish.beat,fish.size,
                         fish.depth,fish.bank,fish.tint,fish.scar,fish.cover,fish.tone};
        TEST(company_at(r[0],r[1],&group),168);
        TEST(matches(values,r+3,6) && (group.kind==JELLY ? close_to(fish.beat,r[9]) :
             same_angle(fish.beat,r[9])) && matches(values+7,r+10,2) &&
             same_angle(fish.bank,r[12]) && matches(values+10,r+13,4),148);
    }
    return 0;
}

/* Compare fields, excluding any compiler padding. */
typedef struct {
    flight f;
    camera c;
    sky s;
    sea water[2];
    company groups[3];
    swimmer fish[3][420];
    real z[3];
    vec stars[2600];
} observation;

static bool observe(observation *o) {
    uint64_t ms = cfg.time_ms;
    if (!starfield_at(&cfg,&o->f) || !drift_at(&cfg,&o->c) || !aurora_at(&cfg,&o->s) ||
        !sea_at(ms,false,&o->water[0]) || !sea_at(ms,true,&o->water[1])) return false;
    for (unsigned k=0; k<3; ++k) {
        if (!curtain_z(&o->s,k,ONE,&o->z[k]) || !company_at(ms,k,&o->groups[k]) ||
            o->groups[k].count > COUNT(o->fish[k])) return false;
        for (unsigned j=0; j<o->groups[k].count; ++j)
            if (!swimmer_at(&seeds,ms,k,j,&o->fish[k][j])) return false;
    }
    for (unsigned i=0; i<COUNT(o->stars); ++i)
        if (!sky_star(&o->s,&seeds,i,&o->stars[i])) return false;
    return true;
}

static bool equal_fields(const real *a, const real *b, unsigned n) {
    for (unsigned i=0; i<n; ++i) if (a[i]!=b[i]) return false;
    return true;
}

#define VIEW(o) (o)->f.speed,(o)->f.roll,(o)->f.x,(o)->f.y,(o)->f.aspect, \
    XYZ((o)->c.eye),XYZ((o)->c.forward),XYZ((o)->c.right),XYZ((o)->c.up), \
    XYZ((o)->c.sun),XYZ((o)->c.sun_air),(o)->c.lens_x,(o)->c.lens_y, \
    XYZ((o)->s.pole),(o)->s.angle,(o)->s.pitch,(o)->s.lens_x,(o)->s.lens_y
#define ANIMAL(v) XYZ((v).position),XYZ((v).direction),(v).beat,(v).size,(v).depth, \
    (v).bank,(v).tint,(v).scar,(v).cover,(v).tone,(v).id

static bool identical(const observation *a, const observation *b) {
    real left[] = {VIEW(a)}, right[] = {VIEW(b)};
    if (a->f.distance!=b->f.distance || !equal_fields(left,right,COUNT(left))) return false;
    for (unsigned i=0; i<COUNT(a->stars); ++i) {
        vec x=a->stars[i], y=b->stars[i];
        if (x.x!=y.x || x.y!=y.y || x.z!=y.z) return false;
    }
    for (unsigned k=0; k<2; ++k) {
        if (a->water[k].focus!=b->water[k].focus) return false;
        for (unsigned j=0; j<46; ++j) {
            wave x=a->water[k].waves[j], y=b->water[k].waves[j];
            if (x.kx!=y.kx || x.kz!=y.kz || x.k!=y.k || x.amplitude!=y.amplitude ||
                x.speed!=y.speed || x.phase!=y.phase) return false;
        }
    }
    for (unsigned k=0; k<3; ++k) {
        company x=a->groups[k], y=b->groups[k];
        if (a->s.fold[k]!=b->s.fold[k] || a->z[k]!=b->z[k] ||
            x.kind!=y.kind || x.age!=y.age || x.count!=y.count) return false;
        for (unsigned j=0; j<x.count; ++j) {
            real u[]={ANIMAL(a->fish[k][j])}, v[]={ANIMAL(b->fish[k][j])};
            if (!equal_fields(u,v,COUNT(u))) return false;
        }
    }
    return true;
}

static int seeks(void) {
    /* Replay identical observations after dense and sparse callbacks with
       an independent second instance between them. */
    scene_init(&other,UINT32_MAX);
    cfg.width=960; cfg.height=540;
    static observation direct, stepped;
    swimmer original, replay, alternate;
    sky s;
    vec first, second, repeated;
    for (unsigned i=0; i<COUNT(cameras); ++i) {
        uint64_t ms = cameras[i][0];
        cfg.time_ms=ms;
        TEST(observe(&direct) && aurora_at(&cfg,&s),159);
        TEST(sky_star(&s,&seeds,i,&first) && sky_star(&s,&other,i,&second),160);
        TEST(first.x != second.x && sky_star(&s,&seeds,i,&repeated),161);
        TEST(first.x==repeated.x && first.y==repeated.y && first.z==repeated.z,162);
        for (unsigned stride=1; stride<=7; stride+=6) {
            for (unsigned j=0; j<60; j+=stride) {
                uint64_t back = 1000-(j*1000)/60;
                cfg.time_ms=ms>back ? ms-back : 0;
                TEST(observe(&stepped),163);
            }
            cfg.time_ms=ms;
            TEST(observe(&stepped),164);
            TEST(identical(&direct,&stepped),165);
        }
        TEST(swimmer_at(&seeds,ms%60000,0,0,&original) &&
             swimmer_at(&other,ms%60000,0,0,&alternate) &&
             swimmer_at(&seeds,ms%60000,0,0,&replay),166);
        TEST(original.position.x!=alternate.position.x && original.position.x==replay.position.x &&
             original.beat==replay.beat,167);
    }
    return 0;
}

static int playback(void) {
    flight f;
    camera c;
    sky s;
    static sea waves;
    company group;
    swimmer fish;
    cfg.width = 7680;
    cfg.height = 1;
    for (unsigned i=0; i<=36000; ++i) {
        cfg.time_ms = i*1000;
        TEST(starfield_at(&cfg,&f) && drift_at(&cfg,&c) && aurora_at(&cfg,&s) &&
             sea_at(cfg.time_ms,i%2,&waves),149);
        for (unsigned k=0; k<3; ++k) {
            TEST(company_at(cfg.time_ms,k,&group),150);
            if (group.count) TEST(swimmer_at(&seeds,cfg.time_ms,k,i%group.count,&fish),151);
        }
    }
    TEST(same_angle(0,TAU-1) && same_angle(1,-TAU) && !same_angle(TAU/2,0),169);
    const uint64_t endpoints[] = {604801000,86400000000ULL,UINT64_MAX/1000,UINT64_MAX};
    for (unsigned i=0; i<COUNT(endpoints); ++i) {
        cfg.time_ms = endpoints[i];
        TEST(starfield_at(&cfg,&f) && drift_at(&cfg,&c) && aurora_at(&cfg,&s) &&
             sea_at(cfg.time_ms,false,&waves) && sea_at(cfg.time_ms,true,&waves),152);
        extended base = (extended)(cfg.time_ms/10000)*51*ONE;
        TEST(f.distance > base-19*ONE && f.distance < base+70*ONE,153);
        for (unsigned k=0; k<3; ++k) {
            real z;
            TEST(curtain_z(&s,k,ONE,&z) && company_at(cfg.time_ms,k,&group),170);
            for (unsigned j=0; j<group.count; ++j)
                TEST(swimmer_at(&seeds,cfg.time_ms,k,j,&fish),171);
        }
    }
    return 0;
}

int scene_tests(void) {
    int result = seed_tests();
    if (!result) result = view_tests();
    if (!result) result = sea_tests();
    if (!result) result = drift_tests();
    if (!result) result = seeks();
    if (!result) result = playback();
    return result;
}
