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
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            #include "KaosGok.hlsl"
            float4 _KaosHava;   // 1/m yoğunluk, yükseklik düşüşü 1/m, başlangıç m, ışık huzmesi gücü (0 kapalı)
            // Güneş huzmesi: bakış ışını boyunca gölge haritası okunur; ağaç ve bina arasından geçen hava parlar, gölgede kalan parlamaz.
            float3 Huzme(float3 d, float u, float2 piksel)
            {
                #if defined(_MAIN_LIGHT_SHADOWS) || defined(_MAIN_LIGHT_SHADOWS_CASCADE)
                if (_KaosHava.w <= 0) return 0;
                float3 L = _MainLightPosition.xyz; float c = dot(d, L), g = .72, faz = (1 - g * g) / pow(max(1 + g * g - 2 * g * c, .02), 1.5) * .080 + .005; faz = faz / (1 + faz * 2.2); float U = min(u, 85), dt = U / 18, t = dt * frac(52.9829189 * frac(dot(piksel, float2(.06711056, .00583715)))), s = 0;
                [loop] for (int j = 0; j < 18; j++, t += dt) { float3 p = _WorldSpaceCameraPos + d * t; s += MainLightRealtimeShadow(TransformWorldToShadowCoord(p)) * exp(-max(p.y - _WorldSpaceCameraPos.y, 0) * .03); }
                return _MainLightColor.rgb * (faz * s * dt * _KaosHava.w);
                #else
                return 0;
                #endif
            }
            float4 f(Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); float2 uv = i.texcoord; float z = SampleSceneDepth(uv);
                #if UNITY_REVERSED_Z
                bool gokMu = z <= 0; z = max(z, 1e-6);
                #else
                bool gokMu = z >= 1; z = lerp(UNITY_NEAR_CLIP_VALUE, 1, min(z, .999999));
                #endif
                float3 ws = ComputeWorldSpacePosition(uv, z, UNITY_MATRIX_I_VP), r = ws - _WorldSpaceCameraPos; float u = length(r); float3 d = r / max(u, 1e-3), hz = Huzme(d, u, i.positionCS.xy); if (gokMu) return float4(hz, 1); u = max(u - _KaosHava.z, 0);
                float k = _KaosHava.y, a = k * d.y * u, y0 = max(_WorldSpaceCameraPos.y, 0), yol = u * exp(-k * y0) * (abs(a) > 1e-3 ? (1 - exp(-a)) / a : 1);
                float od = yol * _KaosHava.x, T = exp(-od);
                float3 renk = KaosGokRengi(normalize(float3(d.x, max(d.y, 0) * .35 + .012, d.z)));
                return float4(renk * (1 - T) + hz, T);
            }
            ENDHLSL
        }
    }
    Fallback Off
}
