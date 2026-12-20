#include "paint.h"

bool canvas_valid(canvas c) {
    return c.data && c.w && c.w <= IM_SAVER_MAX_WIDTH && c.h && c.h <= IM_SAVER_MAX_HEIGHT &&
           c.bytes >= 4u*c.w*c.h && c.bytes-1 <= UINTPTR_MAX-(uintptr_t)c.data;
}

bool canvas_disjoint(canvas a, canvas b) {
    uintptr_t x = (uintptr_t)a.data, y = (uintptr_t)b.data;
    return x < y ? y-x >= a.bytes : x-y >= b.bytes;
}

static uint8_t *pixel(canvas c, uint32_t x, uint32_t y) {
    return c.data + 4u*(y*c.w+x);
}

static void add(uint8_t *p, rgb color, uint32_t coverage) {
    unsigned channels[] = {color.r, color.g, color.b};
    for (int k = 0; k < 3; ++k) {
        unsigned v = p[k] + (channels[k]*coverage + 32768u)/65536u;
        p[k] = v > 255 ? 255 : (uint8_t)v;
    }
    p[3] = 255;
}

static int64_t magnitude(int64_t x) { return x < 0 ? -x : x; }

bool add_line(canvas c, point a, point b, rgb color) {
    if (!canvas_valid(c)) return false;
    /* Iterate only the visible major axis. Interpolate from the lower
       endpoint so reversing the line cannot change a tie. */
    bool steep = magnitude((int64_t)b.y-a.y) > magnitude((int64_t)b.x-a.x);
    int64_t x = steep ? a.y : a.x, y = steep ? a.x : a.y;
    int64_t end = steep ? b.y : b.x, last = steep ? b.x : b.y;
    if (x > end) {
        int64_t tmp = x; x = end; end = tmp;
        tmp = y; y = last; last = tmp;
    }
    uint64_t span = (uint64_t)(end-x);
    for (int64_t i = x < 0 ? 0 : x; i <= end && i < (steep ? c.h : c.w); ++i) {
        uint64_t offset = (uint64_t)(i-x) * (uint64_t)magnitude(last-y);
        int64_t delta = span ? (int64_t)((offset + span/2)/span) : 0;
        int64_t j = last >= y ? y+delta : y-delta;
        if (j >= 0 && j < (steep ? c.w : c.h))
            add(pixel(c, steep ? j : i, steep ? i : j), color, 65536);
    }
    return true;
}

static bool radial(canvas c, point center, int32_t radius, rgb color, bool squared) {
    if (!canvas_valid(c) || radius <= 0) return false;
    int64_t left = (int64_t)center.x-radius, top = (int64_t)center.y-radius;
    int64_t right = (int64_t)center.x+radius, bottom = (int64_t)center.y+radius;
    int64_t rr = (int64_t)radius*radius;
    /* Normalize only enormous radii so computing Q16 coverage fits. */
    unsigned shift = 0;
    while ((rr >> shift) > INT64_MAX/65537) ++shift;
    int64_t scale = rr >> shift;
    for (int64_t y = top < 0 ? 0 : top; y < c.h && y <= bottom; ++y) {
        int64_t dy = y-center.y;
        for (int64_t x = left < 0 ? 0 : left; x < c.w && x <= right; ++x) {
            int64_t dx = x-center.x;
            int64_t remaining = rr-dx*dx-dy*dy;
            if (remaining <= 0) continue;
            int64_t weight = ((remaining >> shift)*65536 + scale/2)/scale;
            if (squared) weight = (weight*weight + 32768)/65536;
            add(pixel(c, x, y), color, (uint32_t)weight);
        }
    }
    return true;
}

bool soft_disc(canvas c, point center, int32_t radius, rgb color) {
    return radial(c, center, radius, color, false);
}

bool glow(canvas c, point center, int32_t radius, rgb color) {
    return radial(c, center, radius, color, true);
}

bool sprite(canvas c, point origin, canvas source) {
    if (!canvas_valid(c) || !canvas_valid(source) || !canvas_disjoint(c, source)) return false;
    for (uint32_t y = 0; y < source.h; ++y) {
        int64_t j = (int64_t)origin.y+y;
        if (j < 0 || j >= c.h) continue;
        for (uint32_t x = 0; x < source.w; ++x) {
            int64_t i = (int64_t)origin.x+x;
            if (i < 0 || i >= c.w) continue;
            uint8_t *p = pixel(c, i, j), *s = pixel(source, x, y);
            for (int k = 0; k < 3; ++k)
                p[k] = (uint8_t)((s[k]*s[3] + p[k]*(255-s[3]) + 127)/255);
            p[3] = 255;
        }
    }
    return true;
}

