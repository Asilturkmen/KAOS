// Havadaki kan damlası: koyu, ıslak, gün ışığını alır.
Shader "Kaos/Kan"
{
    Properties { _BaseMap("Doku", 2D) = "white" {} }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend SrcAlpha OneMinusSrcAlpha, Zero One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex v
            #pragma fragment f
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            CBUFFER_END
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            struct G { float4 p : POSITION; float2 uv : TEXCOORD0; half4 c : COLOR; }; struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; half4 c : COLOR; };
            Y v(G i) { Y o; o.cs = TransformObjectToHClip(i.p.xyz); o.uv = i.uv; o.c = i.c; return o; }
            half4 f(Y i) : SV_Target
            {
                half4 t = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv); Light l = GetMainLight(); half3 isik = l.color * .55h + SampleSH(half3(0, 1, 0));
                return half4(t.rgb * isik, t.a * i.c.a);
            }
            ENDHLSL
        }
    }
}
