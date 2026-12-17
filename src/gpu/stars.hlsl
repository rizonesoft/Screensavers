#include "common.hlsl"

cbuffer StarsParams : register(b0) {
    float2 lens;
    float2 res;
    float pitch;
    float t;
    float2 _pad;
};

struct StarsVSIn {
    float2 q : POSITION;  // quad corner in [-1, 1]^2 (replaces WebGL gl_PointSize)
    float4 r : TEXCOORD0;
    float4 e : TEXCOORD1;
};

struct StarsVSOut {
    float4 pos : SV_Position;
    float2 q   : TEXCOORD0;
    float3 c   : TEXCOORD1;
    float  a   : TEXCOORD2;
};

StarsVSOut vs_main(StarsVSIn inp) {
    StarsVSOut o;
    float y = inp.r.x * 2.0 - 1.0;
    float f = inp.r.y * TAU;
    float sxy = sqrt(max(0.0, 1.0 - y * y));
    float3 d = float3(sxy * cos(f), y, sxy * sin(f));
    float3 ax = normalize(float3(0.25, 0.80, 0.55));
    float w = t * 0.0022;
    d = d * cos(w) + cross(ax, d) * sin(w) + ax * dot(ax, d) * (1.0 - cos(w));
    float C = cos(pitch);
    float S = sin(pitch);
    float z = d.z * C + d.y * S;
    float m = pow(max(0.0, inp.r.z), 9.0);
    float s = (1.5 + 2.6 * m) * max(0.55, res.y / 1080.0);
    float psize = s + 1.0;
    o.a = min(1.0, res.y / 800.0) * (0.05 + 0.22 * inp.r.z * inp.r.z + 2.2 * m)
        * smoothstep(0.0, 0.22, d.y) * (1.0 - 0.22 * sin(t * (2.0 + 3.0 * inp.e.x) + inp.e.y * 60.0) * (1.0 - d.y));
    o.c = (inp.e.z < 0.2) ? float3(1.0, 0.80, 0.62)
        : (inp.e.z < 0.6) ? float3(1.0, 1.0, 1.0)
        : float3(0.68, 0.81, 1.0);
    o.q = inp.q;
    if (z > 0.0 && d.y > 0.0) {
        float2 center = float2(d.x, d.y * C - d.z * S) / z / lens;
        float2 ndc_off = inp.q * (psize / res);
        o.pos = float4(center + ndc_off, 0.0, 1.0);
    } else {
        o.pos = float4(2.0, 2.0, 0.0, 1.0);
    }
    return o;
}

float4 ps_main(StarsVSOut inp) : SV_Target {
    float d = length(inp.q);
    return float4(inp.c * inp.a * exp(-d * d * 3.2), 1.0);
}
