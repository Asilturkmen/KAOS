using Kaos.Kampus;
using UnityEngine;

namespace Kaos.BinaIci
{
    /// <summary>
    /// İçi gezilen bir bina. Katları aynı olan binada (yurt) tek kat vardır, oyuncunun bulunduğu kata taşınır.
    /// Katları farklı olan binada (fakülte) her şey yerinde durur, kat yalnızca neyin çizileceğini belirler.
    /// Uzaktayken hiçbir şey çizilmez; oda yalnızca içindeyken veya kapısı aralıkken, koridor yalnızca binadayken görünür.
    /// </summary>
    public class Bina : MonoBehaviour
    {
        public enum Tur { Koridor, Oda, Lobi, Merdiven, Kopru, Rakam }

        [System.Serializable]
        public struct Bolum
        {
            public string ad;
            public Tur tur;
            [Tooltip("Taşınan katın parçası mı, yoksa sabit bir katta mı duruyor?")] public bool tasinir;
            public int kat;
            [Tooltip("Bina ekseninde x0, z0, x1, z1")] public Vector4 alan;
            public Renderer[] cizim;
        }

        [SerializeField] Bolum[] bolumler;
        [SerializeField] Kapi[] kapilar;
        [SerializeField, Tooltip("Taşınan kat. Katları ayrı ayrı duran binada boş.")] Transform kat;
        [SerializeField, Tooltip("Yalnızca üst katlarda olan parçalar (zeminde yerinde lobi var).")] GameObject ustParcalar;
        [SerializeField, Tooltip("Köprü boşluğunu kapatan duvarlar.")] GameObject tipalar;
        [SerializeField] int[] kopruKatlari;
        [SerializeField] float zemin, katBoyu;
        [SerializeField, Tooltip("Kat döşemelerinin kotları; katlar eşit yükseklikteyse boş.")] float[] kotlar;
        [SerializeField] int katSayisi;
        [SerializeField] Vector4 alan;
        [SerializeField, Tooltip("Lobi camdan bu uzaklığa kadar görünür (m). Cam bundan önce koyulaşır.")] float lobiUzakligi = 36f;

        // Hiçbir bölümde olmayan kapı kanatları ve düğmeler. Camlı kapılar dış cephede de göründüğü için burada değildir.
        const float AyrintiUzakligi = 70f;
        readonly System.Collections.Generic.List<Renderer> ayrinti = new();
        bool ayrintiAcik = true;

        bool[] gorunur;
        bool[] aralik;
        int bekleyenKat = -1;

        public int Kat { get; private set; }
        public int KatSayisi => katSayisi;
        public float KatBoyu => katBoyu;
        public float KatKotu(int k) => kotlar == null || kotlar.Length == 0 ? zemin + katBoyu * k : k < kotlar.Length ? kotlar[k] : kotlar[^1] + katBoyu * (k - kotlar.Length + 1);
        public bool Iceride { get; private set; }

        void Awake()
        {
            // CMPE'nin kökü planın köşesinde. Katlar, kapılar ve asansör aynı taban kotunu paylaşır.
            var merkez = transform.TransformPoint((alan.x + alan.z) * .5f, 0f, (alan.y + alan.w) * .5f);
            transform.position += Vector3.up * KampusKotu.Yukseklik(merkez);

            gorunur = new bool[bolumler.Length];
            aralik = new bool[bolumler.Length];
            var bolumde = new System.Collections.Generic.HashSet<Renderer>();
            foreach (var b in bolumler) foreach (var r in b.cizim) { r.enabled = false; bolumde.Add(r); }
            foreach (var r in GetComponentsInChildren<Renderer>(true))
            {
                var kapi = r.GetComponentInParent<Kapi>(true);
                if (r.enabled && !bolumde.Contains(r) && !(kapi && kapi.transform.Find("Cam"))) ayrinti.Add(r);
            }
            if (kat) KataGec(0);
        }

        /// <summary>Taşınan katı k. kata koyar. Asansör de bunu çağırır.</summary>
        public void KataGec(int k)
        {
            bekleyenKat = -1;
            Kat = k;
            kat.localPosition = new Vector3(0f, KatKotu(k), 0f);
            if (ustParcalar) ustParcalar.SetActive(k > 0);
            if (tipalar) tipalar.SetActive(k > 0 && System.Array.IndexOf(kopruKatlari, k) < 0);
            foreach (var kapi in kapilar) if (kapi.Tasinir) kapi.HemenKapat();
            Physics.SyncTransforms();
        }

