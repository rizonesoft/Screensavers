#pragma once
#include "saver.h"
size_t drift_bytes(void);
bool drift_render(const im_saver_config *cfg, uint8_t *pixels);
/* Seekable design frames and continuous simulated playback, respectively. */
extern const saver_ops drift_ops, drift_live_ops;
