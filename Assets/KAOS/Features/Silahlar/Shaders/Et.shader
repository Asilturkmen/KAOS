// Kesik yüzeyi. uv ortadan kenara: kemik, et, yağ ve deri. Islak parlar.
Shader "Kaos/Et"
{
    Properties { _Kemik("Kemik yaricapi", Range(0,.5)) = .24 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #pragma target 3.5
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float _Kemik;
        CBUFFER_END
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Cull Off
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct G { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; };
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; };
            Y v(G i) { Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); return o; }
            float K(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x); }
            float Gur(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(K(i), K(i + float2(1, 0)), f.x), lerp(K(i + float2(0, 1)), K(i + 1), f.x), f.y); }
            half4 f(Y i, bool on : SV_IsFrontFace) : SV_Target
            {
                float2 q = i.uv * 2 - 1; float a = atan2(q.y, q.x), g = Gur(i.uv * 26), g2 = Gur(i.uv * 70 + 9), r = length(q) + (Gur(float2(a * 3, 2)) - .5) * .10;
                half lif = .75 + .5 * Gur(float2(a * 14, r * 5)); half3 et = lerp(half3(.30h, .012h, .010h), half3(.52h, .045h, .035h), g) * lif, yag = half3(.66h, .42h, .20h), deri = half3(.42h, .16h, .11h), kemik = lerp(half3(.72h, .60h, .44h), half3(.24h, .03h, .02h), smoothstep(.55, .25, r / max(_Kemik, .01)));
                half3 c = lerp(kemik, et, smoothstep(_Kemik - .02, _Kemik + .03, r)); c = lerp(c, yag * (.6 + .5 * g2), smoothstep(.84, .90, r) * .75); c = lerp(c, deri, smoothstep(.95, .99, r)); c = lerp(c, half3(.22h, .004h, .004h), smoothstep(.52, .75, g * .6 + g2 * .4) * .8);
                half3 n = normalize(i.n) * (on ? 1 : -1), V = GetWorldSpaceNormalizeViewDir(i.ws); n = normalize(n + (half3(g, g2, Gur(i.uv * 40 + 3)) - .5h) * .7h);
                Light l = GetMainLight(TransformWorldToShadowCoord(i.ws)); half3 isik = l.color * (saturate(dot(n, l.direction)) * l.shadowAttenuation) + SampleSH(n);
                half par = pow(saturate(dot(n, normalize(l.direction + V))), 90) * l.shadowAttenuation, fr = pow(1 - saturate(dot(n, V)), 4);
                return half4(c * isik + l.color * par * 1.1h + SampleSH(reflect(-V, n)) * (.05h + .3h * fr), 1);
            }
            ENDHLSL
        }
        Pass { Tags { "LightMode"="ShadowCaster" } ColorMask 0 Cull Off
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #define KAOS_GOLGE
            #include "../../Gorunum/Shaders/KaosGecisler.hlsl"
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthOnly" } ColorMask R Cull Off
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #include "../../Gorunum/Shaders/KaosGecisler.hlsl"
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthNormals" } Cull Off
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #define KAOS_NORMAL
            #include "../../Gorunum/Shaders/KaosGecisler.hlsl"
            ENDHLSL }
    }
}
