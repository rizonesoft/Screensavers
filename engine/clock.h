#pragma once
#include "saver.h"

typedef struct {
    int x, y, r, tx, ty;      /* Q16 pixels */
    int hour, minute, second; /* Q16 turns */
    char date[16], time[6], period[3];
} clock_face;

bool clock_layout(const im_saver_config *cfg, clock_face *face);
void clock_render(const im_saver_config *cfg, uint8_t *pixels);
extern const saver_ops clock_ops, clock_live_ops;
void clock_live_render(const im_saver_config *cfg, uint8_t *pixels);
/* Supply this much aligned state for the largest planned canvas.
   A larger dial still renders correctly without retaining the image. */
size_t clock_bytes(unsigned w, unsigned h);
unsigned clock_dial_builds(const void *state);
