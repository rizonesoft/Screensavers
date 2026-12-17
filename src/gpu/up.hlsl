#include "common.hlsl"

Texture2D src_tex : register(t0);
SamplerState lin_smp : register(s0);

cbuffer UpParams : register(b0) {
    float2 px;
    float2 _pad;
};

float4 main(FSIn inp) : SV_Target {
    float3 c = float3(0.0, 0.0, 0.0);
    for (int y = -1; y <= 1; y++) {
        for (int x = -1; x <= 1; x++) {
            float w = float((2 - abs(x)) * (2 - abs(y))) / 16.0;
            c += src_tex.Sample(lin_smp, inp.tex_uv + float2(float(x), float(y)) * px).rgb * w;
        }
    }
    return float4(c * 0.8, 1.0);
}
