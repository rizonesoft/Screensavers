#pragma once
#include "paint.h"

/* State storage is private, aligned to alignment (a power of two), and
   remains owned by the host. Failed init must leave state safe for end.
   Callbacks run synchronously without reentry. Paint fills the entire
   target and must not retain the borrowed config or canvas. The config
   uses target pixels. Display dimensions preserve layout across scaling. */
typedef struct {
    size_t bytes, alignment;
    bool (*init)(void *state, size_t capacity, const im_saver_config *cfg);
    void (*step)(void *state);
    void (*paint)(const void *state, const im_saver_config *cfg, canvas target,
                  unsigned display_w, unsigned display_h);
    void (*end)(void *state);
} saver_ops;

typedef struct {
    saver_ops ops;
    void *state;
    size_t capacity;
    im_saver_id saver;
    uint32_t seed, hz, fraction, phase;
    uint64_t last_us, elapsed_us;
    unsigned level, late, early;
    uint32_t painted_width, painted_height;
    bool started;
} saver;

typedef enum { FRAME_INVALID, FRAME_WAIT, FRAME_PAINTED } frame_result;

/* Zero-initialize the instance. Keep the instance, state and output buffers
   separate. The first frame establishes the monotonic origin. Wall fields
   come from cfg on each call. Simulation starts at zero regardless of
   cfg.time_ms, which belongs to the stateless im_engine_render API. */
bool saver_init(saver *s, saver_ops ops, void *state, size_t capacity,
                im_saver_config cfg, uint32_t refresh_hz);
/* Scratch may be full-sized or limited to the current reduced dimensions.
   A larger canvas supplies capacity, with rows packed at the reduced width. */
frame_result saver_frame(saver *s, im_saver_config cfg, uint64_t now_us,
                         canvas output, canvas scratch);
/* Report rendering cost once per painted frame, excluding the refresh wait. */
void saver_cost(saver *s, uint64_t cost_us);
void saver_end(saver *s);
