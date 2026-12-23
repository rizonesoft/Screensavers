#include "host.h"

static bool event(im_window *window, const im_event *event) {
    stage *s = window->user;
    exit_event what;
    int32_t x = 0, y = 0;
    switch (event->kind) {
    case IM_KEY_DOWN:
        /* The key that started the saver may still be held down. */
        if (event->key_repeat) return true;
        what = KEY_DOWN;
        break;
    case IM_POINTER_DOWN: what = event->pointer_kind == IM_POINTER_KIND_MOUSE ? BUTTON_DOWN : TOUCH_DOWN; break;
    case IM_TOUCH_DOWN: what = TOUCH_DOWN; break;
    case IM_POINTER_MOVE:
        /* The window's own coordinates move with the window, the screen's do not. */
        if (!im_window_pointer_position(&x, &y)) return true;
        if (!s->has_start) {
            s->start = (pointer_origin){x, y, true};
            s->has_start = true;
            return true;
        }
        what = POINTER_MOVE;
        break;
    case IM_WINDOW_ACTIVE_CHANGED:
        /* Another window has the keyboard now, so no key would ever end the saver that covers it. */
        if (!event->active) im_window_close(window);
        return false;
    case IM_SESSION_ENDED: im_window_close(window); return false;
    case IM_DISPLAYS_CHANGED: {
        im_monitor now;
        if (im_window_monitor(0, &now) && (now.x != s->monitor.x || now.y != s->monitor.y ||
                                           now.width != s->monitor.width || now.height != s->monitor.height)) {
            s->moved_screen = true;
            im_window_close(window);
        }
        return false;
    }
    default: return false;
    }
    if (should_leave(&s->start, what, x, y)) im_window_close(window);
    return true;
}

int run_fullscreen(im_saver_id id) {
    im_instance *claim;
    im_instance_result held = im_instance_acquire(L"Screensavers.fullscreen", &claim);
    if (held != IM_INSTANCE_ACQUIRED) return held == IM_INSTANCE_BUSY ? 0 : 1;
    pointer_origin start = {0};
    int x, y;
    bool has_start = im_window_pointer_position(&x, &y);
    if (has_start) start = (pointer_origin){x, y, false};
    int code;
    bool again;
    do {
        stage s;
        stage_prepare(&s, id);
        s.window.event = event;
        s.start = start;
        s.has_start = has_start;
        bool opened = im_window_open_fullscreen(&s.window, 0);
        if (opened) im_window_hide_cursor(&s.window, true);
        code = stage_run(&s, opened);
        /* The screen changed its size or place: cover the new one. */
        again = s.moved_screen && !code;
        start = s.start;
    } while (again);
    im_instance_release(claim);
    return code;
}
