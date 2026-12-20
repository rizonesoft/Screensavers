#include "scene_math.h"
#define SEA_DATA
#include "scene_data.h"

bool sea_at(uint64_t ms, bool aurora, sea *out) {
    if (!out) return false;
    extended t = seconds(ms);
    if (aurora) t = seconds(ms/5*4) + (real)(ms%5)*ONE/1250;
    out->focus = focus;
    for (int i=0; i<46; ++i) {
        wave w = spectrum[i];
        w.phase = phase_r(w.phase + product(t,w.speed))%TAU;
        out->waves[i] = w;
    }
    return true;
}
