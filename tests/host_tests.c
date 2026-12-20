#include "../src/host.h"
#include "clock.h"
#include "drift.h"
#include <impossible/base.h>

static int commands(void) {
    static const struct {
        const wchar_t *tail;
        launch_mode action;
        uintptr_t owner;
    } cases[] = {{L"", CONFIGURE, 0},
                 {L" ", CONFIGURE, 0},
                 {L"/", CONFIGURE, 0},
                 {L"/s", FULLSCREEN, 0},
                 {L"/S", FULLSCREEN, 0},
                 {L"\t/s \r\n", FULLSCREEN, 0},
                 {L"/s 42", CONFIGURE, 0},
                 {L"/ss", CONFIGURE, 0},
                 {L"/s /p 1", CONFIGURE, 0},
                 {L"/c", CONFIGURE, 0},
                 {L"/C\t", CONFIGURE, 0},
                 {L"/c:1", CONFIGURE, 1},
                 {L"/C:00042", CONFIGURE, 42},
                 {L"/c:0", REFUSE, 0},
                 {L"/c:", REFUSE, 0},
                 {L"/c:-1", REFUSE, 0},
                 {L"/c:+8", REFUSE, 0},
                 {L"/c: 1", REFUSE, 0},
                 {L"/C:1z", REFUSE, 0},
                 {L"/c:42 1", REFUSE, 0},
                 {L"/c 123", REFUSE, 0},
                 {L"/p 123", PREVIEW, 123},
                 {L" /P\t45 ", PREVIEW, 45},
                 {L"/p 0009", PREVIEW, 9},
                 {L"/p", REFUSE, 0},
                 {L"/p ", REFUSE, 0},
                 {L"/p:42", REFUSE, 0},
                 {L"/p 0", REFUSE, 0},
                 {L"/p +5", REFUSE, 0},
                 {L"/p -1", REFUSE, 0},
                 {L"/p 0xff", REFUSE, 0},
                 {L"/p 12.3", REFUSE, 0},
                 {L"/p 1 2", REFUSE, 0},
                 {L"/p 1 /s", REFUSE, 0},
                 {L"/p 12a", REFUSE, 0},
                 {L"/p \"42\"", REFUSE, 0},
                 {L"/p 4294967296", PREVIEW, 4294967296ULL},
                 {L"/p 18446744073709551615", PREVIEW, UINTPTR_MAX},
                 {L"/p 18446744073709551616", REFUSE, 0},
                 {L"/c:18446744073709551615", CONFIGURE, UINTPTR_MAX},
                 {L"/c:18446744073709551616", REFUSE, 0},
                 {L"/p 99999999999999999999999999999999999", REFUSE, 0},
                 {L"/p \uff11", REFUSE, 0},
                 {L"?", CONFIGURE, 0},
                 {L"/preview", CONFIGURE, 0},
                 {L"/settings", CONFIGURE, 0},
                 {L"unknown /s", CONFIGURE, 0}};
    for (unsigned i = 0; i < sizeof cases / sizeof cases[0]; ++i) {
        launch cmd = parse_launch(cases[i].tail, IM_SAVER_CLOCK);
        if (cmd.id != IM_SAVER_CLOCK || cmd.mode != cases[i].action || cmd.owner != cases[i].owner)
            return 1 + i;
    }
    const wchar_t *names[] = {L"silk /S",      L"Aurora /s",    L"Drift /s",
                              L"STARFIELD /s", L"glyphfall /s", L"clock /s"};
    for (unsigned i = 0; i < IM_SAVER_COUNT; ++i) {
        launch cmd = parse_launch(names[i], IM_SAVER_SILK);
        if (cmd.id != i || cmd.mode != FULLSCREEN || cmd.owner) return 50 + i;
    }
    launch c = parse_launch(L"clock /C:123", IM_SAVER_SILK);
    if (c.id != IM_SAVER_CLOCK || c.owner != 123 || c.mode != CONFIGURE) return 56;
    if (parse_launch(NULL, IM_SAVER_SILK).mode != REFUSE) return 57;
    return 0;
}

