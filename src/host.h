#pragma once
#include "saver.h"
#include <impossible/window.h>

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
/* Microseconds until the next frame is due, counted from us. */
uint64_t player_wait(const player *p, uint64_t us);

/* One window that shows one live saver. The player opens with the first paint, at the size the window has then.
   now_us is the only clock of the picture, so a test can set it. */
typedef struct {
    im_window window;
    player play;
    im_saver_config cfg;
    uint64_t (*now_us)(void);
    unsigned hz;
    im_monitor monitor;
    pointer_origin start;
    bool has_start, moved_screen, broken;
} stage;
void stage_prepare(stage *s, im_saver_id id);
/* Run an opened stage until it closes and free it. 0 when it was closed, 1 when it could not go on. */
int stage_run(stage *s, bool opened);

int run_fullscreen(im_saver_id id);
int run_preview(im_saver_id id, uintptr_t parent);
int run_settings(im_saver_id id, uintptr_t owner);

/* What a command line starts. Tests give their own functions. */
typedef struct {
    int (*fullscreen)(im_saver_id id);
    int (*preview)(im_saver_id id, uintptr_t parent);
    int (*settings)(im_saver_id id, uintptr_t owner);
} launch_modes;
enum { EXIT_REFUSED = 2 };
int dispatch(const wchar_t *tail, const launch_modes *modes);