bool fade(canvas c, uint8_t amount) {
    if (!canvas_valid(c)) return false;
    for (uint32_t i = 0; i < 4*c.w*c.h; i += 4) {
        for (int k = 0; k < 3; ++k)
            c.data[i+k] = (uint8_t)((c.data[i+k]*(255-amount)+127)/255);
        c.data[i+3] = 255;
    }
    return true;
}

/* Three independent 21-bit lanes hold RGB with room for 10 weight bits
   and two fractional bits between passes. The largest sum including
   rounding is 255*4096+2048, below the lane boundary. */
#define LANES (1ULL | (1ULL << 21) | (1ULL << 42))
#define WEIGHT 1024u

static uint64_t packed(const uint8_t *p) {
    return p[0] | ((uint64_t)p[1] << 21) | ((uint64_t)p[2] << 42);
}

static uint64_t column(const uint8_t *top, const uint8_t *bottom, uint32_t b) {
    uint64_t mix = packed(top)*(WEIGHT-b) + packed(bottom)*b;
    return ((mix + 128*LANES) >> 8) & (1023*LANES);
}

static void write_rgb(uint8_t *p, uint64_t sum) {
    uint64_t value = (sum + 2048*LANES) >> 12;
    p[0] = (uint8_t)value;
    p[1] = (uint8_t)(value >> 21);
    p[2] = (uint8_t)(value >> 42);
    p[3] = 255;
}

bool enlarge(canvas dst, canvas src) {
    if (!canvas_valid(dst) || !canvas_valid(src) || !canvas_disjoint(dst, src) ||
        dst.w < src.w || dst.h < src.h) return false;
    uint32_t w = dst.w > 1 ? dst.w-1 : 1, h = dst.h > 1 ? dst.h-1 : 1;
    /* Q32 stepping avoids division inside the pixel loop. Half a Q10
       unit biases to nearest. Pin the last column by rounding the step down. */
    uint64_t step = ((uint64_t)(src.w - 1) << 32) / w;
    /* At double scale, adjacent destination rows normally share a
       source interval. Unpack each pair of source pixels once for
       both rows. At an unpaired boundary both writes coincide. */
    if (dst.w == 2 * src.w && dst.h == 2 * src.h) {
        for (uint32_t y = 0; y < dst.h;) {
            uint32_t v = y * (src.h - 1), j = v / h, b = (v % h * WEIGHT + h / 2) / h;
            const uint8_t *top = pixel(src, 0, j), *bottom = pixel(src, 0, j + (j + 1 < src.h));
            uint8_t *p = pixel(dst, 0, y);
            uint8_t *q = p;
            uint32_t c = b;
            y++;
            v += src.h - 1;
            if (y < dst.h && v / h == j) {
                q = pixel(dst, 0, y++);
                c = (v % h * WEIGHT + h / 2) / h;
            }
            uint64_t left = column(top, bottom, b), other = column(top, bottom, c);
            uint64_t pos = (1u << 21) + step;
            write_rgb(p, left * WEIGHT);
            write_rgb(q, other * WEIGHT);
            for (uint32_t i = 1; i < src.w; i++) {
                uint64_t right = column(top + 4 * i, bottom + 4 * i, b);
                uint64_t partner = column(top + 4 * i, bottom + 4 * i, c);
                uint32_t first = (uint32_t)(pos >> 22) - (i - 1) * WEIGHT;
                uint32_t second = (uint32_t)((pos + step) >> 22) - (i - 1) * WEIGHT;
                write_rgb(p + 4, left * WEIGHT + (right - left) * first);
                write_rgb(p + 8, left * WEIGHT + (right - left) * second);
                write_rgb(q + 4, other * WEIGHT + (partner - other) * first);
                write_rgb(q + 8, other * WEIGHT + (partner - other) * second);
                left = right;
                other = partner;
                pos += 2 * step;
                p += 8;
                q += 8;
            }
            write_rgb(p + 4, left * WEIGHT);
            write_rgb(q + 4, other * WEIGHT);
        }
        return true;
    }
    for (uint32_t y = 0; y < dst.h; ++y) {
        uint32_t v = y*(src.h-1), j = v/h, b = (v%h*WEIGHT+h/2)/h;
        const uint8_t *top = pixel(src,0,j), *bottom = pixel(src,0,j+(b != 0));
        uint8_t *p = pixel(dst,0,y);
        uint64_t left = column(top,bottom,b), right = left;
        uint64_t pos = 1u << 21;
        uint32_t next = 0;
        for (uint32_t x = 0; x < dst.w; ++x, pos += step, p += 4) {
            uint32_t i = (uint32_t)(pos >> 32);
            if (i == next) {
                left = right;
                ++next;
                if (next < src.w) right = column(top+4*next,bottom+4*next,b);
            }
            uint32_t a = (uint32_t)pos >> 22;
            write_rgb(p, left*(WEIGHT-a) + right*a);
        }
    }
    return true;
}
