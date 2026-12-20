/* Render one screensaver state as a 24-bpp BI_RGB BMP via the portable engine. */
#include <impossible/base.h>
#include <impossible/file.h>
#include <impossible/text.h>
#include "bmp.h"
#include "engine.h"

#define MAX_TIME_SECONDS 86400000ULL

static IM_MEMORY void *bmp_alloc_cb(IM_CONTEXT void *ctx, size_t size) {
    (void)ctx;
    if (size == 0u) return NULL;
    return im_alloc(size);
}

static void bmp_free_cb(IM_CONTEXT void *ctx, IM_MEMORY void *ptr, size_t size) {
    (void)ctx;
    (void)size;
    im_free(ptr);
}

static bool parse_u64(const char *s, uint64_t max_val, uint64_t *out) {
    if (s == NULL || *s == '\0') return false;
    uint64_t v = 0;
    for (const char *p = s; *p != '\0'; p++) {
        if (*p < '0' || *p > '9') return false;
        uint64_t d = (uint64_t)(*p - '0');
        if (v > (max_val - d) / 10u) return false;
        v = v * 10u + d;
    }
    *out = v;
    return true;
}

static bool parse_fixed_digits(const char *s, size_t count, uint32_t *out) {
    uint32_t v = 0;
    for (size_t i = 0; i < count; i++) {
        char c = s[i];
        if (c < '0' || c > '9') return false;
        v = v * 10u + (uint32_t)(c - '0');
    }
    *out = v;
    return true;
}

static bool parse_hex_rgb(const char *s, uint32_t *out) {
    if (s == NULL) return false;
    if (im_length(s) != 6u) return false;
    uint32_t v = 0;
    for (size_t i = 0; i < 6u; i++) {
        char c = s[i];
        uint32_t nibble = 0;
        if (c >= '0' && c <= '9') nibble = (uint32_t)(c - '0');
        else if (c >= 'a' && c <= 'f') nibble = (uint32_t)(c - 'a' + 10);
        else if (c >= 'A' && c <= 'F') nibble = (uint32_t)(c - 'A' + 10);
        else return false;
        v = (v << 4) | nibble;
    }
    *out = v;
    return true;
}

static bool parse_now(const char *s, uint16_t *year, uint8_t *month, uint8_t *day,
                      uint8_t *hour, uint8_t *minute, uint8_t *second) {
    if (s == NULL || im_length(s) != 19u) return false;
    if (s[4] != '-' || s[7] != '-' || s[10] != 'T' || s[13] != ':' || s[16] != ':') return false;
    uint32_t y = 0, mo = 0, d = 0, h = 0, mi = 0, se = 0;
    if (!parse_fixed_digits(s + 0, 4u, &y)) return false;
    if (!parse_fixed_digits(s + 5, 2u, &mo)) return false;
    if (!parse_fixed_digits(s + 8, 2u, &d)) return false;
    if (!parse_fixed_digits(s + 11, 2u, &h)) return false;
    if (!parse_fixed_digits(s + 14, 2u, &mi)) return false;
    if (!parse_fixed_digits(s + 17, 2u, &se)) return false;
    if (!im_engine_valid_date_time((uint16_t)y, (uint8_t)mo, (uint8_t)d,
                                   (uint8_t)h, (uint8_t)mi, (uint8_t)se)) {
        return false;
    }
    *year = (uint16_t)y;
    *month = (uint8_t)mo;
    *day = (uint8_t)d;
    *hour = (uint8_t)h;
    *minute = (uint8_t)mi;
    *second = (uint8_t)se;
    return true;
}

static bool parse_saver(const char *s, im_saver_id *out) {
    if (im_equal(s, "silk")) { *out = IM_SAVER_SILK; return true; }
    if (im_equal(s, "aurora")) { *out = IM_SAVER_AURORA; return true; }
    if (im_equal(s, "drift")) { *out = IM_SAVER_DRIFT; return true; }
    if (im_equal(s, "starfield")) { *out = IM_SAVER_STARFIELD; return true; }
    if (im_equal(s, "glyphfall")) { *out = IM_SAVER_GLYPHFALL; return true; }
    if (im_equal(s, "clock")) { *out = IM_SAVER_CLOCK; return true; }
    return false;
}

