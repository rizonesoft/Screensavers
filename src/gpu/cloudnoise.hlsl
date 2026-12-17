#include "common.hlsl"

cbuffer CloudNoiseParams : register(b0) {
    float layer;
    float3 _pad;
};

float smoothn(float3 p, int m, int s) {
    p *= float(m);
    int3 i = int3(floor(p));
    float3 f = frac(p);
    f = f * f * (3.0 - 2.0 * f);
    float v = 0.0;
    [loop]
    for (int k = 0; k < 8; k++) {
        int3 c = int3(k & 1, (k >> 1) & 1, k >> 2);
        float3 w = lerp(1.0 - f, f, float3(c));
        v += w.x * w.y * w.z * h3(i + c, m, s).x;
    }
    return v;
}

float ridged(float3 p, int m, int s) {
    float v = 1.0 - abs(2.0 * smoothn(p, m, s) - 1.0);
    return v * v;
}

float4 main(FSIn inp) : SV_Target {
    // Data texture slice: write at top-down tex_uv so 3D SampleLevel(smp, fp, 0) reads the exact same (u, v).
    float3 p = float3(inp.tex_uv, layer);
    float3 wv = float3(smoothn(p, 3, 1) - 0.5, smoothn(p, 3, 2) - 0.5, smoothn(p, 3, 3) - 0.5);
    float3 wp = frac(p + wv * 0.14);
    float body = 0.52 * smoothn(wp, 3, 5) + 0.28 * ridged(wp, 6, 6)
               + 0.13 * smoothn(wp, 12, 7) + 0.07 * ridged(wp, 24, 8);
    float med = 0.55 * smoothn(frac(p + wv * 0.22), 5, 11)
              + 0.30 * ridged(frac(p + wv * 0.18), 10, 12) + 0.15 * smoothn(p, 20, 13);
    float wisp = 0.58 * ridged(frac(p + wv * 0.26), 8, 17)
               + 0.28 * ridged(p, 16, 18) + 0.14 * smoothn(p, 32, 19);
    float dust = 0.62 * ridged(frac(p - wv * 0.18), 7, 23) + 0.38 * ridged(p, 15, 24);
    return float4(saturate(body), saturate(med), saturate(wisp), saturate(dust));
}
