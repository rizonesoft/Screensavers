#include "common.hlsl"

cbuffer WavesParams : register(b0) {
    float4 k[46];
    float focal;
    float3 _pad;
};

float4 main(FSIn inp) : SV_Target {
    float h = 0.0;
    float2 g = float2(0.0, 0.0);
    float3 H = float3(0.0, 0.0, 0.0);
    [loop]
    for (int i = 0; i < 46; i++) {
        float2 K = k[i].xy * TAU / 18.0;
        float p = TAU * dot(k[i].xy, inp.tex_uv) + k[i].w;
        float s = sin(p) * k[i].z;
        h += s;
        g += K * k[i].z * cos(p);
        H -= float3(K.x * K.x, K.y * K.y, K.x * K.y) * s;
    }
    H *= focal;
    float det = (1.0 - H.x) * (1.0 - H.y) - H.z * H.z;
    return float4(g, min(6.0, 1.0 / (abs(det) + 0.13)), h);
}
