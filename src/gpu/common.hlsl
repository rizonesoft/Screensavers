// Shared hashes, noise, and helpers for all Screensavers GPU shaders.
// Single-definition source for h1, h3, h4, vn, fbm, and ign.
#ifndef SAVERS_COMMON_HLSL
#define SAVERS_COMMON_HLSL

static const float PI = 3.14159265;
static const float TAU = 6.28318530;

struct FSIn {
    float4 pos    : SV_Position;
    float2 uv     : TEXCOORD0; // bottom-up procedural UV (0=bottom, 1=top, matching WebGL uv)
    float2 tex_uv : TEXCOORD1; // top-down D3D11 render-target UV (0=top, 1=bottom)
};

float glsl_mod(float x, float y) {
    return x - y * floor(x / y);
}

float3 glsl_mod3(float3 x, float3 y) {
    return x - y * floor(x / y);
}

uint mixer(uint n) {
    n ^= n >> 15u;
    n *= 2246822519u;
    n ^= n >> 13u;
    n *= 3266489917u;
    n ^= n >> 16u;
    return n;
}

float h1(float2 p) {
    uint2 q = uint2(int2(p)) * uint2(1597334677u, 3812015801u);
    uint n = (q.x ^ q.y) * 1597334677u;
    n ^= n >> 15u;
    n *= 2246822519u;
    n ^= n >> 13u;
    return float(n >> 8u) / 16777216.0;
}

uint3 hs3(int3 p) {
    uint3 v = uint3(p) * 1664525u + 1013904223u;
    v.x += v.y * v.z;
    v.y += v.z * v.x;
    v.z += v.x * v.y;
    v ^= v >> 16u;
    v.x += v.y * v.z;
    v.y += v.z * v.x;
    v.z += v.x * v.y;
    return v;
}

float3 h3(int3 p, int m, int s) {
    p = ((p % m) + m) % m;
    return float3(hs3(p + s) >> 8u) / 16777216.0;
}

float4 h4(float2 p) {
    uint2 q = uint2(int2(p));
    uint n = mixer(q.x * 1597334677u ^ mixer(q.y * 3812015801u));
    uint4 u = uint4(n, mixer(n + 1u), mixer(n + 2u), mixer(n + 3u)) >> 8u;
    return float4(u) / 16777216.0;
}

float vn(float2 p) {
    float2 i = floor(p);
    float2 f = p - i;
    f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    return lerp(
        lerp(h1(i), h1(i + float2(1.0, 0.0)), f.x),
        lerp(h1(i + float2(0.0, 1.0)), h1(i + float2(1.0, 1.0)), f.x),
        f.y
    );
}

float fbm(float2 p) {
    float s = 0.0;
    float a = 0.5;
    for (int i = 0; i < 5; i++) {
        s += a * vn(p);
        // GLSL mat2(1.6, 1.2, -1.2, 1.6) * p (column-major)
        p = float2(1.6 * p.x - 1.2 * p.y, 1.2 * p.x + 1.6 * p.y) + 17.3;
        a *= 0.5;
    }
    return s;
}

float ign(float2 p) {
    return frac(52.9829189 * frac(dot(p, float2(0.06711056, 0.00583715))));
}

#endif
