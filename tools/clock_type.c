/* Host tool. Rasterise a single Selenium face with the pinned SDK.
   Return the advance and 8-bit ink for each character, in argument order. */
#include "font.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void *allocate(void *ctx, size_t size) {
    (void)ctx;
    return malloc(size);
}
static void *resize(void *ctx, void *ptr, size_t old, size_t size) {
    (void)ctx;
    (void)old;
    return realloc(ptr, size);
}
static void release(void *ctx, void *ptr, size_t size) {
    (void)ctx;
    (void)size;
    free(ptr);
}

int main(int argc, char **argv) {
    static unsigned char data[4194304];
    im_font font;
    im_allocator alloc = {allocate, resize, release, NULL};
    size_t len = fread(data, 1, sizeof data, stdin);
    if (argc < 3 || !im_font_init(&font, data, len) || im_font_get_metrics(&font).units_per_em != 2048)
        return 1;
    int em = atoi(argv[1]);
    if (em < 16 || em > 2048) return 2;
    int n = em + em / 4;
    uint32_t *pixels = calloc(n * n, sizeof *pixels);
    if (!pixels) return 3;
    im_surface surface = {.width = n, .height = n, .stride = n, .pixels = pixels, .scale = 65536};
    for (int i = 2; i < argc; ++i) {
        uint16_t id = im_font_glyph_index(&font, strtoul(argv[i], NULL, 10));
        im_glyph_metrics metrics;
        memset(pixels, 0, n * n * sizeof *pixels);
        if (!id || !im_font_glyph_metrics(&font, id, &metrics) ||
            !im_font_draw_glyph(&surface, alloc, &font, id, (em / 8) << 16, em << 16, em << 16, 0xffffffff))
            return 4;
        printf("%u\n", metrics.advance_width);
        for (int i = 0; i < n * n; ++i)
            putchar(pixels[i] & 255);
    }
    free(pixels);
    return ferror(stdout) ? 5 : 0;
}
