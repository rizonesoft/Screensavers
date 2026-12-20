#pragma once
#include "saver.h"

typedef struct {
    int age, span, sign;
    int tip, light[3]; /* Q16 fraction and linear RGB at full coverage. */
    uint64_t head, turn;
    bool visible;
} rain_cell;

bool glyphfall_cell(const im_saver_config *cfg, bool rear, unsigned x, unsigned y, rain_cell *out);
void glyphfall_render(const im_saver_config *cfg, uint8_t *out);
extern const saver_ops glyphfall_ops;
/* Supply this capacity for the largest intended live target. Larger
   resizes still render correctly by taking the stateless path. */
size_t glyphfall_bytes(unsigned width, unsigned height);
