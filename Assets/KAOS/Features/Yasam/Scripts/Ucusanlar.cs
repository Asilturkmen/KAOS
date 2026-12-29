using UnityEngine;

namespace Kaos.Yasam
{
    /// <summary>Ağaç altında süzülen yapraklar ve güneşte parlayan toz. Bir ağ, bir çizim çağrısı; hareketi Ucusan.shader yapar.</summary>
    public class Ucusanlar : MonoBehaviour
    {
        [SerializeField] Material malzeme;
        [SerializeField] int yaprak = 260, toz = 340;
        Mesh ag;

        void Start()
        {
            if (!malzeme) { enabled = false; return; }
            var n = yaprak + toz;
            var p = new Vector3[n * 4]; var a = new Vector2[n * 4]; var b = new Vector2[n * 4]; var f = new int[n * 6]; var r = new System.Random(5);
            float Z() => (float)r.NextDouble();
            for (var i = 0; i < n; i++)
            {
                Vector2 s = new(Z(), Z()), q = new(Z(), Z());
                for (var k = 0; k < 4; k++) { p[i * 4 + k] = new Vector3(k is 1 or 2 ? 1f : -1f, k > 1 ? 1f : -1f, i < yaprak ? 0f : 1f); a[i * 4 + k] = s; b[i * 4 + k] = q; }
                int v = i * 4, t = i * 6;
                f[t] = v; f[t + 1] = v + 2; f[t + 2] = v + 1; f[t + 3] = v; f[t + 4] = v + 3; f[t + 5] = v + 2;
            }
            ag = new Mesh { name = "Uçuşanlar", vertices = p, uv = a, uv2 = b, triangles = f, bounds = new Bounds(Vector3.zero, Vector3.one * 6000f) };
        }

        void Update()
        {
            if (KaosSettings.LightGraphics) return;
            Graphics.RenderMesh(new RenderParams(malzeme) { worldBounds = ag.bounds, shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off, receiveShadows = true, layer = gameObject.layer }, ag, 0, Matrix4x4.identity);
        }

        void OnDestroy() { if (ag) Destroy(ag); }
    }
}
