#include "common.hlsl"

Texture2D waves_tex : register(t0);
Texture2D curtains_tex : register(t1);
Texture2D land_tex : register(t2);
SamplerState wrap_smp : register(s0);
SamplerState lin_smp : register(s1);

cbuffer ShoreParams : register(b0) {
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

float2 spot_uv(float3 d) {
    float c = cos(pitch);
    float s = sin(pitch);
    float z = d.z * c + d.y * s;
    return float2(d.x, d.y * c - d.z * s) / max(z, 0.05) / lens * 0.5 + 0.5;
}

float3 dome(float3 d) {
    float e = max(d.y, 0.0);
    return lerp(float3(0.0032, 0.0125, 0.0205), float3(0.0006, 0.0016, 0.0065), smoothstep(0.0, 0.55, e));
}

float2 rt_uv(float2 u) {
    return float2(u.x, 1.0 - u.y);
}

float3 broad(float2 at) {
    return curtains_tex.SampleLevel(lin_smp, rt_uv(at), log2(res.x) - 2.6).rgb;
}

float3 glowing(float2 at) {
    return curtains_tex.SampleLevel(lin_smp, rt_uv(at), 0.0).rgb;
}

float4 sample_wave(float2 p) {
    return waves_tex.Sample(wrap_smp, p / 18.0);
}

float4 ground(float2 u) {
    float4 g = land_tex.SampleLevel(lin_smp, rt_uv(u), 0.0);
    float3 l = 0.55 * broad(float2(0.28, 0.62)) + 0.45 * broad(float2(0.5, 0.5)) + float3(0.004, 0.016, 0.018);
    float3 r = 0.6 * broad(float2(0.75, 0.58)) + 0.3 * broad(float2(0.6, 0.7)) + float3(0.003, 0.008, 0.016);
    float3 c = g.r * (l * 0.74 + float3(0.0035, 0.009, 0.018)) + g.g * r * 0.86;
    float y = look_dir(u).y;
    float depth = g.b / max(g.a, 0.001);
    float3 haze = lerp(float3(0.0024, 0.0095, 0.0185), float3(0.0055, 0.0175, 0.0380), depth) + 0.042 * broad(float2(u.x, 0.52));
    c = lerp(c, haze * g.a, saturate(depth * 0.84 + 0.24 * exp(-max(y, 0.0) * 38.0)));
    return float4(c, g.a);
}

float4 main(FSIn inp) : SV_Target {
    float3 d = look_dir(inp.uv);
    if (d.y > -0.0015) {
        return ground(inp.uv);
    }
    float x = min(0.02 / -d.y, 14.0);
    float2 p = d.xz * x * 1000.0;
    float k = 1.0 / (1.0 + x * 1.1);
    float2 g1 = (sample_wave(p * 0.09 + float2(0.0, t * 0.05)).xy * 0.50
               + sample_wave(p.yx * 0.027 + 3.0).xy * 0.60
               + sample_wave(p * 0.0071).xy * 0.35) * 0.17 * lerp(0.45, 1.0, k);
    g1.x *= 0.45;
    float3 sum = float3(0.0, 0.0, 0.0);
    [loop]
    for (int i = 0; i < 7; i++) {
        float j = (float(i) - 3.0 + (ign(inp.pos.xy) - 0.5)) / 3.0;
        float2 sl = g1 + float2(j * 0.004, j * 0.030);
        float3 n = normalize(float3(-sl.x, 1.0, -sl.y));
        float3 r = reflect(d, n);
        r.y = abs(r.y) + 0.002;
        r = normalize(r);
        float2 u = spot_uv(r);
        u.y = min(u.y, 0.995);
        float4 gr = ground(u);
        sum += (dome(r) + glowing(u)) * (1.0 - gr.a) + gr.rgb;
    }
    float F = 0.10 + 0.90 * pow(max(0.0, 1.0 - saturate(-d.y + g1.y * 0.25)), 4.5);
    float3 c = sum / 7.0 * F * 0.92 + float3(0.0006, 0.0032, 0.0052);
    c = lerp(c, float3(0.0030, 0.0115, 0.018) + 0.05 * broad(float2(inp.uv.x, 0.52)), 0.55 * exp(d.y * 60.0));
    return float4(c, 1.0);
}
