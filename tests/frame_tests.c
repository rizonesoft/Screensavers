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
    return 0;
}

typedef struct {
    unsigned ticks, ends, seed;
} probe;

static bool begin(void *memory, const im_saver_config *cfg) {
    probe *p = memory;
    *p = (probe){0,0,cfg->seed};
    return cfg->seed != 0;
}

static void tick(void *memory) {
    probe *p = memory;
    ++p->ticks;
}

static void draw(const void *memory, const im_saver_config *cfg, canvas target) {
    const probe *p = memory;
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
    unsigned paints = 0;
    for (unsigned i = 0; i <= 60*hz; ++i) {
        uint64_t us = (1000000ULL*i+hz-1)/hz;
        frame_result result = saver_frame(&s,initial,us,out,tmp);
        unsigned due = hz <= 60 ? i : i*60/hz;
        CHECK(result == (!i || due > paints ? FRAME_PAINTED : FRAME_WAIT), 65);
        CHECK(guard.p.ticks == us*60/1000000, 66);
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
    probe p = {0}, q = {0};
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
    cfg.second = 42;
    CHECK(saver_frame(&a,cfg,415666,out,tmp) == FRAME_PAINTED && p.ticks == 16 && pixels[2] == (42+282)%256, 79);
    CHECK(saver_frame(&a,cfg,10415666,out,tmp) == FRAME_PAINTED && p.ticks == 16, 80);
    CHECK(pixels[2] == (42+282)%256, 96);
    CHECK(saver_frame(&a,cfg,10416666,out,tmp) != FRAME_INVALID && p.ticks == 17, 81);
    CHECK(saver_frame(&a,cfg,1,out,tmp) == FRAME_INVALID, 82);
    CHECK(saver_frame(&a,cfg,10450000,out,out) == FRAME_INVALID && p.ticks == 17, 83);
    cfg.width = 12;
    canvas short_row = {pixels,44,12,1};
    CHECK(saver_frame(&a,cfg,10450000,short_row,tmp) == FRAME_INVALID && p.ticks == 17, 97);
    CHECK(saver_frame(&a,cfg,10450000,out,tmp) == FRAME_INVALID && p.ticks == 17, 84);
    cfg.width = 11;
    CHECK(saver_frame(&a,cfg,10450000,out,tmp) == FRAME_PAINTED && p.ticks == 19, 85);
    const uint8_t widths[] = {10,8,7,6,6,7,8,10,11};
    uint64_t now = 10450000;
    for (int i = 0; i < 9; ++i) {
        for (int j = 0; j < (i < 5 ? 3 : 30); ++j) {
            saver_cost(&a, i < 5 ? 17000 : 8000);
            now += 20000;
            CHECK(saver_frame(&a,cfg,now,out,tmp) == FRAME_PAINTED, 86);
        }
        CHECK(pixels[41] == widths[i], 87);
    }
    /* Establish a reference sequence in isolation, then repeat the same
       timeline interleaved with the first saver, checking every pixel. */
    cfg.seed = 19;
    cfg.width = 1;
    uint8_t reference[32][4];
    canvas single = {work,4,1,1};
    CHECK(saver_init(&b,ops,&q,sizeof q,cfg,60), 98);
    for (unsigned i = 0; i < 32; ++i) {
        canvas sample = {reference[i],4,1,1};
        CHECK(saver_frame(&b,cfg,i*20000ULL,sample,single) == FRAME_PAINTED, 99);
    }
    saver_end(&b);
    CHECK(saver_init(&b,ops,&q,sizeof q,cfg,60), 88);
    for (unsigned i = 0; i < 10000; ++i) {
        cfg.seed = 19;
        cfg.width = 1;
        canvas sample = {pixels,4,1,1};
        CHECK(saver_frame(&b,cfg,i*20000ULL,sample,single) == FRAME_PAINTED, 89);
        CHECK(pixels[0] == (uint8_t)(19+i*6/5), 90);
        if (i < 32)
            for (unsigned k = 0; k < 4; ++k) CHECK(pixels[k] == reference[i][k], 100);
        cfg.seed = 7;
        cfg.width = 11;
        saver_cost(&a, i%2 ? 18000 : 5000);
        now += 20000;
        CHECK(saver_frame(&a,cfg,now,out,tmp) == FRAME_PAINTED, 91);
        CHECK(pixels[1] == 11 && pixels[0] == (uint8_t)(7+(now-10133001)*60/1000000), 92);
    }
    saver_end(&a);
    saver_end(&a);
    CHECK(p.ends == 1 && !q.ends, 93);
    cfg.seed = 19;
    CHECK(saver_frame(&b,cfg,200000000,out,tmp) == FRAME_PAINTED && q.ticks == 12000, 94);
    CHECK(pixels[41] == 11, 101);
    saver_end(&b);
    CHECK(q.ends == 1, 95);
    return 0;
}

int frame_tests(void) {
    int result = paint_tests();
    if (!result) result = cadence(24);
    if (!result) result = cadence(60);
    if (!result) result = cadence(144);
    if (!result) result = lifecycle();
    return result;
}
