#include "saver.h"

#define CHECK(expr, code) do { if (!(expr)) return code; } while (0)

static int paint_tests(void) {
    uint8_t pixels[38] = {99};
    pixels[37] = 77;
    canvas c = {pixels+1, 36, 3, 3};
    rgb red = {200,0,0};
    point mid = {1,1};
    CHECK(fade(c, 255), 40);
    CHECK(soft_disc(c, mid, 2, red), 41);
    const uint8_t disc[] = {100,150,100,150,200,150,100,150,100};
    for (int i = 0; i < 9; ++i) CHECK(c.data[4*i] == disc[i], 42);
    CHECK(glow(c, mid, 2, (rgb){0,160,0}), 43);
    const uint8_t light[] = {40,90,40,90,160,90,40,90,40};
    for (int i = 0; i < 9; ++i) CHECK(c.data[4*i+1] == light[i], 44);
    CHECK(add_line(c, (point){INT32_MIN,1}, (point){INT32_MAX,1}, red), 45);
    CHECK(add_line(c, (point){1,10}, (point){1,-10}, red), 46);
    for (int i = 0; i < 9; ++i)
        CHECK(c.data[4*i] == (i%2 == 1 || i/3 == 1 ? 255 : 100), 47);
    uint8_t src[] = {0,0,0,0, 0,0,0,255, 0,0,0,255, 255,0,0,128};
    canvas tile = {src, sizeof src, 2, 2};
    CHECK(sprite(c, (point){-1,-1}, tile), 48);
    CHECK(c.data[0] == 178 && c.data[1] == 20 && c.data[3] == 255, 49);
    CHECK(sprite(c, (point){2,2}, tile) && c.data[32] == 100, 50);
    CHECK(fade(c, 128) && c.data[0] == 89 && c.data[1] == 10, 51);
    CHECK(soft_disc(c, (point){INT32_MIN,INT32_MAX}, INT32_MAX, red), 52);
    CHECK(add_line(c, (point){-3,4}, (point){4,4}, red) && c.data[0] == 89, 53);
    CHECK(pixels[0] == 99 && pixels[37] == 77, 54);
    CHECK(!sprite(c, mid, c) && !glow(c, mid, 0, red), 55);
    c.bytes--;
    CHECK(!fade(c, 0) && !enlarge(c, tile), 56);
    c.bytes++;
    CHECK(enlarge(c, tile), 57);
    const uint8_t ramp[] = {0,0,0,0,64,128,0,128,255};
    for (int i = 0; i < 9; ++i) CHECK(c.data[4*i] == ramp[i], 58);
    uint8_t axis[24];
    CHECK(enlarge((canvas){axis,24,1,6}, (canvas){src+8,8,1,2}), 59);
    for (int i = 0; i < 6; ++i) CHECK(axis[i*4] == 51*i, 60);
    CHECK(enlarge((canvas){axis,24,6,1}, (canvas){src+8,8,2,1}), 61);
    for (int i = 0; i < 6; ++i) CHECK(axis[i*4] == 51*i, 62);
    CHECK(!enlarge(c,c) && pixels[0] == 99 && pixels[37] == 77, 63);
    CHECK(fade(c,255) && add_line(c,(point){0,0},(point){2,2},red), 104);
    for (int i = 0; i < 9; ++i) CHECK(c.data[i*4] == (i%4 ? 0 : 200), 105);
    CHECK(sprite(c,(point){INT32_MAX,0},tile) && c.data[0] == 200, 106);
    CHECK(glow(c,(point){INT32_MIN,0},1,red) && c.data[0] == 200, 107);
    CHECK(fade(c,0) && c.data[0] == 200 && pixels[0] == 99 && pixels[37] == 77, 108);
    /* Double width uses paired interpolation, including both endpoints. */
    uint8_t pair[32];
    CHECK(enlarge((canvas){pair,32,4,2}, (canvas){src+8,8,2,1}), 234);
    for (int i=0; i<8; ++i) CHECK(pair[i*4] == 85*(i%4) && pair[i*4+3] == 255, 235);
    /* Compare packed RGB lanes to an exact rational 2x2 to 7x5 blend. */
    uint8_t colors[] = {255,0,13,255, 0,255,170,255, 11,24,255,255, 242,135,0,255};
    /* Double both axes. The two middle rows use different vertical
       weights, with the same rounded interpolation at either edge. */
    uint8_t square[4*4*4];
    CHECK(enlarge((canvas){square,sizeof square,4,4}, (canvas){colors,16,2,2}), 270);
    for (int y = 0; y < 4; ++y)
        for (int x = 0; x < 4; ++x)
            for (int k = 0; k < 4; ++k) {
                int expected = ((colors[k]*(3-x) + colors[4+k]*x)*(3-y) +
                                (colors[8+k]*(3-x) + colors[12+k]*x)*y + 4)/9;
                int error = square[(4*y+x)*4+k] - expected;
                CHECK(error >= -1 && error <= 1, 271);
            }
    uint8_t image[7*5*4];
    CHECK(enlarge((canvas){image,sizeof image,7,5}, (canvas){colors,16,2,2}), 125);
    for (int y = 0; y <= 4; ++y)
        for (int x = 0; x <= 6; ++x)
            for (int k = 0; k < 3; ++k) {
                int expected = ((colors[k]*(6-x) + colors[4+k]*x)*(4-y) +
                                (colors[8+k]*(6-x) + colors[12+k]*x)*y + 12)/24;
                int error = image[(7*y+x)*4+k] - expected;
                CHECK(error >= -1 && error <= 1, 126);
            }
    return 0;
}

