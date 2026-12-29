// Gökyüzü: renk (Gorunum/KaosGok.hlsl), güneş, ay, yıldızlar ve kalınlığı olan bulutlar. Değerleri Gokyuzu.cs verir.
Shader "Kaos/Gok"
{
    Properties
    {
        _AyYon("Ay yonu", Vector) = (-.3, .7, .5, 0)
        _Gece("Gece", Range(0, 1)) = 0
    }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma target 3.0
            #include "UnityCG.cginc"
            float4 _AyYon; float _Gece;
            #include "../../Gorunum/Shaders/KaosGok.hlsl"
            sampler2D _KaosBulut; float4 _KaosBulutAyar, _KaosBulutKat, _KaosBulutIsik, _KaosBulutGolge; float _KaosBulutAdim;   // Gorunum.cs ve Gokyuzu.cs
            struct Y { float4 cs : SV_POSITION; float3 d : TEXCOORD0; };
            Y v(float4 p : POSITION) { Y o; o.cs = UnityObjectToClipPos(p); o.d = p.xyz; return o; }

            float3 Zar3(float3 p) { p = frac(p * float3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return frac((p.xxy + p.yxx) * p.zyx); }
            float Gurultu(float3 p)
            {
                float3 i = floor(p), g = frac(p); g = g * g * (3 - 2 * g);
                float4 a = float4(Zar3(i).x, Zar3(i + float3(1, 0, 0)).x, Zar3(i + float3(0, 1, 0)).x, Zar3(i + float3(1, 1, 0)).x);
                float4 b = float4(Zar3(i + float3(0, 0, 1)).x, Zar3(i + float3(1, 0, 1)).x, Zar3(i + float3(0, 1, 1)).x, Zar3(i + float3(1, 1, 1)).x);
                a = lerp(a, b, g.z); a.xy = lerp(a.xy, a.zw, g.y); return lerp(a.x, a.y, g.x);
            }

            float3 Yildizlar(float3 d)
            {
                float3 q = d * 90, no = floor(q), h = Zar3(no);
                float3 r = 0;
                if (h.x > .92)
                {
                    float3 k = Zar3(no + 17.3);
                    float u = length(frac(q) - .5 - (k - .5) * .5), par = h.y * h.y * h.y * 2.2 + .22;
                    par *= .8 + .2 * sin(_Time.y * (1.5 + h.z * 3) + h.x * 900);
                    r = lerp(float3(1, .80, .62), float3(.70, .82, 1), h.z) * par * smoothstep(.13, .02, u);
                }
                // samanyolu: eğik bir kuşakta soluk leke
                float kusak = dot(d, float3(.48, .42, .77)); kusak = exp(-kusak * kusak * 14);
                float leke = Gurultu(d * 5) * .6 + Gurultu(d * 13) * .4;
                return r + float3(.40, .46, .72) * kusak * leke * leke * .055;
            }

            sampler3D _KaosBulut3B;
            // Bulutun p noktasındaki yoğunluğu: tabanı düz, tepesi kümenin kalınlığına göre kabarık, kenarı üç boyutlu kabarcıkla oyulmuş.
            float Yogun(float3 p, float lod, bool ince)
            {
                float h = saturate((p.y - _KaosBulutKat.x) / (_KaosBulutKat.y - _KaosBulutKat.x)); float2 u = p.xz * _KaosBulutAyar.z + _KaosBulutAyar.xy;
                float ortu = (tex2Dlod(_KaosBulut, float4(u, 0, lod)).r * .72 + tex2Dlod(_KaosBulut, float4(u * .31 + .37, 0, 0)).a * .42 - _KaosBulutAyar.w) * 3.2;
                float y = ortu - h * h * 1.05 - saturate(1 - h * 7) * .30; if (y <= -.15) return 0;
                float3 q = float3(u.x, p.y * _KaosBulutAyar.z, u.y); y -= (1 - tex3Dlod(_KaosBulut3B, float4(q * 7.0, lod * .5)).r) * .62;
                if (ince && y > 0) y -= (1 - tex3Dlod(_KaosBulut3B, float4(q * 23.0 + .31, lod)).g) * .24 * saturate(1.3 - y);
                return saturate(y * 1.6);
            }
            // rgb: ışık, a: arkasını gösterme payı
            float4 Bulutlar(float3 d, float2 piksel)
            {
                if (d.y < .018 || _KaosBulutKat.w < .5) return float4(0, 0, 0, 1);
                float3 o = float3(_WorldSpaceCameraPos.x, clamp(_WorldSpaceCameraPos.y, 0, _KaosBulutKat.x - 60), _WorldSpaceCameraPos.z); float t0 = (_KaosBulutKat.x - o.y) / d.y, t1 = min((_KaosBulutKat.y - o.y) / d.y, t0 + 4200);
                int N = (int)_KaosBulutAdim; float kaba = (t1 - t0) / (N * .5), dt = kaba, lod = clamp(log2(t0 / 4200), 0, 4); float zar = frac(52.9829 * frac(dot(piksel, float2(.06711, .00584)))), t = t0 + kaba * .25 * zar; bool icinde = false; float3 L = _KaosGunYon.w > 0 ? _KaosGunYon.xyz : normalize(_AyYon.xyz); L.y = max(L.y, .12); L = normalize(L);
                float T = 1; float3 r = 0; float c = dot(d, L), faz = .66 + .55 * pow(saturate(c), 5) + .7 * pow(saturate(c), 40); float ilk = t1;
                [loop] for (int j = 0; j < N * 2 && T > .03 && t < t1; j++, t += dt)
                {
                    float3 p = o + d * t; float y = Yogun(p, lod, true);
                    if (y <= .003) { if (icinde) { icinde = false; dt = kaba * .5; } else dt = kaba * .5; continue; }
                    if (!icinde) { icinde = true; t = max(t - dt * .75, t0); dt = kaba * .25; continue; }   // bulutun kenarı küçük adımla aranır
                    ilk = min(ilk, t);
                    float g = Yogun(p + L * 45, lod, false) * 60 + Yogun(p + L * 130, lod + .5, false) * 110 + Yogun(p + L * 330, lod + 1, false) * 220;
                    float h = saturate((p.y - _KaosBulutKat.x) / (_KaosBulutKat.y - _KaosBulutKat.x)), isik = exp(-g * .016) * .86 + exp(-g * .0032) * .24, toz = 1 - exp(-y * 6);
                    float3 s = _KaosBulutIsik.rgb * isik * faz * (.35 + .65 * toz) + _KaosBulutGolge.rgb * (.42 + .62 * h); float e = exp(-y * dt * .030); r += s * T * (1 - e); T *= e;
                }
                float uzak = exp(-max(ilk - 2500, 0) / 9500); r = lerp(KaosGokRengi(d) * (1 - T), r, uzak);
                float solma = smoothstep(.018, .085, d.y); return float4(r * solma, lerp(1, T, solma));
            }

            float4 f(Y i) : SV_Target
            {
                float3 d = normalize(i.d), gun = _KaosGunYon.xyz, ay = normalize(_AyYon.xyz); float3 r = KaosGokRengi(d); float acik = smoothstep(-.02, .01, d.y);
                // tül bulut: çok yüksekte, ince
                if (d.y > .02) { float2 u = d.xz / (d.y + .12) * .22 + _KaosBulutAyar.xy * .4; float tul = tex2Dlod(_KaosBulut, float4(u, 0, 1)).b * smoothstep(.35, .8, tex2Dlod(_KaosBulut, float4(u * .27 + .2, 0, 0)).a); r = lerp(r, _KaosBulutIsik.rgb * .55 + _KaosBulutGolge.rgb * .9, tul * .34 * smoothstep(.04, .3, d.y) * (1 - _Gece * .8)); }
                float4 bulut = Bulutlar(d, i.cs.xy); float3 gunes = _KaosGokGun.rgb * _KaosGokGun.a * (smoothstep(.0175, .0150, length(d - gun)) * 26 + pow(saturate(dot(d, gun)), 900) * .30) * acik;

                if (_Gece > .01)
                {
                    float3 sag = normalize(cross(float3(0, 1, 0), ay)), ust = cross(ay, sag); float2 u = float2(dot(d, sag), dot(d, ust)) / .036;
                    float q = dot(u, u), on = step(0, dot(d, ay)), dis = 1 - smoothstep(.93, 1, q) ; dis *= on;
                    float3 gok = 0;
                    if (d.y > -.02) gok = Yildizlar(d) * smoothstep(.0, .22, d.y) * smoothstep(.45, 1, _Gece) * (1 - dis);
                    float3 n = float3(u, sqrt(saturate(1 - q))); float isik = smoothstep(-.12, .30, dot(n, float3(-.62, .22, .75)));
                    float leke = Gurultu(n * 2.1 + 4.7) * .65 + Gurultu(n * 5.3) * .35;
                    gok += float3(1, .96, .86) * lerp(.62, 1.15, smoothstep(.30, .62, leke)) * isik * dis * 1.25;
                    float ak = saturate(dot(d, ay)); gok += float3(.50, .62, .95) * (pow(ak, 40) * .035 + pow(ak, 420) * .10);
                    r += gok * smoothstep(.15, .8, _Gece) * acik;
                }
                // koyu gökte renk basamakları görünmesin
                r = (r + gunes) * bulut.a + bulut.rgb;
                r += (frac(52.9829 * frac(dot(i.cs.xy, float2(.06711, .00584)))) - .5) * .0022;
                return float4(max(r, 0), 1);
            }
            ENDHLSL
        }
    }
    Fallback Off
}
