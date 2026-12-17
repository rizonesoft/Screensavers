#include "common.hlsl"

Texture2D atlas_tex : register(t0);
SamplerState lin_smp : register(s0);

cbuffer RainParams : register(b0) {
    float2 res;
    float unit;
    float t;
    float3 rgb;
    float _pad;
};

float3 rain_layer(float2 px, float un, float salt, float rate) {
    float2 size = float2(un * 0.84, un);
    float2 cell = floor(px / size);
    float2 f = frac(px / size);
    float rows = ceil(res.y / un);
    float4 a = h4(float2(cell.x, salt));
    float4 b = h4(float2(cell.x, salt + 31.0));
    float dur = rows + 23.0 + floor(22.0 * a.w);
    float ph = a.x * dur + t * (6.0 + 8.0 * a.y) * rate;
    float head = floor(ph);
    float tip = ph - head;
    float r = head - cell.y;
    float cyc = floor(r / dur);
    float age = r - dur * cyc;
    float4 grp = h4(float2(cyc * 7.0 + salt, cell.x));
    float4 s = h4(cell + salt * 17.0);
    float span = 12.0 + floor((grp.w * 0.73 + a.z * 0.27) * min(rows, 39.0));
    float rem = span - age - tip;
    if (rem < 0.0 || (age > 3.0 && s.z < 0.066)) {
        return float3(0.0, 0.0, 0.0);
    }
    float turn = floor((t + s.w * 9.0) * pow(max(0.0, b.x * s.y), 3.0) * 9.0);
    float k = floor(h4(float2(cell.y + cyc * 13.0 + salt, cell.x * 3.0 + turn)).x * 64.0);
    float2 g = float2((f.x - 0.5) * 0.84 / 1.02 + 0.5, (f.y - 0.5) / 1.02 + 0.5);
    float2 at = (float2(glsl_mod(k, 8.0), floor(k / 8.0)) + clamp(g, 0.01, 0.99)) / 8.0;
    float ink = atlas_tex.SampleGrad(lin_smp, at, float2(1.0 / un / 8.0, 0.0), float2(0.0, 1.0 / un / 8.0)).r;
    float energy = (0.78 + 0.22 * b.y) * (0.77 + 0.23 * s.y) * (0.72 + 0.28 * grp.y);
    float body = min(1.0, rem / 5.0) * energy * (0.40 + 0.60 * sqrt(rem / span));
    if (age < 0.5) {
        return ink * (lerp(rgb, float3(1.0, 1.0, 1.0), 0.62) * 1.5 + rgb * 1.6);
    }
    float hot = (age < 1.5) ? exp(-tip * 3.5) : 0.0;
    float3 c = lerp(rgb, float3(1.0, 1.0, 1.0), (age < 1.5) ? (0.30 + 0.45 * hot) : ((s.w > 0.95) ? 0.16 : 0.02));
    return ink * c * body * (1.0 + 1.2 * hot);
}

float4 main(FSIn inp) : SV_Target {
    float2 p = float2(inp.uv.x, 1.0 - inp.uv.y) * res;
    float3 c = float3(0.0002, 0.0005, 0.0016);
    c += rain_layer(p + float2(unit * 0.3, 0.0), unit * 0.56, 7.0, 0.62) * 0.085;
    c += rain_layer(p, unit, 1.0, 1.0);
    return float4(c, 1.0);
}
