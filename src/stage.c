#include "host.h"
#include <impossible/thread.h>

static uint64_t host_us(void) { return (uint64_t)im_clock_monotonic_ns() / 1000; }

static bool wall_time(im_saver_config *cfg) {
    im_calendar_time t;
    if (!im_local_time(&t)) return false;
    cfg->year = (uint16_t)t.year;
    cfg->month = (uint8_t)t.month;
    cfg->day = (uint8_t)t.day;
    cfg->hour = (uint8_t)t.hour;
    cfg->minute = (uint8_t)t.minute;
    cfg->second = (uint8_t)t.second;
    cfg->millisecond = (uint16_t)t.millisecond;
    return true;
}

/* The engine writes bytes R, G, B, A and the window wants 0x00RRGGBB. */
static void copy(const canvas *from, im_canvas *to) {
    im_dirty_rect r = to->dirty;
    for (int y = r.top; y < r.bottom; ++y) {
        const uint8_t *in = from->data + ((size_t)y * from->w + (size_t)r.left) * 4;
        uint32_t *out = to->pixels + (size_t)y * (size_t)to->width + r.left;
        for (int x = r.left; x < r.right; ++x, in += 4)
            *out++ = (uint32_t)in[0] << 16 | (uint32_t)in[1] << 8 | in[2];
    }
}

static void give_up(stage *s, im_canvas *canvas) {
    memset(canvas->pixels, 0, (size_t)canvas->width * (size_t)canvas->height * 4);
    s->broken = true;
    im_window_close(&s->window);
}

/* Each paint asks the player for the picture of this moment. Between two frames, as when another window uncovers this
   one, it shows the last picture again. */
static void paint(im_window *window, im_canvas *canvas) {
    stage *s = window->user;
    s->cfg.width = (uint32_t)canvas->width;
    s->cfg.height = (uint32_t)canvas->height;
    uint64_t begin = s->now_us();
    if (!wall_time(&s->cfg) || (!s->play.loop.state && !player_open(&s->play, s->cfg, s->hz))) {
        give_up(s, canvas);
        return;
    }
    frame_result result = player_tick(&s->play, s->cfg, begin);
    if (result == FRAME_INVALID) {
        give_up(s, canvas);
        return;
    }
    copy(&s->play.output, canvas);
    if (result == FRAME_PAINTED) saver_cost(&s->play.loop, s->now_us() - begin);
    /* Windows hands out a posted wake-up before input and before a paint. One is posted here and none in tick, so
       keys and the pointer are read between every two frames. */
    if (!im_window_request_frame(window, 0)) give_up(s, canvas);
}

/* Sleep ends on a tick of the system, 15.6 ms apart when no program asks for finer ones. Half the time that is left
   never sleeps past a frame because of that, and needs few wake-ups when ticks are fine. */
static void tick(im_window *window) {
    stage *s = window->user;
    for (uint64_t left; (left = player_wait(&s->play, s->now_us())) != 0;)
        im_thread_sleep_ms(left > 4000 ? (uint32_t)(left / 2000) : 1);
    im_window_invalidate(window, 0, 0, window->last_width, window->last_height);
}

void stage_prepare(stage *s, im_saver_id id) {
    *s = (stage){.window = {.title = L"Impossible Screensavers", .width = 640, .height = 360, .paint = paint, .tick = tick},
                 .cfg = {.saver = id,
                         .seed = IM_SAVER_DEFAULT_SEED,
                         .colour_rgb = IM_SAVER_DEFAULT_GLYPHFALL_COLOUR,
                         .hour_24 = 1},
                 .now_us = host_us,
                 .hz = 60};
    s->window.user = s;
    if (im_window_monitor(0, &s->monitor) && s->monitor.refresh_hz) s->hz = s->monitor.refresh_hz;
}

int stage_run(stage *s, bool opened) {
    bool ran = opened && im_window_run_loop();
    if (s->window.state) im_window_close(&s->window);
    player_close(&s->play);
    return ran && !s->broken && !s->window.failed ? 0 : 1;
}
