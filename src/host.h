#pragma once
#include "saver.h"

typedef enum { CONFIGURE, FULLSCREEN, PREVIEW, REFUSE } launch_mode;
typedef struct {
    im_saver_id id;
    launch_mode mode;
    uintptr_t owner;
} launch;

/* UTF-16 command tail, excluding the executable name. */
launch parse_launch(const wchar_t *tail, im_saver_id fallback);

typedef enum { KEY_DOWN, BUTTON_DOWN, TOUCH_DOWN, POINTER_MOVE } exit_event;
typedef struct {
    int32_t x, y;
    bool saw_move;
} pointer_origin;

bool should_leave(pointer_origin *start, exit_event event, int32_t x, int32_t y);

/* A zero-initialized player owns its buffers, including the last frame
   for exposure paints. Use saver_cost after presenting a new frame. */
typedef struct {
    saver loop;
    canvas output, scratch;
} player;
bool player_open(player *p, im_saver_config cfg, unsigned hz);
frame_result player_tick(player *p, im_saver_config cfg, uint64_t us);
void player_close(player *p);
