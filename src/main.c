#include "host.h"

int im_main(void) {
    static const launch_modes modes = {run_fullscreen, run_preview, run_settings};
    return dispatch(im_command_line(), &modes);
}
