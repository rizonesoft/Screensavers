#include "common.hlsl"

Texture2D waves_tex : register(t0);
Texture2D shafts_tex : register(t1);
SamplerState wrap_smp : register(s0);
SamplerState lin_smp : register(s1);

cbuffer FishParams : register(b0) {
    float3 eye;
    float t;
    float3 sun;
    float _pad0;
    float3 camF;
    float _pad1;
    float3 camR;
    float _pad2;
    float3 camU;
    float _pad3;
    float2 lens;
    float2 res;
    float4 lane;
    float4 span;
    float4 form;
    float4 crowd;
    float3 back_col;
    float _pad4;
    float3 accent_col;
    float _pad5;
    float4 look_p;
};

static const float3 WATER_ABS = float3(0.150, 0.040, 0.026);

float3 water_ambient(float3 d) {
    float u = d.y * 0.5 + 0.5;
    float3 c = lerp(float3(0.0006, 0.005, 0.026), float3(0.001, 0.026, 0.075), smoothstep(0.28, 0.78, u));
    c = lerp(c, float3(0.004, 0.085, 0.135), smoothstep(0.62, 1.02, u));
    float s = max(dot(d, sun), 0.0);
    return c + float3(0.02, 0.22, 0.26) * (0.16 * pow(s, 5.0) + 0.34 * pow(s, 26.0));
}

float focus_wave(float3 p, float lod) {
    float2 s = p.xz - sun.xz / sun.y * p.y;
    return waves_tex.SampleLevel(wrap_smp, s / 12.0, lod).b;
}

float3 sunlight(float3 p) {
    return float3(0.62, 0.95, 1.0) * exp(p.y / sun.y * WATER_ABS) * (0.25 + 0.85 * focus_wave(p, 0.8));
}

float3 school_path(float s) {
    return float3(
        lane.x * sin(s * span.x + span.w),
        lane.y + span.y * sin(s * span.x * 1.37 + span.w * 2.1),
        lane.z + lane.w * sin(s * span.x * 0.73 + span.w * 1.7)
    );
}

float4 view_proj(float3 p) {
    p -= eye;
    float z = dot(p, camF);
    // D3D11 [0, w] clip depth converted from WebGL [-w, w]: (z*1.004 - 0.4008 + z) * 0.5
    return float4(dot(p, camR) / lens.x, dot(p, camU) / lens.y, z * 1.002 - 0.2004, z);
}

struct FishVSIn {
    float3 a    : POSITION;
    float3 n    : NORMAL;
    float  part : TEXCOORD0;
    float4 r    : TEXCOORD1;
    float4 e    : TEXCOORD2;
};

struct FishVSOut {
    float4 pos   : SV_Position;
    float3 W     : TEXCOORD0;
    float3 M     : TEXCOORD1;
    float3 L     : TEXCOORD2;
    float4 attr  : TEXCOORD3; // x=K, y=id, z=hue, w=scar
    float3 Fw    : TEXCOORD4;
    float3 Up    : TEXCOORD5;
    float3 fin_l : TEXCOORD6; // xy=fin, z=lit
};

FishVSOut vs_main(FishVSIn inp) {
    FishVSOut o;
    float s = t - crowd.x * inp.r.x;
    float size = form.x * (0.86 + 0.28 * inp.e.x);
    float depthVar = form.z * (0.91 + 0.18 * inp.e.y);
    float3 c = school_path(s);
    float3 fw = normalize(school_path(s + 0.25) - school_path(s - 0.25));
    float3 sd = normalize(cross(fw, float3(0.0, 1.0, 0.0)));
    float3 up = cross(sd, fw);
    float2 off = (float2(inp.r.y + inp.e.z, inp.r.z + inp.e.w) - 1.0) * crowd.yz * (0.8 + 0.3 * sin(s * 0.21));
    off += 0.22 * form.x * float2(sin(t * 0.71 + inp.e.x * 40.0), sin(t * 0.57 + inp.e.y * 40.0));
    float2 in_p = off / (crowd.yz + 0.001);
    float cover = smoothstep(-0.75, 0.80, in_p.y) * 0.70 + 0.30 * smoothstep(0.1, 0.8, abs(in_p.x));
    c += sd * off.x + float3(0.0, 1.0, 0.0) * off.y + fw * (inp.r.w - 0.5) * crowd.w;
    float beam = smoothstep(0.55, 1.10, focus_wave(c, 3.2));
    float lit = lerp(0.30, 1.15, cover) * lerp(0.42, 2.1, beam) * (0.70 + 0.60 * inp.e.x);
    fw = normalize(fw + sd * 0.10 * sin(t * 0.6 + inp.e.y * 30.0) + up * 0.05 * sin(t * 0.5 + inp.e.x * 50.0));
    sd = normalize(cross(fw, float3(0.0, 1.0, 0.0)));
    up = cross(sd, fw);
    float bank = 0.16 * sin(t * 0.83 + inp.e.y * 44.0) + 0.10 * sin(t * 1.7 + inp.e.x * 31.0);
    up = up * cos(bank) + sd * sin(bank);
    sd = cross(fw, up);
    float3 nn = (inp.part > 0.5) ? float3(0.0, 0.0, 1.0) : inp.n;
    float beat = t * form.y * (0.85 + 0.3 * inp.e.y) + inp.e.z * 60.0;
    float u = inp.a.x;
    float amp = (0.010 + 0.095 * u * u) * form.w;
    float ph = beat - u * 5.4;
    float bend = amp * sin(ph);
    float slope = (0.19 * u * form.w) * sin(ph) - 5.4 * amp * cos(ph);
    float3 q = float3(0.42 - u, inp.a.y * depthVar, inp.a.z + bend);
    float3 m = normalize(float3(-nn.x, nn.y / depthVar, nn.z));
    m = normalize(float3(m.x + slope * m.z, m.y, m.z - slope * m.x));
    o.W = c + size * (fw * q.x + up * q.y + sd * q.z);
    o.M = fw * m.x + up * m.y + sd * m.z;
    o.L = inp.a;
    o.attr = float4(inp.part, inp.e.w, inp.e.z, inp.e.y);
    o.Fw = fw;
    o.Up = up;
    o.fin_l = float3(inp.n.xy, lit);
    o.pos = view_proj(o.W);
    return o;
}

