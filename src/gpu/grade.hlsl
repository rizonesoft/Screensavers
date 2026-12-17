#include "common.hlsl"

Texture2D src_tex : register(t0);
Texture2D glow_tex : register(t1);
SamplerState lin_smp : register(s0);

cbuffer GradeParams : register(b0) {
    float strength;
    float exposure;
    float2 _pad;
};

float3 film(float3 x) {
    return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

float4 main(FSIn inp) : SV_Target {
    float3 c = src_tex.Sample(lin_smp, inp.tex_uv).rgb + glow_tex.Sample(lin_smp, inp.tex_uv).rgb * strength;
    float2 v = inp.uv - 0.5;
    c *= 1.0 - 0.42 * dot(v, v);
    c = pow(max(0.0, film(c * exposure)), float3(1.0 / 2.2, 1.0 / 2.2, 1.0 / 2.2));
    return float4(c + (ign(inp.pos.xy) - 0.5) / 255.0, 1.0);
}
