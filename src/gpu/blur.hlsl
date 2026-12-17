#include "common.hlsl"

Texture2D src_tex : register(t0);
SamplerState lin_smp : register(s0);

cbuffer BlurParams : register(b0) {
    float2 px;
    float2 _pad;
};

float4 main(FSIn inp) : SV_Target {
    float3 c = float3(0.0, 0.0, 0.0);
    float n = 0.0;
    [loop]
    for (int y = -3; y <= 3; y++) {
        for (int x = -3; x <= 3; x++) {
            float k = exp(-float(x * x + y * y) * 0.16);
            c += k * src_tex.Sample(lin_smp, inp.tex_uv + float2(float(x), float(y)) * px).rgb;
            n += k;
        }
    }
    return float4(c / n, 1.0);
}
