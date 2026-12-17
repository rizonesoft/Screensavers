#include "common.hlsl"

FSIn main(uint vid : SV_VertexID) {
    FSIn o;
    float2 uv = float2((vid << 1u) & 2u, vid & 2u);
    o.uv = uv;
    o.pos = float4(uv * 2.0 - 1.0, 0.0, 1.0);
    return o;
}
