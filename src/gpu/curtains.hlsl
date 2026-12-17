#include "common.hlsl"

cbuffer CurtainsParams : register(b0) {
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

float n1(float x, float y) {
    return vn(float2(x, y));
}

float curtain_z(float x, float k) {
    float s = t * (0.030 + 0.006 * k);
    return 1.75 + k * 1.55 + k * k * 0.42
         + (0.55 + 0.20 * k) * sin(x * 0.62 + k * 2.3 + s * 1.7)
         + 0.30 * sin(x * 1.45 - k * 1.1 - s * 2.9 + 0.8 * sin(x * 0.5 + s))
         + 0.105 * sin(x * 3.6 + s * 6.1 + k)
         + 0.034 * sin(x * 8.3 - s * 9.7 + 1.3 * sin(x * 2.1));
}

float3 curtain_light(float3 d) {
    float3 c = float3(0.0, 0.0, 0.0);
    float2 f = normalize(d.xz);
    float tn = d.y / length(d.xz);
    float r1 = min(13.0, 4.6 / max(tn, 0.02));
    [loop]
    for (int m = 0; m < 3; m++) {
        float k = float(m);
        float r = 0.8;
        float ds = (r1 - 0.8) / 56.0;
        float g0 = r * f.y - curtain_z(r * f.x, k);
        [loop]
        for (int i = 0; i < 56; i++) {
            float rn = r + ds;
            float g1 = rn * f.y - curtain_z(rn * f.x, k);
            if (g0 * g1 < 0.0) {
                float A = r;
                float B = rn;
                float ga = g0;
                float q = r;
                [loop]
                for (int j = 0; j < 5; j++) {
                    q = 0.5 * (A + B);
                    float gm = q * f.y - curtain_z(q * f.x, k);
                    if (gm * ga > 0.0) {
                        A = q;
                        ga = gm;
                    } else {
                        B = q;
                    }
                }
                float gA = A * f.y - curtain_z(A * f.x, k);
                float gB = B * f.y - curtain_z(B * f.x, k);
                q = A + (B - A) * saturate(gA / (gA - gB));
                float slope = abs(gB - gA) / (B - A);
                float x = q * f.x;
                float alt = q * tn;
                float live = smoothstep(0.22, 0.74, n1(x * 0.42 + k * 13.0 - t * 0.028, t * 0.021 + k * 3.0))
                           * (0.45 + 0.8 * n1(x * 0.9 - t * 0.16, k * 7.0 + t * 0.05));
                float fine = n1(x * 9.0 + t * 0.31, t * 0.17 + k * 5.0);
                float hair = n1(x * 31.0 - t * 0.42, t * 0.23 + k * 9.0);
                float silk_v = n1(x * 74.0 + t * 0.5, k * 4.0 + t * 0.3);
                float ray_v = 0.16 + 0.80 * fine * fine + 0.62 * hair * hair * (0.4 + fine) + 0.22 * silk_v * hair;
                float base_v = 0.93 + 0.10 * n1(x * 1.1 + t * 0.05, k + 2.0);
                float y = alt - base_v;
                float Hh = 0.15 + 0.36 * fine * (0.4 + live) + 0.16 * hair;
                float foot = smoothstep(-0.012, 0.055, y);
                float body = foot * exp(-max(y, 0.0) / Hh);
                float high = foot * smoothstep(0.05, 0.5, y) * exp(-max(y, 0.0) / (Hh * 2.1)) * (1.0 - smoothstep(1.2, 2.6, y));
                float thick = 0.085 / max(slope, 0.15) * smoothstep(0.0, 0.16, slope) * (1.0 + 0.25 * k) * (1.0 - smoothstep(7.0, 13.0, q));
                float I = live * ray_v * thick * 5.2;
                float fy = max(y, 0.0) / 0.045;
                c += I * (body * float3(0.016, 0.62, 0.170)
                        + foot * exp(-fy * fy) * live * fine * float3(0.30, 0.03, 0.16)
                        + high * float3(0.060, 0.006, 0.125)
                        + high * high * float3(0.13, 0.0, 0.05));
            }
            r = rn;
            g0 = g1;
        }
    }
    float tu = (tn - 0.22) / 0.20;
    float low = exp(-tu * tu);
    c += float3(0.0015, 0.013, 0.013) * low;
    return c;
}

float4 main(FSIn inp) : SV_Target {
    if (look_dir(inp.uv).y < 0.002) {
        return float4(0.0, 0.0, 0.0, 1.0);
    }
    float3 rgb = float3(0.0, 0.0, 0.0);
    [loop]
    for (int s = 0; s < 4; s++) {
        rgb += 0.25 * curtain_light(look_dir(inp.uv + float2((float(s) - 1.5) * 0.36, 0.0) / res));
    }
    return float4(rgb, 1.0);
}
