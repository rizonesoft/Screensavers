#include "host.h"

int dispatch(const wchar_t *tail, const launch_modes *modes) {
    launch cmd = parse_launch(tail, IM_SAVER_SILK);
    switch (cmd.mode) {
    case FULLSCREEN: return modes->fullscreen(cmd.id);
    case PREVIEW: return modes->preview(cmd.id, cmd.owner);
    case CONFIGURE: return modes->settings(cmd.id, cmd.owner);
    default: return EXIT_REFUSED;
    }
}
