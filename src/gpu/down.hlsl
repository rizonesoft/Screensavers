#include "common.hlsl"

Texture2D src_tex : register(t0);
SamplerState lin_smp : register(s0);

cbuffer DownParams : register(b0) {
    float2 px;
    float first;
    float _pad;
};

float3 sample_clamped(float2 uv, float x, float y) {
    return min(src_tex.Sample(lin_smp, uv + float2(x, y) * px).rgb, float3(60.0, 60.0, 60.0));
}

float4 main(FSIn inp) : SV_Target {
    float2 uv = inp.tex_uv;
    float3 c = 0.25 * sample_clamped(uv, 0.0, 0.0)
        + 0.125 * (sample_clamped(uv, -1.0, -1.0) + sample_clamped(uv, 1.0, -1.0)
                 + sample_clamped(uv, -1.0,  1.0) + sample_clamped(uv, 1.0,  1.0))
        + 0.0625 * (sample_clamped(uv, -2.0, 0.0) + sample_clamped(uv, 2.0, 0.0)
                  + sample_clamped(uv,  0.0, -2.0) + sample_clamped(uv, 0.0, 2.0));
    if (first > 0.5) {
        float l = max(c.r, max(c.g, c.b));
        c *= smoothstep(0.35, 1.5, l);
    }
    return float4(c, 1.0);
}
