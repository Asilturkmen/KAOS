// Pencere: dokunun alfası 1 ise çerçeve, 0 ise cam. Camın arkasında geometri yok; bakış açısına göre odanın duvarı, tavanı, lambası, perdesi hesaplanır.
// Gece (_KaosGece) bazı odaların ışığı yanar, saat ilerledikçe (_KaosPencere) birer birer söner; ikisini de Features/GeceGunduz verir.
// Köşe rengi (kampus_kit._pencere): R en / 16 m, G boy / 16 m, B oda numarası, A 0 düz / 0.25 renkli cam giydirme (içi görünmez) / 0.5 perdesiz camekan / 1 aynalı.
Shader "Kaos/KampusCam"
{
    Properties
    {
        _BaseMap("Cerceve (A: 0 cam)", 2D) = "white" {}
        _Ic("Icerinin parlakligi", Range(0,2)) = 1
        _Yansima("Yansima", Range(0,2)) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST; half _Ic, _Yansima;
        CBUFFER_END
        float _KaosPencere;
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fog
            #include "../../Gorunum/Shaders/KaosOrtak.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            struct G { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; half4 c : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; nointerpolation half4 k : TEXCOORD3; half fog : TEXCOORD4; };
            Y v(G i) { UNITY_SETUP_INSTANCE_ID(i); Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); o.k = i.c; o.fog = ComputeFogFactor(o.cs.z); return o; }
            half Zar(half s, half k) { return frac(sin(s * 91.7h + k * 17.3h) * 43.758h); }
            bool Yanik(half s) { return Zar(s, 4) > .45 + .5 * _KaosPencere; }
            // odanın içi: p camdaki nokta (x sağa, y yukarı, m), d bakış yönü (z içeri)
            half3 Oda(float2 p, float3 d, float2 b, half s, bool camekan, bool lamba)
            {
                d.z = max(d.z, .02); d.xy += 1e-4; bool vitrin = camekan || b.y > 2.25; float x0 = -.7 - s, x1 = b.x + .7 + Zar(s, 1), y0 = vitrin ? -.1 : -.95, y1 = b.y + (vitrin ? .3 : .38), D = vitrin ? 7 : 4.2 + 2.2 * Zar(s, 2);
                float tx = ((d.x > 0 ? x1 : x0) - p.x) / d.x, ty = ((d.y > 0 ? y1 : y0) - p.y) / d.y, tz = D / d.z, t = min(tz, min(tx, ty)); float3 q = float3(p, 0) + d * t; half uz = saturate(q.z / D);
                half renk = Zar(s, 3); half3 duvar = renk < .4h ? half3(.80h, .74h, .62h) : renk < .7h ? half3(.66h, .74h, .80h) : half3(.72h, .78h, .68h); half gun = lerp(lerp(.62h, .16h, sqrt(uz)), .62h - .14h * uz, lamba ? _KaosGece : 0); half3 r;
                if (t == ty && d.y > 0) { r = half3(.82h, .82h, .80h) * gun * .75h; float2 g = float2(frac(q.x / 2.2) - .5, frac(q.z / 1.9) - .5); if (lamba && abs(g.x) < .27 && abs(g.y) < .08) return half3(1.5h, 1.45h, 1.3h); }
                else if (t == ty) r = (renk < .5h ? half3(.42h, .38h, .32h) : half3(.24h, .32h, .42h)) * gun;
                else
                {
                    r = duvar * gun * (t == tz ? 1 : .82h); half h = q.y - y0; r *= h < 1.05h ? .78h : 1; float a = t == tz ? q.x - x0 : q.z; half es = Zar(s, t == tz ? 5 : 6);
                    if (es < .4h) { if (a > .5 && a < 1.5 && h < 2.05h) { half raf = frac(h / .41h); r = raf < .12h ? r * .45h : lerp(half3(.45h, .22h, .15h), half3(.16h, .28h, .42h), Zar(floor(a * 14) * .37h, floor(h / .41h))) * gun * 1.1h; } }   // kitaplık
                    else if (es < .7h) { if (a > .5 && a < 1.45 && h < 2.1h) r = half3(.40h, .24h, .13h) * gun * (abs(a - .97) < .43 && h < 2.04h ? 1 : .6h); }   // kapı
                    else if (a > .4 && a < 2.1 && h > 1.0h && h < 2.0h) r = (abs(a - 1.25) < .8 && abs(h - 1.5h) < .45h ? half3(.90h, .92h, .93h) : half3(.3h, .3h, .32h)) * gun * 1.15h;   // tahta
                }
                if (!vitrin && Zar(s, 7) > .35h)   // pencere önündeki masa ve ekran
                {
                    float tm = 1.15 / d.z; float2 e = p + d.xy * tm - float2(b.x * .5, y0); if (tm < t && e.y < .76 && abs(e.x) < .75) r = (e.y > .7 ? half3(.62h, .46h, .28h) : half3(.10h, .11h, .14h)) * .5h; else if (tm < t && abs(e.x - .15) < .28 && e.y > .84 && e.y < 1.2) r = half3(.05h, .055h, .07h);
                }
                return lamba ? r * 1.35h + r * half3(.12h, .10h, .06h) : r;
            }
            half4 f(Y i) : SV_Target
            {
                half4 a = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv); half3 n = normalize(i.n); Light l = KaosGunes(i.ws); half ao = 1;
                #if defined(_SCREEN_SPACE_OCCLUSION)
                    ao = GetScreenSpaceAmbientOcclusion(GetNormalizedScreenSpaceUV(i.cs)).indirectAmbientOcclusion;
                #endif
                half3 isik = l.color * saturate(dot(n, l.direction)) * l.shadowAttenuation + SampleSH(n) * ao * 1.25h, r = a.rgb * isik;
                if (a.a < .996h)
                {
                    float2 b = i.k.rg * 16, u = (frac(i.uv * 4) - .016) / .968; bool camekan = abs(i.k.a - .5h) < .12h, giydirme = abs(i.k.a - .25h) < .12h; if (i.k.a > .75h) u.x = 1 - u.x; half s = i.k.b; float2 p = u * b;
                    float3 V = -GetWorldSpaceNormalizeViewDir(i.ws), T = normalize(cross(float3(0, 1, 0), -(float3)n)); float3 d = float3(dot(V, T), V.y, dot(V, -(float3)n));
                    half3 ic; half orte = Zar(s, 8), boy = Zar(s, 9); float2 pp = p + d.xy * (.09 / max(d.z, .05)); bool yanik = camekan ? Zar(s, 4) > .06h + .6h * saturate(_KaosPencere * 1.6h - .5h) : Yanik(s); half3 bez = isik * .55h + lerp(.10h, yanik ? half3(.50h, .34h, .17h) : half3(.006h, .008h, .014h), _KaosGece);   // yanan odanın perdesi içeriden aydınlanır
                    float yakin = saturate(1.6 - fwidth(p.y) * 30);
                    if (giydirme) ic = half3(.028h, .085h, .105h) * (.7h + .6h * s) * (l.color * .5h + .3h - .28h * _KaosGece) + (yanik ? half3(.17h, .13h, .075h) * (.5h + s) * _KaosGece : 0);
                    else if (!camekan && b.y < 2.25 && orte < .34h && pp.y > b.y * (.28h + .6h * boy)) ic = half3(.80h, .77h, .68h) * bez * (1 - .32h * yakin * smoothstep(.55, .95, frac(pp.y * 19)));   // jaluzi
                    else if (!camekan && b.y < 2.25 && orte > .72h && abs(pp.x - b.x * .5) > b.x * (.24h + .16h * boy)) ic = lerp(half3(.70h, .62h, .50h), half3(.42h, .52h, .62h), step(.86h, orte)) * bez * (.80h + .2h * yakin * sin(pp.x * 46));   // kumaş perde
                    else ic = Oda(p, d, b, s, camekan, yanik) * _Ic * lerp(l.color * .20h + .16h, yanik ? (camekan ? half3(2.1h, 1.62h, 1.05h) : half3(1.25h, .92h, .56h)) : half3(.010h, .014h, .024h), _KaosGece);
                    half3 yn = normalize(n + half3(Zar(s, 10) - .5h, Zar(s, 11) - .5h, Zar(s, 12) - .5h) * .035h + .012h * sin(i.ws.yzx * 1.7)), R = reflect(V, yn);
                    half f0 = giydirme ? .24h : .09h, fr = f0 + (1 - f0) * pow(1 - saturate(dot(-V, yn)), 5); half3 gok = GlossyEnvironmentReflection(R, .04h, 1);
                    half ag = R.y - .045h - .05h * sin(R.x * 23 + R.z * 17) - .03h * sin(R.x * 61 - R.z * 47); gok = lerp(half3(.07h, .10h, .055h) * (l.color * .5h + .3h - .28h * _KaosGece), gok, smoothstep(-.02h, .05h, ag));   // karşıdaki ağaçlar
                    half3 c = ic * (1 - fr) + gok * fr * _Yansima * 1.6h + l.color * l.shadowAttenuation * pow(saturate(dot(R, l.direction)), 700) * 6; r = lerp(c * half3(.90h, .97h, 1), r, a.a);
                }
                return half4(MixFog(r, i.fog), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" } ColorMask 0
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection, _LightPosition; struct G { float4 p : POSITION; float3 n : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float4 v(G i) : SV_POSITION
            {
                UNITY_SETUP_INSTANCE_ID(i); float3 w = TransformObjectToWorld(i.p.xyz), n = TransformObjectToWorldNormal(i.n);
                #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 L = normalize(_LightPosition - w);
                #else
                float3 L = _LightDirection;
                #endif
                return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(w, n, L)));
            }
            half4 f() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            struct G { float4 p : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float4 v(G i) : SV_POSITION { UNITY_SETUP_INSTANCE_ID(i); return TransformObjectToHClip(i.p.xyz); }
            half4 f() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthNormals" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            struct G { float4 p : POSITION; float3 n : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct Y { float4 cs : SV_POSITION; half3 n : TEXCOORD0; };
            Y v(G i) { UNITY_SETUP_INSTANCE_ID(i); Y o; o.cs = TransformObjectToHClip(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n); return o; }
            half4 f(Y i) : SV_Target { return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
}
