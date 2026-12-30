// İnce barut dumanı. Işığı dünyadan alır: gece kendiliğinden parlamaz.
Shader "Kaos/NamluDumani"
{
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+10" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend SrcAlpha OneMinusSrcAlpha, Zero One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex v
            #pragma fragment f
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct G { float4 p : POSITION; float2 uv : TEXCOORD0; float4 c : COLOR; }; struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float4 c : COLOR; float3 isik : TEXCOORD1; };
            Y v(G i)
            {
                Y o; o.cs = TransformObjectToHClip(i.p.xyz); o.uv = i.uv; o.c = i.c;
                o.isik = SampleSH(float3(0, 1, 0)) * .8 + GetMainLight().color * .28;
                return o;
            }
            float h2(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
            float g2(float2 p) { float2 a = floor(p), k = frac(p); k = k * k * (3 - 2 * k); return lerp(lerp(h2(a), h2(a + float2(1, 0)), k.x), lerp(h2(a + float2(0, 1)), h2(a + 1), k.x), k.y); }
            half4 f(Y i) : SV_Target
            {
                float2 p = i.uv * 2 - 1; float n = g2(i.uv * 3.1 + i.c.a * 9) * .65 + g2(i.uv * 7.3) * .35;
                float a = pow(saturate(1 - dot(p, p)), 1.5) * smoothstep(.22, .85, n + .18);
                return half4(i.c.rgb * i.isik, a * i.c.a);
            }
            ENDHLSL
        }
    }
}
