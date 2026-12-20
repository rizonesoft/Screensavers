/* Host probes. Include the production translation unit so its private
   quantities can be checked without adding an engine API. */
#include "silk.c"
#include <stdlib.h>
#include <string.h>

void sample(int w, int h, int ms, int m, int y, double *out) {
    for (int x=0; x<w; x+=2) {
        ribbon pair[2];
        for (int j=0; j<2; ++j)
            geometry(pair+j,(2*(x+j)+1)*ONE/(2*w),seconds(ms),h,m);
        for (int j=0; j<2 && x+j<w; ++j) {
            const ribbon *r=pair+j;
            int64_t pos=r->start+y*r->step;
            *out++=(double)r->centre/ONE;
            *out++=(double)r->pixels/ONE/h;
            *out++=(double)r->offset/Q;
            *out++=(double)r->shine/Q;
            *out++=(double)pos/4294967296.-(double)r->offset/Q;
            *out++=(pos>=-ONE/256 && pos<4LL*ONE/256) ? (double)weave(r,pair+1-j,y,pos)/Q : 0;
            *out++=(double)dither(x+j,h-1-y)/Q;
            for (int k=0; k<3; ++k) {
                int fw=(pos>=-ONE/256 && pos<4LL*ONE/256) ? derivative(r,pair+1-j,y,pos) : 0;
                *out++=(pos>=-ONE/256 && pos<4LL*ONE/256) ?
                    (double)band(r,(int)(pos>>8)+r->shift,fw,k)/Q : 0;
            }
        }
    }
}

void mesh_patch(int w, int h, int ms, int m, int top, int rows, double *out) {
    for (int x=0; x<w; ++x) {
        ribbon r, other;
        geometry(&r,(2*x+1)*ONE/(2*w),seconds(ms),h,m);
        geometry(&other,(2*(x^1)+1)*ONE/(2*w),seconds(ms),h,m);
        for (int i=0; i<rows; ++i) {
            int y=top+i;
            int64_t pos=r.start+y*r.step;
            out[i*w+x]=(uint64_t)pos<=(uint64_t)(D(2300)>>8) ?
                (double)weave(&r,&other,y,pos)/Q : 0;
        }
    }
}

int live(unsigned w, unsigned h, uint64_t ms, uint8_t *buffer) {
    im_saver_config cfg={.saver=IM_SAVER_SILK,.width=w,.height=h,.year=2026,.month=1,.day=1};
    if (ms>140000 || !im_engine_validate_config(&cfg)) return 0;
    size_t n=4ULL*w*h;
    uint8_t *ref=malloc(n+2), *tmp=malloc(n);
    silk_state *state=malloc(sizeof *state);
    if (!ref || !tmp || !state) abort();
    ref[0]=ref[n+1]=193;
    canvas scratch={tmp,n,w,h}, dst={buffer,n,w,h};
    saver s={0};
    int ok=saver_init(&s,silk_ops,state,sizeof *state,cfg,60);
    if (ok) {
        /* Advance through real callbacks in a thumbnail before resizing.
           A long gap repaints without advancing the simulation clock. */
        im_saver_config tiny=cfg;
        tiny.width=tiny.height=1;
        canvas preview={buffer,4,1,1};
        for (uint64_t t=0; ok && t<ms; t+=100)
            ok=saver_frame(&s,tiny,t*1000,preview,scratch)!=FRAME_INVALID;
        if (ok) ok=saver_frame(&s,tiny,ms*1000,preview,scratch)!=FRAME_INVALID;
        if (ok) ok=saver_frame(&s,cfg,ms*1000+1000000,dst,scratch)==FRAME_PAINTED;
        saver_end(&s);
    }
    cfg.time_ms=ms;
    cfg.seed=UINT32_MAX;
    cfg.hour_24=true;
    cfg.colour_rgb=0xffffff;
    ok=ok && im_engine_render(&cfg,ref+1) && ref[0]==193 && ref[n+1]==193 && !memcmp(ref+1,buffer,n);
    free(ref);
    free(tmp);
    free(state);
    return ok;
}

int guarded(unsigned w, unsigned h) {
    im_saver_config c={.saver=IM_SAVER_SILK,.width=w,.height=h,.year=2026,.month=1,.day=1,
                       .seed=UINT32_MAX,.time_ms=UINT64_MAX};
    if (!im_engine_validate_config(&c)) return 0;
    size_t n=4ULL*w*h;
    uint8_t *b=calloc(n+2,1);
    if (!b) return 0;
    b[0]=b[n+1]=42;
    int ok=im_engine_render(&c,b+1) && b[0]==42 && b[n+1]==42;
    for (size_t i=4; ok && i<=n; i+=4) ok=b[i]==255;
    free(b);
    return ok;
}
