// Kıvılcım: uzayan sıcak iz. Dokusuz, kenarı yumuşak, toplamalı.
Shader "Kaos/Kivilcim"
{
    Properties { _Guc("Guc", Float) = 6 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend One One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float _Guc;
            CBUFFER_END
            struct G { float4 p : POSITION; float2 uv : TEXCOORD0; half4 c : COLOR; }; struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; half4 c : COLOR; };
            Y v(G i) { Y o; o.cs = TransformObjectToHClip(i.p.xyz); o.uv = i.uv * 2 - 1; o.c = i.c; return o; }
            half4 f(Y i) : SV_Target { half k = saturate(1 - i.uv.y * i.uv.y), b = saturate(1 - abs(i.uv.x)); return half4(lerp(half3(1, .32h, .06h), half3(1, .86h, .55h), k * k) * (k * k * k * b * i.c.a * _Guc), 1); }
            ENDHLSL
        }
    }
}
