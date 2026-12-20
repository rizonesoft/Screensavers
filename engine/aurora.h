#pragma once
#include "saver.h"
size_t aurora_bytes(void);
bool aurora_render(const im_saver_config *cfg, uint8_t *pixels);
extern const saver_ops aurora_ops;
