#include "common.hlsl"

Texture2D waves_tex : register(t0);
Texture2D shafts_tex : register(t1);
SamplerState wrap_smp : register(s0);
SamplerState lin_smp : register(s1);

cbuffer MantaParams : register(b0) {
    float3 eye;
    float t;
    float3 sun;
    float pass_t;
    float3 camF;
    float size;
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
    return float4(dot(p, camR) / lens.x, dot(p, camU) / lens.y, z * 1.002 - 0.2004, z);
}

struct MantaVSIn {
    float3 a : POSITION;
};

struct MantaVSOut {
    float4 pos : SV_Position;
    float3 W   : TEXCOORD0;
    float3 M   : TEXCOORD1;
    float3 L   : TEXCOORD2;
};

float3 manta_body(float u, float v, float k) {
    float s = abs(u);
    float sg = (u < 0.0) ? -1.0 : 1.0;
    float su = (s - 0.17) / 0.06;
    float le = 0.40 - 0.60 * pow(s, 1.55) + 0.05 * exp(-su * su);
    float te = -0.42 + 0.11 * s + 0.17 * sin(PI * pow(s, 0.8));
    te = min(te, le - 0.015);
    float x = lerp(le, te, v);
    float th = 0.115 * pow(max(0.0, 1.0 - s), 1.5) * pow(max(0.0, 4.0 * v * (1.0 - v)), 0.6) * (1.25 - 0.6 * v)
             + 0.004 * (1.0 - s);
    float b = t * 1.45 - s * 1.25;
    float y = 0.36 * pow(s, 1.75) * sin(b) + 0.05 * s;
    float z = s * (1.0 - 0.10 * s * s * (1.0 + sin(b)));
    if (k > 2.5) {
        float g = (k > 3.5) ? 1.0 : -1.0;
        return float3(0.37 + 0.17 * v, -0.02 - 0.06 * v * v, g * (0.16 - 0.02 * v) + (0.5 * u) * 0.055 * (1.0 - 0.6 * v));
    }
    if (k > 1.5) {
        return float3(-0.38 - 0.95 * v, 0.02 * sin(t * 1.1 - v * 3.0), u * 0.011 * (1.0 - v));
    }
    return float3(x, y + k * th, sg * z);
}

MantaVSOut vs_main(MantaVSIn inp) {
    MantaVSOut o;
    float k = inp.a.z;
    float3 p = manta_body(inp.a.x, inp.a.y, k);
    float e = 0.012;
    float3 du = manta_body(min(1.0, inp.a.x + e), inp.a.y, k) - manta_body(max(-1.0, inp.a.x - e), inp.a.y, k);
    float3 dv = manta_body(inp.a.x, min(1.0, inp.a.y + e), k) - manta_body(inp.a.x, max(0.0, inp.a.y - e), k);
    float3 n = normalize(cross(du, dv) + float3(0.0, 1e-6, 0.0));
    if (abs(k) < 1.5 && n.y * k < 0.0) {
        n = -n;
    }
    float s = pass_t * 2.0 - 1.0;
    float3 c = float3(-19.0 * s, -6.6 - 1.1 * cos(s * 2.2), -10.5 - 2.2 * s * s);
    float3 f = normalize(float3(-19.0, 2.42 * sin(s * 2.2), -4.4 * s));
    float3 up = normalize(float3(0.0, 1.0, 0.0) + float3(0.0, 0.0, -1.0) * (0.95 + 0.18 * sin(t * 0.3)));
    float3 sd = normalize(cross(f, up));
    up = cross(sd, f);
    o.W = c + size * (f * p.x + up * p.y + sd * p.z);
    o.M = f * n.x + up * n.y + sd * n.z;
    o.L = float3(inp.a.xy, k);
    o.pos = view_proj(o.W);
    return o;
}

float4 ps_main(MantaVSOut inp) : SV_Target {
    float3 V = normalize(inp.W - eye);
    float3 n = normalize(inp.M);
    float3 S = sunlight(inp.W);
    bool below = dot(n, float3(0.0, 1.0, 0.0)) < 0.0;
    float3 alb = below
        ? lerp(float3(0.85, 0.92, 0.92), float3(0.05, 0.09, 0.11), smoothstep(0.42, 0.9, abs(inp.L.x) + 0.25 * inp.L.y))
        : float3(0.02, 0.035, 0.05);
    if (below) {
        float gill = 0.0;
        for (int i = 0; i < 5; i++) {
            gill += (1.0 - smoothstep(0.004, 0.016, abs(inp.L.y - 0.30 - 0.065 * float(i))))
                  * (1.0 - smoothstep(0.13, 0.16, abs(abs(inp.L.x) - 0.125 + 0.008 * float(i)) / 0.28));
        }
        alb *= 1.0 - 0.38 * min(1.0, gill) * step(abs(abs(inp.L.x) - 0.12), 0.05);
    }
    if (inp.L.z > 1.5) {
        alb = float3(0.03, 0.05, 0.06);
    }
    float3 c = alb * (S * max(dot(n, sun), 0.0) * 1.1 + water_ambient(n) * 2.6 + float3(0.01, 0.06, 0.08))
             + S * 0.10 * pow(max(0.0, 1.0 - abs(dot(n, V))), 3.0)
             + alb * float3(0.34, 0.66, 0.78) * (0.06 + 0.26 * abs(dot(n, V)));
    float3 haze = water_ambient(V) + shafts_tex.Sample(lin_smp, inp.pos.xy / res).rgb * 0.55;
    return float4(lerp(haze, c, exp(-length(inp.W - eye) * float3(0.085, 0.044, 0.036))), 1.0);
}
