using System;
using System.Collections.Generic;
using System.Globalization;
using Kaos.Kampus;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.Araclar
{
    /// <summary>
    /// Park hâlindeki yüzlerce aracı yönetir. Uzaktakiler yalnızca çizilir, oyuncuya yaklaşanlar sürülebilen gerçek araca
    /// dönüşür. Çalınıp bir yere bırakılan araç orada kalır, çok uzaklaşınca park yerine döner.
    /// </summary>
    public class AracDunya : MonoBehaviour
    {
        [Serializable]
        public class Tip
        {
            public string ad;
            public Arac prefab;
            public Mesh orta, uzak, ek;
            [Tooltip("Modelde boyanın kaçıncı malzeme olduğu, yoksa -1.")] public int ortaBoya, uzakBoya;
            public Vector3 boyut;
        }

        class Park
        {
            public int tip, renk;
            public Vector3 yer;
            public Quaternion yon;
            public Matrix4x4 m;
            public Arac gercek;
            public Minimap.Minimap.Isaret isaret;
        }

        class Obek
        {
            public Mesh mesh;
            public RenderParams[] ayar;
            public Matrix4x4[] liste = new Matrix4x4[16];
            public int say;
        }

        const float OrtaUzaklik = 60f, GolgeUzaklik = 50f, CizimUzaklik = 420f;
        const int EnCokSerbest = 10;

        [SerializeField] Tip[] tipler;
        [SerializeField] Material[] boyalar;
        [SerializeField] Material aracMalzemesi;
        [SerializeField] Material yanikMalzeme;
        [SerializeField] TextAsset parkListesi;
        [SerializeField] AracKamera kamera;
        [SerializeField] AracSes ses;
        [SerializeField] AracEfekt efekt;
        [SerializeField] KaosCharacter surucu;
        [SerializeField] AnimationClip surusKlibi;

        readonly List<Park> parklar = new();
        readonly List<Arac> gercekler = new();
        readonly Dictionary<Arac, float> yananlar = new();
        readonly Dictionary<(int, int, int), Obek> obekler = new();
        readonly Plane[] duzlem = new Plane[6];
        readonly Collider[] temas = new Collider[32];
        Stack<Arac>[] havuz;
        Camera kam;
        Vector3 sonYer;
        Quaternion sonYon;
        float sonFov;
        bool degisti = true;

        public static AracDunya Instance { get; private set; }
        public AracKamera Kamera => kamera;
        public AracSes Ses => ses;
        public AracEfekt Efekt => efekt;
        public Material YanikMalzeme => yanikMalzeme;
        /// <summary>Şu an gerçek araç olarak duranların listesi.</summary>
        public IReadOnlyList<Arac> Gercekler => gercekler;
        /// <summary>Online oyunda başka bir oyuncunun yönettiği araçlar. Bunlar kendiliğinden toplanmaz.</summary>
        public HashSet<Arac> Uzaktan { get; } = new();

        // Park çizimi ve fiziksiz trafik de tekerler gibi yolun enine ve boyuna eğimini izler.
        internal static Quaternion ZeminYonu(Vector3 yer, Quaternion yatayYon) =>
            Quaternion.FromToRotation(Vector3.up, KampusKotu.Normal(yer.x, yer.z)) * yatayYon;

        void Awake()
        {
            Instance = this;
            havuz = new Stack<Arac>[tipler.Length];
            for (var i = 0; i < havuz.Length; i++) havuz[i] = new Stack<Arac>();
            foreach (var satir in parkListesi.text.Split('\n'))
            {
                var a = satir.Trim().Split(' ');
                if (a.Length < 5) continue;
                float F(int i) => float.Parse(a[i], CultureInfo.InvariantCulture);
                var x = F(2);
                var z = F(3);
                var yer = new Vector3(x, KampusKotu.Yukseklik(x, z), z);
                if (a.Length > 5) yer.y += F(5);   // yükseltilmiş yerde park (sağlık merkezinin revağı)
                var p = new Park
                {
                    tip = Array.FindIndex(tipler, t => t.ad == a[0]), renk = int.Parse(a[1]),
                    yer = yer, yon = ZeminYonu(yer, Quaternion.Euler(0f, F(4), 0f))
                };
                p.m = Matrix4x4.TRS(p.yer, p.yon, Vector3.one);
                parklar.Add(p);
                if (a[0] == "Otobus") p.isaret = Minimap.Minimap.Ekle(p.yer, Minimap.Simge.Otobus, "DAÜ Otobüsü");
                else if (a[0] == "DaVinci") p.isaret = Minimap.Minimap.Ekle(p.yer, Minimap.Simge.Yildiz, "DA VINCI");
            }
            surucu.gameObject.SetActive(false);
        }

        void Update()
        {
            var oyuncu = KaosPlayer.Local;
            if (oyuncu == null) return;
            if (Arac.Surulen != null)
            {
                // Oyuncu araçla birlikte gider; harita ve başkasının özellikleri onu doğru yerde görür
                oyuncu.Teleport(Arac.Surulen.transform.position + Vector3.up * 0.1f, Quaternion.Euler(0f, Arac.Surulen.transform.eulerAngles.y, 0f));
                if (Arac.Surulen.Can.Current < Arac.Surulen.Can.Max * 0.45f) efekt.Izle(Arac.Surulen);
            }
            var yer = oyuncu.transform.position;
            var yaricap = 30f + (Arac.Surulen != null ? Mathf.Min(Arac.Surulen.Fizik.Govde.linearVelocity.magnitude * 1.1f, 55f) : 0f);
            GercegeCevir(yer, yaricap);
            if (Time.frameCount % 15 == 0) Topla(yer, yaricap + 14f);
            foreach (var p in parklar) if (p.isaret != null) p.isaret.Yer = p.gercek != null ? p.gercek.transform.position : p.yer;
        }

        void GercegeCevir(Vector3 yer, float yaricap)
        {
            var hak = 3;
            for (var n = 0; n < hak; n++)
            {
                Park en = null;
                var enYakin = yaricap * yaricap;
                foreach (var p in parklar)
                {
                    if (p.gercek != null) continue;
                    var u = (p.yer - yer).sqrMagnitude;
                    if (u >= enYakin || Dolu(p)) continue;
                    enYakin = u;
                    en = p;
                }
                if (en == null) return;
                if (Gerceklestir(en)) hak = 0;   // yeni araç yaratmak pahalı, karede bir tane
            }
        }

        /// <summary>Park yerindeki aracı gerçek araca çevirir. Yeni obje yaratıldıysa true döner.</summary>
        bool Gerceklestir(Park en)
        {
            var a = havuz[en.tip].Count > 0 ? havuz[en.tip].Pop() : null;
            var yeni = a == null;
            if (yeni)
            {
                a = Instantiate(tipler[en.tip].prefab, en.yer, en.yon, transform);
                a.name = tipler[en.tip].ad;
            }
            a.Tip = en.tip;
            a.ParkYeri = parklar.IndexOf(en);
            a.gameObject.SetActive(true);
            var yer = en.yer;
            if (Physics.Raycast(yer + Vector3.up * 1.5f, Vector3.down, out var h, 4f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) && h.rigidbody == null) yer.y = h.point.y;
            a.Kur(boyalar[en.renk], yer, en.yon);
            en.gercek = a;
            gercekler.Add(a);
            degisti = true;
            return yeni;
        }

        /// <summary>Park numarasındaki aracı oyuncu uzakta olsa da gerçek yapar. Numara geçersizse null.</summary>
        public Arac GercekYap(int parkYeri)
        {
            if (parkYeri < 0 || parkYeri >= parklar.Count) return null;
            if (parklar[parkYeri].gercek == null) Gerceklestir(parklar[parkYeri]);
            return parklar[parkYeri].gercek;
        }

        /// <summary>
        /// Verilen türden bir aracı istenen yere getirir. Uzaktaki, kimsenin dokunmadığı bir park yerinden alınır; numarası o yerin
        /// numarası olduğu için online oyunda ayrıca bir şey göndermek gerekmez. Hepsi kullanılıyorsa null.
        /// </summary>
        public Arac Cagir(string tip, Vector3 yer, Quaternion yon, Action<Arac> once = null)
        {
            Park sec = null;
            var enIyi = -1f;
            foreach (var p in parklar)
            {
                if (tipler[p.tip].ad != tip) continue;
                if (p.gercek != null && (p.gercek == Arac.Surulen || p.gercek.Mesgul)) continue;
                // önce uzaktaki boştakiler (renk rastgele gelsin), sonra yakındakiler, en son zaten ortada duranlar
                var puan = UnityEngine.Random.value + (p.gercek != null ? Uzaktan.Contains(p.gercek) ? 0f : 1f : (p.yer - yer).sqrMagnitude > 3600f ? 3f : 2f);
                if (puan > enIyi) { enIyi = puan; sec = p; }
            }
            if (sec == null) return null;
            if (sec.gercek == null) Gerceklestir(sec);
            var a = sec.gercek;
            once?.Invoke(a);
            a.Kur(boyalar[sec.renk], yer, yon);
            yananlar.Remove(a);
            a.Cagrildi();
            return a;
        }

        /// <summary>Bakılan yöne en yakın, çizim hâlindeki park etmiş araç. enAzCos: yön ile araç arasındaki açının en küçük kosinüsü.</summary>
        public bool ParkBul(Vector3 bas, Vector3 yon, float enAzCos, float menzil, out Vector3 yer)
        {
            yer = default;
            var bulundu = false;
            foreach (var p in parklar)
            {
                if (p.gercek != null) continue;
                var fark = p.yer - bas;
                var u = fark.magnitude;
                if (u > menzil || u < 1f) continue;
                var c = Vector3.Dot(yon, fark / u);
                if (c <= enAzCos) continue;
                enAzCos = c;
                yer = p.yer;
                bulundu = true;
            }
            return bulundu;
        }

        /// <summary>Verilen yerde duran çizim aracı gerçeğe çevirir (uzaktan vurulunca). Yoksa null.</summary>
        public Arac ParktakiniYap(Vector3 yer, float yaricap)
        {
            foreach (var p in parklar)
            {
                if (p.gercek != null || (p.yer - yer).sqrMagnitude > yaricap * yaricap || Dolu(p)) continue;
                Gerceklestir(p);
                return p.gercek;
            }
            return null;
        }

        /// <summary>Uzakta patlayan bombanın çevresindeki araçlar da hasar alsın: en çok altısını gerçeğe çevirir.</summary>
        public void ParktakileriYap(Vector3 yer, float yaricap)
        {
            for (var i = 0; i < 6; i++) if (ParktakiniYap(yer, yaricap) == null) return;
        }

        /// <summary>Gerçek aracı hemen park yerine döndürür.</summary>
        public void ParkaDondur(Arac a)
        {
            if (gercekler.Contains(a)) Kaldir(a);
        }

        /// <summary>Park yerinde başka bir araç ya da oyuncu duruyor mu?</summary>
        bool Dolu(Park p)
        {
            var b = tipler[p.tip].boyut;
            var n = Physics.OverlapBoxNonAlloc(p.yer + Vector3.up * 1f, new Vector3(b.x * 0.5f, 0.5f, b.z * 0.5f), temas, p.yon, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++) if (temas[i].attachedRigidbody != null || temas[i] is CharacterController) return true;
            return false;
        }

        void Topla(Vector3 yer, float uzaklik)
        {
            var serbest = 0;
            Arac enUzak = null;
            var enUzakU = 110f * 110f;
            for (var i = gercekler.Count - 1; i >= 0; i--)
            {
                var a = gercekler[i];
                if (a == Arac.Surulen || Uzaktan.Contains(a)) continue;
                var p = parklar[a.ParkYeri];
                var u = (a.transform.position - yer).sqrMagnitude;
                if (a.Yandi)
                {
                    if (Time.time > yananlar[a] + (u > 900f ? 15f : 60f)) Kaldir(a);
                    continue;
                }
                if (a.Can.Current < a.Can.Max * 0.6f) efekt.Izle(a);
                if (a.Yaniyor) continue;   // patlamadan toplanmaz
                var yerinde = !a.Calindi && (a.transform.position - p.yer).sqrMagnitude < 0.25f;
                if (yerinde) { if (u > uzaklik * uzaklik) Kaldir(a); continue; }
                serbest++;
                if (u > enUzakU) { enUzakU = u; enUzak = a; }
            }
            if (serbest > EnCokSerbest && enUzak != null) Kaldir(enUzak);
        }

        void Kaldir(Arac a)
        {
            parklar[a.ParkYeri].gercek = null;
            gercekler.Remove(a);
            yananlar.Remove(a);
            a.gameObject.SetActive(false);
            havuz[a.Tip].Push(a);
            degisti = true;
        }

        public void EnkazSay(Arac a) => yananlar[a] = Time.time;

        /// <param name="haric">Patlamadan ayrıca hasar almayacak olan, yoksa null.</param>
        public void Patlat(Arac a, Health haric)
        {
            yananlar[a] = Time.time;
            var yer = a.transform.position + Vector3.up * 0.8f;
            efekt.Patlat(yer, a.KameraUzakligi * 0.5f);
            ses.Patlama(yer);
            var canlar = new HashSet<Health>();
            foreach (var c in Physics.OverlapSphere(yer, 9f, ~0, QueryTriggerInteraction.Ignore))
            {
                var u = Mathf.Clamp01(1f - Vector3.Distance(c.ClosestPointOnBounds(yer), yer) / 9f);
                var h = c.GetComponentInParent<Health>();
                if (h != null && h != a.Can && h != haric && canlar.Add(h)) h.TakeDamage(170f * u * u, a.gameObject);
                if (c.attachedRigidbody != null && c.attachedRigidbody != a.Fizik.Govde) c.attachedRigidbody.AddExplosionForce(5f, yer, 9f, 0.8f, ForceMode.VelocityChange);
            }
        }

        // ------------------------------------------------------------ görünen sürücü
        public void SurucuKoy(Arac a)
        {
            surucu.transform.SetParent(a.Surucu, false);
            surucu.transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
            surucu.gameObject.SetActive(true);
            surucu.Act(surusKlibi);
            SurucuGorunsun(!kamera.Icerden);
        }

        public void SurucuGorunsun(bool gorunsun) => surucu.SetFirstPerson(!gorunsun);

        public void SurucuKaldir()
        {
            surucu.transform.SetParent(transform, false);
            surucu.gameObject.SetActive(false);
        }

        // ------------------------------------------------------------ uzaktaki araçların çizimi
        void LateUpdate()
        {
            if (surucu.gameObject.activeSelf) surucu.Pose(new CharacterPose { Grounded = true });
            if (kam == null || !kam.isActiveAndEnabled)
            {
                kam = Camera.main;
                if (kam == null) foreach (var c in Camera.allCameras) if (c.targetTexture == null) { kam = c; break; }
                degisti = true;
            }
            if (kam == null) return;
            var t = kam.transform;
            if (degisti || (t.position - sonYer).sqrMagnitude > 1f || Quaternion.Angle(t.rotation, sonYon) > 2f || Mathf.Abs(kam.fieldOfView - sonFov) > 1f) Yenile(t);
            foreach (var o in obekler.Values)
                if (o.say > 0) for (var s = 0; s < o.ayar.Length; s++) Graphics.RenderMeshInstanced(o.ayar[s], o.mesh, s, o.liste, o.say);
        }

        void Yenile(Transform t)
        {
            degisti = false;
            sonYer = t.position;
            sonYon = t.rotation;
            sonFov = kam.fieldOfView;
            foreach (var o in obekler.Values) o.say = 0;
            GeometryUtility.CalculateFrustumPlanes(kam, duzlem);
            var k = Mathf.Sqrt(QualitySettings.lodBias * 0.5f) * Mathf.Clamp(60f / sonFov, 0.8f, 3f);
            foreach (var p in parklar)
            {
                if (p.gercek != null) continue;
                var tip = tipler[p.tip];
                var buyuk = tip.boyut.z > 8f ? 1.6f : 1f;
                var u = Vector3.Distance(p.yer, sonYer);
                if (u > CizimUzaklik * k * buyuk) continue;
                if (u > 50f)
                {
                    var disi = false;
                    for (var i = 0; i < 4 && !disi; i++) disi = duzlem[i].GetDistanceToPoint(p.yer + Vector3.up) < -tip.boyut.z;
                    if (disi) continue;
                }
                var duzey = u < GolgeUzaklik ? 0 : u < OrtaUzaklik * k * buyuk ? 1 : 2;
                Ekle(p.tip, p.renk, duzey, p.m);
                if (tip.ek != null) Ekle(p.tip, -1, duzey == 2 ? 1 : duzey, p.m);
            }
        }

        void Ekle(int tip, int renk, int duzey, Matrix4x4 m)
        {
            if (!obekler.TryGetValue((tip, renk, duzey), out var o))
            {
                var t = tipler[tip];
                var mesh = renk < 0 ? t.ek : duzey < 2 ? t.orta : t.uzak;
                var boya = renk < 0 ? -1 : duzey < 2 ? t.ortaBoya : t.uzakBoya;
                obekler[(tip, renk, duzey)] = o = new Obek { mesh = mesh, ayar = new RenderParams[mesh.subMeshCount] };
                for (var s = 0; s < o.ayar.Length; s++)
                    o.ayar[s] = new RenderParams(s == boya ? boyalar[renk] : aracMalzemesi) { worldBounds = new Bounds(Vector3.zero, Vector3.one * 5000f), shadowCastingMode = duzey == 0 ? ShadowCastingMode.On : ShadowCastingMode.Off, receiveShadows = true };
            }
            if (o.say == o.liste.Length) Array.Resize(ref o.liste, o.say * 2);
            o.liste[o.say++] = m;
        }
    }
}
