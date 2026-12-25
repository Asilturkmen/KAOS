// Fakültenin içi. Tek doku, renk köşelerde; ışık önceden hesaplanmış haritadan (Isik.png: R lamba ve pencere, G yere vuran güneş) okunur.
// Köşe renginin alfası desendir (ArtSource/fakulte/palet.py): 1 karo, 2 asma tavan, 3 duvar boyası, 4 kendi ışığı, 5 ahşap, 6 halı, 7 fayans, 8 parlak
Shader "Kaos/IcMekan"
{
    Properties
    {
        _Doku("Doku", 2D) = "white" {}
        _Isik("Isik haritasi", 2D) = "gray" {}
        _Yer("Bina (x, z, cos, sin)", Vector) = (0, 0, 1, 0)
        _Alan("Harita alani (x0, z0, en, boy)", Vector) = (0, 0, 1, 1)
        _Kat("Kat dosemeleri", Vector) = (0, 3.3, 7, 0)
        _Guc("Isik gucu", Float) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _Doku_ST, _Isik_ST, _Yer, _Alan, _Kat; float _Guc;
        CBUFFER_END
        float _KaosGece;   // gece pencereden vuran güneş lekesi söner
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_Doku); SAMPLER(sampler_Doku); TEXTURE2D(_Isik); SAMPLER(sampler_Isik);
            struct G { float4 p : POSITION; float3 n : NORMAL; half4 c : COLOR; float2 uv : TEXCOORD0; };
            struct Y { float4 cs : SV_POSITION; float3 b : TEXCOORD0; half3 nb : TEXCOORD1; half4 c : COLOR; float2 uv : TEXCOORD2; float3 ws : TEXCOORD3; half fog : TEXCOORD4; nointerpolation half desen : TEXCOORD5; };
            float3 Bina(float3 w) { w.xz -= _Yer.xy; return float3(w.x * _Yer.z + w.z * _Yer.w, w.y, -w.x * _Yer.w + w.z * _Yer.z); }
            half3 Dogrusal(half3 c) { return c * (c * (c * 0.305306011h + 0.682171111h) + 0.012522878h); }
            Y v(G i)
            {
                Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.b = Bina(o.ws); float3 n = TransformObjectToWorldNormal(i.n);
                o.nb = half3(n.x * _Yer.z + n.z * _Yer.w, n.y, -n.x * _Yer.w + n.z * _Yer.z); o.c = half4(Dogrusal(i.c.rgb), 1); o.desen = round(i.c.a * 255.0 / 16.0); o.uv = i.uv; o.fog = ComputeFogFactor(o.cs.z); return o;
            }
            float Karma(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x); }
            half Cizgi(float2 p, float ara, float kalin) { float2 q = p / ara, d = abs(frac(q - .5) - .5) * ara, w = fwidth(p) + 1e-4; float2 c = saturate((kalin - d) / w + .5) * saturate(kalin * 2 / w); return max(c.x, c.y); }
            half4 f(Y i) : SV_Target
            {
                half3 n = normalize(i.nb), r = SAMPLE_TEXTURE2D(_Doku, sampler_Doku, i.uv).rgb * i.c.rgb; float3 p = i.b; int d = (int)(i.desen + .5h);
                half3 bak = normalize(GetWorldSpaceViewDir(i.ws)); half3 bb = half3(bak.x * _Yer.z + bak.z * _Yer.w, bak.y, -bak.x * _Yer.w + bak.z * _Yer.z); half fr = pow(1 - saturate(dot(n, bb)), 4);
                half yakin = saturate(1 - length(fwidth(p)) * 60);
                if (d == 4) return half4(MixFog(r * 1.25h, i.fog), 1);
                half kat = p.y < _Kat.y - .25 ? 0 : p.y < _Kat.z - .25 ? 1 : 2; float y0 = kat < .5h ? _Kat.x : kat < 1.5h ? _Kat.y : _Kat.z, h = p.y - y0;
                float2 yuz = abs(n.x) > abs(n.z) ? p.zy : p.xy; half parlak = 0;
                if (d == 1) { half c = Cizgi(p.xz, .6, .004); half2 kf = floor(p.xz / .6); r *= .97h + .06h * Karma(kf); half2 t = floor(p.xz * 70); half k = Karma(t); r = lerp(r, r * (k > .93 ? .55h : k > .86 ? 1.18h : 1), yakin); r *= 1 - .35h * c; parlak = .22h; }
                else if (d == 2) { half c = n.y < -.5h ? Cizgi(p.xz, .6, .006) : 0; r *= 1 - .22h * c; half k = Karma(floor(p.xz * 90)); r *= 1 - .14h * yakin * step(.86h, k); }
                else if (d == 3) { half alt = step(h, 1.12); r = lerp(r, r * half3(.66h, .76h, .86h), alt); half s = saturate((.022 - abs(h - 1.12)) / max(fwidth(h), 1e-4) + .5); r = lerp(r, half3(.022h, .05h, .14h), s); }
                else if (d == 5) { bool yer = n.y > .9h && abs(h) < .05; if (yer) { float s = floor(p.z / .15), a = p.x + Karma(float2(s, 3)) * 2; r *= .82h + .3h * Karma(float2(s, floor(a / 1.4))); r *= 1 - .4h * Cizgi(float2(9, p.z), .15, .002); r *= .94h + .12h * Karma(floor(float2(p.x * 9, p.z * 160))) * yakin; parlak = .16h; }
                    else { float2 q = n.y > .9h ? p.xz : yuz; r *= .93h + .14h * Karma(floor(float2(q.x * 7, q.y * 190))) * yakin; parlak = .05h; } }
                else if (d == 6) { half k = Karma(floor(p.xz * 130)); r *= lerp(1, .78h + .44h * k, yakin); r *= .96h + .08h * fmod(floor(p.x / .5) + floor(p.z / .5) + 400, 2); }
                else if (d == 7) { float2 q = abs(n.y) > .9h ? p.xz : yuz; r *= 1 - .3h * Cizgi(q, .2, .003); r *= .97h + .05h * Karma(floor(q / .2)); parlak = .28h; }
                else if (d == 8) parlak = .38h;

                float2 m = saturate((p.xz + n.xz * .16 - _Alan.xy) / _Alan.zw); half4 L = SAMPLE_TEXTURE2D(_Isik, sampler_Isik, float2((m.x * .998 + .001 + kat) / 3, m.y)); half ao = 1;
                #if defined(_SCREEN_SPACE_OCCLUSION)
                    ao = GetScreenSpaceAmbientOcclusion(GetNormalizedScreenSpaceUV(i.cs)).indirectAmbientOcclusion;
                #endif
                half yon = n.y > .5h ? 1 : n.y < -.5h ? (d == 2 ? .97h : .62h) : .86h + .07h * n.x + .05h * n.z; half3 isik = L.r * 1.25h * yon * ao * _Guc * half3(1, .975h, .93h);
                if (d == 0 || d == 5 || d == 8) isik *= lerp(.74h, 1, saturate(h * 1.25 + .1));
                if (d == 3 || d == 7) isik *= lerp(.86h, 1, saturate(h * 3)) * lerp(.9h, 1, saturate((3.05 - h) * 2));
                isik += L.g * (1 - _KaosGece) * saturate(n.y) * saturate(1.3 - h) * half3(1.25h, 1.1h, .82h) * ao;
                r = r * isik + parlak * (fr * .8h + .03h) * L.r * half3(1, .98h, .94h); return half4(MixFog(r, i.fog), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            float4 v(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
            half4 f() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthNormals" }
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            struct Y { float4 cs : SV_POSITION; half3 n : TEXCOORD0; };
            Y v(float4 p : POSITION, float3 n : NORMAL) { Y o; o.cs = TransformObjectToHClip(p.xyz); o.n = TransformObjectToWorldNormal(n); return o; }
            half4 f(Y i) : SV_Target { return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
}
