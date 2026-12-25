using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using Random = UnityEngine.Random;

namespace Kaos.Araclar
{
    /// <summary>
    /// Araçlardan kopan parçalar, cam kırıkları ve sac kıymıkları. En çok 28 parça durur, yenisi gelince en eskisi küçülüp gider.
    /// Kırıklar GameObject değildir, hepsi iki çizimle görünür. Ortada enkaz yokken hiç iş yapmaz.
    /// </summary>
    public class Enkaz : MonoBehaviour
    {
        const int EnCok = 28, Yedek = 6;
        const float SolmaSuresi = 0.6f, YatmaSuresi = 45f;
        const int Katman = 2;   // Ignore Raycast: süspansiyon, kamera ve etkileşim ışınları enkaza takılmaz, çarpışma sürer

        /// <summary>Uçan ya da yerde yatan bir parça.</summary>
        sealed class Kopuk : MonoBehaviour
        {
            public Rigidbody rb;
            public MeshFilter filtre;
            public MeshRenderer ciz;
            public BoxCollider kutu;
            public MeshCollider yuvarlak;
            public Mesh sahip;
            public readonly List<Collider> yoksay = new();
            public float yoksayBitis, yatma, solma, sesSaati;
            public int sira;

            public Collider Carpan => yuvarlak.enabled ? yuvarlak : kutu;

            void OnCollisionEnter(Collision c)
            {
                var v = c.relativeVelocity.magnitude;
                if (v < 1.5f || Time.time < sesSaati || AracDunya.Instance == null) return;
                sesSaati = Time.time + 0.18f;
                AracDunya.Instance.Ses.Carpma(transform.position, Mathf.Clamp01(v / 40f) * Mathf.Clamp01(rb.mass / 12f));
            }
        }

        /// <summary>Hepsi tek seferde çizilen küçük kırıklar: uçar, seker, yerde yatar, sonra küçülüp gider.</summary>
        sealed class Bulut
        {
            struct Kirik
            {
                public Vector3 yer, hiz, eksen;
                public Quaternion yon;
                public float donus, boy, omur, zemin;
                public bool yatti;
            }

            readonly Kirik[] kirik;
            readonly Matrix4x4[] matris;
            readonly Mesh mesh;
            readonly float sekme;
            RenderParams ayar;
            int say, sonraki;

            public int Say => say;

            public Bulut(Mesh mesh, Material malzeme, int kapasite, float sekme)
            {
                kirik = new Kirik[kapasite];
                matris = new Matrix4x4[kapasite];
                this.mesh = mesh;
                this.sekme = sekme;
                ayar = new RenderParams(malzeme) { shadowCastingMode = ShadowCastingMode.Off, receiveShadows = true };
            }

            public void Sac(Vector3 yer, Vector3 yon, Vector3 tasinan, int adet, float surat, float boy, float zemin, Vector3 en, Vector3 yukari)
            {
                var dagilma = en == Vector3.zero ? 0.2f : 0.03f;
                for (var i = 0; i < adet; i++)
                {
                    var s = say < kirik.Length ? say++ : sonraki = (sonraki + 1) % kirik.Length;   // dolunca en eskinin yerine yazar
                    var savrul = (yon * 0.8f + Random.insideUnitSphere + Vector3.up * 0.35f).normalized;
                    kirik[s] = new Kirik
                    {
                        yer = yer + en * Random.Range(-1f, 1f) + yukari * Random.Range(-1f, 1f) + Random.insideUnitSphere * dagilma,
                        hiz = tasinan * Random.Range(0.35f, 0.85f) + savrul * (surat * Random.Range(0.3f, 1f)),
                        yon = Random.rotationUniform, eksen = Random.onUnitSphere, donus = Random.Range(300f, 1500f),
                        boy = boy * Random.Range(0.45f, 1.25f), omur = Random.Range(4f, 9f), zemin = zemin + 0.006f,
                    };
                }
            }

            public void Oynat(float dt)
            {
                if (say == 0) return;
                var direnc = Mathf.Exp(-0.6f * dt);
                Vector3 enAz = Vector3.positiveInfinity, enCok = Vector3.negativeInfinity;
                for (var i = say - 1; i >= 0; i--)
                {
                    ref var k = ref kirik[i];
                    k.omur -= dt;
                    if (k.omur <= 0f)
                    {
                        k = kirik[--say];
                        matris[i] = matris[say];
                        continue;
                    }
                    if (!k.yatti) Uc(ref k, dt, direnc);
                    var b = k.boy * Mathf.Clamp01(k.omur / 0.7f);
                    matris[i] = Matrix4x4.TRS(k.yer, k.yon, new Vector3(b, b, b));
                    enAz = Vector3.Min(enAz, k.yer);
                    enCok = Vector3.Max(enCok, k.yer);
                }
                if (say == 0) return;
                var sinir = new Bounds();
                sinir.SetMinMax(enAz - Vector3.one, enCok + Vector3.one);
                ayar.worldBounds = sinir;
                Graphics.RenderMeshInstanced(ayar, mesh, 0, matris, say);
            }

