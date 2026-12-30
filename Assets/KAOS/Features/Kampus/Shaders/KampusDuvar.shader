// Bina duvarı: palet dokusu + dünya koordinatıyla döşenen sıva ayrıntısı (Siva.png: RG eğim, B ince ton, A leke / yağmur izi).
// Kir binanın kendi tabanından başlar (KaosArazi), dar ve ağaçlı yerde duvar koyulaşır (KaosAciklik). Işık: Gorunum/KaosOrtak.hlsl
Shader "Kaos/KampusDuvar"
{
    Properties
    {
        _BaseMap("Palet", 2D) = "white" {}
        _Siva("Siva", 2D) = "gray" {}
        _Ayrinti("Siva gucu", Range(0,1)) = 1
        _Ortam("Golge aydinligi", Range(0.5,2)) = 1.25
        _Bayrak("Bayrak: ruzgarda dalgalan", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST, _Siva_ST; half _Ayrinti, _Ortam, _Bayrak;
        CBUFFER_END
        // Bayrağın dalgası: renk, gölge ve derinlik geçişleri aynı köşeyi kullanır
        float3 Dalga(float3 p)
        {
            if (_Bayrak > .5h && p.y > 6.7 && p.z > .09) { float t = saturate(p.z / 2.4), z = _Time.y + dot(UNITY_MATRIX_M._m03_m23, float2(.37, .21)); p.x += (sin(t * 7 - z * 5.2) * .17 + sin(t * 13 - z * 8.1 + p.y * 1.7) * .05) * pow(t, .7); p.y -= t * t * .12 * (1 + sin(z * 1.7)); }
            return p;
        }
        #define KAOS_KOSE(p) Dalga(p)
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
            #include "../../Gorunum/Shaders/KaosOrtak.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_Siva); SAMPLER(sampler_Siva);
            struct G { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half fog : TEXCOORD3; };
            Y v(G i)
            {
                UNITY_SETUP_INSTANCE_ID(i);
                i.p.xyz = Dalga(i.p.xyz);
                Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); o.fog = ComputeFogFactor(o.cs.z); return o; }
            half4 G4(float2 u) { return SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, u); }
            half4 f(Y i) : SV_Target
            {
                half3 n = normalize(i.n), a = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb; bool dik = abs(n.y) < .6h; half g = _Ayrinti;
                half3 T = dik ? normalize(half3(-n.z, 0, n.x)) : half3(1, 0, 0), B = dik ? half3(0, 1, 0) : half3(0, 0, 1);
                float2 m = float2(dot(i.ws, (float3)T), dot(i.ws, (float3)B)); half4 s = SAMPLE_TEXTURE2D(_Siva, sampler_Siva, m * .55);
                half iri = SAMPLE_TEXTURE2D(_Siva, sampler_Siva, m * .043).a, iz = SAMPLE_TEXTURE2D(_Siva, sampler_Siva, float2(m.x * .21, m.y * .017)).a, buyuk = G4(m * .021).r;
                float yer = KaosArazi(i.ws.xz), yuk = i.ws.y - yer; half ac = KaosAciklik(i.ws, n, yer), beyaz = smoothstep(.55h, .85h, min(a.r, min(a.g, a.b)));
                a = lerp(a, a * a * half3(.93h, .905h, .86h), beyaz * .42h * g); half uzak = saturate(1.25 - length(i.ws - _WorldSpaceCameraPos) * .006);   // kir yakında okunur, uzaktan bina kendi renginde kalır
   // yıllanmış boya: saf beyaz kalmaz, leke ve gölge okunur
                half t = 1 + (s.b - .5h) * .20h * g; t *= 1 - .07h * g * saturate((iri - .38h) * 2.2h); t *= lerp(1, lerp(.93h, 1.05h, buyuk), g);
                if (dik)
                {
                    t *= 1 - .15h * uzak * g * saturate((iz - .44h) * 3.0h) * (.45h + .55h * buyuk);   // yağmur izi
                    half sicra = saturate(1 - yuk / (.55 + iri * 1.5)), nem = saturate(1 - yuk / 3.2); a = lerp(a, a * half3(.60h, .53h, .43h), sicra * (.35h + iri * .75h) * g); a *= 1 - .10h * nem * g;
                    // kat derzi ve genleşme derzi: geniş duvara ölçek verir. Uzakta incelip kaybolur, titremez.
                    float ky = abs(frac((yuk - .42) / 3.3) - .5) * 3.3 - (1.65 - .016), kx = abs(frac(m.x / 6.4) - .5) * 6.4 - (3.2 - .014); float2 en = max(fwidth(m) * .75, .004);
                    half derz = saturate(ky / en.y + .5) * step(2.6, yuk); derz = max(derz, saturate(kx / en.x + .5) * .8h) * saturate(.05 / max(en.x, en.y)); t *= 1 - .34h * derz * step(.9h, g);
                    a *= 1 - .30h * g * G4(m * .19).g * smoothstep(.60h, .8h, buyuk);   // sıva çatlağı
                }
                else if (n.y > .6h) { a = lerp(a, half3(.33h, .31h, .27h), smoothstep(.45h, .8h, buyuk * .6h + iri * .5h) * .45h * g); }   // üst yüzde toz ve is
                a *= t; a *= lerp(.88h, 1, ac); half3 ns = normalize(n + (T * (s.r - .5h) + B * (s.g - .5h)) * .34h * g);
                half3 r = KaosIsikla(i.ws, i.cs, ns, a, .14h + .10h * s.b, 0, 1, ac, KaosSeken(ns, yuk, ac));
                return half4(MixFog(r, i.fog), 1);
            }
            ENDHLSL
        }
        Pass { Tags { "LightMode"="ShadowCaster" } ColorMask 0
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #define KAOS_GOLGE
            #include "../../Gorunum/Shaders/KaosGecisler.hlsl"
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #include "../../Gorunum/Shaders/KaosGecisler.hlsl"
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthNormals" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #define KAOS_NORMAL
            #include "../../Gorunum/Shaders/KaosGecisler.hlsl"
            ENDHLSL }
    }
}
