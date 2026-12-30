// Dükkân ve kapı camı. Yakından saydamdır; uzakta iç mekân çizilmediği için camın arkasını kendisi canlandırır:
// raflar, tezgâh hizası ve tavan lambaları. Gece dükkân içeriden aydınlıktır. Göğü yansıtır.
Shader "Kaos/IcCam"
{
    Properties { _Renk("Cam", Color) = (.5, .66, .74, .2) _Uzak("Uzak rengi", Color) = (.1, .14, .19, 1) _Aralik("Kapanma (m)", Vector) = (24, 34, 0, 0) }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend SrcAlpha OneMinusSrcAlpha, Zero One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Renk, _Uzak; float4 _Aralik;
            CBUFFER_END
            #include "../../Gorunum/Shaders/KaosOrtak.hlsl"
            struct Y { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; };
            Y v(float4 p : POSITION, float3 n : NORMAL) { Y o; o.ws = TransformObjectToWorld(p.xyz); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(n); return o; }
            half Zar(float2 p) { return frac(sin(dot(p, float2(12.9898, 78.233))) * 43758.5453); }
            half3 Sahte(float3 ws, half3 n, half3 V)
            {   // camın 1,6 m arkasındaki düzlemde raf ve ürünler, 2,6 m yukarıda lambalar
                float3 T = normalize(cross(float3(0, 1, 0), (float3)n) + float3(1e-4, 0, 0)); float yan = dot(ws, T) - dot(V, T) / max(abs(dot(V, n)), .25) * 1.6, h = ws.y - KaosArazi(ws.xz) - V.y / max(abs(dot(V, n)), .25) * 1.6;
                float2 k = floor(float2(yan * 1.9, h * 2.4)); half z = Zar(k); half3 urun = lerp(half3(.55h, .42h, .30h), half3(.75h, .70h, .62h), z); urun = z > .82h ? half3(.62h, .18h, .12h) : z < .12h ? half3(.14h, .28h, .42h) : urun;
                half raf = step(.86h, frac(h * 2.4)), dolu = step(.25, h) * step(h, 2.1); half3 r = lerp(half3(.70h, .62h, .50h), lerp(urun, half3(.22h, .17h, .13h), raf), dolu * .8h) * lerp(.35h, 1, smoothstep(0, 2.2, h));
                half lamba = smoothstep(.16, .06, abs(frac(yan * .42) - .5) ) * smoothstep(.12, .05, abs(h - 2.75)); return r + lamba * 3;
            }
            half4 f(Y i) : SV_Target
            {
                float3 b = GetCameraPositionWS() - i.ws; float uz = length(b); half3 V = b / uz, n = normalize(i.n); if (dot(n, V) < 0) n = -n; half u = smoothstep(_Aralik.x, _Aralik.y, uz), nv = saturate(dot(V, n)), fr = .04h + .96h * pow(1 - nv, 5);
                Light l = KaosGunes(i.ws); half3 yan = normalize(n + .010h * sin(i.ws.yzx * 1.9)), R = reflect(-V, yan), gok = GlossyEnvironmentReflection(R, .04h, 1); half3 ic = Sahte(i.ws, n, V) * lerp(l.color * .045h + .05h, half3(1.05h, .82h, .55h), _KaosGece);
                half parilti = saturate(sin((i.ws.x + i.ws.z) * 3 + i.ws.y * 2.4) * 6 - 5) * .10h * (1 - .85h * _KaosGece);
                half3 uzak = ic * (1 - fr) + gok * fr * 1.3h, yakin = _Renk.rgb * (1 - .75h * _KaosGece) * .6h + gok * fr * 1.4h + parilti; half ay = saturate(_Renk.a + fr * .75h + parilti);
                return half4(lerp(yakin, uzak, u) + l.color * l.shadowAttenuation * pow(saturate(dot(R, l.direction)), 600) * 5, lerp(ay, 1, u));
            }
            ENDHLSL
        }
    }
}
