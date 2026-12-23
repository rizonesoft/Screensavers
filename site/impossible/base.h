/* The two calls of Impossible SDK that src/saver.c makes. site/engine.c has them for the website, tests/test_site.py for its native build. */
#pragma once
#include <stddef.h>

void *im_alloc(size_t bytes);
void im_free(void *memory);
