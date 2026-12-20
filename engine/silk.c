#include "silk.h"
#include "scene_math.h"
#include "noise.h"
#include "silk_tables.h"

/* Geometry in Q40, vertical increments in Q32, colour and coverage in Q16. */
#define Q 65536
#define C(n) ((int)(((int64_t)(n)*Q+500)/1000))
static inline int times(int a, int b) { return (int)(((int64_t)a*b)>>16); }
static inline int absolute(int x) { return x<0 ? -x : x; }
static inline int limit(int a, int b) { return a<b ? a : b; }

/* The page's software renderer uses a fifth-degree sine. A higher
   precision sine moves a bright edge by a fraction of a pixel at 4K.
   Q30 odd least-squares fit to WebGL highp sin at 4096 midpoints
   of the first quadrant, maximum sampled residual 0.00000013. */
static real shader_sin(extended angle) {
    real a=phase_r(angle);
    if (a>TAU/2) a-=TAU;
    if (a<-TAU/2) a+=TAU;
    if (a>TAU/4) a=TAU/2-a;
    if (a<-TAU/4) a=-TAU/2-a;
    real x=mul(a,699970842190LL);
    real s=mul(x,x);
    return mul(x,1686394380LL*1024+mul(s,-690707450LL*1024+mul(s,78054887LL*1024)));
}

static real shader_cos(extended angle) { return shader_sin(angle+TAU/4); }

typedef struct {
    int64_t start, step;
    int offset, shift, width, shine, red, green, blue;
    int64_t ramp;
    const int *attenuation;
    int thread[3];
    real centre, pixels;
} ribbon;

static void geometry(ribbon *r, real x, extended t, int h, int m) {
    extended ph=product(t,D(136))+D(1720*m), th=mul(x,D(5100))+ph;
    real centre, shine;
    if (m==3) {
        centre=D(560)+mul(D(226),shader_cos(mul(x,D(3910))-product(t,D(140))-D(120)))
                     +mul(D(42),shader_sin(x*8+product(t,D(220))));
        real b=x-D(580)-mul(D(210),shader_sin(product(t,D(200))));
        int q=(int)(((b<0?-b:b)*1024*256)/D(230));
        int i=limit(q>>8,4095);
        int f=shine_factor[i]+((shine_factor[i+1]-shine_factor[i])*(q&255)>>8);
        shine=D(350)+mul(D(650),(real)f<<24);
    } else {
        centre=D(530)+mul(D(160),shader_sin(th))
               +mul(D(73),shader_sin(product(th,D(2100))-product(ph,D(620))))
               +mul(D(47),shader_cos(x*8-product(ph,D(720))));
        real hi=D(560)+mul(D(440),shader_sin(product(th,D(1400))+D(600)));
        shine=mul(mul(hi,hi),D(620));
    }
    real wd=h*(D(120)+mul(D(88),shader_cos(mul(x,D(6840))+ph))
                      +mul(D(32),shader_sin(x*14-ph)));
    if (wd<3*ONE) wd=3*ONE;
    r->centre=centre;
    r->pixels=wd;
    r->step=((1LL<<62)/(wd>>10));
    r->start=(int64_t)(((extended)(ONE/2-centre*h)*r->step)>>40)+(D(480)>>8);
    if (!(m&1)) {
        r->step=-r->step;
        r->start=(D(2300)>>8)-r->start;
    }
    r->width=(int)(wd>>24);
    r->ramp=mul(wd,D(680))>>24;
    r->offset=(int)((D(500)+mul(D(370),shader_cos(th+D(120))))>>24);
    r->shift=(int)((mul(D(35),shader_sin(product(th,D(1300)))))>>16);
    r->shine=(int)(shine>>24);
    int strength=C(240)+r->shine;
    r->red=times(24*Q+78*r->shine,strength);
    r->green=times(m==3 ? 184*Q : 82*Q+61*r->shine,strength);
    r->blue=286*strength;
    r->attenuation=m==3 ? front_opacity : rear_opacity;
    r->thread[0]=(int)(mul(x,D(1600))>>24)+9*m*Q;
    r->thread[1]=(int)(mul(x,D(2300))>>24)+5*m*Q;
    r->thread[2]=(int)(mul(x,D(3100))>>24)+3*m*Q;
}

/* fwidth across the horizontal pixel pair plus the vertical step.
   Ignore distant neighbours once even the coarsest band has faded. */
static int band(const ribbon *r, int q, int fw, int k) {
    static const int freq[]={46,128,300}, weight[]={C(50),C(42),C(30)};
    int width=(fw*freq[k]+128)>>8;
    if (width>=Q/2) return 0;
    int v=width<=C(120) ? Q : (Q/2-width)*Q/C(380);
    int fade=times(times(v,v),3*Q-2*v);
    return times(times(weight[k],fade),vn((int)(((int64_t)q*freq[k])>>8),r->thread[k])-Q/2);
}

static int derivative(const ribbon *r, const ribbon *pair, int y, int64_t pos) {
    int q=(int)(pos>>8)+r->shift;
    int64_t dx=((pair->start+y*pair->step)>>8)+pair->shift-q;
    if (dx < -200000 || dx > 200000) return 200000;
    return limit(200000,(absolute((int)dx)+absolute((int)(r->step>>8)))*3>>1);
}

