#include "host.h"

static bool space(wchar_t c) { return c == L' ' || c == L'\t' || c == L'\n' || c == L'\r'; }

static wchar_t lower(wchar_t c) { return c >= L'A' && c <= L'Z' ? c + (L'a' - L'A') : c; }

static const wchar_t *skip(const wchar_t *s) {
    while (space(*s))
        ++s;
    return s;
}

static const wchar_t *word(const wchar_t *s, const wchar_t *name) {
    while (*name && lower(*s) == *name) {
        ++s;
        ++name;
    }
    return !*name && (!*s || space(*s)) ? skip(s) : NULL;
}

launch parse_launch(const wchar_t *tail, im_saver_id fallback) {
    static const wchar_t *const names[IM_SAVER_COUNT] = {L"silk",      L"aurora",    L"drift",
                                                         L"starfield", L"glyphfall", L"clock"};
    launch cmd = {fallback, CONFIGURE, 0};
    if (!tail || (unsigned)fallback >= IM_SAVER_COUNT) return (launch){.mode = REFUSE};
    const wchar_t *s = skip(tail);
    for (unsigned i = 0; i < IM_SAVER_COUNT; ++i) {
        const wchar_t *next = word(s, names[i]);
        if (next) {
            cmd.id = (im_saver_id)i;
            s = next;
            break;
        }
    }
    if (*s != L'/') return cmd;
    ++s;
    wchar_t mode = lower(*s);
    if (mode == L's') {
        if (!*skip(s + 1)) cmd.mode = FULLSCREEN;
        return cmd;
    }
    if (mode != L'p' && mode != L'c') return cmd;
    ++s;
    if (mode == L'c' && !*skip(s)) return cmd;
    if (*s && !space(*s) && *s != L':') return cmd;
    cmd.mode = REFUSE;
    if (mode == L'c') {
        if (*s != L':') return cmd;
        ++s;
    } else {
        if (!space(*s)) return cmd;
        s = skip(s);
    }
    uintptr_t value = 0;
    while (*s >= L'0' && *s <= L'9') {
        unsigned digit = *s++ - L'0';
        if (value > (UINTPTR_MAX - digit) / 10) return cmd;
        value = value * 10 + digit;
    }
    if (!value || *skip(s)) return cmd;
    cmd.owner = value;
    cmd.mode = mode == L'p' ? PREVIEW : CONFIGURE;
    return cmd;
}
