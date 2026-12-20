#include "scene_math.h"
#include "school.h"
#include "ocean.h"

typedef struct {
    unsigned kind, count;
    real lane[4], span[4], form[4], crowd[4];
} school;
#include "scene_data.h"

habitat school_lane(int lane) {
    int first = 0;
    for (int i=0; i<lane; ++i) first += schools[i].count;
    const school *s = &schools[lane];
    return (habitat){first, s->count, s->kind, s->lane[0] >> 24, s->lane[1] >> 24,
                     -s->lane[2] >> 24, s->form[0] >> 24};
}

real drift_yaw(uint64_t ms) {
    extended t=seconds(ms);
    return sine_r(product(t,D(37)))/5 + mul(D(70),sine_r(product(t,D(83))));
}

bool drift_at(const im_saver_config *cfg, camera *out) {
    if (!out || !im_engine_validate_config(cfg)) return false;
    extended t = seconds(cfg->time_ms);
    real yaw = drift_yaw(cfg->time_ms);
    real pitch = D(335) + mul(D(35),sine_r(product(t,D(51))+ONE));
    real cp = cosine_r(pitch), sp = sine_r(pitch), cw = cosine_r(yaw), sw = sine_r(yaw);
    real az = D(-300), e = D(800), sa = sine_r(az), ca = cosine_r(az);
    real h = cosine_r(e), refracted = mul(h,D(1333));
    *out = (camera){
        .eye={0,-12*ONE+mul(D(400),sine_r(product(t,D(190)))),0},
        .forward={mul(sw,cp),sp,-mul(cw,cp)}, .right={cw,0,sw},
        .up={-mul(sw,sp),cp,mul(cw,sp)},
        .sun={mul(sa,h),sine_r(e),-mul(ca,h)},
        .sun_air={mul(sa,refracted),root_r(ONE-mul(refracted,refracted)),-mul(ca,refracted)},
        .lens_x=D(600)*cfg->width/cfg->height,.lens_y=D(600)
    };
    return true;
}

bool company_at(uint64_t ms, unsigned slot, company *out) {
    if (!out || slot >= 3) return false;
    unsigned kind = (unsigned)(ms/60000+slot)%SPECIES;
    real age = seconds(ms%60000)+(2-slot)*60*ONE;
    unsigned count = 0;
    if (kind == MANTA) count = age >= 16*ONE && age <= 54*ONE;
    if (kind == TURTLE) count = 1;
    if (kind == JELLY) count = 3;
    for (unsigned i=0; i<sizeof schools/sizeof schools[0]; ++i)
        if (kind == schools[i].kind) count += schools[i].count;
    *out = (company){kind,count,age};
    return true;
}

static real hidden(real age, int duration) {
    real edge = age < 90*ONE ? age : 180*ONE-age;
    real x = edge/duration;
    return x >= ONE ? 0 : ONE-mul(mul(x,x),3*ONE-2*x);
}

int school_drop(real age) { return narrow(26 * hidden(age, 12)); }

void school_place(const population *p, const company *group, unsigned index, swimmer *body) {
    for (int j=0; j<LANES_COUNT; ++j) {
        habitat h=school_lane(j);
        if (h.kind != (int)group->kind) continue;
        if (index >= (unsigned)h.count) {
            index -= h.count;
            continue;
        }
        const agent *a=&p->fish[h.first+index];
        const real unit=ONE/65536;
        body->position=(vec){a->position.x*unit,(a->position.y-school_drop(group->age))*unit,a->position.z*unit};
        body->direction=(vec){a->heading.x*unit,a->heading.y*unit,a->heading.z*unit};
        body->tone=a->tone*unit;
        // Estimate overhead occlusion from the other bodies in this
        // lane. Every member shares the same entry and exit offset.
        int shade=0;
        for (int k=h.first;k<h.first+h.count;k++) {
            xyz b=p->fish[k].position;
            int rise=b.y-a->position.y;
            if (rise<=0 || rise>=2*Q) continue;
            int dx=mag(b.x-a->position.x), dz=mag(b.z-a->position.z);
            if (dx>=Q || dz>=Q) continue;
            int footprint=high(0,Q-times(dx,dx)-times(dz,dz));
            shade+=times(footprint, times(low(Q,4*rise),Q-rise/2));
        }
        body->cover=(real)divq(Q,Q+shade)*unit;
        return;
    }
}

static vec path(const school *s, extended time) {
    extended a = product(time,s->span[0]), b = s->span[3];
    return (vec){
        mul(s->lane[0],sine_r(a+b)),
        s->lane[1]+mul(s->span[1],sine_r(product(a,D(1370))+mul(b,D(2100)))),
        s->lane[2]+mul(s->lane[3],sine_r(product(a,D(730))+mul(b,D(1700))))
    };
}

/* Smooth a ratio against two thresholds without a wide division.
   All normalized school offsets fit in Q20. */
static real smooth_ratio(real offset, real divisor, real low, real high) {
    real start = mul(low,divisor), end = mul(high,divisor);
    if (offset <= start) return 0;
    if (offset >= end) return ONE;
    real x = (((offset-start)<<20)/(end-start))<<20;
    return mul(mul(x,x),3*ONE-2*x);
}

