// Bina duvarı: palet dokusu + dünya koordinatıyla döşenen sıva ayrıntısı (Siva.png: RG eğim, B ince ton, A leke / yağmur izi).
// Gölgedeki duvar düz gri kalmasın diye yerden seken ışık eklenir. Farlar ve namlu ışığı da vurur.
Shader "Kaos/KampusDuvar"
{
    Properties
    {
        _BaseMap("Palet", 2D) = "white" {}
        _Siva("Siva", 2D) = "gray" {}
        _Ayrinti("Siva gucu", Range(0,1)) = 1
        _Ortam("Golge aydinligi", Range(0.5,2)) = 1.25
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST, _Siva_ST; half _Ayrinti, _Ortam;
        CBUFFER_END
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_Siva); SAMPLER(sampler_Siva);
            struct G { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half fog : TEXCOORD3; };
            Y v(G i) { UNITY_SETUP_INSTANCE_ID(i); Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); o.fog = ComputeFogFactor(o.cs.z); return o; }
            half4 f(Y i) : SV_Target
            {
                half3 n = normalize(i.n), a = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb; bool dik = abs(n.y) < .6h;
                half3 T = dik ? normalize(half3(-n.z, 0, n.x)) : half3(1, 0, 0), B = dik ? half3(0, 1, 0) : half3(0, 0, 1);
                float2 m = float2(dot(i.ws, (float3)T), dot(i.ws, (float3)B)); half4 s = SAMPLE_TEXTURE2D(_Siva, sampler_Siva, m * .55);
                half iri = SAMPLE_TEXTURE2D(_Siva, sampler_Siva, m * .043).a, iz = SAMPLE_TEXTURE2D(_Siva, sampler_Siva, float2(m.x * .21, m.y * .017)).a;
                half t = 1 + (s.b - .5h) * .12h * _Ayrinti; t *= 1 - .045h * _Ayrinti * saturate((iri - .42h) * 2.2h);
                if (dik) { t *= 1 - .055h * _Ayrinti * saturate((iz - .5h) * 3.0h); half kir = saturate(1 - i.ws.y / 1.4h) * _Ayrinti; a = lerp(a, a * half3(.80h, .75h, .66h), kir * kir * (.35h + iri * .9h)); }
                a *= t; half3 ns = normalize(n + (T * (s.r - .5h) + B * (s.g - .5h)) * .42h * _Ayrinti);
                Light l = GetMainLight(TransformWorldToShadowCoord(i.ws)); half ao = 1, aod = 1;
                #if defined(_SCREEN_SPACE_OCCLUSION)
                    AmbientOcclusionFactor q = GetScreenSpaceAmbientOcclusion(GetNormalizedScreenSpaceUV(i.cs)); ao = q.indirectAmbientOcclusion; aod = q.directAmbientOcclusion;
                #endif
                half yer = saturate(.62h - n.y * .55h) * saturate(1.15h - i.ws.y * .035h);   // yerden seken güneş: alçakta ve aşağı bakan yüzde çok
                half3 isik = l.color * (saturate(dot(ns, l.direction)) * l.shadowAttenuation * aod + yer * .20h * half3(1, .95h, .86h) * ao) + SampleSH(ns) * ao * _Ortam;
                #if defined(_ADDITIONAL_LIGHTS)
                    InputData inputData = (InputData)0; inputData.positionWS = i.ws; inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); uint say = GetAdditionalLightsCount();
                    LIGHT_LOOP_BEGIN(say)
                        Light e = GetAdditionalLight(lightIndex, i.ws, half4(1, 1, 1, 1)); isik += e.color * saturate(dot(ns, e.direction)) * e.distanceAttenuation * e.shadowAttenuation;
                    LIGHT_LOOP_END
                #endif
                return half4(MixFog(a * isik, i.fog), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" } ColorMask 0
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection, _LightPosition; struct G { float4 p : POSITION; float3 n : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float4 v(G i) : SV_POSITION
            {
                UNITY_SETUP_INSTANCE_ID(i); float3 w = TransformObjectToWorld(i.p.xyz), n = TransformObjectToWorldNormal(i.n);
                #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 L = normalize(_LightPosition - w);
                #else
                float3 L = _LightDirection;
                #endif
                return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(w, n, L)));
            }
            half4 f() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            struct G { float4 p : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float4 v(G i) : SV_POSITION { UNITY_SETUP_INSTANCE_ID(i); return TransformObjectToHClip(i.p.xyz); }
            half4 f() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthNormals" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            struct G { float4 p : POSITION; float3 n : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct Y { float4 cs : SV_POSITION; half3 n : TEXCOORD0; };
            Y v(G i) { UNITY_SETUP_INSTANCE_ID(i); Y o; o.cs = TransformObjectToHClip(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n); return o; }
            half4 f(Y i) : SV_Target { return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
}
