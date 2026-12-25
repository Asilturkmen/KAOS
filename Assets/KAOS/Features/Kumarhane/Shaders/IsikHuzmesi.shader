// Lambadan inen ışık huzmesi ve kumaştaki vurgu: üstüne eklenen, derinliğe yazmayan renk.
Shader "Kaos/IsikHuzmesi"
{
    Properties { [HDR] _Renk("Renk", Color) = (1, .8, .5, 1) _Kenar("Kenarda solma", Range(0, 4)) = 0 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend One One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Renk; half _Kenar;
            CBUFFER_END
            struct G { float4 p : POSITION; float3 n : NORMAL; float2 u : TEXCOORD0; };
            struct Y { float4 cs : SV_POSITION; float2 u : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; };
            Y v(G i) { Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.n); o.u = i.u; return o; }
            half4 f(Y i) : SV_Target
            {
                half a = 1;
                if (_Kenar > 0)
                {
                    float3 b = GetWorldSpaceViewDir(i.ws); float2 d = normalize(b.xz + 1e-4), n = normalize(i.n.xz + 1e-4);
                    a = pow(abs(dot(d, n)), _Kenar) * i.u.y * i.u.y * saturate(length(b) - .35);   // u.y lambada 1, masada 0
                }
                return half4(_Renk.rgb * _Renk.a * a, 1);
            }
            ENDHLSL
        }
    }
}
