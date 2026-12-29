// Ağaç altında süzülen yapraklar ve havadaki toz. Tek ağ, tek çizim: yeri, dönüşü ve ömrü tamamen burada hesaplanır.
// Köşe: p.xy yaprağın köşesi (-1..1), p.z tür (0 yaprak, 1 toz); uv.xy ve uv2.xy tanecik sayıları (0..1).
Shader "Kaos/Ucusan"
{
    Properties { _Kutu("Kutu (m)", Vector) = (36, 9, 36, 0) }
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
            float4 _Kutu;
            CBUFFER_END
            #include "../../Gorunum/Shaders/KaosOrtak.hlsl"
            struct G { float4 p : POSITION; float2 a : TEXCOORD0; float2 b : TEXCOORD1; }; struct Y { float4 cs : SV_POSITION; float2 u : TEXCOORD0; half4 renk : TEXCOORD1; half toz : TEXCOORD2; };
            Y v(G i)
            {
                Y o; float t = _Time.y; bool toz = i.p.z > .5; float hiz = toz ? .05 : .45 + .35 * i.b.x; float3 goz = _WorldSpaceCameraPos, k = toz ? float3(14, 5, 14) : _Kutu.xyz, s = float3(i.a, i.b.y);
                float3 akis = float3(.35, 0, .16) * (toz ? .5 : 1) * t; akis.y = -hiz * t; float3 p = (frac(s + (akis - goz) / k) - .5) * k + goz;
                if (!toz) p.xz += float2(sin(t * 1.3 + i.b.x * 40), cos(t * 1.1 + i.a.x * 40)) * .35;
                float yer = KaosArazi(p.xz), ustu = p.y - yer; half4 d = SAMPLE_TEXTURE2D_LOD(_KaosDunya, sampler_KaosDunya, (p.xz - _KaosDunyaAlan.xy) * _KaosDunyaAlan.zw, 1) * step(.5, _KaosHazir); half var_ = toz ? saturate(1.2 - _KaosGece * 1.2) : smoothstep(.12, .4, d.b); var_ *= saturate(ustu * 4) * saturate((toz ? 3.5 : 6.5) - ustu);
                float3 f = p - goz; float uz = length(f); var_ *= saturate(uz * (toz ? 1.5 : .8) - .5) * saturate(2.4 - uz / (k.x * .5) * 1.7);
                float a1 = t * (1.5 + i.b.x * 2) + i.a.x * 50, a2 = t * (1.1 + i.a.y * 1.7) + i.b.y * 50; float3 X = float3(cos(a1), sin(a1) * .6, sin(a1) * .8), Z = normalize(cross(X, float3(sin(a2), cos(a2), .3))); if (toz) { X = UNITY_MATRIX_V[0].xyz; Z = UNITY_MATRIX_V[1].xyz; }
                float boy = (toz ? .0045 + .004 * i.b.x : .026 + .020 * i.b.x) * step(.01, var_); p += (X * i.p.x + Z * i.p.y * (toz ? 1 : .55)) * boy; o.cs = TransformWorldToHClip(p); o.u = i.p.xy; o.toz = toz;
                Light l = KaosGunes(p); half3 V = -f / max(uz, .01); half3 isik = l.color * l.shadowAttenuation; half karsi = pow(saturate(dot(-V, l.direction)), 6);
                o.renk = toz ? half4(isik * (.15h + 3 * karsi), (.12h + .5h * karsi) * var_ * l.shadowAttenuation) : half4(lerp(half3(.22h, .20h, .06h), half3(.36h, .20h, .06h), i.a.x) * (isik * (abs(dot(Z, l.direction)) * .8h + .25h + karsi) + SampleSH(half3(0, 1, 0))), var_); return o;
            }
            half4 f(Y i) : SV_Target
            {
                half r = i.toz > .5h ? saturate(1 - dot(i.u, i.u)) : smoothstep(1, .85h, dot(i.u * half2(1, 1 + .5h * i.u.x), i.u * half2(1, 1 + .5h * i.u.x))); half damar = i.toz > .5h ? 1 : 1 - .3h * smoothstep(.10h, .02h, abs(i.u.y)); return half4(i.renk.rgb * damar, i.renk.a * r);
            }
            ENDHLSL
        }
    }
}
