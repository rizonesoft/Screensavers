#include "common.hlsl"

Texture2D waves_tex : register(t0);
Texture2D shafts_tex : register(t1);
SamplerState wrap_smp : register(s0);
SamplerState lin_smp : register(s1);

cbuffer WaterParams : register(b0) {
    float3 eye;
    float t;
    float3 sun;
    float _pad0;
    float3 sunAir;
    float _pad1;
    float3 camF;
    float _pad2;
    float3 camR;
    float _pad3;
    float3 camU;
    float _pad4;
    float2 lens;
    float2 res;
};

static const float3 WATER_ABS = float3(0.150, 0.040, 0.026);

float3 look_dir(float2 u) {
    u = u * 2.0 - 1.0;
    return normalize(camF + camR * u.x * lens.x + camU * u.y * lens.y);
}

float3 water_ambient(float3 d) {
    float u = d.y * 0.5 + 0.5;
    float3 c = lerp(float3(0.0006, 0.005, 0.026), float3(0.001, 0.026, 0.075), smoothstep(0.28, 0.78, u));
    c = lerp(c, float3(0.004, 0.085, 0.135), smoothstep(0.62, 1.02, u));
    float s = max(dot(d, sun), 0.0);
    return c + float3(0.02, 0.22, 0.26) * (0.16 * pow(s, 5.0) + 0.34 * pow(s, 26.0));
}

float4 sample_wave(float2 p) {
    return waves_tex.Sample(wrap_smp, p / 18.0);
}

float3 water_sky(float3 d) {
    float s = max(dot(d, sunAir), 0.0);
    return lerp(float3(0.50, 0.74, 0.86), float3(0.07, 0.28, 0.56), pow(saturate(d.y), 0.6)) * 0.50
         + float3(1.0, 0.97, 0.86) * (30.0 * pow(s, 500.0) + 3.6 * pow(s, 60.0) + 0.5 * pow(s, 9.0));
}

float3 soft_shafts(float2 u) {
    float2 px = 3.0 / res;
    float3 c = float3(0.0, 0.0, 0.0);
    for (int y = -1; y <= 1; y++) {
        for (int x = -1; x <= 1; x++) {
            float w = float((2 - abs(x)) * (2 - abs(y))) / 16.0;
            c += shafts_tex.Sample(lin_smp, u + float2(float(x), float(y)) * px).rgb * w;
        }
    }
    return c;
}

float4 main(FSIn inp) : SV_Target {
    float3 d = look_dir(inp.uv);
    float3 base = water_ambient(d);
    float3 c = base;
    if (d.y > 0.015) {
        float x = -eye.y / d.y;
        float2 p = eye.xz + d.xz * x;
        // GLSL mat2(.80, .60, -.60, .80) * p (column-major)
        float2 q2 = float2(0.80 * p.x - 0.60 * p.y, 0.60 * p.x + 0.80 * p.y);
        // GLSL v * mat2(.80, .60, -.60, .80) = float2(.80*v.x + .60*v.y, -.60*v.x + .80*v.y)
        float2 w2 = sample_wave(q2 * 2.7 + float2(t * 0.5, 3.0)).xy;
        float2 w3 = sample_wave(q2 * 0.31).xy;
        float2 g1 = sample_wave(p + float2(0.25, 0.1) * t).xy
                  + 0.62 * float2(0.80 * w2.x + 0.60 * w2.y, -0.60 * w2.x + 0.80 * w2.y)
                  + 0.55 * float2(0.80 * w3.x + 0.60 * w3.y, -0.60 * w3.x + 0.80 * w3.y)
                  + 0.34 * sample_wave(p.yx * 6.3 - float2(t * 0.9, 0.0)).yx;
        float3 n = normalize(float3(g1.x, -1.0, g1.y));
        float ci = -dot(d, n);
        if (ci < 0.02) {
            n = normalize(n - d * (ci + 0.02) * -1.0);
            ci = max(0.02, -dot(d, n));
        }
        float k = 1.0 - 1.7769 * (1.0 - ci * ci);
        float3 rl = reflect(d, n);
        rl.y = -abs(rl.y);
        float3 under = water_ambient(rl) * 1.15 + float3(0.0, 0.035, 0.05) * max(0.0, g1.x + g1.y);
        float ct = sqrt(max(k, 0.0));
        float open = smoothstep(-0.10, 0.34, k);
        float rs = (1.333 * ci - ct) / (1.333 * ci + ct);
        float rp = (ci - 1.333 * ct) / (ci + 1.333 * ct);
        float f = 0.5 * (rs * rs + rp * rp);
        float3 refr = min(water_sky(normalize(1.333 * d + (1.333 * ci - ct) * n)), float3(22.0, 22.0, 22.0));
        float3 s = lerp(under, refr, open * (1.0 - f * step(0.0, k)));
        float3 T = exp(-x * WATER_ABS);
        c = lerp(base, s, T * smoothstep(0.015, 0.10, d.y));
    }
    return float4(c + soft_shafts(inp.tex_uv), 1.0);
}
