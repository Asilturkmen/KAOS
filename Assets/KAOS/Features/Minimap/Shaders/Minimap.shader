// Minimap: harita dokusunun bir bölümünü döndürerek çizer, istenirse yuvarlak keser ve kenarına halka koyar.
Shader "Kaos/Minimap"
{
    Properties
    {
        _MainTex ("Harita", 2D) = "white" {}
        _Merkez ("Merkez uv, yarıçap", Vector) = (.5, .5, .05, 0)
        _Donus ("cos, sin", Vector) = (1, 0, 0, 0)
        _Yuvarlak ("Yuvarlak", Float) = 1
        _Kalin ("Bir piksel", Float) = .01
    }
    SubShader
    {
        Tags { "Queue" = "Overlay" "RenderType" = "Transparent" }
        Cull Off ZWrite Off ZTest Always Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex; float4 _Merkez, _Donus; float _Yuvarlak, _Kalin;
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };
            v2f vert(appdata_img v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.uv = v.texcoord; return o; }
            fixed4 frag(v2f i) : SV_Target
            {
                float2 p = i.uv * 2 - 1;
                float2 d = float2(p.x * _Donus.x + p.y * _Donus.y, -p.x * _Donus.y + p.y * _Donus.x) * _Merkez.z;
                float2 uv = _Merkez.xy + d;
                fixed3 c = tex2D(_MainTex, uv).rgb;
                #ifndef UNITY_COLORSPACE_GAMMA
                c = LinearToGammaSpace(c);   // OnGUI doğrudan ekrana yazar
                #endif
                float2 dis = max(abs(uv - .5) - .5, 0);
                c = lerp(c, fixed3(.36, .33, .28), step(1e-5, dis.x + dis.y));
                float r = _Yuvarlak > .5 ? length(p) : max(abs(p.x), abs(p.y));
                float kenar = _Yuvarlak > .5 ? .955 : .992;
                float e = _Kalin * 1.5;
                c = lerp(c * (1 - .18 * smoothstep(.6, 1, r) * _Yuvarlak), fixed3(.075, .09, .11), smoothstep(kenar - e, kenar + e, r));
                c = lerp(c, fixed3(.93, .94, .95), smoothstep(1 - _Kalin * 5 - e, 1 - _Kalin * 5 + e, r) * .85);
                fixed a = 1 - smoothstep(1 - e * 1.6, 1, r);
                return fixed4(c, a);
            }
            ENDHLSL
        }
    }
}