        void LateUpdate()
        {
            var kam = Camera.main;
            if (!kam) return;
            var p = transform.InverseTransformPoint(kam.transform.position);
            var oyuncu = KaosPlayer.Local;
            var o = oyuncu ? transform.InverseTransformPoint(oyuncu.transform.position) : p;
            Iceride = Icinde(alan, o, 0f) && o.y > zemin - 2f && o.y < KatKotu(katSayisi);
            if (kat) KatiIzle(o);

            var yakin = Uzaklik(alan, p) < AyrintiUzakligi;
            if (yakin != ayrintiAcik)
            {
                ayrintiAcik = yakin;
                foreach (var r in ayrinti) if (r) r.enabled = yakin;
            }

            for (int i = 0; i < aralik.Length; i++) aralik[i] = false;
            bool merdivenKapisi = false;
            foreach (var k in kapilar)
            {
                if (!k.Aralik) continue;
                if (k.Bolum >= 0) aralik[k.Bolum] = true;
                else if (k.Kat >= 0) merdivenKapisi = true;
            }

            bool kuyuda = false;   // taşınmayan binada merdiven boşluğundan öteki katlar görünür
            if (!kat) foreach (var b in bolumler) if (b.tur == Tur.Merdiven && Icinde(b.alan, p, .5f)) kuyuda = true;
            var kamerada = Icinde(alan, p, 0f) && p.y > zemin - .5f && p.y < KatKotu(katSayisi) + 3f;
            for (int i = 0; i < bolumler.Length; i++)
            {
                var b = bolumler[i];
                bool gor = !kat ? DuranGorunur(b, p, kamerada, kuyuda, aralik[i]) : b.tur switch
                {
                    Tur.Lobi => Uzaklik(b.alan, p) < lobiUzakligi && p.y < zemin + katBoyu * 2.5f,
                    Tur.Oda => kamerada && KatFarki(b, p) == 0 && (aralik[i] || Icinde(b.alan, p, 0f)),
                    Tur.Merdiven => kamerada && Mathf.Abs(KatFarki(b, p)) <= 2 && (merdivenKapisi && Uzaklik(b.alan, p) < 30f || Icinde(b.alan, p, .4f)),
                    Tur.Kopru => kamerada && KatFarki(b, p) == 0,
                    Tur.Rakam => kamerada && (kat ? b.kat == Kat : KatFarki(b, p) == 0),
                    _ => kamerada && KatFarki(b, p) == 0 || Kat == 0 && Uzaklik(alan, p) < 12f && p.y < zemin + katBoyu,
                };
                if (gor == gorunur[i]) continue;
                gorunur[i] = gor;
                foreach (var r in b.cizim) r.enabled = gor;
            }
        }

        bool DuranGorunur(in Bolum b, Vector3 p, bool kamerada, bool kuyuda, bool acik) => b.tur switch
        {
            Tur.Oda => kamerada && KatFarki(b, p) == 0 && (acik || Icinde(b.alan, p, 0f)),
            Tur.Merdiven => kamerada,
            Tur.Lobi => Uzaklik(b.alan, p) < lobiUzakligi && p.y < KatKotu(1) + 1f || kamerada && kuyuda,
            _ => kamerada && (kuyuda || KatFarki(b, p) == 0) || b.kat == 0 && Uzaklik(alan, p) < 12f && p.y < KatKotu(1),
        };

        int KatFarki(in Bolum b, Vector3 p) => b.tasinir ? 0 : KatNo(p.y) - b.kat;

        int KatNo(float y)
        {
            if (kotlar == null || kotlar.Length == 0) return Mathf.FloorToInt((y - zemin + .1f) / katBoyu);
            int k = 0;
            for (int i = 1; i < kotlar.Length; i++) if (y > kotlar[i] - .1f) k = i;
            return k;
        }

        /// <summary>Merdivende sahanlığı geçince kat değişir; açık kalan merdiven kapısı önce kapanır ki boşluk görünmesin.</summary>
        void KatiIzle(Vector3 o)
        {
            int hedef = Kat;
            if (!Iceride) hedef = 0;
            else
            {
                float f = o.y - KatKotu(Kat);
                if (f > 1.75f) hedef = Mathf.Min(katSayisi - 1, Kat + Mathf.Max(1, Mathf.RoundToInt(f / katBoyu)));
                else if (f < -1.3f) hedef = Mathf.Max(0, Kat + Mathf.Min(-1, Mathf.RoundToInt(f / katBoyu)));
            }
            if (hedef == Kat) { bekleyenKat = -1; return; }
            bool acik = false;
            foreach (var k in kapilar)
            {
                if (k.Kat < 0 || !k.Aralik) continue;
                if (bekleyenKat != hedef) k.Kapat();
                acik = true;
            }
            bekleyenKat = hedef;
            if (!acik || Mathf.Abs(o.y - KatKotu(Kat)) > katBoyu * 1.5f) KataGec(hedef);
        }

        public static bool Icinde(Vector4 a, Vector3 p, float pay) => p.x > a.x - pay && p.z > a.y - pay && p.x < a.z + pay && p.z < a.w + pay;
        static float Uzaklik(Vector4 a, Vector3 p) => new Vector2(Mathf.Max(a.x - p.x, p.x - a.z, 0f), Mathf.Max(a.y - p.z, p.z - a.w, 0f)).magnitude;
    }
}
