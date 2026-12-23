#include "host.h"

/* D01 T01 section 5 opens the settings window of the saver here, owned by the window given. */
int run_settings(im_saver_id id, uintptr_t owner) {
    (void)id;
    (void)owner;
    return 0;
}