static void fish_at(const school *s, const real *r, extended t, real age, swimmer *out) {
    const real *e = r+4;
    extended time = t-mul(s->crowd[0],r[0]);
    vec center = path(s,time);
    center.y -= 26*hidden(age,12);
    vec before = path(s,time-ONE/4), after = path(s,time+ONE/4);
    vec front = unit(plus(after,scale(before,-ONE)));
    vec side = unit((vec){-front.z,0,front.x}), up = cross(side,front);
    real spread = D(800)+mul(D(300),sine_r(product(time,D(210))));
    real jitter = mul(D(220),s->form[0]);
    real dx = mul(mul(r[1]+e[2]-ONE,s->crowd[1]),spread)
            + mul(jitter,sine_r(product(t,D(710))+40*e[0]));
    real dy = mul(mul(r[2]+e[3]-ONE,s->crowd[2]),spread)
            + mul(jitter,sine_r(product(t,D(570))+40*e[1]));
    real vertical = smooth_ratio(dy,s->crowd[2]+D(1),D(-750),D(800));
    real lateral = smooth_ratio(dx < 0 ? -dx : dx,s->crowd[1]+D(1),D(100),D(800));
    out->cover = mul(D(700),vertical)+mul(D(300),lateral);
    out->tone = D(700)+mul(D(600),e[0]);
    center.y += dy;
    out->position = plus(plus(center,scale(side,dx)),scale(front,mul(r[3]-ONE/2,s->crowd[3])));
    out->direction = unit(plus(plus(front,scale(side,sine_r(product(t,D(600))+30*e[1])/10)),
                               scale(up,sine_r(t/2+50*e[0])/20)));
}

static void attributes(const school *s, const real *e, extended t, swimmer *out) {
    out->size = mul(s->form[0],D(860)+mul(D(280),e[0]));
    out->depth = mul(s->form[2],D(910)+mul(D(180),e[1]));
    out->bank = mul(D(160),sine_r(product(t,D(830))+44*e[1])) + sine_r(product(t,D(1700))+31*e[0])/10;
    out->beat = phase_r(product(product(t,s->form[1]),D(850)+mul(D(300),e[1]))+60*e[2]);
    out->tint = e[2];
    out->scar = e[1];
    out->id = e[3];
}

void school_form(int lane, const scene_seeds *seeds, unsigned index, uint64_t ms, swimmer *body) {
    const instance *streams[LANES_COUNT] = {seeds->yellow, seeds->yellow + 120, seeds->jack,
                                           seeds->sardine, seeds->barracuda, seeds->banner, seeds->tuna};
    attributes(&schools[lane], streams[lane][index].v + 4, seconds(ms), body);
}

bool school_swimmer(const population *live, const scene_seeds *seeds, uint64_t ms,
                    unsigned slot, unsigned index, swimmer *out) {
    company group;
    if (!seeds || !out || !company_at(ms,slot,&group) || index >= group.count) return false;
    extended t = seconds(ms);
    real age = group.age;
    *out = (swimmer){.depth=ONE};
    if (group.kind == MANTA) {
        real s = (age-16*ONE)/19-ONE;
        out->position = (vec){-19*s,D(-6600)-mul(D(1100),cosine_r(mul(s,D(2200)))),
                               D(-10500)-mul(D(2200),mul(s,s))};
        out->direction = unit((vec){-19*ONE,mul(D(2420),sine_r(mul(s,D(2200)))),-mul(D(4400),s)});
        out->beat = phase_r(product(t,D(1450)));
        out->size = D(2150);
    } else if (group.kind == TURTLE) {
        real s = age/90-ONE;
        out->position = (vec){18*s,D(-8600)+mul(D(450),sine_r(product(t,D(350)))),
                               D(-9600)-mul(D(2200),mul(s,s))};
        out->direction = unit((vec){18*ONE,cosine_r(product(t,D(350)))/5,-mul(D(4400),s)});
        out->bank = D(220);
        out->beat = phase_r(product(t,D(1150)));
        out->size = D(1550);
    } else if (group.kind == JELLY) {
        const real *p = pods[index];
        real cycle = phase_r(product(t,D(1650))+p[3]);
        real drift = mul(age < 90*ONE ? D(-16500) : D(16500),hidden(age,18));
        real rise = mul(D(220),sine_r(cycle-D(700)))+mul(D(80),sine_r(2*cycle-D(1200)));
        out->position = (vec){p[0]+mul(D(350),sine_r(product(t,D(220))+p[3])),
                               p[1]+drift+rise,p[2]+cosine_r(product(t,D(190))+p[3])/4};
        out->direction = (vec){0,ONE,0};
        out->beat = (ONE+sine_r(cycle))/2;
        out->size = mul(D(880),p[4]);
    } else {
        const instance *streams[SPECIES] = {seeds->yellow,seeds->jack,0,seeds->sardine,0,
                                            seeds->barracuda,seeds->banner,0,seeds->tuna};
        const real *r = streams[group.kind][index].v;
        if (live) school_place(live,&group,index,out);
        for (unsigned i=0; i<sizeof schools/sizeof schools[0]; ++i) {
            if (schools[i].kind != (unsigned)group.kind) continue;
            if (index < schools[i].count) {
                if (!live) fish_at(&schools[i],r,t,age,out);
                attributes(&schools[i],r+4,t,out);
                return true;
            }
            index -= schools[i].count;
        }
        return false;
    }
    return true;
}

bool swimmer_at(const scene_seeds *seeds, uint64_t ms, unsigned slot, unsigned index, swimmer *out) {
    return school_swimmer(NULL,seeds,ms,slot,index,out);
}
