using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.Silahlar
{
    /// <summary>Kılıcın havada bıraktığı parlak yay. Keskin ucun son yerlerinden her kare bir şerit örer.</summary>
    public class KatanaIzi : MonoBehaviour
    {
        const float Omur = 0.13f;
        const int Ara = 5;

        struct An { public Vector3 dip, uc; public float saat, guc; }
        readonly List<An> anlar = new();
        readonly List<Vector3> v = new();
        readonly List<Vector2> u = new();
        readonly List<Color> c = new();
        readonly List<int> t = new();
        Mesh ag;
        Material mal;
        Transform kam;

        /// <summary>0 kapalı. Savururken 1, atılmada 1'den büyük.</summary>
        public float Guc { get; set; }
        public Color Renk { get; set; } = new(0.75f, 0.9f, 1f);
        /// <summary>Kılıcın üstünde dip ve uç (yerel).</summary>
        public Vector3 Dip = new(0f, 0f, 0.14f), Uc = new(0f, 0f, 0.76f);

        void Awake()
        {
            ag = new Mesh { name = "Kılıç izi" };
            ag.MarkDynamic();
            mal = Resources.Load<Material>("KaosKatana/Iz");
        }

        void OnDestroy() { if (ag) Destroy(ag); }
        void OnDisable() => anlar.Clear();

        void LateUpdate()
        {
            if (!mal) return;
            if (!kam) kam = Camera.main ? Camera.main.transform : null;
            if (!kam) return;
            // kameraya göre saklanır: koşarken iz geride kalmasın, savurmanın biçimi okunsun
            anlar.RemoveAll(a => Time.time - a.saat > Omur);
            if (Guc > 0.01f) anlar.Add(new An { dip = kam.InverseTransformPoint(transform.TransformPoint(Dip)), uc = kam.InverseTransformPoint(transform.TransformPoint(Uc)), saat = Time.time, guc = Guc });
            if (anlar.Count < 2) return;
            v.Clear(); u.Clear(); c.Clear(); t.Clear();
            for (var i = 0; i < anlar.Count - 1; i++)
            {
                An a = anlar[Mathf.Max(0, i - 1)], b = anlar[i], d = anlar[i + 1], e = anlar[Mathf.Min(anlar.Count - 1, i + 2)];
                for (var k = 0; k < Ara; k++)
                {
                    var g = k / (float)Ara;
                    Koy(Egri(a.dip, b.dip, d.dip, e.dip, g), Egri(a.uc, b.uc, d.uc, e.uc, g), Mathf.Lerp(b.saat, d.saat, g), Mathf.Lerp(b.guc, d.guc, g));
                }
            }
            Koy(anlar[^1].dip, anlar[^1].uc, anlar[^1].saat, anlar[^1].guc);
            for (var i = 0; i + 3 < v.Count; i += 2) { t.Add(i); t.Add(i + 1); t.Add(i + 2); t.Add(i + 1); t.Add(i + 3); t.Add(i + 2); }
            ag.Clear();
            ag.SetVertices(v); ag.SetUVs(0, u); ag.SetColors(c); ag.SetTriangles(t, 0);
            ag.bounds = new Bounds(Vector3.zero, Vector3.one * 8f);
            Graphics.RenderMesh(new RenderParams(mal) { shadowCastingMode = ShadowCastingMode.Off, layer = gameObject.layer }, ag, 0, kam.localToWorldMatrix);
        }

        static Vector3 Egri(Vector3 a, Vector3 b, Vector3 c, Vector3 d, float t) =>
            0.5f * (2f * b + (c - a) * t + (2f * a - 5f * b + 4f * c - d) * (t * t) + (3f * b - a - 3f * c + d) * (t * t * t));

        void Koy(Vector3 dip, Vector3 uc, float saat, float guc)
        {
            var y = Mathf.Clamp01((Time.time - saat) / Omur);
            v.Add(Vector3.Lerp(dip, uc, 0.25f * y)); v.Add(uc);
            u.Add(new Vector2(y, 0f)); u.Add(new Vector2(y, 1f));
            var r = Renk * guc;
            r.a = (1f - y) * (1f - y) * Mathf.Min(1f, guc);
            c.Add(r); c.Add(r);
        }
    }
}
