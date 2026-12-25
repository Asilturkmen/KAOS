// Ekor Vista ve altındaki kumarhane. SalamisIc.shader'ın 27-31 numaralı desenler eklenmiş hâli.
// Dükkânların içi. Doku yok: renk köşede, desen numarası köşe renginin alfasında (ArtSource/salamis/ic_kit.py DESEN), ışık önceden hesaplanıp köşelere yazılmış.
// uv0 metre, uv1.xy + uv2.x gelen ışık (doğrusal RGB), uv2.y kendi ışığı.
Shader "Kaos/EkorIc"
{
    Properties { _Guc("Isik gucu", Range(0, 3)) = 1 _Dip("En dusuk isik", Range(0, .3)) = .05 _Parla("Neon gucu", Range(0, 4)) = 1 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #pragma target 3.5
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        half _Guc, _Dip, _Parla;
        CBUFFER_END
        float K1(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x); }
        float Gur(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(K1(i), K1(i + float2(1, 0)), f.x), lerp(K1(i + float2(0, 1)), K1(i + 1), f.x), f.y); }
        float Gur3(float2 p) { return Gur(p) * .55 + Gur(p * 2.1 + 7) * .3 + Gur(p * 4.3 + 3) * .15; }
        // yaprak ve tel örgü: boş yerleri keser
        void Kes(int d, float2 u)
        {
            if (d == 20) { float x = abs(u.x - .5) * 2, g = sin(saturate(u.y) * 2.9 + .12) * .95; clip(g - x); }
            else if (d == 10) { float2 q = float2(u.x + u.y, u.x - u.y) / .075, k = abs(frac(q) - .5); float w = max(.07, fwidth(q.x) * .6); clip(max(k.x, k.y) - (.5 - w)); }
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct G { float4 p : POSITION; float3 n : NORMAL; half4 c : COLOR; float2 u : TEXCOORD0; float2 a : TEXCOORD1; float2 b : TEXCOORD2; };
            struct Y { float4 cs : SV_POSITION; float2 u : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; half3 L : TEXCOORD3; nointerpolation half2 d : TEXCOORD4; half4 c : COLOR; half fog : TEXCOORD5; };
            half3 Dog(half3 c) { return c * (c * (c * 0.305306011h + 0.682171111h) + 0.012522878h); }
            Y v(G i)
            {
                Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.n); o.u = i.u; o.L = half3(i.a, i.b.x); o.d = half2(round(i.c.a * 255.0 / 8.0), i.b.y); o.c = half4(Dog(i.c.rgb), 1); o.fog = ComputeFogFactor(o.cs.z); return o;
            }
            // derz: p metre, ara m, kalın m; uzakta kendiliğinden solar
            half Derz(float p, float ara, float kalin) { float q = abs(frac(p / ara - .5) - .5) * ara, w = fwidth(p) + 1e-4; return saturate((kalin - q) / w + .5) * saturate(kalin * 2.5 / w); }
            half Lif(float2 p, half y) { return lerp(1, .84h + .32h * Gur(p * float2(5, 70)) , y) * (.94h + .12h * Gur(p * float2(1.3, 14))); }
            half4 f(Y i) : SV_Target
            {
                int d = (int)(i.d.x + .5h); float2 u = i.u; Kes(d, u);
                half3 n = normalize(i.n), a = i.c.rgb, bak = normalize(GetWorldSpaceViewDir(i.ws)); half fr = pow(1 - saturate(dot(n, bak)), 4), par = .02h, e = 0; half yk = saturate(1.2 - max(fwidth(u.x), fwidth(u.y)) * 90); half3 ek = 0;
                if (d == 4) { half3 r = a * i.d.y * _Parla; half m = max(r.r, max(r.g, r.b)), k = min(r.r, min(r.g, r.b)); r *= lerp(1, min(1, 1.15h / m), saturate((1 - k / max(m, .001h)) * 1.7h - .35h));   // renkli neon beyaza kaçmasın, sıcak beyaz lamba parlasın
                     return half4(MixFog(r, i.fog), 1); }
                if (d == 0) a *= .97h + .06h * Gur(u * 3);
                else if (d == 1) { float s = floor(u.x / .11); a *= (.8h + .36h * K1(float2(s, 3))) * Lif(u.yx + K1(float2(s, 9)) * 40, yk) * (1 - .62h * Derz(u.x, .11, .004)); par = .06h; }
                else if (d == 2) { float s = floor(u.y / .14), k = u.x + K1(float2(s, 5)) * 1.7; a *= (.8h + .36h * K1(float2(s, floor(k / 1.3)))) * Lif(u + s * 13.7, yk) * (1 - .5h * max(Derz(u.y, .14, .0025), Derz(k, 1.3, .002))); par = .16h; }
                else if (d == 3) { float r = floor(u.y / .078), k = u.x + fmod(abs(r), 2) * .11; half t = K1(float2(floor(k / .22), r)); half q = max(Derz(u.y, .078, .0055), Derz(k, .22, .0055)); a *= .68h + .62h * t; a = lerp(a, a.gbr, .12h * K1(float2(r, floor(k / .22)))); a *= .9h + .2h * Gur(u * 60) * yk; a = lerp(a, half3(.24h, .21h, .19h), q); }
                else if (d == 5 || d == 16) { float2 q = u * 1.7 + Gur3(u * 2.3) * 1.6; half t = abs(Gur(q * 1.6) - .5h) * 2; half dm = pow(1 - t, d == 5 ? 26 : 14); a = d == 5 ? a + dm * .30h * half3(1, .97h, .9h) : a * (1 - dm * .42h); a *= .94h + .1h * Gur(u * 6); if (d == 16) a *= 1 - .3h * max(Derz(u.x, .8, .0015), Derz(u.y, .8, .0015)); par = .38h; }
                else if (d == 6) { float2 k = floor(u / .6); a *= (.93h + .13h * K1(k)) * (.95h + .1h * Gur3(u * 5)) * (1 - .4h * max(Derz(u.x, .6, .003), Derz(u.y, .6, .003))); par = .24h; }
                else if (d == 7) { float2 k = floor(u / .22), q = frac(u / .22) - .5; float r = length(q), ac = atan2(q.y, q.x); half s = smoothstep(.02, -.02, r - .30 - .1 * cos(ac * 4)), s2 = smoothstep(.02, -.02, r - .13 - .05 * cos(ac * 4 + 3.14)), ko = smoothstep(.02, -.02, .70 - r - .1); half t = K1(k); half3 b = lerp(half3(.5h, .46h, .38h), a, t > .45h); half3 c2 = t > .7h ? half3(.05h, .09h, .16h) : t > .3h ? half3(.09h, .08h, .075h) : half3(.23h, .07h, .05h); a = lerp(b, c2, saturate(s - s2 + ko) * lerp(.35h, 1, yk)); a *= 1 - .4h * max(Derz(u.x, .22, .002), Derz(u.y, .22, .002)); par = .22h; }
                else if (d == 8) { float2 q = float2(u.x + u.y, u.x - u.y) / .2, k = abs(frac(q) - .5); half c = min(.5 - k.x, .5 - k.y) * 2; a *= .5h + .7h * sqrt(saturate(c * 1.6h)); par = .14h * c; }
                else if (d == 9) { float2 s = float2(u.x, u.y / .052); float r = floor(s.y); half w = frac(s.y); half yz = step(.3h, w) * step(w, .72h) * step(.42h, Gur(float2(u.x * 85, r * 7))) * step(.18h, K1(float2(r, floor(u.x * 4)))) * step(.15h, K1(float2(r, 4))); half3 rk = K1(float2(r, 8)) > .82h ? half3(.9h, .7h, .2h) : K1(float2(r, 2)) > .85h ? half3(.85h, .3h, .3h) : half3(.72h, .72h, .7h); a = lerp(a + .02h * Gur(u * 5), rk, yz * .85h); }
                else if (d == 11) { float2 k = floor(u * .02 + 1), q = u * 2.3; half t = Gur(q + 3), s = Gur(q * 2.3 + 11); half3 r1 = lerp(a, half3(.05h, .05h, .06h), smoothstep(.42h, .5h, t)); r1 = lerp(r1, half3(.55h, .5h, .44h), smoothstep(.62h, .66h, s) * .8h); a = r1; }
                else if (d == 12) { half bnt = step(.35, frac(u.y / .22 + .2)) * step(frac(u.y / .22 + .2), .72); float2 k = floor(u / float2(.11, .22)); half3 r2 = half3(K1(k), K1(k + 9), K1(k + 21)); a = lerp(a, lerp(half3(.85h, .84h, .8h), r2 * r2, .55h), bnt * .85h); a *= .8h + .3h * K1(k + 4); a *= 1 - .45h * Derz(u.x, .11, .003); par = .1h; }
                else if (d == 14) { half t = Gur(u * 4 + _Time.y * .35), s = Gur(u * 9 - _Time.y * .2); half3 r3 = lerp(a, half3(.02h, .03h, .06h), smoothstep(.35h, .6h, t)); r3 += smoothstep(.62h, .7h, s) * half3(.8h, .75h, .6h);
                    if (i.d.y > 1.05h) { float2 q = u + float2(sin(_Time.y * .4) * .25, 0); r3 = lerp(half3(.07h, .30h, .06h), half3(.10h, .40h, .09h), step(.5, frac(q.x * 3.2))); r3 = lerp(r3, .8h, step(abs(q.x - .55), .006) + step(abs(length((q - float2(.55, .3)) * float2(1, 1.3)) - .12), .006)); float2 kk = floor(q / .13), o2 = frac(q / .13) - .5 + .28 * sin(_Time.y * (.5 + K1(kk)) + kk.yx * 5); r3 = lerp(r3, K1(kk + 3) > .5h ? half3(.8h, .05h, .05h) : half3(.9h, .9h, .95h), step(length(o2 * float2(1.6, 1)), .11) * step(.62h, K1(kk + 7))); }   /* televizyonda maç */ return half4(MixFog(r3 * i.d.y, i.fog), 1); }
                else if (d == 15) a *= .72h + .34h * (.5h + .5h * sin(u.x * 70));
                else if (d == 17) { a *= .82h + .3h * Gur(float2(u.x * 4, u.y * 190)); par = .5h; }
                else if (d == 18) a *= .45h + 1.1h * Gur(u * 17);
                else if (d == 19) a *= .8h + .4h * lerp(.5h, K1(floor(u * 140)), yk);
                else if (d == 20) a *= (.7h + .5h * u.y) * (1 - .3h * saturate(1 - abs(u.x - .5) * 22));
                else if (d == 21) { float r = floor(u.y / .1), k = u.x + fmod(abs(r), 2) * .1; a *= .94h + .09h * K1(float2(floor(k / .2), r)); a *= 1 - .38h * max(Derz(u.y, .1, .003), Derz(k, .2, .003)); par = .28h; }
                else if (d == 22) { float s = floor(u.x / .035); half3 r4 = half3(K1(float2(s, 1)), K1(float2(s, 2)), K1(float2(s, 3))); r4 *= r4; r4 = lerp(dot(r4, .33h), r4, .65h) * .8h; a = lerp(a, r4, .55h) * (.75h + .4h * K1(float2(s, 7))) * (1 - .55h * Derz(u.x, .035, .003)); }
                else if (d == 23) { ek = a * .35h; par = .6h; }
                else if (d == 24) { a *= Lif(u, yk); par = .10h; }
                else if (d == 25) { half yb = saturate(1.3 - max(fwidth(u.x), fwidth(u.y)) * 55); a *= .95h + .09h * K1(floor(u / .4)); a *= lerp(1, 1 - .40h * smoothstep(.64h, .74h, Gur(u * 88)) + .20h * smoothstep(.66h, .76h, Gur(u * 47 + 9)), yb); a *= 1 - .28h * max(Derz(u.x, .4, .0018), Derz(u.y, .4, .0018)); par = .42h; }   // cilalı mozaik karo
                else if (d == 26) { float2 q = frac(u / .17); half2 s2 = step(.5, q); half3 r5 = lerp(half3(.80h, .80h, .76h), a, (s2.x + s2.y) * .5h); half2 c2 = step(abs(q - .25), .045); a = lerp(r5, half3(.62h, .45h, .07h), max(c2.x, c2.y) * .55h * yk); }   // ekose örtü
                else if (d == 27) { float r = floor(u.y / .092), k = u.x + fmod(abs(r), 2) * .13; float2 q = float2(frac(k / .26), frac(u.y / .092)); half t = K1(float2(floor(k / .26), r)); half kb = Gur3(u * float2(26, 34) + t * 9); a *= .90h + .10h * t + (kb - .5h) * .22h * yk; a *= 1 + yk * (.10h * smoothstep(.70h, .95h, q.y) - .16h * smoothstep(.30h, .04h, q.y)); a *= 1 - .42h * max(Derz(u.y, .092, .0045), Derz(k, .26, .0045)); }   // beyaz boyalı patlatma tuğla
                else if (d == 28) { float2 q = float2(u.x + u.y, u.y - u.x) * .7071 / .15, h = floor(q), c = q - h; float m = h.x - h.y; m -= 12 * floor(m / 12); bool ya = m < 5.5; float boy = ya ? m + c.x : 11 - m + c.y, en = ya ? c.y : c.x; float2 no = ya ? float2(h.y, h.x - m) : float2(h.x + 71, h.y - 11 + m); half t = K1(no); a *= (.72h + .58h * t) * Lif(float2(boy * .15 + t * 31, en * .15 + no.x), yk); float g = fwidth(q.x) + 1e-4; half bo = max(saturate((.025 - min(en, 1 - en)) / g + .5), saturate((.02 - min(boy, 6 - boy)) / g + .5)) * saturate(.06 / g); a *= 1 - .6h * bo; par = .12h; }   // balıksırtı döşeme
                else if (d == 29) { float2 k = u * float2(16, 27); half t = Gur(k + Gur(u * 5) * 4), t2 = Gur(float2(u.x * 38 + u.y * 9, u.y * 12 - u.x * 21)); a *= .62h + .45h * t + .40h * step(.62h, t2) * yk; a = lerp(a, a * half3(1.12h, .95h, .75h), K1(floor(k * .5))); }   // yonga levha
                else if (d == 30) { float2 h = floor(u / 1.5), q = (frac(u / 1.5) - .5) * 1.5, q2 = (frac(u / 1.5 + .5) - .5) * 1.5; float r = length(q), ac = atan2(q.y, q.x), r2 = length(q2), a2 = atan2(q2.y, q2.x); float g = max(fwidth(u.x), fwidth(u.y)) + .002; half3 altin = half3(.60h, .36h, .08h), yes = half3(.03h, .16h, .15h), krem = half3(.62h, .50h, .32h);
                    half yld = smoothstep(g, -g, r - (.14 + .30 * pow(abs(cos(ac * 4)), 14) + .12 * pow(abs(sin(ac * 4)), 10))), ort = smoothstep(g, -g, r - .10), hal = smoothstep(g, -g, abs(r - .50) - .014), hal2 = smoothstep(g, -g, abs(r - .56) - .035); half kc = smoothstep(g, -g, r2 - (.07 + .09 * abs(cos(a2 * 2)))), kz = smoothstep(g, -g, abs(abs(q2.x) - abs(q2.y)) - .010) * step(r2, .42) * step(.17, r2);
                    a = lerp(a, a * .45h, hal2); a = lerp(a, altin, max(yld, max(hal, kz))); a = lerp(a, yes, ort); a = lerp(a, krem, smoothstep(g, -g, r - .045)); a = lerp(a, krem, kc); a *= .8h + .4h * lerp(.5h, K1(floor(u * 160)), yk); }   // kumarhane halısı
                else if (d == 31) { a *= .97h + .05h * Gur3(u * .9); par = .20h; ek = 0; }   // parlak boya
                half ao = 1;
                #if defined(_SCREEN_SPACE_OCCLUSION)
                    ao = GetScreenSpaceAmbientOcclusion(GetNormalizedScreenSpaceUV(i.cs)).indirectAmbientOcclusion;
                #endif
                half3 L = (i.L * _Guc + _Dip) * ao;
                #if defined(_ADDITIONAL_LIGHTS)
                    InputData inputData = (InputData)0; inputData.positionWS = i.ws; inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); uint say = GetAdditionalLightsCount();
                    LIGHT_LOOP_BEGIN(say)
                        Light q = GetAdditionalLight(lightIndex, i.ws, half4(1, 1, 1, 1)); L += q.color * saturate(dot(n, q.direction)) * q.distanceAttenuation * q.shadowAttenuation;
                    LIGHT_LOOP_END
                #endif
                half3 r = (a + ek) * L + par * (fr * .9h + .05h) * (L * .7h + .03h) * (d == 17 || d == 31 ? a / max(max(a.r, max(a.g, a.b)), .02h) : 1);   // metal ve lake kendi renginde parlar
                return half4(MixFog(r, i.fog), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            struct Y { float4 cs : SV_POSITION; float2 u : TEXCOORD0; nointerpolation half d : TEXCOORD1; };
            Y v(float4 p : POSITION, half4 c : COLOR, float2 u : TEXCOORD0) { Y o; o.cs = TransformObjectToHClip(p.xyz); o.u = u; o.d = round(c.a * 255.0 / 8.0); return o; }
            half4 f(Y i) : SV_Target { Kes((int)(i.d + .5h), i.u); return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthNormals" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            struct Y { float4 cs : SV_POSITION; float2 u : TEXCOORD0; nointerpolation half d : TEXCOORD1; half3 n : TEXCOORD2; };
            Y v(float4 p : POSITION, float3 n : NORMAL, half4 c : COLOR, float2 u : TEXCOORD0) { Y o; o.cs = TransformObjectToHClip(p.xyz); o.u = u; o.d = round(c.a * 255.0 / 8.0); o.n = TransformObjectToWorldNormal(n); return o; }
            half4 f(Y i) : SV_Target { Kes((int)(i.d + .5h), i.u); return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
}
