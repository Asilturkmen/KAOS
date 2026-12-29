// Uzaklık havası: her noktayla göz arasındaki havanın rengi. Saydamlardan önce tek tam ekran geçiş; alçakta yoğun, güneşe doğru sıcak.
Shader "Hidden/Kaos/Hava"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Hava" ZTest Always ZWrite Off Cull Off Blend One SrcAlpha, Zero One
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment f
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            #include "KaosGok.hlsl"
            float4 _KaosHava;   // 1/m yoğunluk, yükseklik düşüşü 1/m, başlangıç m, yerel sis payı
            float4 f(Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); float2 uv = i.texcoord; float z = SampleSceneDepth(uv);
                #if UNITY_REVERSED_Z
                if (z <= 0) return float4(0, 0, 0, 1);
                #else
                if (z >= 1) return float4(0, 0, 0, 1); z = lerp(UNITY_NEAR_CLIP_VALUE, 1, z);
                #endif
                float3 ws = ComputeWorldSpacePosition(uv, z, UNITY_MATRIX_I_VP), r = ws - _WorldSpaceCameraPos; float u = length(r); float3 d = r / max(u, 1e-3); u = max(u - _KaosHava.z, 0);
                float k = _KaosHava.y, a = k * d.y * u, y0 = max(_WorldSpaceCameraPos.y, 0), yol = u * exp(-k * y0) * (abs(a) > 1e-3 ? (1 - exp(-a)) / a : 1);
                float od = yol * _KaosHava.x, T = exp(-od);
                float3 renk = KaosGokRengi(normalize(float3(d.x, max(d.y, 0) * .35 + .012, d.z)));
                return float4(renk * (1 - T), T);
            }
            ENDHLSL
        }
    }
    Fallback Off
}
