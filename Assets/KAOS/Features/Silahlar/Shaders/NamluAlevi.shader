// Namlu alevi: her atışta başka tohumla çizilen yıldız (tur 0) ve namlu doğrultusunda uzayan dil (tur 1). Eklemeli, dokusuz.
Shader "Kaos/NamluAlevi"
{
    Properties { _Tohum ("Tohum", Float) = 0 _Guc ("Güç", Range(0,1)) = 1 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+30" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend One One, Zero One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex v
            #pragma fragment f
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial) float _Tohum, _Guc; CBUFFER_END
            struct G { float4 p : POSITION; float3 uv : TEXCOORD0; }; struct Y { float4 cs : SV_POSITION; float3 uv : TEXCOORD0; };
            Y v(G i) { Y o; o.cs = TransformObjectToHClip(i.p.xyz); o.uv = i.uv; return o; }
            float r1(float n) { return frac(sin(n * 127.1 + _Tohum * 3.17) * 43758.5453); }
            float gur(float x) { float a = floor(x), k = frac(x); k = k * k * (3 - 2 * k); return lerp(r1(a), r1(a + 1), k); }
            half4 f(Y i) : SV_Target
            {
                float2 p = i.uv.xy * 2 - 1; float g;
                if (i.uv.z < .5)
                {
                    // beş altı düzensiz kol, ortada yanan çekirdek
                    float r = length(p), a = atan2(p.y, p.x) / 6.2831853 + .5, n = 5 + floor(r1(9) * 3);
                    float kol = pow(abs(cos(a * 3.14159265 * n + r1(3) * 6)), 5) * (.45 + .55 * r1(floor(a * n) + 20));
                    float boy = .20 + .75 * kol + .10 * gur(a * 34);
                    g = saturate(1 - r / boy); g = g * g * 1.5 + pow(saturate(1 - r * 3.4), 2) * 2.2;
                }
                else
                {
                    // dil: dipte geniş, uca doğru sivrilen ve dalgalanan alev
                    float z = saturate(i.uv.y), en = (.55 * (1 - z) + .05) * smoothstep(0, .12, z) * (.75 + .5 * gur(z * 9 + 40));
                    float x = p.x + (gur(z * 6 + 70) - .5) * .35 * z;
                    g = pow(saturate(1 - abs(x) / max(en, .001)), 1.6) * pow(1 - z, 1.3) * 1.5;
                }
                g = max(g, 0) * _Guc;
                float3 c = lerp(float3(1.0, .30, .05), float3(1.0, .82, .48), saturate(g * 1.1)) * g * 6;
                return half4(c + saturate(g - 1) * 5, 0);
            }
            ENDHLSL
        }
    }
}
