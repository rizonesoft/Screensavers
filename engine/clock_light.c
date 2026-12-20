#include "clock_light.h"
#include "maths.h"

illumination clock_light(const im_saver_config *cfg) {
    const int q = FX_ONE;
    int phase = cfg->still_clock ? 0 : (int)((cfg->time_ms % 7200000) * q / 7200000);
    int direction = phase + 5 * q / 8;
    int wall = ((cfg->hour * 60 + cfg->minute) * 60 + cfg->second) * 1000 + cfg->millisecond;
    // The darker plateau is exactly 22:00 through 06:00. Both ramps
    // lie on the daylight side so startup and resume need no history.
    int ramp = wall < 14 * 3600000 ? wall - 6 * 3600000 : 22 * 3600000 - wall;
    int day = ramp < 0 ? 0 : (ramp > 600000 ? 600000 : ramp);
    int exposure = q / 2 + (int)((int64_t)day * q / 1200000);
    int figures = q;
    if (!cfg->still_clock && !cfg->second && cfg->millisecond < 500)
        figures = 3 * q / 4 + cfg->millisecond * q / 2000;
    return (illumination){phase, fx_cos(direction), fx_sin(direction), exposure, figures, 1704, true};
}