static bool is_sep(char c) {
    return c == '/' || c == '\\';
}

/* Return true if p itself or any ancestor prefix in p is a symlink, junction, or mount point.
   Sets *oom = true and returns true if allocation fails (fail closed). */
static bool has_link_ancestor(const char *p, bool *oom) {
    *oom = false;
    if (p == NULL || *p == '\0') return false;
    size_t len = im_length(p);
    char *buf = (char *)im_alloc(len + 1u);
    if (buf == NULL) {
        *oom = true;
        return true;
    }
    memcpy(buf, p, len + 1u);

    while (len > 1u && is_sep(buf[len - 1u])) {
        if (len == 3u && buf[1] == ':') break;
        buf[--len] = '\0';
    }

    bool found = false;
    for (;;) {
        if (len == 0u) break;
        if (!(len == 2u && buf[1] == ':')) {
            if (im_is_link(buf)) {
                found = true;
                break;
            }
        }
        if (len == 1u && is_sep(buf[0])) break;
        if (len == 3u && buf[1] == ':' && is_sep(buf[2])) break;

        while (len > 0u && !is_sep(buf[len - 1u])) {
            len--;
        }
        while (len > 1u && is_sep(buf[len - 1u])) {
            if (len == 3u && buf[1] == ':') break;
            len--;
        }
        if (len == 2u && buf[1] == ':') break;
        if (len == 0u) break;
        buf[len] = '\0';
    }

    im_free(buf);
    return found;
}

static bool has_unsafe_path(const char *p) {
    if (p == NULL || *p == '\0') return true;
    /* Reject Win32 device prefixes (\\?\ or \\.\). */
    if ((p[0] == '\\' || p[0] == '/') && (p[1] == '\\' || p[1] == '/') &&
        (p[2] == '?' || p[2] == '.') && (p[3] == '\\' || p[3] == '/')) {
        return true;
    }
    const char *seg = p;
    for (const char *cur = p; ; cur++) {
        if (*cur == '/' || *cur == '\\' || *cur == '\0') {
            size_t len = (size_t)(cur - seg);
            if (len == 2u && seg[0] == '.' && seg[1] == '.') return true;
            if (*cur == '\0') break;
            seg = cur + 1;
        }
    }
    return false;
}

static bool apply_setting(im_saver_config *cfg, bool has_setting, const char *setting) {
    if (!has_setting) return true;
    if (setting == NULL || *setting == '\0') return false;
    if (cfg->saver == IM_SAVER_GLYPHFALL) {
        const char prefix[] = "colour=#";
        for (size_t i = 0; i < 8u; i++) {
            if (setting[i] != prefix[i]) return false;
        }
        uint32_t rgb = 0;
        if (!parse_hex_rgb(setting + 8u, &rgb)) return false;
        cfg->colour_rgb = rgb;
        return true;
    }
    if (cfg->saver == IM_SAVER_CLOCK) {
        if (im_equal(setting, "12h")) { cfg->hour_24 = false; return true; }
        if (im_equal(setting, "24h")) { cfg->hour_24 = true; return true; }
        return false;
    }
    return false;
}

static const char *result_name(im_result r) {
    switch (r) {
        case IM_OK: return "IM_OK";
        case IM_EXISTS: return "IM_EXISTS";
        case IM_MISSING: return "IM_MISSING";
        case IM_TOO_LARGE: return "IM_TOO_LARGE";
        case IM_SHARING_VIOLATION: return "IM_SHARING_VIOLATION";
        case IM_ACCESS_DENIED: return "IM_ACCESS_DENIED";
        default: return "IM_FAILED";
    }
}

static uint32_t hash_str(const char *s) {
    uint32_t h = 0x811c9dc5u;
    for (const unsigned char *p = (const unsigned char *)s; *p != 0u; p++) {
        h ^= (uint32_t)*p;
        h *= 0x01000193u;
    }
    return h;
}