typedef struct {
    unsigned ticks, ends, seed;
    unsigned *paints;
    im_saver_config *seen;
} probe;

static bool begin(void *memory, size_t capacity, const im_saver_config *cfg) {
    (void)capacity;
    probe *p = memory;
    *p = (probe){.seed=cfg->seed};
    return cfg->seed != 0;
}

static void tick(void *memory) {
    probe *p = memory;
    ++p->ticks;
}

static void draw(const void *memory, const im_saver_config *cfg, canvas target,
                  unsigned display_w, unsigned display_h) {
    (void)display_w;
    (void)display_h;
    const probe *p = memory;
    if (p->paints) ++*p->paints;
    if (p->seen) *p->seen = *cfg;
    for (unsigned i = 0; i < 4*target.w*target.h; i += 4) {
        target.data[i] = (uint8_t)(p->seed + p->ticks);
        target.data[i+1] = (uint8_t)cfg->width;
        target.data[i+2] = (uint8_t)(cfg->second + cfg->time_ms);
        target.data[i+3] = 255;
    }
}

static void finish(void *memory) { ++((probe *)memory)->ends; }

static const saver_ops ops = {sizeof(probe), _Alignof(probe), begin, tick, draw, finish};
static const im_saver_config initial = {
    .seed=1, .width=1, .height=1, .year=2026, .month=12, .day=20
};

static int cadence(uint32_t hz) {
    saver s = {0};
    struct { unsigned left; probe p; unsigned right; } guard = {123,{0},456};
    uint8_t pixels[6] = {77,0,0,0,0,88}, work[4];
    canvas out = {pixels+1,4,1,1}, tmp = {work,4,1,1};
    CHECK(saver_init(&s,ops,&guard.p,sizeof guard.p,initial,hz), 64);
    unsigned paints = 0, actual = 0;
    guard.p.paints = &actual;
    for (unsigned i = 0; i <= 60*hz; ++i) {
        uint64_t us = (1000000ULL*i+hz-1)/hz;
        frame_result result = saver_frame(&s,initial,us,out,tmp);
        unsigned due = hz <= 60 ? i : i*60/hz;
        CHECK(result == (!i || due > paints ? FRAME_PAINTED : FRAME_WAIT), 65);
        CHECK(guard.p.ticks == us*60/1000000, 66);
        CHECK(actual == due+1, 109);
        if (result == FRAME_PAINTED) {
            CHECK(pixels[1] == (uint8_t)(1 + guard.p.ticks), 67);
            if (i) ++paints;
        }
    }
    CHECK(guard.p.ticks == 3600 && paints == (hz < 60 ? hz*60 : 3600), 68);
    saver_end(&s);
    CHECK(guard.left == 123 && guard.right == 456 && guard.p.ends == 1, 69);
    CHECK(pixels[0] == 77 && pixels[5] == 88, 70);
    return 0;
}

