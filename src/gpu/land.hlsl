#include "common.hlsl"

Texture2D peaks_tex : register(t0);
SamplerState lin_smp : register(s0);

cbuffer LandParams : register(b0) {
    float2 lens;
    float2 res;
    float pitch;
    float t;
    float sampleNo;
    float _pad;
};

float3 look_dir(float2 u) {
    u = (u * 2.0 - 1.0) * lens;
    float c = cos(pitch);
    float s = sin(pitch);
    return normalize(float3(u.x, s + c * u.y, c - s * u.y));
}

float4 sample_map(float2 p) {
    float2 u = float2((p.x + 10.0) / 20.0, (p.y - 1.4) / 14.0);
    if (u.x < 0.0 || u.x > 1.0 || u.y < 0.0 || u.y > 1.0) {
        return float4(0.04, 0.0, 0.0, 1.0);
    }
    return peaks_tex.SampleLevel(lin_smp, u, 0.0);
}

float sample_h(float2 p) {
    return sample_map(p).r * 2.50 - 0.30;
}

float trace_shadow(float3 ro, float3 ld) {
    float sh = 1.0;
    float s = 0.08;
    [loop]
    for (int i = 0; i < 14; i++) {
        float3 q = ro + ld * s;
        float d = q.y - sample_h(q.xz);
        if (d < 0.0) {
            return 0.12;
        }
        sh = min(sh, clamp(d / (s * 0.22), 0.12, 1.0));
        s *= 1.28;
        if (s > 4.2) {
            break;
        }
    }
    return sh;
}

float4 main(FSIn inp) : SV_Target {
    float2 j = (float2(glsl_mod(sampleNo, 4.0), floor(sampleNo / 4.0)) + 0.5) / 4.0 - 0.5;
    float3 d = look_dir(inp.uv + j / res);
    if (d.y < -0.004 || d.y > 0.48) {
        return float4(0.0, 0.0, 0.0, 0.0);
    }
    float x = 1.4;
    float px = x;
    float hit = 0.0;
    [loop]
    for (int i = 0; i < 320; i++) {
        float3 p = d * x + float3(0.0, 0.02, 0.0);
        float y = p.y - sample_h(p.xz);
        if (y < 0.0) {
            hit = 1.0;
            break;
        }
        px = x;
        x += max(0.0055, y * 0.26);
        if (x > 15.4) {
            break;
        }
    }
    if (hit < 0.5) {
        return float4(0.0, 0.0, 0.0, 0.0);
    }
    [loop]
    for (int k = 0; k < 6; k++) {
        float m = 0.5 * (x + px);
        float3 p = d * m + float3(0.0, 0.02, 0.0);
        if (p.y < sample_h(p.xz)) {
            x = m;
        } else {
            px = m;
        }
    }
    float3 p = d * x + float3(0.0, 0.02, 0.0);
    float e = 0.010;
    float3 n = normalize(float3(
        sample_h(p.xz - float2(e, 0.0)) - sample_h(p.xz + float2(e, 0.0)),
        2.0 * e,
        sample_h(p.xz - float2(0.0, e)) - sample_h(p.xz + float2(0.0, e))
    ));
    float4 mt = sample_map(p.xz);
    float gully = mt.g;
    float scree = mt.b;
    float skyAo = mt.a;
    float fault = floor(p.x * 0.55 + p.z * 0.32 + 0.5 * vn(p.xz * 0.8)) * 0.65;
    float st = p.y * 9.5 + p.x * 2.4 - p.z * 1.4 + fault + 1.1 * fbm(p.xz * 1.3);
    float bed = smoothstep(0.20, 0.80, vn(float2(st * 1.4, 0.5)));
    float subBed = vn(float2(st * 3.8, p.x * 0.5));
    float crack = smoothstep(0.04, 0.18, abs(vn(float2(p.x * 22.0 + p.z * 14.0, p.y * 16.0)) - 0.5));
    float rockAlb = (0.042 + 0.068 * bed + 0.028 * subBed + 0.020 * vn(p.xz * 38.0)) * (0.66 + 0.34 * crack);
    rockAlb = lerp(rockAlb, 0.060 + 0.026 * vn(p.xz * 65.0), scree * 0.60);
    float wet = 1.0 - smoothstep(0.004, 0.045, p.y);
    rockAlb *= lerp(1.0, 0.38, wet);
    float2 wind = normalize(float2(0.80, -0.60));
    float lee = max(0.0, dot(n.xz, wind));
    float snowline = 0.16 + 0.11 * (fbm(p.xz * 6.5) - 0.5) - 0.13 * gully - 0.10 * lee;
    float slopeSnow = smoothstep(0.643, 0.80, n.y);
    float snow = slopeSnow * smoothstep(snowline - 0.03, snowline + 0.05, p.y) * smoothstep(0.022, 0.052, p.y);
    float treeElev = smoothstep(0.024, 0.050, p.y) * (1.0 - smoothstep(0.09, 0.28, p.y));
    float stand = smoothstep(0.26, 0.62, fbm(p.xz * 4.5) + 0.28 * (1.0 - smoothstep(0.04, 0.26, p.y)));
    float trees = treeElev * stand * smoothstep(0.58, 0.82, n.y) * (1.0 - snow * 0.45);
    float alb = lerp(rockAlb, 0.48, snow);
    alb = lerp(alb, 0.018 + 0.016 * vn(p.xz * 110.0), trees * 0.92);
    float3 L1 = normalize(float3(-0.35, 0.62, -0.55));
    float3 L2 = normalize(float3(0.75, 0.32, -0.25));
    float sh1 = trace_shadow(p + n * 0.016, L1);
    float sh2 = trace_shadow(p + n * 0.016, L2);
    float occ = skyAo * skyAo;
    float rockBoost = lerp(1.35, 1.0, snow);
    float lit1 = alb * rockBoost * (max(0.0, dot(n, L1)) * sh1 * 0.86 + 0.14 * occ) * (0.42 + 0.58 * skyAo);
    float lit2 = alb * rockBoost * (max(0.0, dot(n, L2)) * sh2 * 0.86 + 0.14 * occ) * (0.42 + 0.58 * skyAo);
    float far_v = saturate(1.0 - exp(-max(x - 1.6, 0.0) * 0.135));
    return float4(lit1, lit2, far_v, 1.0) / 16.0;
}
