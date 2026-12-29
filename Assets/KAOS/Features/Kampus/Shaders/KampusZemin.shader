// Kampüs toprağı: kontrol dokusuna göre çim / kuru ot / kırmızı toprak / açık toprak karışımı. Dünya koordinatıyla döşenir. Farlar ve sokak lambaları da aydınlatır.
Shader "Kaos/KampusZemin"
{
    Properties
    {
        _Kontrol("Kontrol (R cim, G kuru ot, B kirmizi toprak, A acik toprak)", 2D) = "red" {}
        _Alan("Kontrol alani (x0, z0, genislik, yukseklik)", Vector) = (0, 0, 1, 1)
        _A("Cim", 2D) = "white" {} _B("Kuru ot", 2D) = "white" {} _C("Kirmizi toprak", 2D) = "white" {} _D("Acik toprak", 2D) = "white" {}
        _AN("Cim kabartma", 2D) = "gray" {} _BN("Kuru ot kabartma", 2D) = "gray" {} _CN("Kirmizi toprak kabartma", 2D) = "gray" {} _DN("Acik toprak kabartma", 2D) = "gray" {}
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
            #include "../../Gorunum/Shaders/KaosZemin.hlsl"
            TEXTURE2D(_AN); TEXTURE2D(_BN); TEXTURE2D(_CN); TEXTURE2D(_DN);
            struct G { float4 p : POSITION; }; struct Y { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float fog : TEXCOORD1; };
            Y v(G i) { Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.fog = ComputeFogFactor(o.cs.z); return o; }
            half4 f(Y i) : SV_Target
            {
                float2 w = i.ws.xz, u = w * _Olcek; half4 k = SAMPLE_TEXTURE2D(_Kontrol, sampler_Kontrol, (w - _Alan.xy) / _Alan.zw);
                half4 g1 = SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, w * .0093), g2 = SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, w * .052 + .4), g3 = SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, w * .77);
                half sec = smoothstep(.36h, .64h, g2.r); half3 a = KaosDoku(TEXTURE2D_ARGS(_A, sampler_A), u, sec), b = KaosDoku(TEXTURE2D_ARGS(_B, sampler_A), u, sec), c = KaosDoku(TEXTURE2D_ARGS(_C, sampler_A), u, sec), d = KaosDoku(TEXTURE2D_ARGS(_D, sampler_A), u, sec);
                a = KaosCimRengi(a, g1, g2); k = KaosPay(k, g1, g2);
                // doku parlaklığıyla sertleştirilmiş geçiş: ot toprağın içine tek tek girer
                half4 h = half4(a.g, b.g, c.r, d.r) * .5 + k * 1.6; h = saturate(h - max(max(h.x, h.y), max(h.z, h.w)) + .32) * step(.02, k); h /= max(dot(h, 1), 1e-3);
                half3 r = a * h.x + b * h.y + c * h.z + d * h.w; r *= lerp(.80h, 1.14h, g1.r); r *= 1 + (g3.a - .5h) * .16h;
                half ac = KaosDunya(w).r; r *= lerp(.80h, 1, ac); ac = lerp(.42h, 1, ac);
                float2 e = float2(.021, 0); half3 n = KaosAraziNormali(w); half y0 = g3.a; float2 uh = w * .77;
                n = normalize(n + half3(y0 - SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, uh + e.xy).a, 0, y0 - SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, uh + e.yx).a) * .55h * saturate(1.2 - length(i.ws - _WorldSpaceCameraPos) * .04));
                float yk = length(i.ws - _WorldSpaceCameraPos); half parlak = .10h;
                [branch] if (yk < 70)
                {   // yalnız baskın yüzeyin kabartması okunur
                    float2 dx = ddx(u), dy = ddy(u); half3 nr; half en = max(max(h.x, h.y), max(h.z, h.w));
                    if (en == h.x) nr = SAMPLE_TEXTURE2D_GRAD(_AN, sampler_A, u, dx, dy).rgb; else if (en == h.y) nr = SAMPLE_TEXTURE2D_GRAD(_BN, sampler_A, u, dx, dy).rgb; else if (en == h.z) nr = SAMPLE_TEXTURE2D_GRAD(_CN, sampler_A, u, dx, dy).rgb; else nr = SAMPLE_TEXTURE2D_GRAD(_DN, sampler_A, u, dx, dy).rgb;
                    half guc = saturate(1.3 - yk / 55) * 1.1h; n = normalize(n + half3(nr.r * 2 - 1, 0, nr.g * 2 - 1) * guc); parlak = lerp(.10h, saturate(1 - nr.b) * .5h, guc);
                }
                half3 isik = KaosIsikla(i.ws, i.cs, n, r, parlak, 0, 1, ac, 0);
                return half4(MixFog(isik, i.fog), 1);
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
            #include "../../Gorunum/Shaders/KaosOrtak.hlsl"
            struct Y { float4 cs : SV_POSITION; float2 w : TEXCOORD0; };
            Y v(float4 p : POSITION) { Y o; float3 ws = TransformObjectToWorld(p.xyz); o.w = ws.xz; o.cs = TransformWorldToHClip(ws); return o; }
            half4 f(Y i) : SV_Target { return half4(KaosAraziNormali(i.w), 0); }
            ENDHLSL
        }
    }
}
