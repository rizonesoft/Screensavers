/* The windows of the program with a clock the test sets, and what each command line starts. */
#include "../src/host.h"

static struct {
    int mode;
    im_saver_id id;
    uintptr_t owner;
} got;
static int note(int mode, im_saver_id id, uintptr_t owner) {
    got.mode = mode;
    got.id = id;
    got.owner = owner;
    return mode;
}
static int full(im_saver_id id) { return note(10, id, 0); }
static int small(im_saver_id id, uintptr_t parent) { return note(11, id, parent); }
static int settings(im_saver_id id, uintptr_t owner) { return note(12, id, owner); }

static int routes(void) {
    static const struct {
        const wchar_t *tail;
        int mode;
        im_saver_id id;
        uintptr_t owner;
    } cases[] = {{L"/s", 10, IM_SAVER_SILK, 0},
                 {L"Clock /S", 10, IM_SAVER_CLOCK, 0},
                 {L"drift /p 77", 11, IM_SAVER_DRIFT, 77},
                 {L"/p 18446744073709551615", 11, IM_SAVER_SILK, UINTPTR_MAX},
                 {L"glyphfall /c:4294967297", 12, IM_SAVER_GLYPHFALL, 4294967297ULL},
                 {L"", 12, IM_SAVER_SILK, 0},
                 {L"/p", EXIT_REFUSED, IM_SAVER_SILK, 0},
                 {L"/p 0", EXIT_REFUSED, IM_SAVER_SILK, 0},
                 {L"/c:x", EXIT_REFUSED, IM_SAVER_SILK, 0}};
    const launch_modes modes = {full, small, settings};
    for (unsigned i = 0; i < sizeof cases / sizeof cases[0]; ++i) {
        note(0, IM_SAVER_SILK, 0);
        if (dispatch(cases[i].tail, &modes) != cases[i].mode) return 1 + (int)i;
        if (got.mode != (cases[i].mode == EXIT_REFUSED ? 0 : cases[i].mode) || got.id != cases[i].id ||
            got.owner != cases[i].owner)
            return 21 + (int)i;
    }
    return 0;
}

/* Every reading moves the clock on by `cost`, and the test moves it between frames. */
static uint64_t now, cost;
static uint64_t clock_us(void) { return now += cost; }

static void (*real_paint)(im_window *window, im_canvas *canvas);
static unsigned frames, wrong, slowest;
enum { FRAMES = 4, STEP_US = 50000 };

static void compared(im_window *window, im_canvas *canvas) {
    stage *s = window->user;
    real_paint(window, canvas);
    if (s->broken) return;
    im_saver_config cfg = s->cfg;
    cfg.time_ms = frames * (uint64_t)STEP_US / 1000;
    cfg.workspace_bytes = im_engine_workspace_bytes(&cfg);
    cfg.workspace = cfg.workspace_bytes ? im_alloc(cfg.workspace_bytes) : NULL;
    size_t pixels = (size_t)cfg.width * cfg.height;
    uint8_t *want = im_alloc(pixels * 4);
    bool same = want && im_engine_render(&cfg, want);
    for (size_t i = 0; same && i < pixels; ++i) {
        const uint8_t *p = want + 4 * i;
        same = (canvas->pixels[i] & 0xffffffu) == ((uint32_t)p[0] << 16 | (uint32_t)p[1] << 8 | p[2]);
    }
    if (!same) ++wrong;
    im_free(want);
    im_free(cfg.workspace);
    now += STEP_US;
    if (++frames == FRAMES) im_window_close(window);
}

static void small_window(stage *s, im_saver_id id, void (*instead)(im_window *, im_canvas *)) {
    stage_prepare(s, id);
    real_paint = s->window.paint;
    s->window.paint = instead;
    s->window.width = 320;
    s->window.height = 180;
    s->now_us = clock_us;
}

/* The live window shows the engine's picture of the time that has passed, frame after frame. */
static int pictures(void) {
    static const im_saver_id ids[] = {IM_SAVER_SILK, IM_SAVER_AURORA, IM_SAVER_STARFIELD, IM_SAVER_GLYPHFALL};
    for (unsigned i = 0; i < sizeof ids / sizeof ids[0]; ++i) {
        stage s;
        small_window(&s, ids[i], compared);
        if (s.cfg.saver != ids[i] || !s.hz) return 41;
        now = 7000000;
        cost = 0;
        frames = wrong = 0;
        if (stage_run(&s, im_window_open(&s.window, false))) return 42;
        if (frames != FRAMES) return 43;
        if (wrong) return 50 + (int)i;
        if (s.play.loop.state || s.play.output.data) return 44;
    }
    return 0;
}

static void counted(im_window *window, im_canvas *canvas) {
    stage *s = window->user;
    real_paint(window, canvas);
    if (s->play.loop.level > slowest) slowest = s->play.loop.level;
    if (++frames == 8) im_window_close(window);
}

/* A picture that takes too long is drawn smaller: the window tells the player what a frame cost. */
static int pace(void) {
    stage s;
    small_window(&s, IM_SAVER_SILK, counted);
    now = 0;
    cost = 30000;
    frames = slowest = 0;
    if (stage_run(&s, im_window_open(&s.window, false))) return 61;
    return slowest ? 0 : 62;
}

static int waits(void) {
    player p = {0};
    if (player_wait(&p, 5)) return 71;
    p.loop.started = true;
    p.loop.hz = 60;
    p.loop.last_us = 1000;
    if (player_wait(&p, 1000) != 16667 || player_wait(&p, 11000) != 6667 || player_wait(&p, 17667) ||
        player_wait(&p, 900000) || player_wait(&p, 999))
        return 72;
    p.loop.phase = 999999;
    return player_wait(&p, 1000) == 1 ? 0 : 73;
}

/* A stage that cannot draw ends with an error and keeps nothing. */
static int failures(void) {
    stage s;
    stage_prepare(&s, IM_SAVER_SILK);
    s.hz = 0;
    if (stage_run(&s, im_window_open(&s.window, false)) != 1 || s.window.state || s.play.loop.state) return 81;
    if (run_preview(IM_SAVER_SILK, 0x7ffffff0) != 1) return 82;
    stage_prepare(&s, IM_SAVER_SILK);
    return stage_run(&s, false) == 1 ? 0 : 83;
}

int im_main(void) {
    int error = routes();
    if (!error) error = waits();
    if (!error) error = pictures();
    if (!error) error = pace();
    if (!error) error = failures();
    return error;
}
