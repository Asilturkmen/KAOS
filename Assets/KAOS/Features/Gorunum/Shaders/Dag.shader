// Sınır dağları. Halka dokusu (Daglar.png) genel rengi, dünya koordinatından üç yönlü döşenen kaya yakındaki ayrıntıyı verir.
// DagMaske: R kar, G bitki, B moloz, A açıklık. DagDetay: R kar, G moloz, B maki (0,5 nötr).
Shader "Kaos/Dag"
{
    Properties
    {
        _BaseMap("Halka rengi", 2D) = "gray" {} _Maske("Maske", 2D) = "black" {} [Normal] _BumpMap("Halka normali", 2D) = "bump" {}
        _Kaya("Kaya", 2D) = "gray" {} [Normal] _KayaN("Kaya normali", 2D) = "bump" {} _Detay("Kar, moloz, maki", 2D) = "gray" {}
        _Ot("Etek otu", 2D) = "gray" {} _Toprak("Etek topragi", 2D) = "gray" {}
        _KayaBoy("Kaya dosemesi (m)", Float) = 24 _DetayBoy("Ayrinti dosemesi (m)", Float) = 9 _Guc("Halka normali gucu", Range(0,2)) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #pragma target 3.5
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST; float _KayaBoy, _DetayBoy, _Guc;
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
            #pragma multi_compile_fog
            #include "KaosOrtak.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_Maske); TEXTURE2D(_BumpMap); TEXTURE2D(_Kaya); SAMPLER(sampler_Kaya); TEXTURE2D(_KayaN); TEXTURE2D(_Detay); TEXTURE2D(_Ot); TEXTURE2D(_Toprak);
            struct G { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; };
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half fog : TEXCOORD3; };
            Y v(G i) { Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); o.fog = ComputeFogFactor(o.cs.z); return o; }
            half4 Uc(TEXTURE2D_PARAM(d, s), float3 p, half3 b) { return SAMPLE_TEXTURE2D(d, s, p.zy) * b.x + SAMPLE_TEXTURE2D(d, s, p.xz) * b.y + SAMPLE_TEXTURE2D(d, s, p.xy) * b.z; }
            half4 f(Y i) : SV_Target
            {
                half3 n0 = normalize(i.n), n = n0; half4 m = SAMPLE_TEXTURE2D(_Maske, sampler_BaseMap, i.uv); half3 a = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb;
                float3 dx = ddx(i.ws), dy = ddy(i.ws); float2 ux = ddx(i.uv), uy = ddy(i.uv); ux.x -= round(ux.x); uy.x -= round(uy.x); float3 cx = cross(dy, n0), cy = cross(n0, dx), T = cx * ux.x + cy * uy.x, B = cx * ux.y + cy * uy.y; float g = max(dot(T, T), dot(B, B));
                if (g > 1e-20) { half3 t = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BaseMap, i.uv), _Guc); T *= rsqrt(max(dot(T, T), 1e-20)); B *= rsqrt(max(dot(B, B), 1e-20)); n = normalize(T * t.x + B * t.y + n0 * max(t.z, .2h)); }
                half3 b = pow(abs(n0), 4); b /= b.x + b.y + b.z; float uz = length(i.ws - _WorldSpaceCameraPos); half yk = saturate(1.25 - uz / 900), ort = saturate(1.3 - uz / 2600);
                float3 p = i.ws / _KayaBoy; half kaya = saturate(1 - m.r - m.g * .85h - m.b * .7h);
                half3 k1 = Uc(TEXTURE2D_ARGS(_Kaya, sampler_Kaya), p, b).rgb, k2 = Uc(TEXTURE2D_ARGS(_Kaya, sampler_Kaya), p * .19 + .3, b).rgb; half l1 = dot(k1, half3(.3h, .59h, .11h)), l2 = dot(k2, half3(.3h, .59h, .11h));
                half ton = lerp(1, l2 / .42h, .75h * ort) * lerp(1, l1 / .42h, .65h * yk); a *= lerp(1, clamp(ton, .45h, 1.8h), kaya * .9h + .1h);
                half3 de = Uc(TEXTURE2D_ARGS(_Detay, sampler_Kaya), i.ws / _DetayBoy, b).rgb; half dt = dot(de - .5h, half3(m.r * .35h, m.b, m.g * 1.2h)); a *= 1 + dt * 1.3h * yk;
                half dip = saturate(1.35 - uz / 260);   // yakında halkanın yayvan dokusu yetmez: ot, toprak ve kaya kendi çözünürlüğünde gelir
                [branch] if (dip > .01h)
                {
                    half3 ot = SAMPLE_TEXTURE2D(_Ot, sampler_Kaya, i.ws.xz * .21).rgb * half3(.70h, .80h, .60h), to = Uc(TEXTURE2D_ARGS(_Toprak, sampler_Kaya), i.ws * .19, b).rgb; half4 gu = SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, i.ws.xz * .021);
                    half yes = smoothstep(.25h, .6h, m.g + (gu.r - .5h) * .7h) * saturate(n0.y * 2.2h - .7h); half3 yk2 = lerp(lerp(k1 * .85h, to, saturate(m.b + m.g * .8h + (gu.b - .2h) * .4h)), ot, yes); a = lerp(a, yk2 * lerp(.8h, 1.15h, gu.r), dip * .85h);
                }
                half3 nk = UnpackNormalScale(SAMPLE_TEXTURE2D(_KayaN, sampler_Kaya, b.y > .5h ? p.xz : b.x > b.z ? p.zy : p.xy), 1.0h * yk + .001h); half3 tk = b.y > .5h ? half3(nk.x, 0, nk.y) : b.x > b.z ? half3(0, nk.y, nk.x) : half3(nk.x, nk.y, 0); n = normalize(n + tk * kaya * yk);
                // orta mesafe: aynı kabartma iri ölçekte, kaya yüzünü keskin gölgelere böler
                float3 pb = p * .115 + .27; half3 nb = UnpackNormalScale(SAMPLE_TEXTURE2D(_KayaN, sampler_Kaya, b.x > b.z ? pb.zy : pb.xy), 1.5h), tb = b.x > b.z ? half3(0, nb.y, nb.x) : half3(nb.x, nb.y, 0); n = normalize(n + tb * (kaya * .9h + .25h) * ort);
                half3 kb = Uc(TEXTURE2D_ARGS(_Kaya, sampler_Kaya), p * .052 + .6, b).rgb; a *= lerp(1, clamp(dot(kb, half3(.3h, .59h, .11h)) / .42h, .55h, 1.5h), (kaya * .7h + .2h) * ort);
                half3 r = KaosIsikla(i.ws, i.cs, n, a, .08h + .12h * m.r, 0, 1, m.a, _MainLightColor.rgb * a * .05h * m.a);
                return half4(MixFog(r, i.fog), 1);
            }
            ENDHLSL
        }
        Pass { Tags { "LightMode"="ShadowCaster" } ColorMask 0
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #define KAOS_GOLGE
            #include "KaosGecisler.hlsl"
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #include "KaosGecisler.hlsl"
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthNormals" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #define KAOS_NORMAL
            #include "KaosGecisler.hlsl"
            ENDHLSL }
    }
}
