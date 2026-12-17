#include "common.hlsl"

Texture2D waves_tex : register(t0);
Texture2D shafts_tex : register(t1);
SamplerState wrap_smp : register(s0);
SamplerState lin_smp : register(s1);

cbuffer JellyParams : register(b0) {
    float3 eye;
    float t;
    float3 sun;
    float phase;
    float3 camF;
    float size;
    float3 camR;
    float _pad0;
    float3 camU;
    float _pad1;
    float3 basePos;
    float _pad2;
    float2 lens;
    float2 res;
};

static const float3 WATER_ABS = float3(0.150, 0.040, 0.026);

float3 water_ambient(float3 d) {
    float u = d.y * 0.5 + 0.5;
    float3 c = lerp(float3(0.0006, 0.005, 0.026), float3(0.001, 0.026, 0.075), smoothstep(0.28, 0.78, u));
    c = lerp(c, float3(0.004, 0.085, 0.135), smoothstep(0.62, 1.02, u));
    float s = max(dot(d, sun), 0.0);
    return c + float3(0.02, 0.22, 0.26) * (0.16 * pow(s, 5.0) + 0.34 * pow(s, 26.0));
}

float focus_wave(float3 p, float lod) {
    float2 s = p.xz - sun.xz / sun.y * p.y;
    return waves_tex.SampleLevel(wrap_smp, s / 12.0, lod).b;
}

float3 sunlight(float3 p) {
    return float3(0.62, 0.95, 1.0) * exp(p.y / sun.y * WATER_ABS) * (0.25 + 0.85 * focus_wave(p, 0.8));
}

float4 view_proj(float3 p) {
    p -= eye;
    float z = dot(p, camF);
    return float4(dot(p, camR) / lens.x, dot(p, camU) / lens.y, z * 1.002 - 0.2004, z);
}

struct JellyVSIn {
    float3 a    : POSITION;
    float3 n    : NORMAL;
    float  part : TEXCOORD0;
};

struct JellyVSOut {
    float4 pos   : SV_Position;
    float3 W     : TEXCOORD0;
    float3 M     : TEXCOORD1;
    float2 kp    : TEXCOORD2; // x=K, y=pulse
};

JellyVSOut vs_main(JellyVSIn inp) {
    JellyVSOut o;
    float3 p = inp.a;
    float cyc = t * 1.65 + phase;
    float con = sin(cyc);
    float pulse = 0.5 + 0.5 * con;
    float rise = 0.22 * sin(cyc - 0.7) + 0.08 * sin(cyc * 2.0 - 1.2);
    if (inp.part < 0.5) {
        float rim = 1.0 - smoothstep(-0.06, 0.25, p.y);
        float rad = 1.0 - 0.22 * con * rim;
        p.xz *= rad;
        p.y *= 1.0 + 0.14 * con;
    } else {
        float u = inp.part - 1.0;
        p.x += 0.12 * u * sin(t * 1.4 + phase - u * 3.2);
        p.z += 0.10 * u * cos(t * 1.1 + phase - u * 2.8);
    }
    float3 c = basePos + float3(0.35 * sin(t * 0.22 + phase), rise, 0.25 * cos(t * 0.19 + phase));
    o.W = c + size * p;
    o.M = inp.n;
    o.kp = float2(inp.part, pulse);
    o.pos = view_proj(o.W);
    return o;
}

float4 ps_main(JellyVSOut inp) : SV_Target {
    float K = inp.kp.x;
    float pulse = inp.kp.y;
    float3 V = normalize(inp.W - eye);
    float3 n = normalize(inp.M);
    float fres = pow(max(0.0, 1.0 - abs(dot(n, V))), 2.2);
    float3 S = sunlight(inp.W);
    float3 glow = lerp(float3(0.32, 0.78, 0.94), float3(0.78, 0.62, 0.95), fres * 0.6 + 0.2 * pulse);
    float3 c = glow * (0.38 + 0.75 * fres + 0.45 * S);
    float alpha = (K < 0.5) ? (0.22 + 0.55 * fres) : (0.36 * (1.0 - 0.58 * (K - 1.0)));
    float3 haze = water_ambient(V) + shafts_tex.Sample(lin_smp, inp.pos.xy / res).rgb * 0.55;
    return float4(lerp(haze, c, exp(-length(inp.W - eye) * float3(0.070, 0.040, 0.032))), alpha);
}