float2 fish_scale(float2 p) {
    float row = floor(p.y);
    p.x += 0.5 * glsl_mod(row, 2.0);
    float2 f = frac(p) - 0.5;
    float r = length(float2(f.x + 0.28, f.y * 1.05));
    return float2((1.0 - smoothstep(0.62, 0.80, r)) * smoothstep(0.30, 0.74, r), h1(floor(p) + 40.0));
}

float4 ps_main(FishVSOut inp) : SV_Target {
    float K = inp.attr.x;
    float id = inp.attr.y;
    float hue = inp.attr.z;
    float scar = inp.attr.w;
    float2 fin = inp.fin_l.xy;
    float lit = inp.fin_l.z;
    float3 V = normalize(inp.W - eye);
    float3 n = normalize(inp.M);
    float x = length(inp.W - eye);
    if (K < 0.5) {
        n = normalize(n - V * max(0.0, dot(n, V) + 0.02));
    } else if (dot(n, V) > 0.0) {
        n = -n;
    }
    float against = pow(max(dot(V, sun), 0.0), 3.0);
    float3 S = sunlight(inp.W) * lit;
    float y = inp.L.y / 0.12;
    float s = inp.L.x;
    float near_v = 1.0 - smoothstep(7.0, 19.0, x);
    float3 c = float3(0.0, 0.0, 0.0);
    float alpha = 1.0;
    float3 fill = float3(0.30, 0.62, 0.76) * (0.035 + 0.30 * pow(max(0.0, -dot(n, V)), 1.5))
                * (0.10 + 0.90 * lit) * (1.0 - 0.75 * against);
    if (K < 0.5) {
        float head = 1.0 - smoothstep(0.19, 0.225, s + 0.5 * inp.L.y * inp.L.y * 9.0);
        float2 sc = fish_scale(float2(s * 92.0, inp.L.y * 104.0)) * (1.0 - head) * near_v;
        n = normalize(n + inp.Fw * (sc.y - 0.5) * 0.34 * near_v * (1.0 - head) + inp.Up * (sc.x - 0.3) * 0.16 * near_v);
        float top = smoothstep(-0.02, 0.52, y + 0.05 * sin(s * 31.0 + id * 9.0));
        float belly = 1.0 - smoothstep(-0.80, -0.25, y);
        float3 silver = lerp(float3(0.66, 0.74, 0.78), float3(0.82, 0.74, 0.68), 0.5 + 0.5 * sin(y * 5.0 + s * 9.0 + id * 6.0))
                      * lerp(float3(0.92, 0.96, 1.04), float3(1.06, 0.98, 0.92), hue);
        float3 backT = back_col * lerp(float3(0.86, 0.94, 1.08), float3(1.12, 0.98, 0.88), hue);
        float3 alb = lerp(silver, backT, top);
        alb = lerp(alb, float3(0.93, 0.95, 0.94), belly);
        float ly = (y - 0.17 - 0.22 * sin(s * 3.2)) / 0.085;
        float line_v = exp(-ly * ly) * smoothstep(0.13, 0.26, s);
        alb = lerp(alb, accent_col, line_v * look_p.x);
        float sy = (y - 0.10 - 0.35 * pow(max(0.0, 0.55 - s), 1.3)) / 0.030;
        float side = exp(-sy * sy) * smoothstep(0.2, 0.24, s);
        alb *= 1.0 - 0.28 * side * near_v;
        if (look_p.w > 0.5) {
            float band = smoothstep(0.10, 0.65, sin(s * 24.0 + 0.3));
            alb = lerp(backT * 0.65, accent_col, band);
        } else {
            alb *= 1.0 - look_p.y * 0.45 * smoothstep(0.15, 0.75, sin(s * 46.0 + y * 1.2))
                 * smoothstep(-0.35, 0.35, y) * smoothstep(0.2, 0.3, s);
        }
        float scx = (s - (0.34 + 0.32 * scar)) / 0.028;
        float scy = (y - (0.10 - 0.35 * id)) / 0.055;
        float scarMark = exp(-(scx * scx + scy * scy)) * step(0.68, scar);
        alb = lerp(alb, float3(0.78, 0.76, 0.72), scarMark * 0.28);
        alb *= 0.92 + 0.16 * sc.y;
        alb = lerp(alb, alb * 0.80 + float3(0.02, 0.02, 0.02), head * 0.6);
        float gx = (s - 0.212 + 0.62 * (inp.L.y - 0.004) * (inp.L.y - 0.004) * 9.0) / 0.0055;
        float gill = exp(-gx * gx) * (1.0 - smoothstep(0.45, 0.82, abs(y)));
        alb *= 1.0 - 0.42 * gill;
        float cx = (s - 0.150 + 0.5 * inp.L.y * inp.L.y * 9.0) / 0.0035;
        float cheek = exp(-cx * cx) * step(abs(y + 0.12), 0.38);
        alb *= 1.0 - 0.25 * cheek;
        float jx = (inp.L.y + 0.010 + 0.30 * s) / 0.0022;
        float jaw = exp(-jx * jx) * (1.0 - smoothstep(0.050, 0.066, s));
        alb *= 1.0 - 0.80 * jaw;
        float3 rf = reflect(V, n);
        float fr = 0.30 + 0.6 * pow(max(0.0, 1.0 - max(0.0, -dot(n, V))), 4.0);
        float3 env = lerp(water_ambient(normalize(float3(rf.x, abs(rf.y) + 0.10, rf.z))) * 1.9 * (0.25 + 0.75 * lit),
                          S * 0.42, 0.35 + 0.35 * saturate(rf.y));
        c = alb * (S * (max(dot(n, sun), 0.0) * 1.25 + 0.10) + fill + water_ambient(float3(0.0, 1.0, 0.0)) * 0.35 * (0.5 + 0.5 * n.y));
        c += env * fr * (1.0 - 0.80 * top) * (0.7 + 0.7 * sc.x);
        c += S * (pow(max(dot(rf, sun), 0.0), 36.0) * 1.1 + sc.x * pow(max(dot(rf, sun), 0.0), 7.0) * 0.55) * (1.0 - 0.5 * top);
        c *= lerp(0.30, 1.12, smoothstep(-1.0, 0.30, y)) * (0.80 + 0.28 * pow(max(0.0, -dot(n, V)), 1.4));
        float2 ev = float2(s - 0.077, inp.L.y - 0.016) / 0.0128;
        float er = length(ev);
        float flat_v = step(0.006, abs(inp.L.z));
        float3 iris = lerp(float3(0.78, 0.76, 0.62), float3(0.86, 0.62, 0.22), look_p.x * 0.6) * (S * 0.28 + fill * 0.9);
        c = lerp(c, c * 0.35, (1.0 - smoothstep(1.05, 1.35, er)) * flat_v * 0.7);
        c = lerp(c, iris, (1.0 - smoothstep(0.94, 1.05, er)) * flat_v);
        c = lerp(c, float3(0.002, 0.005, 0.009), (1.0 - smoothstep(0.56, 0.66, er)) * flat_v);
        c += float3(1.2, 1.2, 1.2) * (1.0 - smoothstep(0.08, 0.22, length(ev - float2(-0.20, 0.26)))) * flat_v * near_v;
    } else {
        float tail = step(1.5, K) * step(K, 2.5);
        float pec = step(3.5, K);
        float ray_v = (tail > 0.5) ? (fin.y * 40.0) : ((pec > 0.5) ? (fin.y * 13.0) : (fin.x * 34.0));
        float lines = 0.5 + 0.5 * cos(TAU * ray_v);
        float out_v = (tail > 0.5) ? fin.x : ((pec > 0.5) ? fin.x : fin.y);
        float3 alb = lerp(back_col * 1.4 + 0.05, lerp(back_col * 1.2 + 0.06, accent_col, look_p.x), (tail > 0.5) ? 0.92 : 0.25);
        alb = lerp(alb, alb * 0.45, look_p.z * smoothstep(0.45, 1.0, out_v));
        float lead = (tail > 0.5) ? smoothstep(0.80, 1.0, abs(fin.y * 2.0 - 1.0)) : ((pec > 0.5) ? 0.0 : (1.0 - smoothstep(0.0, 0.14, fin.x)));
        float through = pow(max(dot(V, sun), 0.0), 2.0);
        c = alb * (0.78 + 0.22 * lines) * (S * (0.34 + 0.75 * through) + fill * 1.1 + water_ambient(float3(0.0, 1.0, 0.0)) * 0.35);
        alpha = lerp(0.92, 0.46 + 0.28 * lines, smoothstep(0.05, 0.65, out_v));
        alpha = max(alpha, lead);
        alpha *= (pec > 0.5) ? 0.86 : 1.0;
    }
    float3 haze = water_ambient(V) + shafts_tex.Sample(lin_smp, inp.pos.xy / res).rgb * 0.55;
    return float4(lerp(haze, c * 1.22, exp(-x * float3(0.080, 0.046, 0.038))), alpha);
}
