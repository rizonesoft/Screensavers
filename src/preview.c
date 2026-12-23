#include "host.h"

/* The small screen in the Windows settings. It takes no input, and the SDK ends it with its parent. */
int run_preview(im_saver_id id, uintptr_t parent) {
    stage s;
    stage_prepare(&s, id);
    return stage_run(&s, im_window_open_child(&s.window, parent));
}
