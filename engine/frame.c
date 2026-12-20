#include "saver.h"

#define SECOND_US 1000000u
#define MAX_GAP_US 133000u

static const unsigned scales[] = {100, 85, 70, 55, 50};

static canvas storage(void *p, size_t bytes) {
    return (canvas){p, bytes, 0, 0};
}

bool saver_init(saver *s, saver_ops ops, void *state, size_t capacity,
                im_saver_config cfg, uint32_t refresh_hz) {
    if (!s || s->state || !state || !ops.init || !ops.step || !ops.paint || !ops.end ||
        !ops.bytes || ops.bytes > capacity || !ops.alignment ||
        (ops.alignment & (ops.alignment-1)) || (uintptr_t)state % ops.alignment ||
        capacity-1 > UINTPTR_MAX-(uintptr_t)state ||
        !canvas_disjoint(storage(s,sizeof *s),storage(state,capacity)) ||
        !refresh_hz || !im_engine_validate_config(&cfg)) return false;
    cfg.time_ms = 0;
    if (!ops.init(state, capacity, &cfg)) {
        ops.end(state);
        return false;
    }
    *s = (saver){.ops=ops, .state=state, .capacity=capacity, .saver=cfg.saver, .seed=cfg.seed,
                 .hz=refresh_hz > 60 ? 60 : refresh_hz};
    return true;
}

void saver_end(saver *s) {
    if (s && s->state) {
        s->ops.end(s->state);
        *s = (saver){0};
    }
}

void saver_cost(saver *s, uint64_t cost_us) {
    if (!s || !s->started) return;
    s->late = cost_us > SECOND_US/s->hz ? s->late+1 : 0;
    s->early = cost_us <= (SECOND_US-1)/(2*s->hz) ? s->early+1 : 0;
    if (s->late == 3) {
        if (s->level+1 < sizeof scales/sizeof scales[0]) ++s->level;
        s->late = 0;
    }
    if (s->early == 30) {
        if (s->level) --s->level;
        s->early = 0;
    }
}

static bool usable(saver *s, canvas c) {
    return canvas_valid(c) &&
           canvas_disjoint(c,storage(s,sizeof *s)) &&
           canvas_disjoint(c,storage(s->state,s->capacity));
}

frame_result saver_frame(saver *s, im_saver_config cfg, uint64_t now_us,
                         canvas output, canvas scratch) {
    if (!s || !s->state || now_us < s->last_us || !im_engine_validate_config(&cfg) ||
        cfg.saver != s->saver || cfg.seed != s->seed ||
        !usable(s,output) || output.w != cfg.width || output.h != cfg.height ||
        !usable(s,scratch) ||
        !canvas_disjoint(output,scratch)) return FRAME_INVALID;

    unsigned percent = scales[s->level];
    uint32_t width = (output.w*percent+99)/100, height = (output.h*percent+99)/100;
    if (s->level && (scratch.w < width || scratch.h < height)) return FRAME_INVALID;

    /* Carry both fractional clocks independently. A long gap advances
       neither, but repaint immediately to show the current wall clock. */
    uint64_t gap = now_us-s->last_us;
    bool restart = !s->started || gap > MAX_GAP_US;
    uint32_t delta = restart ? 0 : (uint32_t)gap;
    s->last_us = now_us;
    s->started = true;
    s->elapsed_us += delta;
    s->fraction += delta*60;
    unsigned steps = s->fraction/SECOND_US;
    s->fraction %= SECOND_US;
    /* At most (999999 + 133000*60)/1000000 = 8 steps. */
    for (unsigned i = 0; i < steps; ++i) s->ops.step(s->state);
    s->phase += delta*s->hz;
    /* A resized target has no previous image to expose. Paint it at
       the current simulation time without moving the next deadline. */
    bool resized = output.w != s->painted_width || output.h != s->painted_height;
    if (!restart && !resized && s->phase < SECOND_US) return FRAME_WAIT;
    s->painted_width = output.w;
    s->painted_height = output.h;
    s->phase %= SECOND_US;
    cfg.time_ms = s->elapsed_us/1000;
    if (!s->level) {
        s->ops.paint(s->state,&cfg,output,output.w,output.h);
    } else {
        cfg.width = scratch.w = width;
        cfg.height = scratch.h = height;
        s->ops.paint(s->state,&cfg,scratch,output.w,output.h);
        if (!enlarge(output,scratch)) return FRAME_INVALID;
    }
    return FRAME_PAINTED;
}
