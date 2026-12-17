#include "common.hlsl"

Texture2D waves_tex : register(t0);
Texture2D shafts_tex : register(t1);
SamplerState wrap_smp : register(s0);
SamplerState lin_smp : register(s1);

cbuffer TurtleParams : register(b0) {
    float3 eye;
    float t;
    float3 sun;
    float size;
    float3 camF;
    float age;
    float3 camR;
    float _pad0;
    float3 camU;
    float _pad1;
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
    return float4(dot(p, camR) / lens.x, dot(p, camU) / lens.y, z * 1.004 - 0.4008, z);
}

struct TurtleVSIn {
    float3 a    : POSITION;
    float3 n    : NORMAL;
    float  part : TEXCOORD0;
};

struct TurtleVSOut {
    float4 pos : SV_Position;
    float3 W   : TEXCOORD0;
    float3 M   : TEXCOORD1;
    float3 L   : TEXCOORD2;
    float  K   : TEXCOORD3;
};

TurtleVSOut vs_main(TurtleVSIn inp) {
    TurtleVSOut o;
    float3 p = inp.a;
    float3 nn = inp.n;
    if (abs(inp.part) > 1.5 && abs(inp.part) < 2.5) {
        float span = max(0.0, abs(p.z) - 0.22) / 0.58;
        float ph = t * 1.15;
        float rowY = (sin(ph - span * 0.55) - 0.35) * 0.26 * span;
        float rowX = -cos(ph - span * 0.45) * 0.24 * span;
        p.y += rowY;
        p.x += rowX;
    } else if (abs(inp.part) > 2.5) {
        p.y += 0.03 * sin(t * 1.15 + 1.4);
    }
    float s = (age / 180.0) * 2.0 - 1.0;
    float3 c = float3(18.0 * s, -8.6 + 0.45 * sin(t * 0.35), -9.6 - 2.2 * s * s);
    float3 fw = normalize(float3(18.0, 0.20 * cos(t * 0.35), -4.4 * s));
    float3 sd = normalize(cross(fw, float3(0.0, 1.0, 0.0)));
    float3 up = cross(sd, fw);
    float bank = 0.22;
    up = up * cos(bank) + sd * sin(bank);
    sd = cross(fw, up);
    o.W = c + size * (fw * p.x + up * p.y + sd * p.z);
    o.M = fw * nn.x + up * nn.y + sd * nn.z;
    o.L = inp.a;
    o.K = inp.part;
    o.pos = view_proj(o.W);
    return o;
}

float4 ps_main(TurtleVSOut inp) : SV_Target {
    float3 V = normalize(inp.W - eye);
    float3 n = normalize(inp.M);
    if (dot(n, V) > 0.0) {
        n = -n;
    }
    float3 S = sunlight(inp.W);
    float scute = smoothstep(0.22, 0.72, sin(inp.L.x * 22.0) * cos(inp.L.z * 22.0) * 0.5 + 0.5);
    float3 alb = (inp.K < 0.5) ? lerp(float3(0.06, 0.09, 0.05), float3(0.28, 0.22, 0.11), scute)
                               : float3(0.12, 0.16, 0.11);
    if (inp.L.y < -0.02 && inp.K < 0.5) {
        alb = float3(0.56, 0.54, 0.42);
    }
    if (inp.K > 0.5 && inp.K < 1.5) {
        float ed = length(inp.L.xy - float2(0.63, 0.035));
        alb = lerp(alb, float3(0.01, 0.02, 0.03), 1.0 - smoothstep(0.018, 0.028, ed));
    }
    float3 c = alb * (S * (max(dot(n, sun), 0.0) * 1.25 + 0.18) + water_ambient(n) * 1.8);
    float3 haze = water_ambient(V) + shafts_tex.Sample(lin_smp, inp.pos.xy / res).rgb * 0.55;
    return float4(lerp(haze, c, exp(-length(inp.W - eye) * float3(0.082, 0.045, 0.036))), 1.0);
}
