// Gökyüzü: ufuktan tepeye geçen renk, güneş, alacakaranlık kızıllığı, ay ve yıldızlar. Değerleri Gokyuzu.cs verir.
Shader "Kaos/Gok"
{
    Properties
    {
        _Tepe("Tepe", Color) = (.27, .50, .82, 1)
        _Ufuk("Ufuk (sis rengiyle ayni)", Color) = (.68, .77, .86, 1)
        _Alt("Ufkun alti", Color) = (.60, .70, .80, 1)
        _GunRenk("Gunes", Color) = (1, .94, .82, 1)
        _Alaca("Kizillik (A: guc)", Color) = (1, .45, .18, 0)
        _GunYon("Gunes yonu", Vector) = (.3, .7, -.5, 0)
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
            float4 _Tepe, _Ufuk, _Alt, _GunRenk, _Alaca, _GunYon, _AyYon; float _Gece;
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

            float4 f(Y i) : SV_Target
            {
                float3 d = normalize(i.d), gun = normalize(_GunYon.xyz), ay = normalize(_AyYon.xyz); float y = saturate(d.y);
                float3 r = lerp(_Ufuk.rgb, _Tepe.rgb, 1 - pow(1 - y, 2.6));
                r = lerp(r, _Alt.rgb, saturate(-d.y * 6));

                // batan güneşin çevresindeki kızıllık: ufka yakın geniş, tepeye doğru morarır
                float yan = dot(normalize(d.xz + 1e-5), normalize(gun.xz + 1e-5)) * .5 + .5, alcak = exp(-abs(d.y) * 5.5);
                r += _Alaca.rgb * _Alaca.a * (yan * yan * yan * alcak * .6 + pow(yan, 12) * exp(-abs(d.y) * 11) * .7);
                r += float3(.42, .16, .34) * _Alaca.a * exp(-abs(d.y - .22) * 6) * (.35 + .65 * yan) * .28;

                float gk = saturate(dot(d, gun)), acik = smoothstep(-.02, .01, d.y);
                r += _GunRenk.rgb * (pow(gk, 14) * .07 + pow(gk, 220) * .35) * _GunRenk.a * acik;
                r += _GunRenk.rgb * _GunRenk.a * smoothstep(.0300, .0255, length(d - gun)) * 9 * acik;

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
                r += (frac(52.9829 * frac(dot(i.cs.xy, float2(.06711, .00584)))) - .5) * .0022;
                return float4(max(r, 0), 1);
            }
            ENDHLSL
        }
    }
    Fallback Off
}
