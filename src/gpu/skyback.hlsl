#include "common.hlsl"

Texture2D curtains_tex : register(t0);
SamplerState lin_smp : register(s0);

cbuffer SkyBackParams : register(b0) {
    float2 lens;
    float2 res;
    float pitch;
    float t;
    float2 _pad;
};

float3 look_dir(float2 u) {
    u = (u * 2.0 - 1.0) * lens;
    float c = cos(pitch);
    float s = sin(pitch);
    return normalize(float3(u.x, s + c * u.y, c - s * u.y));
}

float3 dome(float3 d) {
    float e = max(d.y, 0.0);
    return lerp(float3(0.0032, 0.0125, 0.0205), float3(0.0006, 0.0016, 0.0065), smoothstep(0.0, 0.55, e));
}

float3 sky_sample(float2 u) {
    float2 px = 1.0 / res;
    return curtains_tex.Sample(lin_smp, u).rgb * 0.4
         + 0.15 * (curtains_tex.Sample(lin_smp, u + px * float2( 1.0,  1.0)).rgb
                 + curtains_tex.Sample(lin_smp, u + px * float2(-1.0,  1.0)).rgb
                 + curtains_tex.Sample(lin_smp, u + px * float2( 1.0, -1.0)).rgb
                 + curtains_tex.Sample(lin_smp, u - px).rgb);
}

float4 main(FSIn inp) : SV_Target {
    float3 d = look_dir(inp.uv);
    float3 col = (d.y > -0.01) ? (dome(d) + sky_sample(inp.tex_uv)) : float3(0.0, 0.0, 0.0);
    return float4(col, 1.0);
}
