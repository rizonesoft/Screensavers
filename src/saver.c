#include "host.h"
#include "aurora.h"
#include "clock.h"
#include "drift.h"
#include "glyphfall.h"
#include "silk.h"
#include "starfield.h"
#include <impossible/base.h>

static const saver_ops *const painters[IM_SAVER_COUNT] = {&silk_ops,      &aurora_ops,    &drift_live_ops,
                                                          &starfield_ops, &glyphfall_ops, &clock_live_ops};

static bool buffers(player *p, unsigned w, unsigned h) {
    size_t bytes = (size_t)w * h * 4;
    uint8_t *data = im_alloc(2 * bytes);
    if (!data) return false;
    im_free(p->output.data);
    p->output = (canvas){data, bytes, w, h};
    p->scratch = (canvas){data + bytes, bytes, w, h};
    return true;
}

void player_close(player *p) {
    void *state = p->loop.state;
    saver_end(&p->loop);
    im_free(state);
    im_free(p->output.data);
    *p = (player){0};
}

bool player_open(player *p, im_saver_config cfg, unsigned hz) {
    if (p->loop.state || !im_engine_validate_config(&cfg) || !hz || cfg.use_test_pattern) return false;
    saver_ops ops = *painters[cfg.saver];
    size_t size = ops.bytes;
    if (cfg.saver == IM_SAVER_GLYPHFALL) size = glyphfall_bytes(cfg.width, cfg.height);
    if (cfg.saver == IM_SAVER_CLOCK) size = clock_bytes(cfg.width, cfg.height);
    void *state = im_alloc(size);
    if (!saver_init(&p->loop, ops, state, size, cfg, hz)) {
        im_free(state);
        return false;
    }
    if (buffers(p, cfg.width, cfg.height)) return true;
    player_close(p);
    return false;
}

frame_result player_tick(player *p, im_saver_config cfg, uint64_t us) {
    if (!p->loop.state || !im_engine_validate_config(&cfg) || cfg.use_test_pattern ||
        cfg.saver != p->loop.saver || cfg.seed != p->loop.seed || us < p->loop.last_us)
        return FRAME_INVALID;
    if (cfg.width != p->output.w || cfg.height != p->output.h) {
        if (!buffers(p, cfg.width, cfg.height)) return FRAME_INVALID;
    }
    return saver_frame(&p->loop, cfg, us, p->output, p->scratch);
}

uint64_t player_wait(const player *p, uint64_t us) {
    const saver *s = &p->loop;
    if (!s->started || us < s->last_us) return 0;
    uint64_t due = (1000000u - s->phase + s->hz - 1) / s->hz, gone = us - s->last_us;
    return gone < due ? due - gone : 0;
}
