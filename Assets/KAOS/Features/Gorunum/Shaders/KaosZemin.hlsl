#ifndef KAOS_ZEMIN_INCLUDED
#define KAOS_ZEMIN_INCLUDED
// Toprağın rengi. Hem arazi hem üstündeki ot okur: ot altındaki yerin renginden çıkar, seyrelip bittiği yerde çizgi görünmez.
#include "KaosOrtak.hlsl"
TEXTURE2D(_Kontrol); SAMPLER(sampler_Kontrol); TEXTURE2D(_A); SAMPLER(sampler_A); TEXTURE2D(_B); TEXTURE2D(_C); TEXTURE2D(_D);
// Aynı doku iki ayrı ölçek ve açıda; hangisinin görüneceğini geniş gürültü seçer, döşeme deseni oluşmaz.
half3 KaosDoku(TEXTURE2D_PARAM(d, s), float2 u, half k) { return lerp(SAMPLE_TEXTURE2D(d, s, u).rgb, SAMPLE_TEXTURE2D(d, s, float2(u.x * 1.07 - u.y * .71, u.x * .71 + u.y * 1.07) + .37).rgb, k); }
half4 KaosPay(half4 k, half4 g1, half4 g2)
{
    k.g += k.r * smoothstep(.62h, .90h, g2.r * .55h + g1.r * .5h) * .55h; k.a += k.r * smoothstep(.80h, .97h, g2.r) * .30h; return k;
}
half3 KaosCimRengi(half3 a, half4 g1, half4 g2)
{   // çimen fosforlu değil: güneşte sararan, gölgede koyulaşan gerçek çim
    half ga = dot(a, half3(.3h, .59h, .11h)); a = lerp(ga.xxx, a, .95h) * half3(.62h, .82h, .56h);
    a = lerp(a, a * half3(1.75h, 1.22h, 1.05h), smoothstep(.42h, .85h, g1.r * .6h + g2.r * .45h)); return a * lerp(.74h, 1.14h, g2.r);
}
#endif
