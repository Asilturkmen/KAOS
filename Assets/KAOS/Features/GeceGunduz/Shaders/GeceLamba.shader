// Sokak lambalarının ucundaki parıltı. Bütün lambalar tek ağdadır: köşe yeri lambanın başı, uv.xy köşe, uv.z yarıçap, uv.w lambaya özel sayı.
Shader "Kaos/GeceLamba"
{
    Properties { _Guc("Guc", Range(0, 4)) = 1 _Hale("Hale", Range(0, 1)) = .16 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+10" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend One One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex v
            #pragma fragment f
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half _Guc, _Hale;
            CBUFFER_END
            float _KaosFener;
            struct G { float4 p : POSITION; float4 u : TEXCOORD0; half4 c : COLOR; };
            struct Y { float4 cs : SV_POSITION; float2 u : TEXCOORD0; half3 c : TEXCOORD1; };
            Y v(G i)
            {
                Y o; float3 m = TransformObjectToWorld(i.p.xyz), b = GetCameraPositionWS() - m; float u = max(length(b), .01);
                half yanik = saturate(_KaosFener * 1.6 - i.u.w * .6);
                float r = max(i.u.z * 5, u * .009) * step(.001, yanik);   // uzaktaki lamba tek noktaya inip titremesin
                float3 w = m + (UNITY_MATRIX_V[0].xyz * i.u.x + UNITY_MATRIX_V[1].xyz * i.u.y) * r + b / u * min(.45, u * .5);
                o.cs = TransformWorldToHClip(w); o.u = i.u.xy; o.c = i.c.rgb * yanik * _Guc * saturate(u * unity_FogParams.z + unity_FogParams.w); return o;
            }
            half4 f(Y i) : SV_Target
            {
                float q = dot(i.u, i.u); half h = saturate(1 - sqrt(q));
                return half4(i.c * (exp(-q * 55) * 3.2h + h * h * h * _Hale), 1);
            }
            ENDHLSL
        }
    }
}
