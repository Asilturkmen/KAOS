// Ağaç yaprağı, gövde ve uzak ağaç kartı. Köşe rengi: R rüzgar, G gölge. Toplu çizim (instancing) için.
// Gece en yakın sokak lambaları köşe başına hesapla aydınlatır (_KaosLamba, Features/GeceGunduz).
Shader "Kaos/KampusYaprak"
{
    Properties
    {
        _BaseMap("Doku", 2D) = "white" {} _BaseColor("Renk", Color) = (1,1,1,1) _Cutoff("Kesme", Range(0,1)) = 0.4
        _Ruzgar("Ruzgar", Float) = 1 _Isik("Icinden gecen isik", Range(0,1)) = 0.35 _Cesit("Renk cesitliligi", Range(0,1)) = 0.5 _Yan("Yandan gorunen karti gizle", Range(0,1)) = 0
        _NR("Kabuk kabartmasi (RG egim, B puruz)", 2D) = "gray" {} _Kabartma("Kabartma gucu", Range(0,2)) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Yuz", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType"="TransparentCutout" "RenderPipeline"="UniversalPipeline" "Queue"="AlphaTest" }
        Cull [_Cull]
        HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #pragma instancing_options assumeuniformscaling
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST; half4 _BaseColor; half _Cutoff, _Ruzgar, _Isik, _Cesit, _Yan, _Cull, _Kabartma;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        float4 _KaosLamba[8], _KaosLambaRenk[8]; // yer, 1 / menzil kare; renk, 1 ise ışık aşağı bakar
        struct G { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; half4 c : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        float3 Yer(float3 p, half s, out float3 kok)
        {
            kok = float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23); float3 w = TransformObjectToWorld(p); float f = dot(kok.xz, float2(.13, .17)), t = _Time.y;
            float d = sin(t * 1.1 + f) * .6 + sin(t * 2.3 + f * 1.7 + w.y * .5) * .4; float k = sin(t * 5.1 + w.x * 1.9 + w.z * 1.3) * .3;
            w.xz += float2(.9, .45) * (d + k) * s * _Ruzgar * .13; w.y += k * s * _Ruzgar * .03; return w;
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            AlphaToMask On
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fog
            #include "../../Gorunum/Shaders/KaosOrtak.hlsl"
            TEXTURE2D(_NR);
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float4 ws : TEXCOORD1; half3 n : TEXCOORD2; half4 k : TEXCOORD3; half3 lamba : TEXCOORD4; };
            half3 Lambalar(float3 w, float3 n)
            {
                float3 r = 0;
                if (_KaosGece > .01) for (int j = 0; j < 8; j++)
                {
                    float3 b = _KaosLamba[j].xyz - w; float q = max(dot(b, b), .25), k = saturate(1 - q * q * _KaosLamba[j].w * _KaosLamba[j].w); b *= rsqrt(q);
                    r += _KaosLambaRenk[j].rgb * (k * k / q * (.35 + .65 * saturate(dot(n, b))) * lerp(1, saturate(b.y * 4 + .2), _KaosLambaRenk[j].a));
                }
                return min(r, 3);
            }
            Y v(G i)
            {
                UNITY_SETUP_INSTANCE_ID(i); Y o; float3 kok; o.ws.xyz = Yer(i.p.xyz, i.c.r, kok); o.cs = TransformWorldToHClip(o.ws.xyz); o.ws.w = ComputeFogFactor(o.cs.z); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n);
                half c = frac(sin(dot(floor(kok.xz * 4), float2(12.9898, 78.233))) * 43758.5453) - .5; o.k = half4(1 + half3(.22, .10, -.10) * c * _Cesit + frac(c * 7.3) * .12 * _Cesit - .06 * _Cesit, i.c.g); o.lamba = Lambalar(o.ws.xyz, o.n) * lerp(.5, 1, i.c.g); return o;
            }
            half4 f(Y i) : SV_Target
            {
                half4 t = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv) * _BaseColor; half3 V = GetWorldSpaceNormalizeViewDir(i.ws.xyz);
                half yan = abs(dot(normalize(cross(ddy(i.ws.xyz), ddx(i.ws.xyz))), V)); half al = t.a * lerp(1, smoothstep(.04, .24, yan), _Yan); al = _Cutoff > .01h ? saturate((al - _Cutoff) / max(fwidth(al), .02h) + .5h) : 1; clip(al - .02h);   // tam yandan görünen yaprak kartı bıçak gibi durmasın
                half3 a = t.rgb * i.k.rgb; half gri = dot(a, half3(.3h, .59h, .11h)); a = lerp(gri.xxx, a, .78h) * half3(.40h, .50h, .33h);   // Akdeniz yeşili: koyu ve biraz tozlu
                half3 n = normalize(i.n);
                if (_Kabartma > .01h)
                {
                    a = t.rgb * lerp(.85h, 1.1h, i.k.r - .5h);
                    float3 dx = ddx(i.ws.xyz), dy = ddy(i.ws.xyz); float2 ux = ddx(i.uv), uy = ddy(i.uv); float3 cx = cross(dy, n), cy = cross(n, dx), T = cx * ux.x + cy * uy.x, B = cx * ux.y + cy * uy.y; float m = max(dot(T, T), dot(B, B));
                    if (m > 1e-14) { half2 q = (SAMPLE_TEXTURE2D(_NR, sampler_BaseMap, i.uv).rg * 2 - 1) * _Kabartma; n = normalize((T * q.x + B * q.y) * rsqrt(m) + n); }
                }
                Light l = KaosGunes(i.ws.xyz); half nl = saturate((dot(n, l.direction) + .3) / 1.3), g = i.k.w;
                half ic = pow(saturate(dot(-V, normalize(l.direction + n * .35))), 4) * _Isik * 1.3h * (1 - _Kabartma * .9h); half3 r = a * (l.color * l.shadowAttenuation * (nl * lerp(.7, 1, g) + ic) + SampleSH(n) * g * 1.75h + i.lamba);
                return half4(MixFog(r, i.ws.w), al);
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
            float3 _LightDirection, _LightPosition; struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; };
            Y v(G i)
            {
                UNITY_SETUP_INSTANCE_ID(i); Y o; float3 kok, w = Yer(i.p.xyz, i.c.r, kok), n = TransformObjectToWorldNormal(i.n);
                #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 L = normalize(_LightPosition - w);
                #else
                float3 L = _LightDirection;
                #endif
                o.cs = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(w, L, L))); o.uv = i.uv; return o;
            }
            half4 f(Y i) : SV_Target { clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff); return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; };
            Y v(G i) { UNITY_SETUP_INSTANCE_ID(i); Y o; float3 kok; o.cs = TransformWorldToHClip(Yer(i.p.xyz, i.c.r, kok)); o.uv = i.uv; return o; }
            half4 f(Y i) : SV_Target { clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff); return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthNormals" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; half3 n : TEXCOORD1; };
            Y v(G i) { UNITY_SETUP_INSTANCE_ID(i); Y o; float3 kok; o.cs = TransformWorldToHClip(Yer(i.p.xyz, i.c.r, kok)); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); return o; }
            half4 f(Y i) : SV_Target { clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff); return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
}