int im_main(void) {
    int argc = 0;
    char **argv = im_args(&argc);
    if (argv == NULL) {
        im_print("saver-frames: out of memory reading arguments\n");
        return 2;
    }

    im_saver_config cfg;
    memset(&cfg, 0, sizeof(cfg));
    cfg.seed = IM_SAVER_DEFAULT_SEED;
    cfg.colour_rgb = IM_SAVER_DEFAULT_GLYPHFALL_COLOUR;
    cfg.hour_24 = true;
    cfg.year = 2026u;
    cfg.month = 12u;
    cfg.day = 17u;
    cfg.hour = 10u;
    cfg.minute = 8u;
    cfg.second = 36u;

    bool has_saver = false;
    bool has_time = false;
    bool has_width = false;
    bool has_height = false;
    bool has_seed = false;
    bool has_now = false;
    bool has_setting = false;
    bool has_out = false;
    const char *setting_arg = NULL;
    const char *out_path = NULL;

    for (int i = 1; i < argc; i++) {
        const char *flag = argv[i];
        if (im_equal(flag, "--test-pattern")) {
            if (cfg.use_test_pattern) {
                im_print("saver-frames: duplicate --test-pattern\n");
                im_args_free(argv);
                return 1;
            }
            cfg.use_test_pattern = true;
            continue;
        }
        if (i + 1 >= argc) {
            im_print("saver-frames: missing value for argument\n");
            im_args_free(argv);
            return 1;
        }
        const char *val = argv[++i];
        if (im_equal(flag, "--saver")) {
            if (has_saver || !parse_saver(val, &cfg.saver)) {
                im_print("saver-frames: invalid or duplicate --saver\n");
                im_args_free(argv);
                return 1;
            }
            has_saver = true;
        } else if (im_equal(flag, "--time")) {
            uint64_t secs = 0;
            if (has_time || !parse_u64(val, MAX_TIME_SECONDS, &secs)) {
                im_print("saver-frames: invalid or duplicate --time\n");
                im_args_free(argv);
                return 1;
            }
            cfg.time_ms = secs * 1000ULL;
            has_time = true;
        } else if (im_equal(flag, "--width")) {
            uint64_t w = 0;
            if (has_width || !parse_u64(val, IM_SAVER_MAX_WIDTH, &w) || w < 1u) {
                im_print("saver-frames: invalid or duplicate --width\n");
                im_args_free(argv);
                return 1;
            }
            cfg.width = (uint32_t)w;
            has_width = true;
        } else if (im_equal(flag, "--height")) {
            uint64_t h = 0;
            if (has_height || !parse_u64(val, IM_SAVER_MAX_HEIGHT, &h) || h < 1u) {
                im_print("saver-frames: invalid or duplicate --height\n");
                im_args_free(argv);
                return 1;
            }
            cfg.height = (uint32_t)h;
            has_height = true;
        } else if (im_equal(flag, "--seed")) {
            uint64_t seed = 0;
            if (has_seed || !parse_u64(val, 0xFFFFFFFFULL, &seed)) {
                im_print("saver-frames: invalid or duplicate --seed\n");
                im_args_free(argv);
                return 1;
            }
            cfg.seed = (uint32_t)seed;
            has_seed = true;
        } else if (im_equal(flag, "--now")) {
            if (has_now || !parse_now(val, &cfg.year, &cfg.month, &cfg.day,
                                      &cfg.hour, &cfg.minute, &cfg.second)) {
                im_print("saver-frames: invalid or duplicate --now\n");
                im_args_free(argv);
                return 1;
            }
            has_now = true;
        } else if (im_equal(flag, "--setting")) {
            if (has_setting) {
                im_print("saver-frames: duplicate --setting\n");
                im_args_free(argv);
                return 1;
            }
            setting_arg = val;
            has_setting = true;
        } else if (im_equal(flag, "--out")) {
            if (has_out || has_unsafe_path(val)) {
                im_print("saver-frames: invalid, unsafe, or duplicate --out\n");
                im_args_free(argv);
                return 1;
            }
            bool link_oom = false;
            if (has_link_ancestor(val, &link_oom)) {
                im_print(link_oom
                         ? "saver-frames: out of memory checking --out path\n"
                         : "saver-frames: refusing symlink or junction in --out path\n");
                im_args_free(argv);
                return link_oom ? 2 : 1;
            }
            out_path = val;
            has_out = true;
        } else {
            im_print("saver-frames: unknown argument\n");
            im_args_free(argv);
            return 1;
        }
    }

    if (!has_saver || !has_time || !has_width || !has_height || !has_out) {
        im_print("saver-frames: required flags: --saver --time --width --height --out\n");
        im_args_free(argv);
        return 1;
    }

    if (!apply_setting(&cfg, has_setting, setting_arg)) {
        im_print("saver-frames: invalid --setting for saver\n");
        im_args_free(argv);
        return 1;
    }

    size_t pixel_bytes = (size_t)cfg.width * (size_t)cfg.height * 4u;
    uint8_t *pixels = (uint8_t *)im_alloc(pixel_bytes);
    if (pixels == NULL) {
        im_print("saver-frames: out of memory allocating pixel buffer\n");
        im_args_free(argv);
        return 2;
    }

    cfg.workspace_bytes = im_engine_workspace_bytes(&cfg);
    if (cfg.workspace_bytes) cfg.workspace = im_alloc(cfg.workspace_bytes);
    bool rendered = im_engine_render(&cfg, pixels);
    if (cfg.workspace) im_free(cfg.workspace);
    if (!rendered) {
        im_print("saver-frames: engine render failed\n");
        im_free(pixels);
        im_args_free(argv);
        return 2;
    }

    im_image img;
    img.width = cfg.width;
    img.height = cfg.height;
    img.stride = cfg.width * 4u;
    img.format = IM_PIXEL_RGBA8;
    img.pixels = pixels;
    img.byte_size = pixel_bytes;

    im_bmp_alloc alloc = { bmp_alloc_cb, bmp_free_cb, NULL };
    uint8_t *bmp_data = NULL;
    size_t bmp_len = 0;
    im_image_error err = im_bmp_encode(&img, IM_BMP_WRITE_24, &alloc, &bmp_data, &bmp_len);
    im_free(pixels);
    if (err != IM_IMAGE_OK) {
        im_print("saver-frames: BMP encode failed\n");
        im_args_free(argv);
        return 2;
    }

    /* Mix timestamp, ASLR stack address, and path/config hashes so concurrent processes
       in the same clock tick never collide on the temporary filename. */
    uint64_t entropy = im_now() ^ ((uint64_t)(uintptr_t)&cfg << 13) ^ (uint64_t)hash_str(out_path);
    entropy ^= ((uint64_t)cfg.saver << 48) ^ ((uint64_t)cfg.seed << 16) ^ cfg.time_ms;
    im_text uniq = {0};
    im_add(&uniq, "sf-");
    im_add_number(&uniq, entropy, 1);
    im_add(&uniq, "-");
    im_add_number(&uniq, (uint64_t)hash_str(out_path), 1);
    if (uniq.failed) {
        im_text_free(&uniq);
        im_free(bmp_data);
        im_args_free(argv);
        im_print("saver-frames: out of memory building temp suffix\n");
        return 2;
    }

    bool link_oom = false;
    if (has_link_ancestor(out_path, &link_oom)) {
        im_text_free(&uniq);
        im_free(bmp_data);
        im_args_free(argv);
        im_print(link_oom
                 ? "saver-frames: out of memory checking --out path\n"
                 : "saver-frames: refusing symlink or junction in --out path\n");
        return link_oom ? 2 : 1;
    }

    im_result wr = im_write(out_path, bmp_data, bmp_len, true, uniq.data);
    im_text_free(&uniq);
    im_free(bmp_data);
    if (wr != IM_OK) {
        im_text msg = {0};
        im_add(&msg, "saver-frames: write failed: ");
        im_add(&msg, result_name(wr));
        im_add(&msg, "\n");
        if (!msg.failed) im_print(msg.data);
        im_text_free(&msg);
        im_args_free(argv);
        return 3;
    }

    im_args_free(argv);
    return 0;
}
