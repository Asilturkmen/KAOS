// Yol, parke, çatı, saha: dünya koordinatından eskime, leke, çatlak ve parlaklık. Özellik adları URP/Lit ile aynıdır, malzeme
// Lit'ten buraya çevrilince değerleri korunur. Tür: 0 genel, 1 asfalt, 2 parke ve taş, 3 çatı, 4 saha, 5 boya (yol çizgisi, bordür)
Shader "Kaos/Yuzey"
{
    Properties
    {
        [MainTexture] _BaseMap("Doku", 2D) = "white" {} [MainColor] _BaseColor("Renk", Color) = (1,1,1,1)
        _BumpMap("Kabartma (RG egim, B puruz; dogrusal)", 2D) = "gray" {} _BumpScale("Kabartma gucu", Float) = 1
        _Smoothness("Parlaklik", Range(0,1)) = .2 _Metallic("Metal", Range(0,1)) = 0
        _Tur("Tur", Float) = 0 _Eskime("Eskime", Range(0,2)) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST, _BaseColor; float _BumpScale, _Smoothness, _Metallic, _Tur, _Eskime;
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
            #include "KaosOrtak.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);
            struct G { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half fog : TEXCOORD3; };
            Y v(G i) { UNITY_SETUP_INSTANCE_ID(i); Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); o.n = TransformObjectToWorldNormal(i.n); o.fog = ComputeFogFactor(o.cs.z); return o; }
            half4 G4(float2 u) { return SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, u); }
            half4 f(Y i, bool on : SV_IsFrontFace) : SV_Target
            {
                half3 n0 = normalize(i.n), n = n0; if (!on) n = n0 = -n0; float2 u = i.uv; int tur = (int)(_Tur + .5); float2 w = i.ws.xz; bool dik = abs(n0.y) < .55h; if (dik) w = float2(dot(i.ws.xz, normalize(float2(-n0.z, n0.x))), i.ws.y);
                half3 a = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, u).rgb;
                half4 genis = G4(w * .0137), orta = G4(w * .071 + .31); half e = _Eskime, leke = genis.r * .62h + orta.r * .38h, parlak = _Smoothness;
                if (tur == 1)   // aynı dokunun döndürülmüş ikinci katı döşeme izini siler
                {
                    half3 a2 = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, float2(u.x * .43 - u.y * .31, u.x * .31 + u.y * .43) + .5).rgb; a = lerp(a, a2, smoothstep(.35h, .65h, orta.r));
                }
                half isikli = dot(a, half3(.3h, .59h, .11h));
                float3 dx = ddx(i.ws), dy = ddy(i.ws); float2 ux = ddx(u), uy = ddy(u); float3 cx = cross(dy, n0), cy = cross(n0, dx), T = cx * ux.x + cy * uy.x, B = cx * ux.y + cy * uy.y; float m = max(dot(T, T), dot(B, B));
                half puruz = .5h; half3 nr = SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, u).rgb;
                if (tur == 1) { float2 u2 = float2(u.x * .43 - u.y * .31, u.x * .31 + u.y * .43) + .5; nr = lerp(nr, SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, u2).rgb, smoothstep(.35h, .65h, orta.r)); }
                puruz = nr.b; if (m > 1e-12 && _BumpScale > .001) { half2 t = (nr.rg * 2 - 1) * _BumpScale; float s = rsqrt(m); n = normalize(T * s * t.x + B * s * t.y + n0); }
                a *= _BaseColor.rgb;
                parlak = saturate(parlak + (.62h - puruz) * .75h);   // taranmış pürüz parlaklığı noktadan noktaya değiştirir
                half yakin = saturate(1.4 - length(i.ws - _WorldSpaceCameraPos) * .018);
                if (tur == 1)
                {
                    half cat = G4(w * .083).g * smoothstep(.46h, .62h, genis.r) * e, yag = G4(w * .061 + .17).b * smoothstep(.40h, .62h, G4(w * .0231 + .6).r) * e;
                    a *= lerp(1, lerp(.74h, 1.26h, leke), .75h * e); a *= 1 - .62h * cat; a *= 1 - .42h * yag; a = lerp(a, a * half3(1.10h, 1.03h, .93h), smoothstep(.5h, .8h, genis.r) * e);
                    parlak = saturate(parlak + .10h + (isikli - .3h) * .5h + yag * .30h - cat * .2h); n = normalize(lerp(n, n0, yag * .6h));
                }
                else if (tur == 2)
                {
                    half tas = G4(floor(u * 4) * .137).a;   // taştan taşa ton farkı
                    a *= lerp(1, lerp(.80h, 1.16h, leke), .8h * e) * (1 + (tas - .5h) * .10h * e); half derz = saturate((.42h - isikli) * 3); a = lerp(a, half3(.20h, .19h, .15h) * (.6h + isikli), derz * .35h * e);
                    half yosun = smoothstep(.62h, .88h, orta.r) * smoothstep(.35h, .7h, genis.r); a = lerp(a, a * half3(.72h, .78h, .58h), yosun * .55h * e); parlak = saturate(parlak + .08h + (isikli - .45h) * .35h - derz * .15h);
                }
                else if (tur == 3)
                {
                    half iz = G4(float2(w.x * .9, w.y * .05) * .35).r; a *= lerp(1, lerp(.70h, 1.18h, leke), .85h * e); a = lerp(a, half3(.17h, .17h, .14h), smoothstep(.60h, .86h, orta.r) * .45h * e); a = lerp(a, a * half3(1.1h, 1.0h, .86h), iz * .4h * e); parlak *= .8h + leke * .4h;
                }
                else if (tur == 4) { a *= lerp(1, lerp(.80h, 1.14h, leke), .8h * e) * (1 + (G4(w * .9).a - .5h) * .22h * yakin); }
                else if (tur == 5) { half as = smoothstep(.52h, .74h, G4(w * .37).a * .55h + orta.r * .55h) * e; a = lerp(a, a * .52h, as * .75h); a *= lerp(1, lerp(.80h, 1.06h, leke), e); }
                else { a *= lerp(1, lerp(.84h, 1.10h, leke), .7h * e); }
                a *= 1 + (G4(w * 1.7).a - .5h) * .10h * yakin * e;
                float yer = KaosArazi(i.ws.xz); half ac = KaosAciklik(i.ws, n0, yer); a *= lerp(.82h, 1, ac);
                if (dik) { half kir = saturate(1 - (i.ws.y - yer) / 1.1) * e; a = lerp(a, a * half3(.62h, .56h, .47h), kir * kir * (.4h + orta.r * .8h)); }
                half3 r = KaosIsikla(i.ws, i.cs, n, a, parlak, _Metallic, 1, ac, KaosSeken(n, i.ws.y - yer, ac) * step(n0.y, .8h));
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
