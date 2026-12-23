/* The host of the program's engine in a web page. engine/ draws and src/saver.c keeps the pace, both as they stand.
   tools/website.py compiles them with this file to WebAssembly, which has no C library. */
#include "../src/host.h"
#include <impossible/base.h>

#define SHOWN(name) __attribute__((export_name(name)))

/* What the compiler calls by itself. With -mbulk-memory each of the first three is one instruction, not a call of itself. */
void *memcpy(void *restrict to, const void *restrict from, size_t bytes) {
    return __builtin_memcpy(to, from, bytes);
}

void *memmove(void *to, const void *from, size_t bytes) {
    return __builtin_memmove(to, from, bytes);
}

void *memset(void *to, int value, size_t bytes) {
    return __builtin_memset(to, value, bytes);
}

typedef union {
    __int128 all;
    struct { uint64_t low, high; } half;
} wide;

/* 64 by 64 bits, then the two halves that only reach the upper 64. */
__int128 __multi3(__int128 a, __int128 b) {
    wide x = {.all = a}, y = {.all = b}, out;
    uint64_t xl = (uint32_t)x.half.low, xh = x.half.low >> 32, yl = (uint32_t)y.half.low, yh = y.half.low >> 32;
    uint64_t low = xl * yl, middle = xh * yl + (low >> 32), other = xl * yh + (uint32_t)middle;
    out.half.low = other << 32 | (uint32_t)low;
    out.half.high = xh * yh + (middle >> 32) + (other >> 32) + x.half.high * y.half.low + x.half.low * y.half.high;
    return out.all;
}

/* Bit by bit, in halves: a shift of 128 bits would be one more thing the compiler calls. The engine asks for few of these in a frame. */
unsigned __int128 __udivti3(unsigned __int128 a, unsigned __int128 b) {
    wide x = {.all = (__int128)a}, y = {.all = (__int128)b}, out = {0};
    uint64_t low = 0, high = 0;
    for (int at = 0; at < 128; at++) {
        bool over = high >> 63;
        high = high << 1 | low >> 63;
        low = low << 1 | x.half.high >> 63;
        x.half.high = x.half.high << 1 | x.half.low >> 63;
        x.half.low <<= 1;
        out.half.high = out.half.high << 1 | out.half.low >> 63;
        out.half.low <<= 1;
        if (over || high > y.half.high || (high == y.half.high && low >= y.half.low)) {
            high -= y.half.high + (low < y.half.low);
            low -= y.half.low;
            out.half.low |= 1;
        }
    }
    return (unsigned __int128)out.all;
}

/* A page holds one saver: its state, its pictures, and new pictures when the size changes. Sizes are rounded up to a power
   of two, so a place that was given back is found again and turning a phone all day needs no more memory. */
typedef struct {
    size_t start, bytes;
    bool used;
} place;
extern unsigned char __heap_base;
static place places[32];
static unsigned place_count;

void *im_alloc(size_t bytes) {
    size_t need = 65536;
    if (!bytes || bytes > (size_t)1 << 30) return nullptr;
    while (need < bytes) need *= 2;
    for (unsigned i = 0; i < place_count; ++i) {
        if (places[i].used || places[i].bytes != need) continue;
        places[i].used = true;
        return memset((void *)places[i].start, 0, need);
    }
    if (place_count == sizeof places / sizeof *places) return nullptr;
    size_t start = place_count ? places[place_count - 1].start + places[place_count - 1].bytes : ((size_t)&__heap_base + 63) & ~(size_t)63;
    size_t have = __builtin_wasm_memory_size(0), want = (start + need + 65535) / 65536;
    if (want > have && __builtin_wasm_memory_grow(0, want - have) == (size_t)-1) return nullptr;
    places[place_count++] = (place){start, need, true};
    return memset((void *)start, 0, need);
}

void im_free(void *memory) {
    for (unsigned i = 0; i < place_count; ++i)
        if (memory && places[i].start == (size_t)memory) places[i].used = false;
}

static im_saver_config cfg;
static player shown;
static uint8_t *still;

/* What the next picture is drawn from. The date and time are those on the reader's wall, which only Clock shows. */
SHOWN("set") void page_set(uint32_t width, uint32_t height, uint32_t colour, uint32_t hour_24) {
    cfg.width = width;
    cfg.height = height;
    cfg.colour_rgb = colour;
    cfg.hour_24 = hour_24 != 0;
}

SHOWN("wall") void page_wall(uint32_t year, uint32_t month, uint32_t day, uint32_t hour, uint32_t minute, uint32_t second, uint32_t millisecond) {
    cfg.year = (uint16_t)year;
    cfg.month = (uint8_t)month;
    cfg.day = (uint8_t)day;
    cfg.hour = (uint8_t)hour;
    cfg.minute = (uint8_t)minute;
    cfg.second = (uint8_t)second;
    cfg.millisecond = (uint16_t)millisecond;
}

/* Begins a saver at its first moment, after set and wall. False when something is not as the engine asks, or there is no memory. */
SHOWN("open") bool page_open(uint32_t saver, uint32_t seed, uint32_t hz) {
    player_close(&shown);
    cfg.saver = saver < IM_SAVER_COUNT ? (im_saver_id)saver : IM_SAVER_COUNT;
    cfg.seed = seed;
    return player_open(&shown, cfg, hz);
}

/* 0: not yet time for a picture, 1: there is a new one, 2: refused. */
SHOWN("tick") uint32_t page_tick(double now_us) {
    switch (player_tick(&shown, cfg, (uint64_t)now_us)) {
        case FRAME_WAIT: return 0;
        case FRAME_PAINTED: return 1;
        default: return 2;
    }
}

SHOWN("cost") void page_cost(double us) { saver_cost(&shown.loop, us > 0 ? (uint64_t)us : 0); }
SHOWN("pixels") uint8_t *page_pixels(void) { return shown.output.data; }
SHOWN("level") uint32_t page_level(void) { return shown.loop.level; }
SHOWN("elapsed") double page_elapsed(void) { return (double)shown.loop.elapsed_us; }

/* One picture of one moment, without a loop. */
SHOWN("still") uint8_t *page_still(uint32_t saver, uint32_t seed, double time_ms) {
    im_saver_config one = cfg;
    one.saver = saver < IM_SAVER_COUNT ? (im_saver_id)saver : IM_SAVER_COUNT;
    one.seed = seed;
    one.time_ms = (uint64_t)time_ms;
    im_free(still);
    still = nullptr;
    if (!im_engine_validate_config(&one)) return nullptr;
    one.workspace_bytes = im_engine_workspace_bytes(&one);
    void *work = one.workspace_bytes ? im_alloc(one.workspace_bytes) : nullptr;
    if (one.workspace_bytes && !work) return nullptr;
    one.workspace = work;
    still = im_alloc((size_t)one.width * one.height * 4);
    if (still && !im_engine_render(&one, still)) {
        im_free(still);
        still = nullptr;
    }
    im_free(work);
    return still;
}
