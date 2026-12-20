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

int silk_tests(void) {
    saver a={0}, b={0};
    im_saver_config cfg={.saver=IM_SAVER_SILK,.width=160,.height=90,.year=2026,.month=1,.day=1};
    canvas output=target(0,160,90), other=target(1,160,90);
    canvas scratch=target(2,160,90), expected=target(3,160,90);
    CHECK(saver_init(&a,silk_ops,memory[0],sizeof memory[0],cfg,60),175);
    CHECK(saver_init(&b,silk_ops,memory[1],sizeof memory[1],cfg,30),176);
    for (unsigned i=0; i<=60; ++i) {
        uint64_t us=(1000000ULL*i+59)/60;
        cfg.time_ms=us/1000;
        CHECK(saver_frame(&a,cfg,us,output,scratch)==FRAME_PAINTED,177);
        CHECK(im_engine_render(&cfg,expected.data),178);
        bool both=i%2==0 && i!=12;
        if (both) CHECK(saver_frame(&b,cfg,us,other,scratch)==FRAME_PAINTED,179);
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
    CHECK(saver_frame(&b,cfg,11000000,output,scratch)==FRAME_PAINTED,183);
    CHECK(im_engine_render(&cfg,expected.data),184);
    for (unsigned j=0; j<output.bytes; ++j) CHECK(output.data[j]==expected.data[j],185);
    CHECK(intact(output),186);
    saver_end(&b);
    return 0;
}