static int lifecycle(void) {
    saver a = {0}, b = {0};
    probe p = {0};
    im_saver_config cfg = initial;
    uint8_t pixels[44], work[44];
    canvas out = {pixels,44,11,1}, tmp = {work,44,11,1};
    cfg.width = 11;
    CHECK(!saver_init(&a,ops,&p,sizeof p-1,cfg,60), 71);
    cfg.seed = 0;
    CHECK(!saver_init(&a,ops,&p,sizeof p,cfg,60), 72);
    saver_end(&a);
    CHECK(p.ends == 1, 73);
    cfg.seed = 7;
    CHECK(saver_init(&a,ops,&p,sizeof p,cfg,60), 74);
    CHECK(!saver_init(&a,ops,&p,sizeof p,cfg,60), 102);
    CHECK(saver_frame(&a,cfg,0,out,(canvas){pixels+1,44,11,1}) == FRAME_INVALID, 103);
    CHECK(saver_frame(&a,cfg,0,out,tmp) == FRAME_PAINTED && pixels[0] == 7, 75);
    CHECK(saver_frame(&a,cfg,16666,out,tmp) == FRAME_WAIT, 76);
    CHECK(saver_frame(&a,cfg,149666,out,tmp) == FRAME_PAINTED && p.ticks == 8, 77);
    CHECK(saver_frame(&a,cfg,282665,out,tmp) == FRAME_PAINTED && p.ticks == 16, 78);
    im_saver_config seen = {0};
    p.seen = &seen;
    cfg.hour = 23;
    cfg.minute = 59;
    cfg.second = 42;
    CHECK(saver_frame(&a,cfg,415666,out,tmp) == FRAME_PAINTED && p.ticks == 16 && pixels[2] == (42+282)%256, 79);
    CHECK(seen.hour == 23 && seen.minute == 59 && seen.second == 42, 110);
    cfg.year = 2027;
    cfg.month = 1;
    cfg.day = 1;
    cfg.hour = 1;
    cfg.minute = 2;
    CHECK(saver_frame(&a,cfg,10415666,out,tmp) == FRAME_PAINTED && p.ticks == 16, 80);
    CHECK(pixels[2] == (42+282)%256, 96);
    CHECK(seen.year == 2027 && seen.month == 1 && seen.day == 1 &&
          seen.hour == 1 && seen.minute == 2 && seen.second == 42, 111);
    CHECK(saver_frame(&a,cfg,10416666,out,tmp) != FRAME_INVALID && p.ticks == 17, 81);
    CHECK(saver_frame(&a,cfg,1,out,tmp) == FRAME_INVALID, 82);
    CHECK(saver_frame(&a,cfg,10450000,out,out) == FRAME_INVALID && p.ticks == 17, 83);
    cfg.width = 12;
    canvas short_row = {pixels,44,12,1};
    CHECK(saver_frame(&a,cfg,10450000,short_row,tmp) == FRAME_INVALID && p.ticks == 17, 97);
    CHECK(saver_frame(&a,cfg,10450000,out,tmp) == FRAME_INVALID && p.ticks == 17, 84);
    uint8_t new_pixels[48], new_work[48];
    canvas resized = {new_pixels,48,12,1}, replacement = {new_work,48,12,1};
    CHECK(saver_frame(&a,cfg,10450000,resized,replacement) == FRAME_PAINTED, 85);
    CHECK(p.ticks == 19 && new_pixels[44] == 26 && new_pixels[45] == 12 &&
          new_pixels[47] == 255 && seen.width == 12 && seen.time_ms == 316, 127);
    cfg.width = 11;
    const uint8_t widths[] = {10,8,7,6,6,7,8,10,11};
    uint64_t now = 10450000;
    for (int i = 0; i < 9; ++i) {
        for (int j = 0; j < (i < 5 ? 3 : 30); ++j) {
            saver_cost(&a, i < 5 ? 17000 : 8000);
            now += 20000;
            unsigned width = j == (i < 5 ? 2 : 29) ? widths[i] : (i ? widths[i-1] : 11);
            canvas reduced = {work,4*width,width,1};
            if (width < 11) {
                canvas small = {work,4*(width-1),width-1,1};
                CHECK(saver_frame(&a,cfg,now,out,small) == FRAME_INVALID, 112);
            }
            CHECK(saver_frame(&a,cfg,now,out,reduced) == FRAME_PAINTED, 86);
            CHECK(pixels[41] == width, 113);
        }
        CHECK(pixels[41] == widths[i], 87);
    }
    saver_end(&a);
    saver_end(&a);
    CHECK(p.ends == 1, 93);
    struct { probe state; uint8_t tail[4]; } padded = {0};
    CHECK(saver_init(&b,ops,&padded,sizeof padded,initial,60), 114);
    canvas tail = {padded.tail,4,1,1};
    CHECK(saver_frame(&b,initial,0,tail,tmp) == FRAME_INVALID, 115);
    CHECK(saver_frame(&b,initial,0,(canvas){pixels,4,1,1},tail) == FRAME_INVALID, 116);
    saver_end(&b);
    return 0;
}

