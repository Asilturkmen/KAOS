// Birinci şahıs kolu. Deri: ışık kenarda kızararak söner, ince yerlerden (parmak arası) arkadan gelen ışık geçer, ter parlaması ince pürüzlüdür.
// Kumaş ve metal aynı gölgelendiriciyi kullanır (_Deri 0). Maske: R pürüzsüzlük, G deride geçirgenlik / kumaşta metal, B yağ lekesi.
Shader "Kaos/Kol"
{
    Properties
    {
        [MainTexture] _BaseMap ("Renk", 2D) = "white" {}
        [Normal] _BumpMap ("Normal", 2D) = "bump" {}
        _MaskMap ("Maske", 2D) = "gray" {}
        [MainColor] _BaseColor ("Renk çarpanı", Color) = (1,1,1,1)
        _BumpScale ("Kabartı", Float) = 1
        _Deri ("Deri", Range(0,1)) = 1
        _Yag ("Yağ lekesi", Range(0,1)) = 0
        _Puruz ("Pürüzsüzlük çarpanı", Range(0,2)) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #pragma target 4.5
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap); TEXTURE2D(_MaskMap); SAMPLER(sampler_MaskMap);
        CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST; half4 _BaseColor; half _BumpScale, _Deri, _Yag, _Puruz;
        CBUFFER_END
        struct G { float4 p : POSITION; float3 n : NORMAL; float4 t : TANGENT; float2 uv : TEXCOORD0; };
        struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half4 t : TEXCOORD3; };
        Y v(G i)
        {
            Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n);
            o.t = half4(TransformObjectToWorldDir(i.t.xyz), i.t.w * GetOddNegativeScale()); return o;
        }
        half3 Yon(Y i, half guc)
        {
            half3 k = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, i.uv), guc), n = normalize(i.n), t = normalize(i.t.xyz);
            return normalize(k.x * t + k.y * cross(n, t) * i.t.w + k.z * n);
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BLENDING
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BOX_PROJECTION
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            // Deride ışığın altına yayılan kısım: kırmızı en uzağa gider, gölge kenarı sıcak kalır
            half3 DeriIsik(Light l, half3 n, half3 yumusak, half3 V, half gecirgen)
            {
                half3 L = l.direction; half golge = l.distanceAttenuation * l.shadowAttenuation, sert = saturate(dot(n, L));
                half3 yay = half3(.42h, .16h, .08h), d = saturate((dot(yumusak, L) + yay) / ((1 + yay) * (1 + yay)));
                half arka = pow(saturate(dot(V, -normalize(L + n * .35h))), 3) * gecirgen;
                return l.color * (golge * max(d - sert, 0) + golge * arka * half3(1.0h, .22h, .09h) * 1.6h);
            }
            half4 f(Y i) : SV_Target
            {
                half4 m = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, i.uv);
                half3 renk = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb * _BaseColor.rgb;
                half yag = _Yag * m.b * _Deri; renk = lerp(renk, half3(.021h, .015h, .010h), yag);
                half3 n = Yon(i, _BumpScale), yumusak = normalize(lerp(n, normalize(i.n), .65h)), V = GetWorldSpaceNormalizeViewDir(i.ws);

                InputData d = (InputData)0; d.positionWS = i.ws; d.positionCS = i.cs; d.normalWS = n; d.viewDirectionWS = V; d.shadowCoord = TransformWorldToShadowCoord(i.ws);
                d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); d.bakedGI = SampleSH(yumusak); d.shadowMask = 1;
                SurfaceData s = (SurfaceData)0; s.albedo = renk; s.metallic = m.g * (1 - _Deri); s.smoothness = saturate(m.r * _Puruz + yag * .25h); s.occlusion = 1; s.alpha = 1; s.normalTS = half3(0, 0, 1);
                half4 c = UniversalFragmentPBR(d, s);

                if (_Deri > .5h)
                {
                    AmbientOcclusionFactor ao = GetScreenSpaceAmbientOcclusion(d.normalizedScreenSpaceUV);
                    half3 alt = DeriIsik(GetMainLight(d.shadowCoord), n, yumusak, V, m.g) * ao.directAmbientOcclusion;
                    #if defined(_ADDITIONAL_LIGHTS)
                    InputData inputData = d; uint say = GetAdditionalLightsCount();
                    LIGHT_LOOP_BEGIN(say)
                        // namlu alevi gibi çok yakın ve güçlü ışık deriyi kor gibi göstermesin
                        Light yakin = GetAdditionalLight(lightIndex, i.ws); half3 isik = yakin.color * yakin.distanceAttenuation; yakin.color = isik / (1 + Max3(isik.r, isik.g, isik.b)); yakin.distanceAttenuation = 1;
                        alt += DeriIsik(yakin, n, yumusak, V, m.g) * .5h;
                    LIGHT_LOOP_END
                    #endif
                    c.rgb += alt * renk;
                }
                return half4(c.rgb, 1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            half4 f(Y i) : SV_Target { return i.cs.z; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthNormals" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            half4 f(Y i) : SV_Target { return half4(Yon(i, _BumpScale), 0); }
            ENDHLSL
        }
    }
}
