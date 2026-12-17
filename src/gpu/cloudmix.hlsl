#include "common.hlsl"

Texture2D src_tex : register(t0);
SamplerState lin_smp : register(s0);

cbuffer CloudMixParams : register(b0) {
    float2 px;
    float2 heading;
    float aspect;
    float roll;
    float2 _pad;
};

float4 main(FSIn inp) : SV_Target {
    float4 c = float4(0.0, 0.0, 0.0, 0.0);
    for (int y = -1; y <= 1; y++) {
        for (int x = -1; x <= 1; x++) {
            c += src_tex.SampleLevel(lin_smp, inp.tex_uv + float2(float(x), float(y)) * px, 0.0);
        }
    }
    c /= 9.0;
    float2 p = (inp.uv * 2.0 - 1.0) * float2(aspect, 1.0) - heading;
    float cr = cos(roll);
    float sr = sin(roll);
    // GLSL mat2(cr, sr, -sr, cr) * p (column-major)
    p = float2(cr * p.x - sr * p.y, sr * p.x + cr * p.y);
    float ba = (p.y + 0.34 * p.x) * 1.2;
    float band = exp(-(ba * ba));
    float3 bg = float3(0.0010, 0.0016, 0.0060) + band * float3(0.006, 0.008, 0.020) * (0.4 + fbm(p * 2.3));
    return float4(c.rgb + c.a * bg, 1.0);
}
