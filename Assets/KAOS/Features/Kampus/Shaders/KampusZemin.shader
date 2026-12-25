// Kampüs toprağı: kontrol dokusuna göre çim / kuru ot / kırmızı toprak / açık toprak karışımı. Dünya koordinatıyla döşenir. Farlar ve sokak lambaları da aydınlatır.
Shader "Kaos/KampusZemin"
{
    Properties
    {
        _Kontrol("Kontrol (R cim, G kuru ot, B kirmizi toprak, A acik toprak)", 2D) = "red" {}
        _Alan("Kontrol alani (x0, z0, genislik, yukseklik)", Vector) = (0, 0, 1, 1)
        _A("Cim", 2D) = "white" {} _B("Kuru ot", 2D) = "white" {} _C("Kirmizi toprak", 2D) = "white" {} _D("Acik toprak", 2D) = "white" {}
        _Olcek("Doseme (1/m)", Float) = 0.25
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry-10" }
        HLSLINCLUDE
        #pragma target 3.5
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _Kontrol_ST, _Alan, _A_ST, _B_ST, _C_ST, _D_ST; float _Olcek;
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
            TEXTURE2D(_Kontrol); SAMPLER(sampler_Kontrol); TEXTURE2D(_A); SAMPLER(sampler_A); TEXTURE2D(_B); TEXTURE2D(_C); TEXTURE2D(_D);
            struct G { float4 p : POSITION; }; struct Y { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float fog : TEXCOORD1; };
            Y v(G i) { Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.fog = ComputeFogFactor(o.cs.z); return o; }
            half4 f(Y i) : SV_Target
            {
                float2 w = i.ws.xz, u = w * _Olcek; half4 k = SAMPLE_TEXTURE2D(_Kontrol, sampler_Kontrol, (w - _Alan.xy) / _Alan.zw);
                half3 a = SAMPLE_TEXTURE2D(_A, sampler_A, u).rgb, b = SAMPLE_TEXTURE2D(_B, sampler_A, u).rgb, c = SAMPLE_TEXTURE2D(_C, sampler_A, u).rgb, d = SAMPLE_TEXTURE2D(_D, sampler_A, u).rgb;
                // doku parlaklığıyla sertleştirilmiş geçiş: ot toprağın içine tek tek girer
                half4 h = half4(a.g, b.g, c.r, d.r) * .5 + k * 1.6; h = saturate(h - max(max(h.x, h.y), max(h.z, h.w)) + .32) * step(.02, k); h /= max(dot(h, 1), 1e-3);
                half3 r = a * h.x + b * h.y + c * h.z + d * h.w;
                half iri = SAMPLE_TEXTURE2D(_B, sampler_A, w * .013).g; r *= .82 + iri * .34;   // büyük lekeler, döşeme izi görünmesin
                Light l = GetMainLight(TransformWorldToShadowCoord(i.ws)); half ao = 1;
                #if defined(_SCREEN_SPACE_OCCLUSION)
                    AmbientOcclusionFactor q = GetScreenSpaceAmbientOcclusion(GetNormalizedScreenSpaceUV(i.cs)); ao = q.indirectAmbientOcclusion;
                #endif
                half3 n = half3(0, 1, 0), isik = l.color * saturate(dot(n, l.direction)) * l.shadowAttenuation + SampleSH(n) * ao * 1.3;
                #if defined(_ADDITIONAL_LIGHTS)
                    InputData inputData = (InputData)0; inputData.positionWS = i.ws; inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); uint say = GetAdditionalLightsCount();
                    LIGHT_LOOP_BEGIN(say)
                        Light e = GetAdditionalLight(lightIndex, i.ws, half4(1, 1, 1, 1)); isik += e.color * saturate(e.direction.y) * e.distanceAttenuation * e.shadowAttenuation;
                    LIGHT_LOOP_END
                #endif
                return half4(MixFog(r * isik, i.fog), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            float4 v(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
            half4 f() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthNormals" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            float4 v(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
            half4 f() : SV_Target { return half4(0, 1, 0, 0); }
            ENDHLSL
        }
    }
}
