// Kılıcın havadaki izi: uçta keskin parlak kenar, dibe doğru eriyen soluk yay. Eklemeli.
Shader "Kaos/KatanaIz"
{
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+20" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend SrcAlpha One, Zero One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex v
            #pragma fragment f
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct G { float4 p : POSITION; float2 uv : TEXCOORD0; float4 c : COLOR; }; struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float4 c : COLOR; };
            Y v(G i) { Y o; o.cs = TransformObjectToHClip(i.p.xyz); o.uv = i.uv; o.c = i.c; return o; }
            half4 f(Y i) : SV_Target
            {
                float h = i.uv.y, kenar = smoothstep(.86, .985, h) * smoothstep(1.001, .99, h), govde = pow(saturate(h), 3.2) * .30, cizgi = .75 + .25 * sin(h * 90 + i.uv.x * 6);
                return half4(i.c.rgb * (kenar * 1.9 + govde * cizgi), i.c.a);
            }
            ENDHLSL
        }
    }
}
