// Ekrandaki yazı: TextMesh, ama öndeki eşyaların arkasında kalır.
Shader "Kaos/IcYazi"
{
    Properties { _MainTex("Font", 2D) = "white" {} _Color("Renk", Color) = (1, 1, 1, 1) }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+5" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            CBUFFER_START(UnityPerMaterial)
            float4 _MainTex_ST; half4 _Color;
            CBUFFER_END
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; half4 c : COLOR; };
            Y v(float4 p : POSITION, float2 uv : TEXCOORD0, half4 c : COLOR) { Y o; o.cs = TransformObjectToHClip(p.xyz); o.uv = uv; o.c = c * _Color; return o; }
            half4 f(Y i) : SV_Target { return half4(i.c.rgb, i.c.a * SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv).a); }
            ENDHLSL
        }
    }
}