typedef struct {
    unsigned left;
    probe state;
    unsigned right;
    uint8_t pixels[14], work[14];
    saver instance;
} fixture;

static int sequence(unsigned first, unsigned limit, uint8_t records[2][10000][12], bool compare) {
    fixture pair[2] = {0};
    for (unsigned k = first; k < limit; ++k) {
        fixture *f = pair+k;
        f->left = f->right = 123;
        f->pixels[0] = f->pixels[13] = f->work[0] = f->work[13] = 99;
        im_saver_config cfg = initial;
        cfg.seed += k;
        cfg.width = 3;
        CHECK(saver_init(&f->instance,ops,&f->state,sizeof f->state,cfg,60), 117);
    }
    for (unsigned i = 0; i < 10000; ++i) {
        for (unsigned k = first; k < limit; ++k) {
            fixture *f = pair+k;
            im_saver_config cfg = initial;
            cfg.seed += k;
            cfg.width = 3;
            canvas out = {f->pixels+1,12,3,1}, tmp = {f->work+1,12,3,1};
            if (i) saver_cost(&f->instance,k ? 20000 : (i%2 ? 18000 : 5000));
            uint64_t time = i*(20000ULL + k*1000);
            CHECK(saver_frame(&f->instance,cfg,time,out,tmp) == FRAME_PAINTED, 118);
            CHECK(f->state.ticks == time*60/1000000, 119);
            CHECK(out.data[0] == (uint8_t)(cfg.seed+f->state.ticks), 120);
            CHECK(out.data[1] == (k && i >= 9 ? 2 : 3), 121);
            for (int j = 0; j < 12; ++j) {
                if (compare) {
                    CHECK(records[k][i][j] == out.data[j], 122);
                } else records[k][i][j] = out.data[j];
            }
            CHECK(f->left == 123 && f->right == 123 && f->pixels[0] == 99 &&
                  f->pixels[13] == 99 && f->work[0] == 99 && f->work[13] == 99, 123);
            if (i == 9999) {
                saver_end(&f->instance);
                saver_end(&f->instance);
                CHECK(f->state.ends == 1, 124);
            }
        }
    }
    return 0;
}

int frame_tests(void) {
    static uint8_t records[2][10000][12];
    int result = paint_tests();
    if (!result) result = cadence(24);
    if (!result) result = cadence(60);
    if (!result) result = cadence(144);
    if (!result) result = lifecycle();
    if (!result) result = sequence(0,1,records,false);
    if (!result) result = sequence(1,2,records,false);
    if (!result) result = sequence(0,2,records,true);
    return result;
}
