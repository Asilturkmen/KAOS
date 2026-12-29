#ifndef KAOS_ORTAK_INCLUDED
#define KAOS_ORTAK_INCLUDED
// Dünya yüzeylerinin ortak hesabı: arazi kotu, çevre kapanması, bulut gölgesi, eskime ve ışık. Değerleri Gorunum.cs verir;
// verilmemişse (sahne düzenleyicisi, prefab önizlemesi) hepsi etkisiz kalır.
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

TEXTURE2D(_KaosKot); SAMPLER(sampler_KaosKot);           // arazi yüksekliği (m)
TEXTURE2D(_KaosDunya); SAMPLER(sampler_KaosDunya);       // R yerdeki göğün açıklığı, G üstteki yapının yüksekliği / 64 m, B ağaç örtüsü
TEXTURE2D(_KaosGurultu); SAMPLER(sampler_KaosGurultu);   // R leke, G çatlak, B yağ, A pütür
TEXTURE2D(_KaosBulut); SAMPLER(sampler_KaosBulut);
float4 _KaosKotAlan, _KaosDunyaAlan;                     // x0, z0, 1/en, 1/boy
float4 _KaosBulutAyar;                                   // xz sürüklenme, 1/döşeme, örtü eşiği
float4 _KaosBulutKat;                                    // taban, tavan (m), gölge gücü, hazır mı
float _KaosHazir, _KaosGece;

float KaosArazi(float2 xz)
{
    float2 u = (xz - _KaosKotAlan.xy) * _KaosKotAlan.zw;
    return _KaosHazir > .5 && all(u > 0) && all(u < 1) ? SAMPLE_TEXTURE2D_LOD(_KaosKot, sampler_KaosKot, u, 0).r : 0;
}
float3 KaosAraziNormali(float2 xz)
{
    const float e = 2.5; float x = KaosArazi(xz - float2(e, 0)) - KaosArazi(xz + float2(e, 0)), z = KaosArazi(xz - float2(0, e)) - KaosArazi(xz + float2(0, e));
    return normalize(float3(x, 2 * e, z));
}
half4 KaosDunya(float2 xz) { return _KaosHazir > .5 ? SAMPLE_TEXTURE2D(_KaosDunya, sampler_KaosDunya, (xz - _KaosDunyaAlan.xy) * _KaosDunyaAlan.zw) : half4(1, 0, 0, 0); }

// Bir noktanın gördüğü gök: yapıların arasında, ağaç altında ve duvar dibinde azalır, yükseldikçe açılır.
half KaosAciklik(float3 ws, half3 n, float yer)
{
    half4 d = KaosDunya(ws.xz + n.xz * 1.6); float ust = max(d.g * 64, 3);
    return lerp(max(d.r, .30h), 1, saturate((ws.y - yer) / ust) * .85h);
}

float KaosBulutOrtu(float2 xz, float lod)
{
    float2 u = xz * _KaosBulutAyar.z + _KaosBulutAyar.xy; float a = SAMPLE_TEXTURE2D_LOD(_KaosBulut, sampler_KaosBulut, u, lod).r, b = SAMPLE_TEXTURE2D_LOD(_KaosBulut, sampler_KaosBulut, u * .31 + .37, 0).a;
    return saturate((a * .72 + b * .42 - _KaosBulutAyar.w) * 3.2);
}
half KaosBulutGolgesi(float3 ws, float3 L)
{
    if (_KaosBulutKat.w < .5) return 1;
    float2 p = ws.xz + L.xz / max(L.y, .16) * (_KaosBulutKat.x - ws.y); return 1 - _KaosBulutKat.z * smoothstep(.05, .75, KaosBulutOrtu(p, 2.5));
}

Light KaosGunes(float3 ws)
{
    Light l = GetMainLight(TransformWorldToShadowCoord(ws), ws, half4(1, 1, 1, 1)); l.shadowAttenuation *= KaosBulutGolgesi(ws, l.direction); return l;
}

// Yüzey ışığı. aciklik: KaosAciklik; seken: yerden dönen güneş (duvarda ve saçak altında).
half3 KaosIsikla(float3 ws, float4 cs, half3 n, half3 albedo, half parlak, half metal, half ao, half aciklik, half3 seken)
{
    half3 V = GetWorldSpaceNormalizeViewDir(ws); float2 ekran = GetNormalizedScreenSpaceUV(cs); half aoD = 1, aoI = ao;
    #if defined(_SCREEN_SPACE_OCCLUSION)
        AmbientOcclusionFactor q = GetScreenSpaceAmbientOcclusion(ekran); aoI = min(aoI, q.indirectAmbientOcclusion); aoD = q.directAmbientOcclusion;
    #endif
    half yansitan = lerp(.04h, 1, metal), pur = 1 - parlak, r2 = max(pur * pur, .008h), r4 = r2 * r2; half3 dif = albedo * (1 - metal) * .96h, spec = lerp(half3(.04h, .04h, .04h), albedo, metal);
    Light g = KaosGunes(ws); half nl = saturate(dot(n, g.direction)); half3 isik = g.color * (nl * g.shadowAttenuation * aoD);
    float3 H = SafeNormalize(float3(g.direction) + float3(V)); float nh = saturate(dot(n, H)); half lh = saturate(dot(g.direction, H)); float dd = nh * nh * (r4 - 1) + 1.00001;
    half3 r = isik * (dif + spec * min(r4 / (dd * dd * max(.1h, lh * lh) * (r2 * 4 + 2)), 40));
    half3 ortam = SampleSH(n) * aciklik + seken; r += ortam * dif * aoI;
    half nv = saturate(dot(n, V)), fr = Pow4(1 - nv); half3 R = reflect(-V, n);
    // Kaba yüzeyde gök yansıması ufka yakın bakışta belirir; kapalı yerde göğü görmez.
    r += GlossyEnvironmentReflection(R, pur, 1) * lerp(spec, saturate(parlak + yansitan).xxx, fr) / (r4 + 1) * aoI * aciklik * aciklik;
    #if defined(_ADDITIONAL_LIGHTS)
        InputData inputData = (InputData)0; inputData.positionWS = ws; inputData.normalizedScreenSpaceUV = ekran; uint say = GetAdditionalLightsCount();
        LIGHT_LOOP_BEGIN(say)
            Light e = GetAdditionalLight(lightIndex, ws, half4(1, 1, 1, 1)); half3 ei = e.color * (saturate(dot(n, e.direction)) * e.distanceAttenuation * e.shadowAttenuation);
            float3 h2 = SafeNormalize(float3(e.direction) + float3(V)); float n2 = saturate(dot(n, h2)), l2 = saturate(dot(e.direction, h2)), d2 = n2 * n2 * (r4 - 1) + 1.00001;
            r += ei * (dif + spec * min(r4 / (d2 * d2 * max(.1, l2 * l2) * (r2 * 4 + 2)), 20));
        LIGHT_LOOP_END
    #endif
    return r;
}
// Güneşli yerin duvara ve saçak altına verdiği sıcak ışık.
half3 KaosSeken(half3 n, float yukseklik, half aciklik)
{
    float3 L = _MainLightPosition.xyz; return _MainLightColor.rgb * half3(1, .93h, .80h) * (saturate(L.y) * .115h * saturate(.55h - n.y * .6h) * saturate(1.1 - yukseklik * .03) * (.35h + .65h * aciklik));
}
#endif