static int weave(const ribbon *r, const ribbon *pair, int y, int64_t pos) {
    int q=(int)(pos>>8)+r->shift;
    int fw=derivative(r,pair,y,pos);
    return band(r,q,fw,0)+band(r,q,fw,1)+band(r,q,fw,2);
}

/* Fractional dot product in Q32, including both half-pixel offsets.
   Adding ign before truncation combines the half-step bias and rounding. */
static inline int dither(unsigned x, unsigned bottom) {
    uint32_t p=x*288237664u+bottom*25070368u+156654016u;
    return (int)(((uint64_t)p*3472288u)>>32)&65535;
}

static inline int channel(int c, int a, int light, int colour) {
    return limit(255*Q,c+(int)(((int64_t)light*colour-(int64_t)c*a)>>16));
}

typedef struct { int r,g,b,yy; } field;

static field gradient(int y, int h) {
    int fy=(2*y+1)*Q/(2*h), dy=(fy-C(450))*5/4;
    int v=2*fy-Q;
    return (field){5*Q+v*(v<0?4:-3),22*Q+v*(v<0?19:-13),69*Q+v*(v<0?47:-39),times(dy,dy)};
}

static void render(const im_saver_config *cfg, uint8_t *pixels, field *rows) {
    int w=cfg->width, h=cfg->height;
    extended t=seconds(cfg->time_ms);
    enum { ROWS=96 };
    if (rows) for (int y=0; y<h; ++y) rows[y]=gradient(y,h);
    for (int base=0; base<w; base+=2) {
        ribbon pair[2][4];
        for (int i=0; i<2; ++i) {
            real x=(2*(base+i)+1)*ONE/(2*w);
            for (int m=0; m<4; ++m) geometry(&pair[i][m],x,t,h,m);
        }
        for (int x=base; x<base+2 && x<w; ++x) {
            ribbon *r=pair[x-base], *neighbour=pair[1-(x-base)];
            int dx=((2*x+1)*Q/(2*w)-C(630))*100/65;
            int xx=times(dx,dx);
            int first[4], end[4];
            for (int m=0; m<4; ++m) {
                int64_t step=r[m].step, start=r[m].start, maximum=D(2300)>>8;
                if (step<0) { step=-step; start=maximum-start; }
                first[m]=start>=0 ? 0 : (int)((step-1-start)/step);
                end[m]=start>maximum ? 0 : (int)((maximum-start)/step)+1;
            }
            for (int top=0; top<h; top+=ROWS) {
                int red[ROWS], green[ROWS], blue[ROWS], stop=limit(top+ROWS,h);
                for (int y=top; y<stop; ++y) {
                    field f=rows ? rows[y] : gradient(y,h);
                    int g=glow_factor[limit(4096,(xx+f.yy+8)>>4)];
                    red[y-top]=f.r-times(f.r,g);
                    green[y-top]=f.g+times(81*Q-f.g,g);
                    blue[y-top]=f.b+times(213*Q-f.b,g);
                }
                for (int m=0; m<4; ++m) {
                    const ribbon *a=r+m;
                    int row=first[m]>top ? first[m] : top;
                    int last=limit(end[m],stop);
                    int64_t pos=a->start+row*a->step;
                    for (int y=row; y<last; ++y, pos+=a->step) {
                        int u=(int)(pos>>16), index=(u+8)>>4;
                        int cu=absolute(u-a->offset);
                        /* At width <= 138 even the vertical derivative alone
                           suppresses all three bands (1.5 * 46 / 138). */
                        int mesh=a->width>138*Q ? weave(a,neighbour+m,y,pos) : 0;
                        int p=pearl[index]+(cu<Q ? curl[(cu+8)>>4] : 0);
                        int aa=limit(Q,(int)((pos*a->ramp)>>32));
                        int alpha=times(aa,a->attenuation[index]);
                        int light=times(times(aa,C(170)+p+mesh),tail[index]);
                        red[y-top]=channel(red[y-top],alpha,light,a->red);
                        green[y-top]=channel(green[y-top],alpha,light,a->green);
                        blue[y-top]=channel(blue[y-top],alpha,light,a->blue);
                    }
                }
                for (int y=top; y<stop; ++y) {
                    int n=dither(x,h-1-y);
                    uint8_t *out=pixels+4*(y*w+x);
                    out[0]=(red[y-top]+n)>>16;
                    out[1]=(green[y-top]+n)>>16;
                    out[2]=(blue[y-top]+n)>>16;
                    out[3]=255;
                }
            }
        }
    }
}

void silk_render(const im_saver_config *cfg, uint8_t *pixels) {
    render(cfg,pixels,NULL);
}

typedef struct {
    field *work;
    field rows[IM_SAVER_MAX_HEIGHT];
} silk_state;

static bool init(void *state, size_t capacity, const im_saver_config *cfg) {
    (void)capacity;
    silk_state *s=state;
    s->work=s->rows;
    return cfg->saver==IM_SAVER_SILK;
}
static void idle(void *state) { (void)state; }
static void paint(const void *state, const im_saver_config *cfg, canvas target,
                  unsigned display_w, unsigned display_h) {
    (void)display_w;
    (void)display_h;
    const silk_state *s=state;
    if (cfg->use_test_pattern) im_engine_render(cfg,target.data);
    else render(cfg,target.data,s->work);
}
const saver_ops silk_ops={sizeof(silk_state),_Alignof(silk_state),init,idle,paint,idle};
