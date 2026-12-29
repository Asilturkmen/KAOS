// Kuş sürüsü: kanat çırpma ve baş eğme köşede hesaplanır. Köşe rengi R kanat ucuna doğru çırpma payı, G baş.
// _Hal[i]: x çırpma hızı (0 süzülür), y faz, z yem yeme (0..1), w ton.
Shader "Kaos/Kus"
{
    Properties { _BaseMap("Doku", 2D) = "gray" {} }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Cull Off
        HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST;
        CBUFFER_END
        UNITY_INSTANCING_BUFFER_START(Kus)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Hal)
        UNITY_INSTANCING_BUFFER_END(Kus)
        struct G { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; half4 c : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        float3 Kipir(float3 p, half4 c, float4 h)
        {
            float t = _Time.y * h.x + h.y, a = h.x > .01 ? sin(t) * .95 + .12 : .16 + .05 * sin(_Time.y * 1.3 + h.y); a *= c.r;
            p.y += abs(p.x) * sin(a) ; p.x *= cos(a); p.y -= (h.x > .01 ? cos(t) * .018 : 0);
            float b = c.g * h.z * saturate(sin(_Time.y * 6 + h.y * 3) * 1.4 + .2); p.y -= b * .085; p.z += b * .03; return p;
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #include "../../Gorunum/Shaders/KaosOrtak.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half ton : TEXCOORD3; };
            Y v(G i) { UNITY_SETUP_INSTANCE_ID(i); Y o; float4 h = UNITY_ACCESS_INSTANCED_PROP(Kus, _Hal); o.ws = TransformObjectToWorld(Kipir(i.p.xyz, i.c, h)); o.cs = TransformWorldToHClip(o.ws); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); o.ton = h.w; return o; }
            half4 f(Y i, bool on : SV_IsFrontFace) : SV_Target
            {
                half3 a = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb * i.ton, n = normalize(i.n) * (on ? 1 : -1); Light l = KaosGunes(i.ws); half3 V = GetWorldSpaceNormalizeViewDir(i.ws);
                half3 r = a * (l.color * l.shadowAttenuation * saturate(dot(n, l.direction) * .85h + .15h) + SampleSH(n)) + l.color * l.shadowAttenuation * pow(saturate(dot(n, normalize(l.direction + V))), 24) * .10h; return half4(r, 1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" } ColorMask 0
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;
            float4 v(G i) : SV_POSITION { UNITY_SETUP_INSTANCE_ID(i); float3 w = TransformObjectToWorld(Kipir(i.p.xyz, i.c, UNITY_ACCESS_INSTANCED_PROP(Kus, _Hal))); return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(w, _LightDirection, _LightDirection))); }
            half4 f() : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