static int events(void) {
    pointer_origin p = {-100, 20, false};
    if (should_leave(&p, POINTER_MOVE, 1000, 999) || should_leave(&p, POINTER_MOVE, -100, 20) ||
        should_leave(&p, POINTER_MOVE, -96, 24) || should_leave(&p, POINTER_MOVE, -93, 20) ||
        should_leave(&p, POINTER_MOVE, -107, 20) || !should_leave(&p, POINTER_MOVE, -108, 20) ||
        !should_leave(&p, POINTER_MOVE, -94, 14))
        return 58;
    p = (pointer_origin){INT32_MAX, INT32_MIN, true};
    if (!should_leave(&p, POINTER_MOVE, INT32_MIN, INT32_MAX)) return 59;
    for (unsigned e = KEY_DOWN; e <= TOUCH_DOWN; ++e) {
        p = (pointer_origin){0};
        if (!should_leave(&p, (exit_event)e, 0, 0)) return 60;
    }
    return 0;
}

static bool matches(player *p, im_saver_config cfg) {
    if (!im_engine_render(&cfg, p->scratch.data)) return false;
    bool same = !memcmp(p->output.data, p->scratch.data, p->output.bytes);
    if (cfg.saver == IM_SAVER_CLOCK) {
        clock_live_render(&cfg, p->scratch.data);
        return !same && !memcmp(p->output.data, p->scratch.data, p->output.bytes);
    }
    if (cfg.saver != IM_SAVER_DRIFT) return same;
    // The fixture keeps its procedural motion. Compare production
    // against a separate population stepped one tick at a time.
    if (same) return false;
    void *state = im_alloc(drift_live_ops.bytes);
    if (!state) return false;
    bool ok = drift_live_ops.init(state, drift_live_ops.bytes, &cfg);
    if (ok) {
        for (unsigned i = 0; i < cfg.time_ms * 60 / 1000; i++)
            drift_live_ops.step(state);
        drift_live_ops.paint(state, &cfg, p->scratch, cfg.width, cfg.height);
        ok = !memcmp(p->output.data, p->scratch.data, p->output.bytes);
    }
    drift_live_ops.end(state);
    im_free(state);
    return ok;
}

static int playback(void) {
    player p = {0};
    im_saver_config cfg = {.width = 160,
                           .height = 90,
                           .year = 2026,
                           .month = 12,
                           .day = 20,
                           .seed = IM_SAVER_DEFAULT_SEED,
                           .colour_rgb = IM_SAVER_DEFAULT_GLYPHFALL_COLOUR};
    if (player_open(&p, cfg, 0) || player_tick(&p, cfg, 0) != FRAME_INVALID) return 61;
    for (unsigned id = 0; id < IM_SAVER_COUNT; ++id) {
        cfg.saver = (im_saver_id)id;
        cfg.width = 160;
        cfg.time_ms = 0;
        cfg.workspace_bytes = im_engine_workspace_bytes(&cfg);
        cfg.workspace = cfg.workspace_bytes ? im_alloc(cfg.workspace_bytes) : NULL;
        if (!player_open(&p, cfg, 120) || player_open(&p, cfg, 60) || p.loop.hz != 60) return 62;
        if (player_tick(&p, cfg, 12000) != FRAME_PAINTED || player_tick(&p, cfg, 12001) != FRAME_WAIT)
            return 63;
        if (!matches(&p, cfg)) return 64;
        cfg.width = 161;
        if (player_tick(&p, cfg, 12001) != FRAME_PAINTED || player_tick(&p, cfg, 12002) != FRAME_WAIT ||
            p.loop.elapsed_us != 2)
            return 65;
        cfg.time_ms = 50;
        cfg.hour = 11;
        if (player_tick(&p, cfg, 62000) != FRAME_PAINTED || !matches(&p, cfg)) return 66;
        im_free(cfg.workspace);
        player_close(&p);
        player_close(&p);
        if (p.loop.state || p.output.data || p.scratch.data) return 67;
    }
    return 0;
}

int host_tests(void) {
    int error = commands();
    if (!error) error = events();
    if (!error) error = playback();
    return error;
}
