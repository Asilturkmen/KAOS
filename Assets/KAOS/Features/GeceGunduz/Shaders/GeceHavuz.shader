// Uzaktaki lambanın yerde aydınlattığı daire. Gerçek ışık değil: altındaki rengi parlatır, o yüzden çimde yeşil, asfaltta gri kalır.
// Köşe yeri dairenin ortası, uv.xy köşe, uv.z yarıçap, uv.w lambaya özel sayı; köşe alfası, gerçek ışık yanınca 0'a iner.
Shader "Kaos/GeceHavuz"
{
    Properties { _Guc("Guc", Range(0, 8)) = 2.6 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent-100" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend DstColor One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half _Guc;
            CBUFFER_END
            float _KaosFener;
            struct G { float4 p : POSITION; float4 u : TEXCOORD0; half4 c : COLOR; };
            struct Y { float4 cs : SV_POSITION; float2 u : TEXCOORD0; half3 c : TEXCOORD1; };
            Y v(G i)
            {
                Y o; half guc = saturate(_KaosFener * 1.6 - i.u.w * .6) * i.c.a;
                float3 w = TransformObjectToWorld(i.p.xyz) + float3(i.u.x, 0, i.u.y) * i.u.z * step(.001, guc), b = GetCameraPositionWS() - w; float u = max(length(b), .01);
                o.cs = TransformWorldToHClip(w);
                float4 on = TransformWorldToHClip(w + b / u * min(.7, u * .25)); o.cs.z = on.z / on.w * o.cs.w;   // kaldırım ve ot dairenin üstünü kesmesin: derinlikte biraz öne alınır
                o.u = i.u.xy; o.c = i.c.rgb * guc * _Guc * saturate(u * unity_FogParams.z + unity_FogParams.w); return o;
            }
            half4 f(Y i) : SV_Target
            {
                half q = dot(i.u, i.u), k = saturate(1 - q);
                return half4(i.c * k * k / (1 + 2.5h * q), 1);
            }
            ENDHLSL
        }
    }
}
