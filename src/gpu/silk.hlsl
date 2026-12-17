#include "common.hlsl"

cbuffer SilkParams : register(b0) {
    float2 res;
    float t;
    float _pad;
};

float4 main(FSIn inp) : SV_Target {
    float x = inp.uv.x;
    float y = 1.0 - inp.uv.y;
    float H = res.y;
    float3 c = y < 0.5
        ? lerp(float3(1.0, 3.0, 22.0), float3(5.0, 22.0, 69.0), y * 2.0)
        : lerp(float3(5.0, 22.0, 69.0), float3(2.0, 9.0, 30.0), y * 2.0 - 1.0);
    float r = min(1.0, length((float2(x, y) - float2(0.63, 0.45)) * res / (float2(0.65, 0.8) * res)));
    c = lerp(c, float3(0.0, 81.0, 213.0), 0.37 * (1.0 - r) * (1.0 - r));
    [loop]
    for (int m = 0; m < 4; m++) {
        float fm = float(m);
        float ph = t * 0.136 + fm * 1.72;
        bool front = (m == 3);
        float th = 5.1 * x + ph;
        float ce = 0.53 + 0.16 * sin(th) + 0.073 * sin(2.1 * th - ph * 0.62) + 0.047 * cos(x * 8.0 - ph * 0.72);
        if (front) {
            ce = 0.56 + 0.226 * cos(3.91 * x - t * 0.14 - 0.12) + 0.042 * sin(x * 8.0 + t * 0.22);
        }
        float wd = max(3.0, (0.12 + 0.088 * cos(x * 6.84 + ph) + 0.032 * sin(x * 14.0 - ph)) * H);
        float edge = ce * H - wd * 0.48;
        float v = (y * H - edge) / wd;
        float hi = 0.56 + 0.44 * sin(th * 1.4 + 0.6);
        hi *= hi;
        float b = (x - 0.58 - 0.21 * sin(t * 0.2)) / 0.23;
        float shine = front ? (0.35 + 0.65 * exp(-b * b)) : (hi * 0.62);
        float u = (m % 2 == 1) ? v : (2.3 - v);
        float cu = u - (0.5 + 0.37 * cos(th + 0.12));
        float q0 = u + 0.035 * sin(th * 1.3);
        float fw = fwidth(q0) * 1.5;
        float mesh_v = 0.0;
        mesh_v += 0.050 * (vn(float2(q0 * 46.0,  x * 1.6 + fm * 9.0)) - 0.5) * (1.0 - smoothstep(0.12, 0.5, fw * 46.0));
        mesh_v += 0.042 * (vn(float2(q0 * 128.0, x * 2.3 + fm * 5.0)) - 0.5) * (1.0 - smoothstep(0.12, 0.5, fw * 128.0));
        mesh_v += 0.030 * (vn(float2(q0 * 300.0, x * 3.1 + fm * 3.0)) - 0.5) * (1.0 - smoothstep(0.12, 0.5, fw * 300.0));
        float pearl = 0.72 * exp(-u * 4.8) + 0.42 * exp(-u * 80.0) + exp(-cu * cu * 42.0) * 0.19;
        float aa = min(1.0, u * wd * 0.68);
        float v1 = aa * (0.17 + pearl + mesh_v) * (0.24 + shine) * min(1.0, (2.3 - u) * 0.94);
        if (v >= 0.0 && v <= 2.3) {
            c = c * (1.0 - aa * (front ? 0.72 : 0.58) * exp(-u * 1.9))
              + v1 * float3(24.0 + 78.0 * shine, front ? 184.0 : (82.0 + 61.0 * shine), 286.0);
        }
        c = min(c, 255.0);
    }
    return float4((c + ign(inp.pos.xy) - 0.5) / 255.0, 1.0);
}
