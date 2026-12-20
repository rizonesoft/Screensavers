#include "scene_math.h"
#define SEA_DATA
#include "scene_data.h"

bool sea_at(uint64_t ms, bool aurora, sea *out) {
    if (!out || ms > SCENE_MAX_MS) return false;
    real t = seconds(ms);
    if (aurora) t = t*4/5;
    out->focus = focus;
    for (int i=0; i<46; ++i) {
        wave w = spectrum[i];
        w.phase = (w.phase + mul(t,w.speed))%TAU;
        out->waves[i] = w;
    }
    return true;
}
