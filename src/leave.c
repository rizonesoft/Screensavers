#include "host.h"

bool should_leave(pointer_origin *start, exit_event event, int32_t x, int32_t y) {
    if (event != POINTER_MOVE) return event == KEY_DOWN || event == BUTTON_DOWN || event == TOUCH_DOWN;
    if (!start->saw_move) {
        start->saw_move = true;
        return false;
    }
    int64_t dx = (int64_t)x - start->x, dy = (int64_t)y - start->y;
    if (dx <= -8 || dx >= 8 || dy <= -8 || dy >= 8) return true;
    return dx * dx + dy * dy >= 64;
}
