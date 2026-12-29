// Havuz suyu: kıpırdayan yüzey, dipte karo ve ışık ağı (kostik), göğün ve güneşin yansıması, kenarda ince köpük.
Shader "Kaos/Su"
{
    Properties { _BaseMap("Dip karosu", 2D) = "white" {} _BaseColor("Su rengi", Color) = (.10, .42, .52, 1) _Derin("Derinlik (m)", Float) = .8 _Dalga("Dalga", Range(0,2)) = 1 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry+5" }
        HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST, _BaseColor; float _Derin, _Dalga;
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
            #include "KaosOrtak.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            struct G { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct Y { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; };
            Y v(G i) { UNITY_SETUP_INSTANCE_ID(i); Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.n); return o; }
            half Yk(float2 w) { float t = _Time.y; return SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, w * .11 + t * float2(.011, .007)).r * .6h + SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, w * .27 - t * float2(.019, -.013)).r * .4h; }
            half Ag(float2 w) { float t = _Time.y; half a = SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, w * .19 + t * float2(.013, .009)).r, b = SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, w * .19 - t * float2(.011, .015) + .4).r; return pow(saturate(1 - abs(a - b) * 5.5h), 5); }
            half4 f(Y i) : SV_Target
            {
                float2 w = i.ws.xz; half3 V = GetWorldSpaceNormalizeViewDir(i.ws); if (i.n.y < .5h) { half3 c = _BaseColor.rgb; return half4(c * (SampleSH(i.n) + .2h), 1); }
                float e = .06; half y0 = Yk(w); half3 n = normalize(half3((y0 - Yk(w + float2(e, 0))) * 9 * _Dalga, 1, (y0 - Yk(w + float2(0, e))) * 9 * _Dalga));
                float3 kir = -V / max(V.y, .25) * _Derin; float2 dip = w + kir.xz * .75 + n.xz * _Derin * .55; float2 q = abs(frac(dip * 3.3) - .5); half karo = 1 - .35h * smoothstep(.455h, .49h, max(q.x, q.y));
                Light l = KaosGunes(i.ws); half3 gun = l.color * l.shadowAttenuation; half3 taban = half3(.62h, .80h, .84h) * karo * (.92h + .16h * SAMPLE_TEXTURE2D(_KaosGurultu, sampler_KaosGurultu, floor(dip * 3.3) * .137).a);
                half yol = saturate(_Derin / max(V.y, .25h) * .55h); half3 ic = taban * (gun * (.55h + 1.5h * Ag(dip * 1.0)) * saturate(l.direction.y) + SampleSH(half3(0, 1, 0)) * .8h); ic = lerp(ic, _BaseColor.rgb * (gun * .30h * saturate(l.direction.y) + SampleSH(half3(0, 1, 0)) * .8h), yol);
                half fr = .02h + .98h * pow(1 - saturate(dot(n, V)), 5); half3 R = reflect(-V, n); R.y = abs(R.y); half3 gok = GlossyEnvironmentReflection(R, .05h, 1);
                half3 r = ic * (1 - fr) + gok * fr + gun * pow(saturate(dot(R, l.direction)), 380) * 9;
                #if defined(_ADDITIONAL_LIGHTS)
                    InputData inputData = (InputData)0; inputData.positionWS = i.ws; inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); uint say = GetAdditionalLightsCount();
                    LIGHT_LOOP_BEGIN(say)
                        Light a = GetAdditionalLight(lightIndex, i.ws, half4(1, 1, 1, 1)); r += a.color * a.distanceAttenuation * (taban * .4h * saturate(a.direction.y) + pow(saturate(dot(R, a.direction)), 160) * 3);
                    LIGHT_LOOP_END
                #endif
                return half4(r, 1);
            }
            ENDHLSL
        }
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
