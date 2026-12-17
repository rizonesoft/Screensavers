#include "common.hlsl"

Texture2D waves_tex : register(t0);
SamplerState wrap_smp : register(s0);

cbuffer SnowParams : register(b0) {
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
    float2 res;
};

float focus_wave(float3 p, float lod) {
    float2 s = p.xz - sun.xz / sun.y * p.y;
    return waves_tex.SampleLevel(wrap_smp, s / 12.0, lod).b;
}

float4 view_proj(float3 p) {
    p -= eye;
    float z = dot(p, camF);
    return float4(dot(p, camR) / lens.x, dot(p, camU) / lens.y, z * 1.004 - 0.4008, z);
}

struct SnowVSIn {
    float2 q : POSITION;  // quad corner in [-1, 1]^2 (replaces WebGL gl_PointSize)
    float4 r : TEXCOORD0;
    float4 e : TEXCOORD1;
};

struct SnowVSOut {
    float4 pos : SV_Position;
    float2 q   : TEXCOORD0;
    float3 c   : TEXCOORD1;
    float  a   : TEXCOORD2;
};

SnowVSOut vs_main(SnowVSIn inp) {
    SnowVSOut o;
    float3 B = float3(22.0, 12.0, 15.0);
    float3 p = inp.r.xyz * B + float3(0.09 * t + 0.5 * sin(t * 0.11 + inp.e.x * 9.0),
                                      -0.05 * t * (0.4 + inp.e.y),
                                      0.04 * t);
    p = glsl_mod3(p, B) - float3(11.0, 17.5, 15.6);
    float4 v = view_proj(p);
    float x = length(p - eye);
    float s = res.y * (0.0028 + 0.006 * pow(max(0.0, inp.e.z), 5.0)) / x * 2.2;
    float psize = clamp(s, 1.6, res.y * 0.012);
    float2 ndc_off = inp.q * (psize / res) * v.w;
    o.pos = float4(v.xy + ndc_off, v.z, v.w);
    o.q = inp.q;
    o.a = min(1.0, s * s / 2.56) * smoothstep(1.0, 2.4, x) * exp(-x * 0.16) * (0.4 + 0.6 * inp.e.w);
    o.c = float3(0.28, 0.62, 0.68) * (0.10 + 0.5 * focus_wave(p, 1.0) * exp(p.y * 0.09));
    return o;
}

float4 ps_main(SnowVSOut inp) : SV_Target {
    float d = length(inp.q);
    return float4(inp.c * inp.a * (1.0 - smoothstep(0.15, 1.0, d)) * 0.55, 1.0);
}