            void Uc(ref Kirik k, float dt, float direnc)
            {
                k.hiz.y += Physics.gravity.y * 1.2f * dt;
                k.hiz *= direnc;
                k.yer += k.hiz * dt;
                k.yon = Quaternion.AngleAxis(k.donus * dt, k.eksen) * k.yon;
                if (k.yer.y > k.zemin || k.hiz.y > 0f) return;
                k.yer.y = k.zemin;
                k.hiz = new Vector3(k.hiz.x * 0.62f, -k.hiz.y * sekme, k.hiz.z * 0.62f);
                k.donus *= 0.55f;
                if (k.hiz.sqrMagnitude > 0.35f) return;
                k.yatti = true;
                k.yon = Quaternion.Euler(Random.Range(-7f, 7f), Random.value * 360f, Random.Range(-7f, 7f));
            }
        }

        [SerializeField] Material camMalzemesi;
        [SerializeField] Material sacMalzemesi;
        [SerializeField] AudioClip camSesi;

        static readonly Collider[] yakindaki = new Collider[32];
        static readonly RaycastHit[] vurus = new RaycastHit[8];
        static readonly List<Vector3> koseler = new();
        readonly List<Kopuk> canli = new(EnCok + Yedek);
        readonly Stack<Kopuk> bos = new(EnCok + Yedek);
        Bulut cam, sac;
        PhysicsMaterial sacFizigi, lastikFizigi;
        Mesh silindir;
        float camSaati;
        int sayac;

        public static Enkaz Instance { get; private set; }
        /// <summary>Şu an duran kopuk parça sayısı.</summary>
        public int ParcaSayisi => canli.Count;
        public int KirikSayisi => cam.Say + sac.Say;

        void Awake()
        {
            Instance = this;
            cam = new Bulut(Levha("Cam kırığı", 0.09f, new Vector2(-0.5f, -0.36f), new Vector2(0.55f, -0.22f), new Vector2(0.02f, 0.62f)), camMalzemesi, 500, 0.28f);
            sac = new Bulut(Levha("Sac kıymığı", 0.05f, new Vector2(-0.6f, -0.28f), new Vector2(0.42f, -0.4f), new Vector2(0.62f, 0.2f), new Vector2(-0.35f, 0.36f)), sacMalzemesi, 200, 0.36f);
            sacFizigi = new PhysicsMaterial("Sac") { dynamicFriction = 0.4f, staticFriction = 0.45f, bounciness = 0.18f, bounceCombine = PhysicsMaterialCombine.Maximum };
            lastikFizigi = new PhysicsMaterial("Lastik") { dynamicFriction = 0.8f, staticFriction = 0.8f, bounciness = 0.5f, bounceCombine = PhysicsMaterialCombine.Maximum };
            silindir = Silindir();
            for (var i = 0; i < 10; i++) bos.Push(Yarat());   // ilk kazada takılmasın
            enabled = false;
        }

        void OnDestroy() { if (Instance == this) Instance = null; }

