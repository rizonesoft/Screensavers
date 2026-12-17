#include "common.hlsl"

Texture2D base_tex : register(t0);
SamplerState lin_smp : register(s0);

float sample_base_h(float2 u) {
    return base_tex.SampleLevel(lin_smp, u, 0.0).r * 2.50 - 0.30;
}

float4 main(FSIn inp) : SV_Target {
    // Data texture: write at top-down tex_uv so SampleLevel(smp, u, 0) in land.hlsl reads the exact same (u, v).
    float2 uv = inp.tex_uv;
    float2 p = float2(uv.x * 20.0 - 10.0, 1.4 + uv.y * 14.0);
    float4 b = base_tex.SampleLevel(lin_smp, uv, 0.0);
    float y = b.r * 2.50 - 0.30;
    float mask = smoothstep(-0.04, 0.07, y);
    float2 e = float2(1.0 / 192.0, 0.0);
    float2 grad = float2(
        (sample_base_h(uv + e.xy) - sample_base_h(uv - e.xy)) / (2.0 * 20.0 / 192.0),
        (sample_base_h(uv + e.yx) - sample_base_h(uv - e.yx)) / (2.0 * 14.0 / 192.0)
    );
    float sl = length(grad);
    float2 down = (sl > 0.02) ? (grad / sl) : float2(1.0, 0.0);
    float2 across = float2(-down.y, down.x);
    float2 ap = float2(dot(p, across) * 6.2, dot(p, down) * 1.8);
    float rib = 1.0 - abs(2.0 * vn(ap + float2(fbm(p * 2.1) * 1.4, 0.0)) - 1.0);
    rib = rib * rib;
    float fineRib = 1.0 - abs(2.0 * vn(ap * 2.4 + 3.7) - 1.0);
    float cliff = smoothstep(0.45, 1.15, sl);
    float crag = (1.0 - abs(2.0 * vn(p * 9.5) - 1.0)) * 0.034
               + (1.0 - abs(2.0 * vn(p * 22.0 + 0.7) - 1.0)) * 0.014;
    float fault = floor(p.x * 0.55 + p.y * 0.32 + 0.5 * vn(p * 0.8)) * 0.65;
    float st = y * 9.5 + p.x * 2.4 - p.y * 1.4 + fault + 1.1 * fbm(p * 1.3);
    float bed = smoothstep(0.25, 0.75, vn(float2(st * 1.4, 0.5))) * 0.016;
    float shoreZone = smoothstep(-0.02, 0.01, y) * (1.0 - smoothstep(0.02, 0.06, y));
    float boulder = shoreZone * pow(max(0.0, vn(p * 18.0)), 2.0) * 0.028;
    y += mask * (1.0 - 0.55 * b.b) * ((rib - 0.42) * 0.038 + (fineRib - 0.5) * 0.014 + cliff * (crag - 0.018) + bed) + boulder;
    float treeElev = smoothstep(0.024, 0.050, y) * (1.0 - smoothstep(0.09, 0.28, y));
    float treeSlope = 1.0 - smoothstep(0.55, 0.85, sl);
    float stand = smoothstep(0.28, 0.65, fbm(p * 4.5) + 0.28 * (1.0 - smoothstep(0.04, 0.26, y)));
    float treeMask = treeElev * treeSlope * stand;
    if (treeMask > 0.02) {
        float2 g1 = p * 15.0;
        float2 id = floor(g1);
        float2 fr = frac(g1) - 0.5;
        float2 j = float2(h1(id + 1.7) - 0.5, h1(id + 9.3) - 0.5) * 0.52;
        float d1 = length(fr - j);
        float spire = max(0.0, 1.0 - d1 * 2.7);
        spire = spire * spire;
        float hVar = 0.65 + 0.55 * h1(id + 4.1);
        y += treeMask * spire * 0.055 * hVar;
    }
    return float4(saturate((y + 0.30) / 2.50), b.g, b.b, b.a);
}
