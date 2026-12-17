#include "common.hlsl"

Texture2D waves_tex : register(t0);
SamplerState wrap_smp : register(s0);

cbuffer ShaftsParams : register(b0) {
    float3 eye;
    float t;
    float3 sun;
    float _pad0;
    float3 camF;
    float _pad1;
    float3 camR;
    float _pad2;
    float3 camU;
    float _pad3;
    float2 lens;
    float2 _pad4;
};

float3 look_dir(float2 u) {
    u = u * 2.0 - 1.0;
    return normalize(camF + camR * u.x * lens.x + camU * u.y * lens.y);
}

float focus_wave(float3 p, float lod) {
    float2 s = p.xz - sun.xz / sun.y * p.y;
    return waves_tex.SampleLevel(wrap_smp, s / 12.0, lod).b;
}

float4 main(FSIn inp) : SV_Target {
    float3 d = look_dir(inp.uv);
    float end_t = (d.y > 0.01) ? min(38.0, -eye.y / d.y) : 38.0;
    float n = 30.0;
    float ds = end_t / n;
    float x = ds * ign(inp.pos.xy);
    float s = 0.0;
    [loop]
    for (int i = 0; i < 30; i++) {
        float3 p = eye + d * x;
        float c = focus_wave(p, 1.6);
        float depth = -p.y;
        s += pow(max(c - 0.34, 0.0), 1.55) * exp(-(x * 0.075 + depth * 0.085)) * smoothstep(0.0, 1.2, depth + 0.3) * ds;
        x += ds;
    }
    float m = max(dot(d, sun), 0.0);
    float ph = 0.035 + 0.30 * pow(m, 4.0) + 0.8 * pow(m, 18.0);
    return float4(float3(0.10, 0.66, 0.80) * s * ph * 0.085, 1.0);
}