        // ------------------------------------------------------------ kopan parça
        /// <summary>Parçayı dünyaya bırakır. İlk anda içinde durduğu araçlara çarpmaz, onları fırlatmaz.</summary>
        /// <param name="sahip">Yalnızca bu parçaya ait mesh kopyası, parça gidince silinir. Yoksa null.</param>
        /// <param name="kutu">Çarpışma kutusu, mesh'e göre.</param>
        public void Birak(Mesh mesh, Mesh sahip, Material[] malzeme, Vector3 yer, Quaternion yon, Bounds kutu, Vector3 hiz, Vector3 donus, float kutle, bool teker, Rigidbody arac)
        {
            if (canli.Count >= EnCok + Yedek) Kaldir(EnEski());
            var k = bos.Count > 0 ? bos.Pop() : Yarat();
            k.sira = sayac++;
            k.yatma = k.solma = k.sesSaati = 0f;
            k.sahip = sahip;
            k.filtre.sharedMesh = mesh;
            k.ciz.sharedMaterials = malzeme;
            k.kutu.enabled = !teker;
            k.yuvarlak.enabled = teker;
            k.kutu.center = kutu.center;
            k.kutu.size = Vector3.Max(kutu.size * 0.94f, Vector3.one * 0.05f);   // çok ince sac hızlıyken zeminden geçer
            k.yuvarlak.transform.localPosition = kutu.center;
            k.yuvarlak.transform.localScale = kutu.extents;
            k.transform.SetPositionAndRotation(yer, yon);
            k.transform.localScale = Vector3.one;
            k.gameObject.SetActive(true);
            k.rb.mass = kutle;
            k.rb.centerOfMass = kutu.center;
            k.rb.linearVelocity = hiz;
            k.rb.angularVelocity = donus;

            k.yoksay.Clear();
            arac.GetComponents(k.yoksay);
            var n = Physics.OverlapSphereNonAlloc(k.transform.TransformPoint(kutu.center), kutu.extents.magnitude + 0.3f, yakindaki, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++) if (yakindaki[i].attachedRigidbody != null && yakindaki[i].attachedRigidbody != arac || yakindaki[i] is CharacterController) k.yoksay.Add(yakindaki[i]);
            foreach (var c in k.yoksay) Physics.IgnoreCollision(k.Carpan, c, true);
            k.yoksayBitis = Time.time + 0.5f;
            canli.Add(k);
            enabled = true;
        }

        Kopuk Yarat()
        {
            var o = new GameObject("Enkaz") { layer = Katman };
            o.SetActive(false);
            o.transform.SetParent(transform, false);
            var k = o.AddComponent<Kopuk>();
            k.rb = o.AddComponent<Rigidbody>();
            k.rb.interpolation = RigidbodyInterpolation.Interpolate;
            k.rb.collisionDetectionMode = CollisionDetectionMode.ContinuousSpeculative;
            k.rb.maxAngularVelocity = 30f;
            k.rb.maxDepenetrationVelocity = 2f;   // arabanın altında kalan kapı onu havaya atmasın
            k.rb.sleepThreshold = 0.03f;
            k.rb.angularDamping = 0.4f;
            k.filtre = o.AddComponent<MeshFilter>();
            k.ciz = o.AddComponent<MeshRenderer>();
            k.kutu = o.AddComponent<BoxCollider>();
            k.kutu.sharedMaterial = sacFizigi;
            var y = new GameObject("Teker") { layer = Katman };
            y.transform.SetParent(o.transform, false);
            k.yuvarlak = y.AddComponent<MeshCollider>();
            k.yuvarlak.convex = true;
            k.yuvarlak.sharedMesh = silindir;
            k.yuvarlak.sharedMaterial = lastikFizigi;
            return k;
        }

        int EnEski()
        {
            var e = 0;
            for (var i = 1; i < canli.Count; i++) if (canli[i].sira < canli[e].sira) e = i;
            return e;
        }

        void Kaldir(int i)
        {
            var k = canli[i];
            canli.RemoveAt(i);
            Carpsin(k);
            k.gameObject.SetActive(false);
            k.filtre.sharedMesh = null;
            if (k.sahip != null) Destroy(k.sahip);
            k.sahip = null;
            bos.Push(k);
        }

        static void Carpsin(Kopuk k)
        {
            foreach (var c in k.yoksay) if (c != null) Physics.IgnoreCollision(k.Carpan, c, false);
            k.yoksay.Clear();
        }

        /// <summary>Parça hâlâ bir aracın içindeyse çarpışma açılmaz, biraz daha beklenir.</summary>
        static bool Icinde(Kopuk k)
        {
            var a = k.Carpan;
            foreach (var c in k.yoksay)
                if (c != null && c.gameObject.activeInHierarchy && Physics.ComputePenetration(a, a.transform.position, a.transform.rotation, c, c.transform.position, c.transform.rotation, out _, out _)) return true;
            return false;
        }

        void LateUpdate()
        {
            var dt = Time.deltaTime;
            for (var i = canli.Count - 1; i >= 0; i--)
            {
                var k = canli[i];
                if (k.yoksay.Count > 0 && Time.time > k.yoksayBitis)
                {
                    if (Icinde(k)) k.yoksayBitis = Time.time + 0.2f; else Carpsin(k);
                }
                k.yatma = k.rb.IsSleeping() ? k.yatma + dt : 0f;
                if (k.solma <= 0f && (k.yatma > YatmaSuresi || k.transform.position.y < -20f || canli.Count > EnCok && sayac - k.sira > EnCok)) k.solma = SolmaSuresi;
                if (k.solma <= 0f) continue;
                k.solma -= dt;
                if (k.solma <= 0f) Kaldir(i); else k.transform.localScale = Vector3.one * (k.solma / SolmaSuresi);
            }
            cam.Oynat(dt);
            sac.Oynat(dt);
            if (canli.Count == 0 && KirikSayisi == 0) enabled = false;
        }

