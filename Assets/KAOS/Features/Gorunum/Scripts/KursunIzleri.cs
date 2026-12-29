using System.Collections.Generic;
using Kaos.Araclar;
using Kaos.Kampus;
using UnityEngine;

namespace Kaos.Gorunum
{
    public enum IzTuru { Metal, Cam, Beton, Toprak, Ahsap, Yanik }

    /// <summary>
    /// Mermi izleri. Araca gelen mermi, aracın çizilen yüzeyine denk getirilir: sacda delik ve göçük, camda önce çatlak sonra kırılma.
    /// İzler sabit bir havuzdan gelir, dolunca en eskisi yenisinin yerine geçer.
    /// </summary>
    public class KursunIzleri : MonoBehaviour
    {
        const int Havuz = 150;
        static readonly (int x, int y)[][] Gozler = { new[] { (0, 0), (2, 1) }, new[] { (1, 0), (3, 1) }, new[] { (2, 0) }, new[] { (3, 0) }, new[] { (0, 1) }, new[] { (1, 1) } };

        public static KursunIzleri Ornek { get; private set; }

        readonly Transform[] izler = new Transform[Havuz];
        readonly MeshFilter[] aglar = new MeshFilter[Havuz];
        readonly Dictionary<(int, int), Mesh> kareler = new();
        Material mal;
        int sira;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Dogur() { if (KaosGame.Instance) new GameObject("Kurşun izleri").AddComponent<KursunIzleri>(); }

        void Awake()
        {
            Ornek = this;
            var s = Resources.Load<Material>("KaosGorunum/Iz");
            if (!s) { enabled = false; return; }
            mal = new Material(s) { enableInstancing = true };
            mal.SetTexture("_BaseMap", Resources.Load<Texture2D>("KaosGorunum/KursunIzi"));
            CombatFx.Isabet += Isabet;
        }

        void OnDestroy()
        {
            CombatFx.Isabet -= Isabet;
            foreach (var m in kareler.Values) Destroy(m);
            if (mal) Destroy(mal);
        }

        Mesh Kare((int x, int y) g)
        {
            if (kareler.TryGetValue(g, out var m)) return m;
            float u = g.x / 4f, v = 1f - (g.y + 1) / 2f;
            m = new Mesh { name = "İz", vertices = new[] { new Vector3(-.5f, -.5f), new Vector3(.5f, -.5f), new Vector3(.5f, .5f), new Vector3(-.5f, .5f) }, normals = new[] { Vector3.forward, Vector3.forward, Vector3.forward, Vector3.forward }, uv = new[] { new Vector2(u, v), new Vector2(u + .25f, v), new Vector2(u + .25f, v + .5f), new Vector2(u, v + .5f) }, triangles = new[] { 0, 2, 1, 0, 3, 2 } };
            return kareler[g] = m;
        }

        /// <summary>Yüzeye bir iz koyar. ust: izin birlikte hareket edeceği obje, sabit yüzeyde null.</summary>
        public void Koy(IzTuru tur, Vector3 yer, Vector3 normal, float boy, Transform ust = null)
        {
            if (!mal) return;
            var i = sira;
            sira = (sira + 1) % Havuz;
            if (!izler[i])   // üstünde durduğu parça yok edilmişse iz de gitmiştir
            {
                var o = new GameObject("İz", typeof(MeshFilter), typeof(MeshRenderer));
                izler[i] = o.transform;
                aglar[i] = o.GetComponent<MeshFilter>();
                var r = o.GetComponent<MeshRenderer>();
                r.sharedMaterial = mal;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            var g = Gozler[(int)tur];
            aglar[i].sharedMesh = Kare(g[Random.Range(0, g.Length)]);
            var t = izler[i];
            t.SetParent(null, false);
            t.SetPositionAndRotation(yer + normal * 0.004f, Quaternion.LookRotation(normal, Random.onUnitSphere));
            t.localScale = Vector3.one * boy;
            t.SetParent(ust ? ust : transform, true);
            t.gameObject.SetActive(true);
        }

        void Isabet(Vector3 yer, Vector3 normal, Vector3 yon, Collider c)
        {
            var hasar = c.GetComponentInParent<AracHasar>();
            if (hasar)
            {
                if (!hasar.Kursun(yer, yon, out var p, out var n, out var parca, out var cam, out var kirildi) || kirildi) return;
                Koy(cam ? IzTuru.Cam : IzTuru.Metal, p, n, cam ? Random.Range(.30f, .46f) : Random.Range(.085f, .12f), parca);
                return;
            }
            if (c.GetComponentInParent<Health>() || c.attachedRigidbody) return;
            var arazi = yer.y - KampusKotu.Yukseklik(yer) < 0.10f;
            var tur = !arazi ? c is CapsuleCollider ? IzTuru.Ahsap : IzTuru.Beton : Ses.SesZemini.Arazi(yer.x, yer.z) is Ses.Yuzey.Cim or Ses.Yuzey.Toprak or Ses.Yuzey.Kum ? IzTuru.Toprak : IzTuru.Beton;
            Koy(tur, yer, normal, tur == IzTuru.Toprak ? .20f : Random.Range(.11f, .16f));
        }
    }
}
