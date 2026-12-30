#ifndef KAOS_GECISLER_INCLUDED
#define KAOS_GECISLER_INCLUDED
// Kesmesiz dünya yüzeylerinin gölge, derinlik ve normal geçişleri.
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#ifndef KAOS_KOSE
#define KAOS_KOSE(p) (p)   // köşesi oynayan yüzey bunu tanımlar (bayrak)
#endif
struct GG { float4 p : POSITION; float3 n : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
#if defined(KAOS_GOLGE)
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
float3 _LightDirection, _LightPosition;
float4 v(GG i) : SV_POSITION
{
    UNITY_SETUP_INSTANCE_ID(i); float3 w = TransformObjectToWorld(KAOS_KOSE(i.p.xyz)), n = TransformObjectToWorldNormal(i.n);
    #if _CASTING_PUNCTUAL_LIGHT_SHADOW
    float3 L = normalize(_LightPosition - w);
    #else
    float3 L = _LightDirection;
    #endif
    return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(w, n, L)));
}
half4 f() : SV_Target { return 0; }
#elif defined(KAOS_NORMAL)
struct GY { float4 cs : SV_POSITION; half3 n : TEXCOORD0; };
GY v(GG i) { UNITY_SETUP_INSTANCE_ID(i); GY o; o.cs = TransformObjectToHClip(KAOS_KOSE(i.p.xyz)); o.n = TransformObjectToWorldNormal(i.n); return o; }
half4 f(GY i) : SV_Target { return half4(normalize(i.n), 0); }
#else
float4 v(GG i) : SV_POSITION { UNITY_SETUP_INSTANCE_ID(i); return TransformObjectToHClip(KAOS_KOSE(i.p.xyz)); }
half4 f() : SV_Target { return 0; }
#endif
#endif