        // ------------------------------------------------------------ kırıklar
        /// <summary>Camı olduğu yerde dağıtır. en ve yukari camın yarı boyutları, disari kırıkların saçıldığı yön.</summary>
        public void CamSac(Vector3 yer, Vector3 disari, Vector3 en, Vector3 yukari, Vector3 hiz, float guc = 1f)
        {
            var alan = 4f * en.magnitude * yukari.magnitude;
            cam.Sac(yer, disari, hiz, Mathf.Clamp(Mathf.RoundToInt(alan * 65f), 5, 60), 3.6f * guc, 0.04f, Zemin(yer), en, yukari);
            enabled = true;
            if (Time.time < camSaati || AracDunya.Instance == null) return;
            camSaati = Time.time + 0.1f;
            AracDunya.Instance.Ses.Cal(camSesi, yer, 0.9f);
        }

        /// <summary>Vurulan yerden sac ve boya parçası sıçratır. miktar 0-1.</summary>
        public void SacSac(Vector3 yer, Vector3 yon, Vector3 hiz, float miktar)
        {
            sac.Sac(yer, yon, hiz, Mathf.RoundToInt(Mathf.Lerp(3f, 26f, miktar)), 7f, 0.05f, Zemin(yer), Vector3.zero, Vector3.zero);
            enabled = true;
        }

        static float Zemin(Vector3 yer)
        {
            var n = Physics.RaycastNonAlloc(yer + Vector3.up * 0.3f, Vector3.down, vurus, 30f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            var y = -100f;
            for (var i = 0; i < n; i++) if (vurus[i].rigidbody == null && vurus[i].collider is not CharacterController) y = Mathf.Max(y, vurus[i].point.y);
            return y;
        }

        /// <summary>Mesh'in gerçek kutusu; hasarlı kopyaların bounds değeri büyütülmüştür.</summary>
        /// <param name="enCokYan">Ortalamadan yana bu kadar uzak köşeler sayılmaz.</param>
        public static Bounds Kutu(Mesh mesh, float enCokYan = 100f)
        {
            mesh.GetVertices(koseler);
            var ort = 0f;
            foreach (var v in koseler) ort += v.x;
            ort /= Mathf.Max(1, koseler.Count);
            Vector3 az = Vector3.positiveInfinity, cok = Vector3.negativeInfinity;
            foreach (var v in koseler)
            {
                if (Mathf.Abs(v.x - ort) > enCokYan) continue;
                az = Vector3.Min(az, v);
                cok = Vector3.Max(cok, v);
            }
            var b = new Bounds();
            if (koseler.Count > 0) b.SetMinMax(az, cok);
            return b;
        }

        static Mesh Levha(string ad, float kalinlik, params Vector2[] cevre)
        {
            var n = cevre.Length;
            var v = new List<Vector3>();
            var t = new List<int>();
            void Yuz(params Vector3[] k)
            {
                var b = v.Count;
                v.AddRange(k);
                for (var i = 2; i < k.Length; i++) t.AddRange(new[] { b, b + i - 1, b + i });
            }
            Vector3 K(int i, float y) => new(cevre[i % n].x, y * kalinlik * 0.5f, cevre[i % n].y);
            var ust = new Vector3[n];
            var alt = new Vector3[n];
            for (var i = 0; i < n; i++) { ust[i] = K(n - 1 - i, 1f); alt[i] = K(i, -1f); }
            Yuz(ust);
            Yuz(alt);
            for (var i = 0; i < n; i++) Yuz(K(i, 1f), K(i + 1, 1f), K(i + 1, -1f), K(i, -1f));
            var m = new Mesh { name = ad };
            m.SetVertices(v);
            m.SetTriangles(t, 0);
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }

        /// <summary>Yarıçapı ve yarı eni 1 olan, ekseni x silindir.</summary>
        static Mesh Silindir()
        {
            const int n = 14;
            var v = new Vector3[n * 2];
            var t = new List<int>();
            for (var i = 0; i < n; i++)
            {
                var a = i * Mathf.PI * 2f / n;
                v[i] = new Vector3(-1f, Mathf.Cos(a), Mathf.Sin(a));
                v[n + i] = new Vector3(1f, v[i].y, v[i].z);
                var s = (i + 1) % n;
                t.AddRange(new[] { i, s, n + i, s, n + s, n + i });
            }
            return new Mesh { name = "Teker çarpışması", vertices = v, triangles = t.ToArray() };
        }
    }
}
