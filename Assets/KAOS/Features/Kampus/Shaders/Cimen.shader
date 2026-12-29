// Yakındaki ot kümeleri. Rengini altındaki topraktan alır (KaosZemin), uzaklaştıkça yere gömülerek biter: nerede bittiği seçilmez.
Shader "Kaos/Cimen"
{
    Properties
    {
        _BaseMap("Yaprak dokusu", 2D) = "white" {} _Cutoff("Kesme", Range(0,1)) = .4 _Ruzgar("Ruzgar", Float) = 1 _Uzaklik("Bitis (m)", Float) = 40
        _Kontrol("Kontrol", 2D) = "red" {} _Alan("Kontrol alani", Vector) = (0,0,1,1) _A("Cim", 2D) = "white" {} _B("Kuru ot", 2D) = "white" {} _Olcek("Doseme (1/m)", Float) = .25
    }
    SubShader
    {
        Tags { "RenderType"="TransparentCutout" "RenderPipeline"="UniversalPipeline" "Queue"="AlphaTest+10" }
        Cull Off
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            AlphaToMask On
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST, _Alan; float _Cutoff, _Ruzgar, _Uzaklik, _Olcek;
            CBUFFER_END
            #include "../../Gorunum/Shaders/KaosZemin.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            struct G { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; half4 c : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half4 renk : TEXCOORD3; };
            Y v(G i)
            {
                UNITY_SETUP_INSTANCE_ID(i); Y o; float3 kok = float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23), w = TransformObjectToWorld(i.p.xyz); half uc = saturate(i.c.r * 4.5h);
                float zar = frac(sin(dot(kok.xz, float2(12.9898, 78.233))) * 43758.5453), uz = distance(kok, _WorldSpaceCameraPos), kal = 1 - smoothstep(.45 + .35 * zar, .72 + .28 * zar, uz / _Uzaklik);
                w = kok + (w - kok) * float3(1, kal, 1); w.y -= (1 - kal) * .04;
                float t = _Time.y, dalga = sin(dot(kok.xz, float2(.21, .14)) - t * 1.3) * .5 + .5, k = sin(t * 4.3 + w.x * 1.9 + w.z * 1.3); w.xz += float2(.9, .45) * uc * _Ruzgar * (.05 * dalga * dalga + .014 * k) * kal;
                o.ws = w; o.cs = TransformWorldToHClip(w); if (kal < .02) o.cs = float4(0, 0, -2, 1); o.uv = i.uv; o.n = normalize(KaosAraziNormali(kok.xz) + float3(i.n.x, 0, i.n.z) * .35);
                // toprağın buradaki rengi (köşede, bulanık okunur)
                half4 g1 = SAMPLE_TEXTURE2D_LOD(_KaosGurultu, sampler_KaosGurultu, kok.xz * .0093, 0), g2 = SAMPLE_TEXTURE2D_LOD(_KaosGurultu, sampler_KaosGurultu, kok.xz * .052 + .4, 0); half4 pay = KaosPay(SAMPLE_TEXTURE2D_LOD(_Kontrol, sampler_Kontrol, (kok.xz - _Alan.xy) / _Alan.zw, 0), g1, g2);
                half3 a = KaosCimRengi(SAMPLE_TEXTURE2D_LOD(_A, sampler_A, kok.xz * _Olcek, 5).rgb, g1, g2), b = SAMPLE_TEXTURE2D_LOD(_B, sampler_A, kok.xz * _Olcek, 5).rgb; half kuru = saturate(pay.g / max(pay.r + pay.g, .05h));
                o.renk = half4(lerp(a, b, kuru) * lerp(.80h, 1.14h, g1.r) * lerp(.88h, 1.16h, zar), uc); return o;
            }
            half4 f(Y i) : SV_Target
            {
                half4 t = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv); half al = saturate((t.a - _Cutoff) / max(fwidth(t.a), .02h) + .5h); clip(al - .02h); half par = dot(t.rgb, half3(.3h, .59h, .11h));
                half ac = KaosDunya(i.ws.xz).r, uc = i.renk.a; half3 a = i.renk.rgb * lerp(.50h, 1.45h, saturate(par * 3.6h)) * lerp(.52h, 1.25h, uc) * lerp(.72h, 1, ac); half3 n = normalize(i.n), V = GetWorldSpaceNormalizeViewDir(i.ws);
                Light l = KaosGunes(i.ws); half nl = saturate(dot(n, l.direction)), ic = pow(saturate(dot(-V, l.direction)), 4) * .55h * uc;   // güneşe karşı ot ışır
                half3 r = a * (l.color * l.shadowAttenuation * (nl + ic) + SampleSH(n) * lerp(.55h, 1, ac) * lerp(1.0h, 1.5h, uc));
                #if defined(_ADDITIONAL_LIGHTS)
                    InputData inputData = (InputData)0; inputData.positionWS = i.ws; inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); uint say = GetAdditionalLightsCount();
                    LIGHT_LOOP_BEGIN(say)
                        Light e = GetAdditionalLight(lightIndex, i.ws, half4(1, 1, 1, 1)); r += a * e.color * ((saturate(dot(n, e.direction)) * .7h + .15h) * e.distanceAttenuation);
                    LIGHT_LOOP_END
                #endif
                return half4(r, al);
            }
            ENDHLSL
        }
    }
}
