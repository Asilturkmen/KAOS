// Kapı camı: yakından saydam, uzaktan koyu (uzakta iç mekân çizilmediği için).
Shader "Kaos/IcCam"
{
    Properties { _Renk("Cam", Color) = (.5, .66, .74, .2) _Uzak("Uzak rengi", Color) = (.1, .14, .19, 1) _Aralik("Kapanma (m)", Vector) = (24, 34, 0, 0) }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Renk, _Uzak; float4 _Aralik;
            CBUFFER_END
            float _KaosGece;
            struct Y { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; half fog : TEXCOORD2; };
            Y v(float4 p : POSITION, float3 n : NORMAL) { Y o; o.ws = TransformObjectToWorld(p.xyz); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(n); o.fog = ComputeFogFactor(o.cs.z); return o; }
            half4 f(Y i) : SV_Target
            {
                float3 b = GetCameraPositionWS() - i.ws; half u = smoothstep(_Aralik.x, _Aralik.y, length(b)), fr = pow(1 - abs(dot(normalize(b), normalize(i.n))), 3), s = saturate(sin((i.ws.x + i.ws.z) * 3 + i.ws.y * 2.4) * 6 - 5) * .12h * (1 - .85h * _KaosGece);
                half4 r = lerp(_Renk, _Uzak, u); r.a = saturate(r.a + fr * .4h + s); r.rgb = MixFog(r.rgb * (1 - .75h * _KaosGece) + s, i.fog); return r;
            }
            ENDHLSL
        }
    }
}
