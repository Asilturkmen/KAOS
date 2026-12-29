// Yüzeye yapışan iz: kurşun deliği, cam çatlağı, yanık. Altındaki yüzeyle aynı ışığı alır.
Shader "Kaos/Iz"
{
    Properties { _BaseMap("Doku", 2D) = "white" {} _Parlak("Kenar parlamasi", Range(0,1)) = .3 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent-200" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend SrcAlpha OneMinusSrcAlpha, Zero One ZWrite Off Offset -2, -2 Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex v
            #pragma fragment f
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST; float _Parlak;
            CBUFFER_END
            #include "KaosOrtak.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            struct G { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct Y { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; half3 n : TEXCOORD2; };
            Y v(G i) { UNITY_SETUP_INSTANCE_ID(i); Y o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); return o; }
            half4 f(Y i) : SV_Target
            {
                half4 t = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv); Light l = KaosGunes(i.ws); half3 n = normalize(i.n), V = GetWorldSpaceNormalizeViewDir(i.ws);
                half3 isik = l.color * (saturate(dot(n, l.direction)) * l.shadowAttenuation) + SampleSH(n); half par = pow(saturate(dot(n, normalize(l.direction + V))), 40) * _Parlak * l.shadowAttenuation;
                return half4(t.rgb * isik + l.color * par * t.r, t.a * saturate(2 - length(i.ws - _WorldSpaceCameraPos) * .02));
            }
            ENDHLSL
        }
    }
}
