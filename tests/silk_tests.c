#include "silk.h"

#define CHECK(c,n) do { if (!(c)) return n; } while (0)

static _Alignas(16) uint8_t memory[2][70000];
static uint8_t images[4][160*90*4+2];

static canvas target(int i, unsigned w, unsigned h) {
    images[i][0]=images[i][4*w*h+1]=201;
    return (canvas){images[i]+1,4*w*h,w,h};
}

static int intact(canvas c) {
    return c.data[-1]==201 && c.data[c.bytes]==201;
}

/* Count the pixels that reverse brightness more than three times in
   any rolling second. Steady movement in one direction is not a flash. */
typedef struct {
    int direction;
    unsigned turns[4];
} brightness;

static brightness history[160*90];

static int luma(const uint8_t *p) {
    return 54*p[0]+183*p[1]+19*p[2];
}

static bool strobes(brightness *h, const uint8_t *now, const uint8_t *before, unsigned frame) {
    int delta=luma(now)-luma(before);
    if (delta) {
        int direction=delta>0 ? 1 : -1;
        if (h->direction && h->direction!=direction) {
            for (int j=3; j>0; --j) h->turns[j]=h->turns[j-1];
            h->turns[0]=frame;
        }
        h->direction=direction;
    }
    return h->turns[3] && frame-h->turns[3]<60;
}

int silk_tests(void) {
    saver a={0}, b={0};
    im_saver_config cfg={.saver=IM_SAVER_SILK,.width=160,.height=90,.year=2026,.month=1,.day=1};
    canvas output=target(0,160,90), other=target(1,160,90);
    canvas scratch=target(2,160,90), expected=target(3,160,90);
    CHECK(saver_init(&a,silk_ops,memory[0],sizeof memory[0],cfg,60),175);
    CHECK(saver_init(&b,silk_ops,memory[1],sizeof memory[1],cfg,30),176);
    for (unsigned i=0; i<=180; ++i) {
        uint64_t us=(1000000ULL*i+59)/60;
        cfg.time_ms=us/1000;
        CHECK(saver_frame(&a,cfg,us,output,scratch)==FRAME_PAINTED,177);
        CHECK(im_engine_render(&cfg,expected.data),178);
        bool both=i%2==0 && i!=12;
        if (both) CHECK(saver_frame(&b,cfg,us,other,scratch)==FRAME_PAINTED,179);
        unsigned flashing=0;
        for (unsigned j=0; j<output.bytes; j+=4) {
            if (!i) history[j/4]=(brightness){0};
            else if (strobes(&history[j/4],output.data+j,scratch.data+j,i)) ++flashing;
        }
        CHECK(flashing<=160*90/4,187);
        unsigned delta=0;
        for (unsigned j=0; j<output.bytes; ++j) {
            CHECK(output.data[j]==expected.data[j] && (!both || other.data[j]==expected.data[j]),180);
            int change=output.data[j]-scratch.data[j];
            delta+=change<0 ? -change : change;
            scratch.data[j]=output.data[j];
        }
        if (i) CHECK(delta>0 && delta<output.bytes*4,181);
    }
    CHECK(intact(output) && intact(other) && intact(scratch) && intact(expected),182);
    saver_end(&a);
    cfg.width=113;
    cfg.height=61;
    output=target(0,113,61);
    CHECK(saver_frame(&b,cfg,13000000,output,scratch)==FRAME_PAINTED,183);
    CHECK(im_engine_render(&cfg,expected.data),184);
    for (unsigned j=0; j<output.bytes; ++j) CHECK(output.data[j]==expected.data[j],185);
    CHECK(intact(output),186);
    saver_end(&b);
    return 0;
}
