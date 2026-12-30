using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Silahlar
{
    public enum Uzuv { Kafa, SagKol, SolKol, SagOnKol, SolOnKol, SagBacak, SolBacak, SagBaldir, SolBaldir, Bel }

    /// <summary>
    /// Bir insanı kılıç düzlemi boyunca keser: gövdenin ağından uzvu ayırır, iki kesiği de etle kapatır, kopan parçayı fiziğe bırakır.
    /// Ağı okunabilen ve insansı iskeleti olan her KaosCharacter kesilir. Canı yeniden dolan karakter kendiliğinden bütünlenir.
    /// </summary>
    public class Kesme : MonoBehaviour
    {
        class Ham { public Vector3[] v, n; public Vector4[] t; public Vector2[] u; public BoneWeight[] w; public int[][] uc; }
        static readonly Dictionary<Mesh, Ham> hamlar = new();
        static readonly Queue<GameObject> parcalar = new();
        const int EnCokParca = 14;
        static Material et;

        readonly HashSet<Uzuv> kopan = new();
        readonly List<Transform> kopanKemik = new();
        SkinnedMeshRenderer[] cizim;
        Mesh[] asil;
        Material[][] asilMalzeme;
        Mesh[] simdiki;
        Health can;
        float bakma;
        bool oldu;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() { hamlar.Clear(); parcalar.Clear(); et = null; }

        static (HumanBodyBones kok, HumanBodyBones sonraki) Kemik(Uzuv u) => u switch
        {
            Uzuv.Kafa => (HumanBodyBones.Neck, HumanBodyBones.Head),
            Uzuv.SagKol => (HumanBodyBones.RightUpperArm, HumanBodyBones.RightLowerArm),
            Uzuv.SolKol => (HumanBodyBones.LeftUpperArm, HumanBodyBones.LeftLowerArm),
            Uzuv.SagOnKol => (HumanBodyBones.RightLowerArm, HumanBodyBones.RightHand),
            Uzuv.SolOnKol => (HumanBodyBones.LeftLowerArm, HumanBodyBones.LeftHand),
            Uzuv.SagBacak => (HumanBodyBones.RightUpperLeg, HumanBodyBones.RightLowerLeg),
            Uzuv.SolBacak => (HumanBodyBones.LeftUpperLeg, HumanBodyBones.LeftLowerLeg),
            Uzuv.SagBaldir => (HumanBodyBones.RightLowerLeg, HumanBodyBones.RightFoot),
            Uzuv.SolBaldir => (HumanBodyBones.LeftLowerLeg, HumanBodyBones.LeftFoot),
            _ => (HumanBodyBones.Spine, HumanBodyBones.Chest),
        };

        /// <summary>Kesik kemiğin neresinden geçer: 0 kök eklem, 1 sonraki eklem.</summary>
        static float Yeri(Uzuv u) => u switch { Uzuv.Kafa => 0.45f, Uzuv.Bel => 0.5f, Uzuv.SagBacak or Uzuv.SolBacak => 0.42f, Uzuv.SagKol or Uzuv.SolKol => 0.45f, _ => 0.4f };

        public static bool Kesilir(KaosCharacter k)
        {
            if (!k || !k.TryGetComponent<Animator>(out var a) || !a.isHuman) return false;
            foreach (var r in k.GetComponentsInChildren<SkinnedMeshRenderer>()) if (r.sharedMesh && r.sharedMesh.isReadable) return true;
            return false;
        }

        /// <summary>Bakış ışınına en yakın uzvu seçer. genis: beli de seçebilen ağır vuruş.</summary>
        public static bool Sec(KaosCharacter k, Ray bakis, bool genis, out Uzuv secilen, out float kafaUzakligi)
        {
            secilen = Uzuv.Kafa;
            kafaUzakligi = 9f;
            if (!k.TryGetComponent<Animator>(out var a) || !a.isHuman) return false;
            k.TryGetComponent<Kesme>(out var eski);
            var en = float.MaxValue;
            for (var u = Uzuv.Kafa; u <= Uzuv.Bel; u++)
            {
                if (u == Uzuv.Bel && !genis || eski && eski.Koptu(u)) continue;
                var (kb, sb) = Kemik(u);
                Transform t0 = a.GetBoneTransform(kb), t1 = a.GetBoneTransform(sb);
                if (!t0 || !t1) continue;
                Vector3 p0 = t0.position, p1 = u == Uzuv.Kafa ? t1.position + a.transform.up * 0.14f : t1.position;
                var d = Uzaklik(bakis, p0, p1);
                if (u == Uzuv.Kafa) { kafaUzakligi = d; d -= 0.07f; }
                if (u == Uzuv.Bel) d -= 0.16f;
                if (u is Uzuv.SagOnKol or Uzuv.SolOnKol) d += 0.05f;
                if (d < en) (en, secilen) = (d, u);
            }
            return en < float.MaxValue;
        }

        static float Uzaklik(Ray r, Vector3 a, Vector3 b)
        {
            var en = float.MaxValue;
            for (var i = 0; i <= 4; i++)
            {
                var p = Vector3.Lerp(a, b, i / 4f);
                var t = Mathf.Max(0f, Vector3.Dot(p - r.origin, r.direction));
                en = Mathf.Min(en, Vector3.Distance(r.origin + r.direction * t, p));
            }
            return en;
        }

        bool Koptu(Uzuv u) => kopan.Contains(u)
            || u == Uzuv.SagOnKol && kopan.Contains(Uzuv.SagKol) || u == Uzuv.SolOnKol && kopan.Contains(Uzuv.SolKol)
            || u == Uzuv.SagBaldir && kopan.Contains(Uzuv.SagBacak) || u == Uzuv.SolBaldir && kopan.Contains(Uzuv.SolBacak)
            || kopan.Contains(Uzuv.Bel) && u is Uzuv.Kafa or Uzuv.SagKol or Uzuv.SolKol or Uzuv.SagOnKol or Uzuv.SolOnKol && kopan.Contains(Uzuv.Bel);

        /// <summary>Uzvu keser. duzlem: kılıcın geçtiği düzlemin normali, savrulma: kopan parçanın hızı.</summary>
        public static GameObject Kes(KaosCharacter k, Uzuv u, Vector3 duzlem, Vector3 savrulma)
        {
            if (!Kan.Acik || !Kesilir(k)) return null;
            if (!k.TryGetComponent<Kesme>(out var s)) s = k.gameObject.AddComponent<Kesme>();
            return s.Koptu(u) ? null : s.Ayir(u, duzlem, savrulma);
        }

        void Hazirla()
        {
            if (cizim != null) return;
            var l = new List<SkinnedMeshRenderer>();
            foreach (var r in GetComponentsInChildren<SkinnedMeshRenderer>()) if (r.sharedMesh && r.sharedMesh.isReadable) l.Add(r);
            cizim = l.ToArray();
            asil = System.Array.ConvertAll(cizim, r => r.sharedMesh);
            asilMalzeme = System.Array.ConvertAll(cizim, r => r.sharedMaterials);
            simdiki = new Mesh[cizim.Length];
            can = GetComponentInParent<Health>();
        }

        static Ham Oku(Mesh m)
        {
            if (hamlar.TryGetValue(m, out var h)) return h;
            h = new Ham { v = m.vertices, n = m.normals, t = m.tangents, u = m.uv, w = m.boneWeights, uc = new int[m.subMeshCount][] };
            if (h.t.Length == 0) h.t = new Vector4[h.v.Length];
            if (h.u.Length == 0) h.u = new Vector2[h.v.Length];
            for (var i = 0; i < h.uc.Length; i++) h.uc[i] = m.GetTriangles(i);
            return h;
        }

        /// <summary>İlk kesikte takılma olmasın diye ağı önceden okur.</summary>
        public static void Isit(KaosCharacter k)
        {
            foreach (var r in k.GetComponentsInChildren<SkinnedMeshRenderer>()) if (r.sharedMesh && r.sharedMesh.isReadable) hamlar[r.sharedMesh] = Oku(r.sharedMesh);
        }

        GameObject Ayir(Uzuv u, Vector3 duzlem, Vector3 savrulma)
        {
            Hazirla();
            var a = GetComponent<Animator>();
            var (kb, sb) = Kemik(u);
            Transform kok = a.GetBoneTransform(kb), son = a.GetBoneTransform(sb);
            var eksen = (son.position - kok.position).normalized;
            if (Vector3.Dot(duzlem, eksen) < 0f) duzlem = -duzlem;
            var N = Vector3.RotateTowards(eksen, duzlem.normalized, 46f * Mathf.Deg2Rad, 0f);   // çok yatık kesik eklemi dağıtır
            var P = Vector3.Lerp(kok.position, son.position, Yeri(u));
            if (!et) et = Resources.Load<Material>("KaosKatana/Et");

            var parca = new GameObject("Kopan " + u);
            parca.transform.position = Vector3.Lerp(P, son.position, 0.5f);
            var bos = true;
            for (var i = 0; i < cizim.Length; i++) bos &= !Bol(i, kok, son, P, N, parca);
            if (bos) { Destroy(parca); return null; }
            kopan.Add(u);
            kopanKemik.Add(kok);
            Fizik(parca, savrulma, u);
            Yigilma.Birak(GetComponent<KaosCharacter>(), son);
            Kan.Kesik(kok, P, N, u is Uzuv.Kafa or Uzuv.Bel ? 1.5f : 1f);
            Kan.Kesik(parca.transform, P, -N, 0.6f);
            oldu = true;
            return parca;
        }

        // Kalan ve kopan yarının toplandığı yer
        class Yapi
        {
            public readonly List<Vector3> v = new(), n = new();
            public readonly List<Vector4> t = new();
            public readonly List<Vector2> u = new();
            public readonly List<BoneWeight> w = new();
            public readonly List<int>[] uc;
            public readonly Dictionary<int, int> no = new();
            public readonly List<(int a, int b)> kesit = new();
            public Yapi(int alt) { uc = new List<int>[alt + 1]; for (var i = 0; i <= alt; i++) uc[i] = new List<int>(); }
        }

        bool Bol(int sira, Transform kok, Transform son, Vector3 P, Vector3 N, GameObject parca)
        {
            var r = cizim[sira];
            var m = r.sharedMesh;
            var h = m == asil[sira] ? hamlar.TryGetValue(m, out var hazir) ? hazir : hamlar[m] = Oku(m) : Oku(m);
            var alt = h.uc.Length;
            var etVar = simdiki[sira] != null;   // daha önce kesilmiş ağın son parçası etin kendisidir
            var kemikler = r.bones;
            var uzuv = new int[kemikler.Length];   // 0 gövde, 1 kesilen kemik, 2 onun ucu
            for (var i = 0; i < kemikler.Length; i++) uzuv[i] = kemikler[i].IsChildOf(son) ? 2 : kemikler[i].IsChildOf(kok) ? 1 : 0;

            var pis = new Mesh();
            r.BakeMesh(pis, true);
            var dunya = pis.vertices;
            var dunyaN = pis.normals;
            Destroy(pis);
            var M = r.transform.localToWorldMatrix;
            var f = new float[dunya.Length];
            var kesilen = false;
            for (var i = 0; i < dunya.Length; i++)
            {
                dunya[i] = M.MultiplyPoint3x4(dunya[i]);
                dunyaN[i] = M.MultiplyVector(dunyaN[i]).normalized;
                var w = h.w[i];
                float uc = 0f, orta = 0f;
                void Topla(int b, float a) { if (uzuv[b] == 2) uc += a; else if (uzuv[b] == 1) orta += a; }
                Topla(w.boneIndex0, w.weight0); Topla(w.boneIndex1, w.weight1); Topla(w.boneIndex2, w.weight2); Topla(w.boneIndex3, w.weight3);
                f[i] = uc > 0.5f ? 1f : uc + orta < 0.03f ? -1f : Vector3.Dot(dunya[i] - P, N);
                if (Mathf.Abs(f[i]) < 1e-5f) f[i] = 1e-5f;
                kesilen |= f[i] > 0f;
            }
            if (!kesilen) return false;

            Yapi kalan = new(etVar ? alt - 1 : alt), giden = new(etVar ? alt - 1 : alt);
            var W = parca.transform.worldToLocalMatrix;
            int Koy(Yapi y, int i)
            {
                if (y.no.TryGetValue(i, out var no)) return no;
                y.no[i] = no = y.v.Count;
                if (y == kalan) { y.v.Add(h.v[i]); y.n.Add(h.n[i]); y.w.Add(h.w[i]); }
                else { y.v.Add(W.MultiplyPoint3x4(dunya[i])); y.n.Add(W.MultiplyVector(dunyaN[i])); }
                y.t.Add(h.t[i]); y.u.Add(h.u[i]);
                return no;
            }
            int Ara(Yapi y, int icte, int dista)
            {
                var k = Mathf.Clamp01(f[icte] / (f[icte] - f[dista]));
                var no = y.v.Count;
                if (y == kalan) { y.v.Add(Vector3.Lerp(h.v[icte], h.v[dista], k)); y.n.Add(Vector3.Lerp(h.n[icte], h.n[dista], k).normalized); y.w.Add(h.w[icte]); }
                else { y.v.Add(W.MultiplyPoint3x4(Vector3.Lerp(dunya[icte], dunya[dista], k))); y.n.Add(W.MultiplyVector(Vector3.Lerp(dunyaN[icte], dunyaN[dista], k)).normalized); }
                y.t.Add(h.t[icte]); y.u.Add(Vector2.Lerp(h.u[icte], h.u[dista], k));
                return no;
            }
            for (var s = 0; s < alt; s++)
            {
                var uc = h.uc[s];
                for (var i = 0; i < uc.Length; i += 3)
                {
                    int a = uc[i], b = uc[i + 1], c = uc[i + 2];
                    bool A = f[a] > 0f, B = f[b] > 0f, C = f[c] > 0f;
                    if (A == B && B == C)
                    {
                        var y = A ? giden : kalan;
                        y.uc[s].Add(Koy(y, a)); y.uc[s].Add(Koy(y, b)); y.uc[s].Add(Koy(y, c));
                        continue;
                    }
                    // a, tek başına kalan köşe olacak şekilde döndür
                    if (A == C) (a, b, c) = (b, c, a); else if (A == B) (a, b, c) = (c, a, b);
                    var tek = f[a] > 0f ? giden : kalan;
                    var cift = tek == giden ? kalan : giden;
                    int t0 = Koy(tek, a), t1 = Ara(tek, a, b), t2 = Ara(tek, a, c);
                    tek.uc[s].Add(t0); tek.uc[s].Add(t1); tek.uc[s].Add(t2);
                    tek.kesit.Add((t1, t2));
                    int c0 = Koy(cift, b), c1 = Koy(cift, c), c2 = Ara(cift, c, a), c3 = Ara(cift, b, a);
                    cift.uc[s].Add(c0); cift.uc[s].Add(c1); cift.uc[s].Add(c2);
                    cift.uc[s].Add(c0); cift.uc[s].Add(c2); cift.uc[s].Add(c3);
                    cift.kesit.Add((c2, c3));
                }
            }
            Kapat(kalan);
            Kapat(giden);

            var ad = asil[sira].name;
            var yeni = Kur(kalan, ad + " (kesik)");
            yeni.bindposes = asil[sira].bindposes;
            yeni.boneWeights = kalan.w.ToArray();
            if (simdiki[sira]) Destroy(simdiki[sira]);
            r.sharedMesh = simdiki[sira] = yeni;
            var mal = new List<Material>(asilMalzeme[sira]) { et };
            r.sharedMaterials = mal.ToArray();

            if (giden.v.Count < 3) return true;
            var g = new GameObject(ad, typeof(MeshFilter), typeof(MeshRenderer));
            g.transform.SetParent(parca.transform, false);
            g.GetComponent<MeshFilter>().sharedMesh = Kur(giden, ad + " (kopan)");
            g.GetComponent<MeshRenderer>().sharedMaterials = r.sharedMaterials;
            return true;
        }

        /// <summary>Kesik halkasını ortasına doğru üçgenlerle kapatır. Doku yarıçapa göre: ortada kemik, çevresinde et, kenarda deri.</summary>
        static void Kapat(Yapi y)
        {
            if (y.kesit.Count == 0) return;
            var orta = Vector3.zero;
            var yon = Vector3.zero;
            foreach (var (a, b) in y.kesit) orta += y.v[a] + y.v[b];
            orta /= y.kesit.Count * 2;
            foreach (var (a, b) in y.kesit) yon += Vector3.Cross(y.v[b] - orta, y.v[a] - orta);   // komşu yüzeyin tersine dolanır, dışa bakar
            yon = yon.sqrMagnitude > 1e-12f ? yon.normalized : Vector3.up;
            var x = Vector3.Cross(yon, Mathf.Abs(yon.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
            var z = Vector3.Cross(yon, x);
            int Ekle(Vector3 p, Vector2 u, int benzer)
            {
                y.v.Add(p); y.n.Add(yon); y.t.Add(new Vector4(x.x, x.y, x.z, 1f)); y.u.Add(u);
                if (y.w.Count > 0) y.w.Add(y.w[benzer]);
                return y.v.Count - 1;
            }
            Vector2 Kenar(Vector3 p) { var d = new Vector2(Vector3.Dot(p - orta, x), Vector3.Dot(p - orta, z)).normalized; return new Vector2(0.5f, 0.5f) + d * 0.5f; }
            var liste = y.uc[^1];
            var o = Ekle(orta, new Vector2(0.5f, 0.5f), y.kesit[0].a);
            foreach (var (a, b) in y.kesit)
            {
                liste.Add(o); liste.Add(Ekle(y.v[b], Kenar(y.v[b]), b)); liste.Add(Ekle(y.v[a], Kenar(y.v[a]), a));
            }
        }

        static Mesh Kur(Yapi y, string ad)
        {
            var m = new Mesh { name = ad };
            if (y.v.Count > 65000) m.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            m.SetVertices(y.v); m.SetNormals(y.n); m.SetTangents(y.t); m.SetUVs(0, y.u);
            m.subMeshCount = y.uc.Length;
            for (var i = 0; i < y.uc.Length; i++) m.SetTriangles(y.uc[i], i, false);
            m.RecalculateBounds();
            return m;
        }

        static void Fizik(GameObject g, Vector3 hiz, Uzuv u)
        {
            var b = new Bounds();
            var ilk = true;
            foreach (var f in g.GetComponentsInChildren<MeshFilter>()) { if (ilk) b = f.sharedMesh.bounds; else b.Encapsulate(f.sharedMesh.bounds); ilk = false; }
            if (u == Uzuv.Kafa) { var s = g.AddComponent<SphereCollider>(); (s.center, s.radius) = (b.center, Mathf.Max(0.07f, b.extents.magnitude * 0.55f)); }
            else
            {
                var k = g.AddComponent<BoxCollider>();
                (k.center, k.size) = (b.center, Vector3.Max(b.size * 0.8f, Vector3.one * 0.06f));
            }
            var r = g.AddComponent<Rigidbody>();
            (r.mass, r.linearDamping, r.angularDamping, r.interpolation) = (u == Uzuv.Bel ? 30f : 5f, 0.15f, 0.6f, RigidbodyInterpolation.Interpolate);
            r.linearVelocity = hiz;
            r.angularVelocity = Random.onUnitSphere * (u == Uzuv.Bel ? 2.5f : 9f);
            g.AddComponent<KopanParca>();
            parcalar.Enqueue(g);
            while (parcalar.Count > EnCokParca) { var e = parcalar.Dequeue(); if (e) Destroy(e); }
        }

        void Update()
        {
            if (!oldu || Time.time < bakma) return;
            bakma = Time.time + 0.2f;
            if (can && !can.IsDead) Butunle();
        }

        /// <summary>Asıl gövdeye döner: yeniden doğan ya da havuzdan çıkan karakter.</summary>
        public void Butunle()
        {
            if (cizim == null) return;
            for (var i = 0; i < cizim.Length; i++)
            {
                if (cizim[i]) (cizim[i].sharedMesh, cizim[i].sharedMaterials) = (asil[i], asilMalzeme[i]);
                if (simdiki[i]) Destroy(simdiki[i]);
                simdiki[i] = null;
            }
            kopan.Clear();
            kopanKemik.Clear();
            oldu = false;
        }

        void OnDestroy() { if (simdiki != null) foreach (var m in simdiki) if (m) Destroy(m); }
    }

    /// <summary>Kopan uzuv: yere düştükçe kan bırakır, bir süre sonra kaybolur.</summary>
    public class KopanParca : MonoBehaviour
    {
        const float Omur = 28f;
        float dogdu, sonIz;

        void Awake() => dogdu = Time.time;

        void OnCollisionEnter(Collision c)
        {
            if (Time.time < sonIz + 0.25f || c.relativeVelocity.sqrMagnitude < 1.5f || c.contactCount == 0) return;
            sonIz = Time.time;
            var t = c.GetContact(0);
            Kan.Leke(t.point, t.normal, Random.Range(0.25f, 0.5f), c.rigidbody ? c.transform : null);
        }

        void Update()
        {
            var y = Time.time - dogdu;
            if (y > Omur) { Destroy(gameObject); return; }
            if (y > Omur - 1f) transform.localScale = Vector3.one * Mathf.Clamp01(Omur - y);
        }

        void OnDestroy() { foreach (var f in GetComponentsInChildren<MeshFilter>()) if (f.sharedMesh) Destroy(f.sharedMesh); }
    }
}
