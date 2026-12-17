#include "common.hlsl"

Texture3D vol_tex : register(t0);
SamplerState wrap_smp : register(s0);

cbuffer CloudsParams : register(b0) {
    float2 heading;
    float aspect;
    float dist;
    float roll;
    float3 _pad;
};

float2 puff(float3 p, float fine) {
    float3 fp = float3(p.x * 0.058 + p.y * 0.034, p.y * 0.108 - p.x * 0.022, p.z * 0.076);
    float4 a = vol_tex.SampleLevel(wrap_smp, fp, 0.0);
    float3 warp = float3(a.g - 0.5, a.b - 0.5, a.r - 0.5);
    float cover = vol_tex.SampleLevel(wrap_smp, p * 0.024 + float3(0.37, 0.11, 0.63) + warp * 0.05, 0.0).g;
    float2 c = p.xy - float2(1.1 * sin(p.z * 0.16), 0.8 * sin(p.z * 0.21 + 1.0));
    float room = smoothstep(2.2, 5.8, length(c * float2(0.62, 1.0)));
    float base = a.r * 0.68 + a.g * 0.32 - lerp(0.82, 0.50, smoothstep(0.40, 0.68, cover) * room);
    if (base <= 0.0) {
        return float2(0.0, 0.0);
    }
    float d = base;
    float dust = a.a;
    if (fine > 0.0) {
        float4 b = vol_tex.SampleLevel(wrap_smp, fp * 2.35 + warp * 0.18, 0.0);
        float erode = (0.22 * (1.0 - b.b) + 0.10 * (1.0 - b.g)) * fine * (1.0 - smoothstep(0.0, 0.28, d) * 0.72);
        d = max(0.0, d - erode);
        dust = saturate(dust * 0.55 + b.a * 0.55);
    }
    float veil = smoothstep(0.0, 0.14, d) * 0.32;
    float core = smoothstep(0.10, 0.40, d) * 1.65;
    return float2(clamp((veil + core) * 1.45, 0.0, 2.4), dust);
}

float4 main(FSIn inp) : SV_Target {
    float2 s = (inp.uv * 2.0 - 1.0) * float2(aspect, 1.0) - heading;
    float3 rd = normalize(float3(s * 0.6, 1.0));
    float cr = cos(roll);
    float sr = sin(roll);
    // GLSL mat2(cr, sr, -sr, cr) * rd.xy (column-major)
    rd.xy = float2(cr * rd.x - sr * rd.y, sr * rd.x + cr * rd.y);
    float3 ro = float3(0.0, 0.0, dist * 0.16);
    float3 L = normalize(float3(-0.62, 0.66, 0.30));
    float T = 1.0;
    float x = 3.0 + 0.16 * ign(inp.pos.xy);
    float3 sum = float3(0.0, 0.0, 0.0);
    float mu = dot(rd, L);
    float ph = 0.45 + 0.95 * pow(max(mu, 0.0), 3.0) + 0.65 * pow(max(mu, 0.0), 10.0);
    [loop]
    for (int i = 0; i < 60; i++) {
        float ds = 0.13 + x * 0.027;
        float3 p = ro + rd * x;
        float zfade = smoothstep(3.2, 8.0, x) * (1.0 - smoothstep(15.0, 24.0, x));
        float2 pd = puff(p, 1.0);
        float d = pd.x * zfade;
        if (d > 0.004) {
            float sh = 0.0;
            float st = 0.18;
            float3 q = p;
            [loop]
            for (int j = 0; j < 5; j++) {
                q += L * st;
                sh += puff(q, (j < 2) ? 0.7 : 0.0).x * st;
                st *= 1.65;
            }
            float rim = exp(-sh * 6.0);
            float deep_sc = exp(-sh * 1.75);
            float sharp_rim = rim * rim;
            float sun_v = 2.65 * rim + 1.35 * sharp_rim + 0.07 * deep_sc;
            float powder = 1.0 - 0.70 * exp(-d * 5.0);
            float lane = smoothstep(0.56, 0.84, pd.y) * smoothstep(0.07, 0.36, d);
            float dust_att = 1.0 - 0.94 * lane;
            float local_mix = vol_tex.SampleLevel(wrap_smp, p * 0.16 + float3(0.19, 0.43, 0.71), 0.0).g;
            float emission = smoothstep(0.18, 0.66, rim * 0.64 + (local_mix - 0.44) * 0.92 + smoothstep(0.10, 0.45, d) * 0.35);
            float3 rose = float3(1.00, 0.38, 0.56);
            float3 blue = float3(0.22, 0.64, 1.00);
            float3 lit_c = lerp(blue, rose, emission);
            float veil_blue = (1.0 - emission) * smoothstep(0.02, 0.28, d) * (0.03 + 0.95 * deep_sc);
            float3 shade = lerp(float3(0.0025, 0.0075, 0.024), float3(0.009, 0.003, 0.011), emission) * (0.35 + 0.30 * d);
            float3 c = (lit_c * sun_v * powder * ph * 0.38 + blue * veil_blue * 0.17 + shade * 0.16) * dust_att;
            float far_v = exp(-x * 0.058);
            c *= far_v;
            float a = 1.0 - exp(-d * ds * 2.15);
            sum += T * a * c;
            T *= 1.0 - a;
            if (T < 0.012) {
                break;
            }
        }
        x += ds * ((d > 0.004) ? 1.0 : 1.55);
        if (x > 24.0) {
            break;
        }
    }
    return float4(sum, T);
}
