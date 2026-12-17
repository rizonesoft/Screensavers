#include "common.hlsl"

Texture2D veil_tex : register(t0);
SamplerState lin_smp : register(s0);

cbuffer StarParams : register(b0) {
    float2 res;
    float2 heading;
    float aspect;
    float dist;
    float roll;
    float far_z;
    float speed;
    float gain;
    float2 _pad;
};

struct StarVSIn {
    float2 q : POSITION;
    float4 a : TEXCOORD0;
    float4 b : TEXCOORD1;
};

struct StarVSOut {
    float4 pos  : SV_Position;
    float2 l    : TEXCOORD0;
    float4 meta : TEXCOORD1; // x=len, y=rad, z=lum, w=deep
    float3 tint : TEXCOORD2;
};

float2 proj_star(float3 p) {
    return p.xy / (p.z * 0.6);
}

StarVSOut vs_main(StarVSIn inp) {
    StarVSOut o;
    float z = far_z * (1.0 - frac(inp.a.z + dist / far_z)) + 0.12;
    float3 p = float3((inp.a.xy - 0.5) * 2.0 * far_z * 0.64 * float2(aspect, 1.0) * 1.15, z);
    float cr = cos(roll);
    float sr = sin(roll);
    // GLSL mat2(cr, -sr, sr, cr) * p.xy (column-major)
    p.xy = float2(cr * p.x + sr * p.y, -sr * p.x + cr * p.y);
    float deep = smoothstep(2.0, 14.0, z);
    float px = res.y * 0.5;
    float mag = pow(max(0.0, inp.b.x), 11.0);
    float2 h = (proj_star(p) + heading) * px;
    float2 e = (proj_star(p + float3(0.0, 0.0, speed * (0.08 + 0.07 * inp.b.w))) + heading) * px;
    float2 d = h - e;
    float len = length(d);
    float2 ax = (len > 0.001) ? (d / len) : float2(1.0, 0.0);
    float unit = res.y / 1080.0;
    float rad = unit * (0.62 + 0.5 * mag + min(2.4, (0.5 + 2.2 * mag) / z));
    float fade = (1.0 - smoothstep(far_z * 0.72, far_z, z)) * smoothstep(0.12, 0.7, z);
    float lum = gain * 1.25 * fade * (0.05 + 0.42 * inp.b.x * inp.b.x * inp.b.x + 9.0 * mag)
              * min(9.0, 1.0 + 16.0 / (z * z)) / (1.0 + 0.055 * len / rad);
    float k = inp.b.y;
    float3 tint = (k < 0.16) ? float3(1.0, 0.56, 0.28)
                : (k < 0.34) ? float3(1.0, 0.84, 0.64)
                : (k < 0.66) ? float3(0.86, 0.92, 1.0)
                : float3(0.46, 0.66, 1.0);
    float m = rad * 3.0;
    float2 l = float2(lerp(-m, len + m, inp.q.x), inp.q.y * m);
    float2 at = e + ax * l.x + float2(-ax.y, ax.x) * l.y;
    o.l = l;
    o.meta = float4(len, rad, lum, deep);
    o.tint = tint;
    o.pos = (fade <= 0.0) ? float4(2.0, 2.0, 0.0, 1.0) : float4(at / px / float2(aspect, 1.0), 0.0, 1.0);
    return o;
}

float4 ps_main(StarVSOut inp) : SV_Target {
    float len = inp.meta.x;
    float rad = inp.meta.y;
    float lum = inp.meta.z;
    float deep = inp.meta.w;
    float x = clamp(inp.l.x, 0.0, len);
    float d = length(inp.l - float2(x, 0.0));
    float k = (len > 0.01) ? (x / len) : 1.0;
    float r = rad * lerp(0.45, 1.0, k);
    float core = exp(-d * d / (r * r));
    float tail = lerp(1.0, k * k * (0.35 + 0.65 * k), smoothstep(1.0, 6.0, len / rad));
    float3 c = lerp(inp.tint, float3(1.0, 1.0, 1.0), 0.55 * core * k * k);
    float veil_a = veil_tex.SampleLevel(lin_smp, inp.pos.xy / res, 0.0).a;
    return float4(c * core * tail * lum * lerp(1.0, veil_a, deep), 1.0);
}
