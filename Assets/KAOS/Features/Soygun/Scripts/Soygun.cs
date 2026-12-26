using System;
using System.Collections.Generic;
using Kaos.Araclar;
using Kaos.GeceGunduz;
using Kaos.Online;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Kaos.Soygun
{
    [Serializable]
    public class SoygunSesleri
    {
        public AudioClip kapiAc, kapiKapat, kilitle, kilitAc, maymuncuk, matkap, alarm, sok, kelepce, para, birak, kirilma, lastik, fark, telsiz;
    }

    /// <summary>
    /// Rektörlük soygunu. Her gece 20.00'de yeni mallar, yeni güvenlik düzeni ve yeni bir alıcı gelir; bina 06.00'da kapanır, dışarı
    /// çıkarılmış mal ertesi akşama kadar satılabilir. Bütün kurallar patronda işler: tek başınayken burada, odadayken kuranda.
    /// Ötekiler istek gönderir (Kom), sonucu durum paketinden ve olaylardan (Ol) öğrenir.
    /// </summary>
    [DefaultExecutionOrder(70)]
    public partial class Soygun : MonoBehaviour
    {
        public const ulong Kimse = ulong.MaxValue - 1;
        public static ulong NpcKimligi(int no) => ulong.MaxValue - 10 - (ulong)no;
        public static Soygun Ornek { get; private set; }

        // denge
        const float Acilis = 20f, Kapanis = 6f;
        const float AranmaSuresi = 30f, HucreSuresi = 45f, BayginlikSuresi = 4f, KelepceSuresi = 3f;
        const float AlarmSuresi = 60f, DestekSuresi = 45f, MatkapSuresi = 35f, BekciDonus = 20f;
        const int Maas = 500, TemizGeceOdulu = 500, YakalamaOdulu = 300, NpcOdulu = 250, BekciBasi = 500, EnCokOdul = 1500;
        const float GeriOrani = 0.4f, IhanetOlasiligi = 0.25f, RusvetSuresi = 60f;
        public const int NpcRusveti = 750;
        const int BagajYeri = 4, EnCokCivi = 2;

        [SerializeField] SoygunPlani plan;
        [SerializeField] SoygunSesleri sesler;
        [SerializeField] SoygunKapi[] kapilar;
        [SerializeField] Guvenlik guvenlikPrefab;
        [SerializeField] KaosCharacter karakterPrefab;
        [SerializeField] GameObject[] malModelleri;
        [SerializeField] GameObject kartModeli, matkapModeli, civiModeli;
        [SerializeField] Transform[] kameralar;
        [SerializeField] Transform[] panolar;
        [SerializeField] GameObject ic;
        [SerializeField] SokTabancasi sokPrefab;
        [SerializeField] TasinanMal tasinanPrefab;

        public SoygunPlani Plan => plan;
        public SoygunSesleri Sesler => sesler;
        public IReadOnlyList<SoygunKapi> Kapilar => kapilar;

        // ------------------------------------------------------------ herkesin bildiği durum
        readonly List<Kisi> kisiler = new();
        readonly List<Mal> mallar = new();
        readonly List<Guvenlik> guvenlikler = new();
        readonly List<(Vector3 yer, float yon)> civiler = new();
        public List<Kisi> Kisiler => kisiler;
        public IReadOnlyList<Mal> Mallar => mallar;
        public IReadOnlyList<Guvenlik> Guvenlikler => guvenlikler;
        public bool Patron { get; private set; } = true;
        public bool GeceAcik { get; private set; }
        public byte GeceNo { get; private set; }
        public GeceOlayi Olay { get; private set; }
        public int AliciNo { get; private set; }
        public ulong Bekci { get; private set; } = Kimse;
        public int Satilan { get; private set; }
        /// <summary>Kırık kameralar, bit bit.</summary>
        public int KirikKamera { get; private set; }
        /// <summary>Kart duruyorsa yeri, alındıysa -1.</summary>
        public int KartYeri { get; private set; } = -1;
        /// <summary>Kasaya takılı matkabın ilerleyişi 0-1, yoksa -1.</summary>
        public float Matkap { get; private set; } = -1f;
        public bool MatkapSikisti { get; private set; }
        float alarmBiter = -1f;
        public bool AlarmCaliyor => Time.time < alarmBiter;
        public Vector3 AlarmYeri { get; private set; }

        // ------------------------------------------------------------ patronun defteri
        readonly float[] telsiz = new float[8];
        readonly float[] kameraSayac = new float[8];
        readonly HashSet<ulong> gorulen = new();
        readonly Dictionary<ulong, int> yakalanma = new();
        readonly Dictionary<ulong, (int miktar, float bitis)> teklifler = new();
        readonly HashSet<int> rusvetAlan = new();
        float ihanetSaati, destekSaati = -1f, sikismaAni, matkapGurultu, darbeSaati, bekciBasladi, geceBasladi, bekciOlum = -1f;
        int destek, ihanetci = -1;
        bool bekciYandi;
        OnlineSistemi ag;
        bool dinliyor;

        ulong Ben => ag != null && ag.Bagli ? ag.Kimligim : 0;
        public Kisi BenKisi { get; private set; }
        public bool BenBekci => Bekci == Ben && BenKisi != null;

        void Awake()
        {
            Ornek = this;
            transform.position += Vector3.up * Kampus.KampusKotu.Yukseklik(transform.position);
            for (byte i = 0; i < kapilar.Length; i++) kapilar[i].Kur(i);
            for (byte i = 0; i < 5; i++)
            {
                var g = Instantiate(guvenlikPrefab, transform.position, Quaternion.identity, transform);
                g.name = $"Guvenlik {i}";
                g.Kur(this, i, karakterPrefab);
                g.Kaldir();
                guvenlikler.Add(g);
            }
            AracHasar.Carpildi += Carpildi;
            GunduzKapilari();
            GorunusKur();
            OyuncuKur();
        }

        void OnDestroy()
        {
            AracHasar.Carpildi -= Carpildi;
            if (dinliyor && ag != null) ag.OzelGeldi -= Geldi;
            OyuncuBitir();
            if (Ornek == this) Ornek = null;
        }

        void Update()
        {
            var oyuncu = KaosPlayer.Local;
            if (oyuncu == null || Time.timeSinceLevelLoad < 1f) return;
            AgaBak();
            KisileriTazele(oyuncu);
            var dt = Time.deltaTime;
            if (dt <= 0f) return;
            if (Patron) Yonet(dt);
            OyuncuGuncelle(oyuncu, dt);
        }

        void AgaBak()
        {
            if (ag == null) ag = OnlineSistemi.Ornek;
            if (ag != null && !dinliyor) { ag.OzelGeldi += Geldi; dinliyor = true; }
            var patron = ag == null || !ag.Bagli || ag.OdaSahibi;
            if (patron == Patron) return;
            Patron = patron;
            foreach (var g in guvenlikler) g.Patronluk(patron);
            kisiler.Clear();
            BenKisi = null;
            ElimiBosalt();
            Bekci = Kimse;
            if (!patron) return;
            // odadan çıktık: gece baştan kurulur
            GeceAcik = false;
            GunduzKapilari();
            MallariSil();
            foreach (var g in guvenlikler) g.Kaldir();
        }

        // ------------------------------------------------------------ kişiler
        void KisileriTazele(KaosPlayer oyuncu)
        {
            var ben = Ben;
            BenKisi = KisiAl(ben);
            BenKisi.Ad = ag != null && ag.Bagli ? ag.Adim : "Sen";
            BenKisi.Arabada = Arac.Surulen != null;
            BenKisi.AracNo = BagajVar(Arac.Surulen) ? (short)Arac.Surulen.ParkYeri : (short)-1;
            BenKisi.Yer = BenKisi.Arabada ? Arac.Surulen.transform.position : oyuncu.transform.position;
            BenKisi.Egik = oyuncu.Motor.IsCrouching || oyuncu.Motor.IsSliding;
            BenKisi.Olu = oyuncu.Health.IsDead;
            for (var i = kisiler.Count - 1; i >= 0; i--)
            {
                var k = kisiler[i];
                if (k != BenKisi && (ag == null || !ag.Bagli || !ag.Digerleri.TryGetValue(k.Kimlik, out var u) || u == null))
                {
                    kisiler.RemoveAt(i);
                    if (Patron) Ayrildi(k);
                }
            }
            if (ag == null || !ag.Bagli) return;
            foreach (var (id, u) in ag.Digerleri)
            {
                if (u == null) continue;
                var k = KisiAl(id);
                if (k.Uzak != u) { k.Uzak = u; UzakOyuncuyaTak(k); }
                k.Ad = u.Ad;
                var arac = u.transform.parent != null ? u.GetComponentInParent<Arac>() : null;
                k.Arabada = arac != null;
                k.AracNo = BagajVar(arac) ? (short)arac.ParkYeri : (short)-1;
                k.Yer = arac != null ? arac.transform.position : u.transform.position;
                k.Egik = !k.Arabada && u.TryGetComponent<CapsuleCollider>(out var c) && c.height < 1.5f;
                k.Olu = u.CanOrani <= 0f;
            }
        }

        Kisi KisiAl(ulong id)
        {
            var k = Bul(id);
            if (k == null) kisiler.Add(k = new Kisi { Kimlik = id, Ad = "" });
            return k;
        }

        public Kisi Bul(ulong id)
        {
            foreach (var k in kisiler) if (k.Kimlik == id) return k;
            return null;
        }

        void Ayrildi(Kisi k)
        {
            MaliBirak(k, false);
            if (k.Kart && KartYeri < 0) KartYeri = Random.Range(0, plan.kartlar.Length);
            teklifler.Remove(k.Kimlik);
            if (Bekci == k.Kimlik) { Bekci = Kimse; civiler.Clear(); }
        }

        // ------------------------------------------------------------ bina
        public Vector3 Nokta(int i) => transform.TransformPoint(plan.noktalar[i]);

        public bool Icerde(Vector3 p)
        {
            var y = transform.InverseTransformPoint(p);
            if (y.y < -0.6f || y.y > 3.6f) return false;
            foreach (var o in plan.odalar) if (y.x > o.x && y.x < o.z && y.z > o.y && y.z < o.w) return true;
            return false;
        }

        /// <summary>Noktaya en yakın sira'ncı yol noktası.</summary>
        public int YakinNokta(Vector3 yer, int sira)
        {
            sirali.Clear();
            for (var i = 0; i < plan.noktalar.Length; i++) sirali.Add((((Nokta(i) - yer).sqrMagnitude), i));
            sirali.Sort((a, b) => a.Item1.CompareTo(b.Item1));
            return sirali[Mathf.Min(sira, sirali.Count - 1)].Item2;
        }
        readonly List<(float, int)> sirali = new();
        float[] maliyet;
        int[] onceki;
        bool[] bitti;

        /// <summary>İki yer arasını plandaki noktalardan bağlar. Uçlarda gövdenin düz gidebildiği en uygun nokta seçilir.</summary>
        public void YolBul(Vector3 a, Vector3 b, List<int> yol, Guvenlik g)
        {
            var n = plan.noktalar.Length;
            maliyet ??= new float[n];
            onceki ??= new int[n];
            bitti ??= new bool[n];
            var son = UcNoktasi(b, g);
            for (var i = 0; i < n; i++) { maliyet[i] = float.MaxValue; onceki[i] = -1; bitti[i] = false; }
            YakinNokta(a, 0);
            var acikVar = false;
            bool Dene(int no)
            {
                if (maliyet[no] < float.MaxValue || !g.Bos(a, Nokta(no))) return false;
                maliyet[no] = Vector3.Distance(a, Nokta(no));
                return acikVar = true;
            }
            for (var i = 0; i < Mathf.Min(6, n); i++)
            {
                var no = sirali[i].Item2;
                if (!Dene(no)) continue;
                // komşular da denenir: iki nokta arasındayken geridekine dönüp durmasın
                for (var e = 0; e < plan.yollar.Length; e += 2)
                    if (plan.yollar[e] == no) Dene(plan.yollar[e + 1]);
                    else if (plan.yollar[e + 1] == no) Dene(plan.yollar[e]);
            }
            if (!acikVar) maliyet[sirali[0].Item2] = 0f;
            for (; ; )
            {
                var en = -1;
                for (var i = 0; i < n; i++) if (!bitti[i] && maliyet[i] < float.MaxValue && (en < 0 || maliyet[i] < maliyet[en])) en = i;
                if (en < 0 || en == son) break;
                bitti[en] = true;
                for (var e = 0; e < plan.yollar.Length; e += 2)
                {
                    var o = plan.yollar[e] == en ? plan.yollar[e + 1] : plan.yollar[e + 1] == en ? plan.yollar[e] : -1;
                    if (o < 0) continue;
                    var m = maliyet[en] + Vector3.Distance(plan.noktalar[en], plan.noktalar[o]);
                    if (m >= maliyet[o]) continue;
                    maliyet[o] = m;
                    onceki[o] = en;
                }
            }
            if (maliyet[son] == float.MaxValue) return;
            for (var i = son; i >= 0; i = onceki[i]) yol.Insert(0, i);
        }

        int UcNoktasi(Vector3 b, Guvenlik g)
        {
            var ilk = YakinNokta(b, 0);
            for (var i = 0; i < Mathf.Min(5, sirali.Count); i++) if (g.Bos(Nokta(sirali[i].Item2), b)) return sirali[i].Item2;
            return ilk;
        }

        /// <summary>Bu noktayı gören bir oyuncu var mı?</summary>
        public bool GorenVar(Vector3 yer)
        {
            var ust = yer + Vector3.up * 1.2f;
            foreach (var k in kisiler)
                if ((k.Yer - yer).sqrMagnitude < 60f * 60f && !Physics.Linecast(k.Goz, ust, out var h, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) return true;
                else if ((k.Yer - yer).sqrMagnitude < 9f) return true;
            return false;
        }

        /// <summary>Güvenliğin yolundaki kapı kendiliğinden açılır, arkasından kapanır. Kilidi değişmez.</summary>
        public void KapidanGecir(Guvenlik g, Vector3 hedef)
        {
            foreach (var k in kapilar)
            {
                if (k.Tur is KapiTuru.Es or KapiTuru.Hucre) continue;
                var f = k.Yeri - g.transform.position;
                f.y = 0f;
                if (f.sqrMagnitude > 1.5f * 1.5f) continue;
                if (!k.Acik && Vector3.Dot(f, hedef - g.transform.position) < 0f) continue;
                if (!k.Acik) k.Ayarla(k.Kilitli, k.Yon(g.transform.position), false);
                else if (k.AcilmaSaati <= 0f) continue;   // oyuncunun açık bıraktığı kapı açık kalır
                k.AcilmaSaati = Time.time + 1.6f;
            }
        }

        // ------------------------------------------------------------ suç
        public bool Suclu(Kisi k)
        {
            if (!GeceAcik || k.Kimlik == Bekci || k.Olu || k.Hal == KisiHali.Hucrede || Time.time < k.Dokunulmaz) return false;
            if (k.Aranma > 0f || Icerde(k.Yer)) return true;
            foreach (var m in mallar) if (m.Tasiniyor(k.Kimlik) || m.Hal == MalHali.Bagajda && k.Arabada && m.Arac == k.AracNo) return true;
            return false;
        }

        public void Goruldu(Kisi k, Guvenlik g)
        {
            if (k.Aranma <= 0f) { Yay(Ol.Goruldu, k.Kimlik); if (Icerde(k.Yer)) k.Ekip = true; }
            k.Aranma = AranmaSuresi;
            gorulen.Add(k.Kimlik);
            if (!AlarmCaliyor && g != null && telsiz[g.No] <= 0f)
            {
                telsiz[g.No] = Time.time + 2.5f;   // telsize sarılır: önce davranan susturabilir
                Yay(Ol.Ses, Kimse, (byte)SesNo.Telsiz, v: g.Bas);
            }
            if (AlarmCaliyor) { alarmBiter = Mathf.Max(alarmBiter, Time.time + AlarmSuresi * 0.5f); AlarmYeri = k.Yer; }
        }

        void AlarmBas(Vector3 yer)
        {
            var yeni = !AlarmCaliyor;
            alarmBiter = Time.time + AlarmSuresi;
            AlarmYeri = yer;
            if (!yeni) return;
            if (destekSaati < 0f && destek < 2) destekSaati = Time.time + DestekSuresi;
            foreach (var g in guvenlikler) g.Duydu(yer);
            Yay(Ol.Alarm, Kimse, v: yer);
        }

        void Gurultu(Vector3 yer, float uzak)
        {
            foreach (var g in guvenlikler) if ((g.transform.position - yer).sqrMagnitude < uzak * uzak) g.Duydu(yer);
        }

        public void GuvenlikDustu(Guvenlik g, Kisi vuran)
        {
            telsiz[g.No] = 0f;
            if (vuran != null && vuran.Kimlik != Bekci)
            {
                vuran.Odul += NpcOdulu;
                vuran.Ekip = true;
            }
            Gurultu(g.transform.position, 45f);
            if (destekSaati < 0f && destek < 2) destekSaati = Time.time + DestekSuresi;
        }

        /// <summary>Şok yedi: elindeki düşer, birkaç saniye yerde kalır.</summary>
        public void Bayilt(Kisi k)
        {
            if (k.Hal != KisiHali.Serbest || k.Olu || Time.time < k.Dokunulmaz) return;
            MaliBirak(k, true);
            k.Hal = KisiHali.Baygin;
            k.Sure = BayginlikSuresi;
            k.Kelepce = k.Kurtulma = 0f;
            k.Kelepceleyen = Kimse;
            Yay(Ol.Bayildi, k.Kimlik);
        }

        public void SokGoster(Vector3 bas, Vector3 son, bool vurdu) => Yay(Ol.Sok, Kimse, (byte)(vurdu ? 1 : 0), v: bas, w: son);
        public void CopVur(Kisi k, float hasar, Guvenlik g) => Yay(Ol.Hasar, k.Kimlik, g.No, Mathf.RoundToInt(hasar * 10f));

        void Yakala(Kisi k, ulong yakalayan)
        {
            MaliBirak(k, false);
            if (yakalayan == Bekci && Bekci != Kimse)
            {
                yakalanma.TryGetValue(k.Kimlik, out var kac);
                yakalanma[k.Kimlik] = kac + 1;
                var odul = kac < 2 ? YakalamaOdulu + Mathf.Min(k.Odul, EnCokOdul) : 0;   // aynı kişiyi art arda yakalamak para basmasın
                if (odul > 0) Yay(Ol.Odeme, Bekci, (byte)OdemeTuru.Yakalama, odul, k.Kimlik);
            }
            if (k.Kart) { k.Kart = false; KartYeri = Random.Range(0, plan.kartlar.Length); }
            k.Odul = 0;
            k.Aranma = 0f;
            k.Hal = KisiHali.Hucrede;
            k.Sure = HucreSuresi;
            k.Kelepceleyen = Kimse;
            var hucre = kapilar[HucreKapisi];
            hucre.Ayarla(true, 0, true);
            Yay(Ol.Yakalandi, k.Kimlik, h: yakalayan);
        }

        public int HucreKapisi { get { for (var i = 0; i < kapilar.Length; i++) if (kapilar[i].Tur == KapiTuru.Hucre) return i; return 0; } }
        public int KasaKapisi { get { for (var i = 0; i < kapilar.Length; i++) if (kapilar[i].Tur == KapiTuru.Kasa) return i; return 0; } }

        // ------------------------------------------------------------ gece
        static bool GeceMi => Zaman.Saat >= Acilis || Zaman.Saat < Kapanis;

        void GeceyiKur()
        {
            GeceAcik = true;
            GeceNo++;
            geceBasladi = Time.time;
            Satilan = 0;
            alarmBiter = destekSaati = -1f;
            destek = 0;
            ihanetci = -1;
            bekciYandi = false;
            Matkap = -1f;
            MatkapSikisti = false;
            rusvetAlan.Clear();
            yakalanma.Clear();
            civiler.Clear();
            Array.Clear(telsiz, 0, telsiz.Length);
            Array.Clear(kameraSayac, 0, kameraSayac.Length);
            foreach (var k in kisiler)
            {
                if (k.Hal != KisiHali.Serbest) Yay(Ol.Salindi, k.Kimlik);
                k.Hal = KisiHali.Serbest;
                k.Ekip = k.Kart = false;
                k.Aranma = 0f;
            }
            Olay = Random.value < 0.35f ? GeceOlayi.Sakin : (GeceOlayi)Random.Range(1, 5);
            var eskiAlici = AliciNo;
            AliciNo = Random.Range(0, plan.alicilar.Length);
            if (AliciNo == eskiAlici) AliciNo = (AliciNo + 1) % plan.alicilar.Length;
            KirikKamera = 0;
            if (Olay == GeceOlayi.KameraBozuk) while (BitSay(KirikKamera) < 2) KirikKamera |= 1 << Random.Range(0, kameralar.Length);
            KartYeri = Olay == GeceOlayi.KartMasada ? 0 : Random.Range(0, plan.kartlar.Length);
            foreach (var k in kapilar) { k.AcilmaSaati = 0f; if (k.Tur != KapiTuru.Es) k.Ayarla(k.Tur != KapiTuru.Acik, 0, true); }
            MallariDagit();
            var sayi = Olay == GeceOlayi.EkDevriye ? 3 : 2;
            for (var i = 0; i < guvenlikler.Count; i++)
            {
                if (i >= sayi) { guvenlikler[i].Kaldir(); continue; }
                var no = (GeceNo + i) % plan.devriyeler.Length;
                guvenlikler[i].Basla(Nokta(plan.devriyeler[no].noktalar[0]), no, false, default);
            }
            Yay(Ol.GeceBasladi, Kimse);
        }

        static int BitSay(int n) { var s = 0; for (; n != 0; n &= n - 1) s++; return s; }

        /// <summary>Gündüz bina ziyarete açıktır, kasa ve nezaret kapalı.</summary>
        void GunduzKapilari()
        {
            foreach (var k in kapilar)
            {
                k.AcilmaSaati = 0f;
                if (k.Tur != KapiTuru.Es) k.Ayarla(k.Tur is KapiTuru.Kasa or KapiTuru.Hucre, 0, true);
            }
        }

        void GeceyiBitir()
        {
            GeceAcik = false;
            alarmBiter = -1f;
            Matkap = -1f;
            foreach (var g in guvenlikler) g.Kaldir();
            foreach (var m in mallar) if (m.Hal == MalHali.Yerinde || m.Hal == MalHali.Yerde && Icerde(m.Konum)) m.Hal = MalHali.Gitti;
            foreach (var k in kisiler)
            {
                k.Aranma = 0f;
                if (k.Hal == KisiHali.Serbest) continue;
                k.Hal = KisiHali.Serbest;
                Yay(Ol.Salindi, k.Kimlik);
            }
            GunduzKapilari();
            if (Bekci == Kimse) return;
            // geç başlayan çalıştığı kadarını alır: sabaha beş kala bekçi olmak para etmesin
            var calisti = Mathf.Clamp01((Time.time - bekciBasladi) / Mathf.Max(1f, Time.time - geceBasladi));
            var maas = bekciYandi ? 0 : Mathf.RoundToInt((Maas + (Satilan == 0 ? TemizGeceOdulu : 0)) * calisti / 10f) * 10;
            Yay(Ol.Odeme, Bekci, (byte)OdemeTuru.Maas, maas);
            Bekci = Kimse;
            civiler.Clear();
        }

        // ------------------------------------------------------------ her kare (patron)
        void Yonet(float dt)
        {
            var gece = GeceMi;
            if (gece && !GeceAcik) GeceyiKur();
            else if (!gece && GeceAcik) GeceyiBitir();

            gorulen.Clear();
            if (GeceAcik) foreach (var g in guvenlikler) g.Yurut(dt);
            foreach (var k in kisiler) KisiyiYonet(k, dt);
            MallariYonet(dt);
            if (GeceAcik)
            {
                KameralariYonet(dt);
                AlarmiYonet();
                MatkabiYonet(dt);
            }
            foreach (var k in kapilar)
                if (k.AcilmaSaati > 0f && Time.time > k.AcilmaSaati)
                {
                    k.AcilmaSaati = 0f;
                    k.Ayarla(k.Kilitli, 0, false);
                }
            BekciyiYonet();
            DurumGonder();
        }

        void KisiyiYonet(Kisi k, float dt)
        {
            k.Hiz = Mathf.Lerp(k.Hiz, Vector3.Distance(k.Yer, k.Onceki) / dt, 0.2f);
            k.Onceki = k.Yer;
            if (k.Olu)
            {
                if (!k.OluyduK)
                {
                    MaliBirak(k, true);
                    k.Aranma = 0f;
                    k.Hal = KisiHali.Serbest;
                    if (k.Kart) { k.Kart = false; KartYeri = Random.Range(0, plan.kartlar.Length); }
                }
                k.OluyduK = true;
                return;
            }
            if (k.OluyduK) { k.OluyduK = false; k.Dokunulmaz = Time.time + 3f; }
            if (GeceAcik && !k.Ekip && k.Kimlik != Bekci && Icerde(k.Yer)) k.Ekip = true;

            if (k.Aranma > 0f && k.Hal == KisiHali.Serbest && !gorulen.Contains(k.Kimlik))
            {
                k.Aranma -= dt;
                if (k.Aranma <= 0f) { k.Aranma = 0f; Yay(Ol.Kacti, k.Kimlik); }
            }

            if (k.Hal == KisiHali.Baygin)
            {
                if (Time.time - k.KelepceSaati < 0.35f && k.Kelepceleyen != Kimse)
                {
                    k.Kelepce += dt / KelepceSuresi;
                    if (k.Kelepce >= 1f) { Yakala(k, k.Kelepceleyen); return; }
                }
                else
                {
                    k.Kelepceleyen = Kimse;
                    k.Kelepce = Mathf.Max(0f, k.Kelepce - dt * 0.4f);
                    k.Sure -= dt;
                }
                if (k.Sure > 0f && k.Kurtulma < 1f) return;
                // kendi çırpındı ya da kimse yetişemedi: ayağa kalkar
                foreach (var g in guvenlikler) if (g.Kimlik == k.Kelepceleyen) g.Sersemlet(2.5f);
                if (k.Kelepceleyen == Bekci && Bekci != Kimse) Yay(Ol.Sersem, Bekci);
                Kalk(k, 3f);
            }
            else if (k.Hal == KisiHali.Hucrede)
            {
                k.Sure -= dt;
                if (k.Sure > 0f && !kapilar[HucreKapisi].Acik) return;
                k.Hal = KisiHali.Serbest;
                if (k.Sure <= 0f) { k.Dokunulmaz = Time.time + 12f; Yay(Ol.Salindi, k.Kimlik); }
                else { k.Dokunulmaz = Time.time + 3f; Yay(Ol.Kurtarildi, k.Kimlik); }
            }
        }

        /// <summary>Omuz yiyenin kelepçelediği kişi ayağa kalkar.</summary>
        void Kurtar(ulong kelepceleyen)
        {
            foreach (var o in kisiler) if (o.Hal == KisiHali.Baygin && o.Kelepceleyen == kelepceleyen) Kalk(o, 3f);
        }

        void Kalk(Kisi k, float koruma)
        {
            k.Hal = KisiHali.Serbest;
            k.Kelepceleyen = Kimse;
            k.Kelepce = k.Kurtulma = 0f;
            k.Dokunulmaz = Time.time + koruma;
        }

        void KameralariYonet(float dt)
        {
            for (var i = 0; i < kameralar.Length; i++)
            {
                if ((KirikKamera >> i & 1) != 0) continue;
                var bas = kameralar[i].position;
                var gordu = false;
                foreach (var k in kisiler)
                {
                    if (!Suclu(k)) continue;
                    var f = k.Goz - bas;
                    if (f.sqrMagnitude > 16f * 16f || Vector3.Angle(kameralar[i].forward, f) > 34f || !guvenlikler[0].Acik(bas, k.Goz, k)) continue;
                    gordu = true;
                    kameraSayac[i] += dt * (k.Egik ? 0.6f : 1f);
                    if (kameraSayac[i] < 1.6f) continue;
                    kameraSayac[i] = -4f;
                    foreach (var g in guvenlikler) g.Duydu(k.Yer);
                    Yay(Ol.KameraGordu, k.Kimlik, (byte)i, v: k.Yer);
                    if (Bekci == Kimse && k.Aranma > 0f) AlarmBas(k.Yer);
                }
                if (!gordu) kameraSayac[i] = Mathf.MoveTowards(kameraSayac[i], 0f, dt);
            }
        }

        void AlarmiYonet()
        {
            for (var i = 0; i < guvenlikler.Count; i++)
            {
                if (telsiz[i] <= 0f) continue;
                var g = guvenlikler[i];
                if (!g.Ayakta || g.Rusvetli) { telsiz[i] = 0f; continue; }
                if (Time.time < telsiz[i]) continue;
                telsiz[i] = 0f;
                AlarmBas(g.transform.position);
            }
            if (ihanetci >= 0 && Time.time > ihanetSaati)
            {
                var g = guvenlikler[ihanetci];
                ihanetci = -1;
                if (g.Ayakta) { g.RusvetAl(-1f); AlarmBas(g.transform.position); Yay(Ol.Ihanet, Kimse); }
            }
            if (destekSaati < 0f || Time.time < destekSaati) return;
            destekSaati = -1f;
            var yeni = guvenlikler[3 + destek];
            destek++;
            yeni.Basla(Nokta(YakinNokta(transform.TransformPoint(plan.birak), 0)), destek, true, AlarmYeri == Vector3.zero ? transform.position : AlarmYeri);
            Yay(Ol.Destek, Kimse);
        }

        void MatkabiYonet(float dt)
        {
            if (Matkap < 0f || MatkapSikisti) return;
            Matkap += dt / MatkapSuresi;
            var kapi = kapilar[KasaKapisi];
            if (Time.time > matkapGurultu) { matkapGurultu = Time.time + 6f; Gurultu(kapi.Yeri, 13f); }
            if (sikismaAni > 0f && Matkap > sikismaAni) { sikismaAni = -1f; MatkapSikisti = true; Yay(Ol.MatkapSikisti, Kimse, v: kapi.Yeri); }
            if (Matkap < 1f) return;
            Matkap = -1f;
            kapi.Ayarla(false, kapi.Yon(kapi.Yeri - kapi.Iceri * 2f), false);
            Yay(Ol.KasaAcildi, Kimse, v: kapi.Yeri);
        }

        void BekciyiYonet()
        {
            foreach (var id in new List<ulong>(teklifler.Keys))
                if (Time.time > teklifler[id].bitis || Bekci == Kimse) { Yay(Ol.RusvetSonuc, id, 0, teklifler[id].miktar); teklifler.Remove(id); }
            var b = Bekci == Kimse ? null : Bul(Bekci);
            if (b == null) { bekciOlum = -1f; return; }
            if (b.Olu && bekciOlum < 0f)
            {
                bekciOlum = Time.time;
                if (GeceAcik && destekSaati < 0f && destek < 2) destekSaati = Time.time + DestekSuresi;
            }
            if (bekciOlum < 0f || b.Olu || Time.time < bekciOlum + BekciDonus) return;
            bekciOlum = -1f;
            Yay(Ol.BekciDondu, Bekci);
        }

        void BekciRusvetAldi(Kisi b)
        {
            // rüşvet alırken bir iş arkadaşı ya da kamera görürse maaş yanar
            var goren = false;
            foreach (var g in guvenlikler) goren |= g.Ayakta && !g.Rusvetli && (g.transform.position - b.Yer).sqrMagnitude < 12f * 12f && g.Acik(g.Bas, b.Goz, b);
            for (var i = 0; i < kameralar.Length; i++)
                goren |= (KirikKamera >> i & 1) == 0 && (kameralar[i].position - b.Goz).sqrMagnitude < 14f * 14f && Vector3.Angle(kameralar[i].forward, b.Goz - kameralar[i].position) < 34f && guvenlikler[0].Acik(kameralar[i].position, b.Goz, b);
            if (!goren || bekciYandi) return;
            bekciYandi = true;
            Yay(Ol.MaasYandi, Bekci);
        }

        // ------------------------------------------------------------ istekler (patron)
        void KomutGeldi(ulong kim, Kom kom, byte a, int b, ulong h, Vector3 v)
        {
            var k = Bul(kim);
            if (k == null) return;
            var serbest = k.Hal == KisiHali.Serbest && !k.Olu;
            var bekci = kim == Bekci;
            bool Yakin(Vector3 p, float u = 6f) => (p - k.Yer).sqrMagnitude < u * u;
            switch (kom)
            {
                case Kom.Kapi:
                {
                    if (!serbest || a >= kapilar.Length) return;
                    var kapi = kapilar[a];
                    if (kapi.Tur == KapiTuru.Es || !Yakin(kapi.Yeri)) return;
                    if (b == 1)   // bekçi kilitler ya da açar
                    {
                        if (!bekci || kapi.Tur == KapiTuru.Hucre) return;
                        kapi.AcilmaSaati = 0f;
                        kapi.Ayarla(!kapi.Kilitli, 0, false);
                        return;
                    }
                    var anahtar = bekci || b == 2 || !kapi.Kilitli || kapi.Tur == KapiTuru.Acil && kapi.IcTarafta(k.Yer) || kapi.Tur == KapiTuru.Kasa && k.Kart;
                    if (!kapi.Acik && !anahtar) return;
                    kapi.AcilmaSaati = 0f;
                    if (kapi.Tur == KapiTuru.Kasa) Matkap = -1f;
                    if (b == 2 && kapi.Tur == KapiTuru.Hucre) Gurultu(kapi.Yeri, 18f);
                    kapi.Ayarla(kapi.Kilitli && !(b == 2 || kapi.Tur == KapiTuru.Kasa), kapi.Acik ? 0 : kapi.Yon(k.Yer), false);
                    return;
                }
                case Kom.UzaktanKilit:
                    if (!bekci || a >= kapilar.Length || kapilar[a].Tur is KapiTuru.Es or KapiTuru.Hucre || !Yakin(transform.TransformPoint(plan.ekran))) return;
                    kapilar[a].AcilmaSaati = 0f;
                    kapilar[a].Ayarla(!kapilar[a].Kilitli, 0, false);
                    return;
                case Kom.Matkap:
                    if (!serbest || bekci || !GeceAcik || !Yakin(kapilar[KasaKapisi].Yeri) || kapilar[KasaKapisi].Acik) return;
                    if (Matkap < 0f) { Matkap = 0f; MatkapSikisti = false; sikismaAni = Random.Range(0.3f, 0.75f); matkapGurultu = Time.time + 3f; }
                    else MatkapSikisti = false;
                    return;
                case Kom.Al: MaliAl(k, a, serbest, bekci); return;
                case Kom.Birak: if (serbest) MaliBirak(k, false); return;
                case Kom.Bagaja: if (serbest) BagajaKoy(k, (short)b); return;
                case Kom.Bagajdan: if (serbest) BagajdanAl(k, (short)b); return;
                case Kom.Darbe: AracDarbesi((short)b, a / 255f); return;
                case Kom.Sat: if (serbest && !bekci) Sat(k); return;
                case Kom.Kart:
                    if (!serbest || bekci || KartYeri < 0 || !Yakin(transform.TransformPoint(plan.kartlar[KartYeri].yer))) return;
                    KartYeri = -1;
                    k.Kart = true;
                    Yay(Ol.KartAlindi, kim);
                    return;
                case Kom.KameraVur:
                    if (a >= kameralar.Length || (KirikKamera >> a & 1) != 0) return;
                    KirikKamera |= 1 << a;
                    Yay(Ol.Ses, Kimse, (byte)SesNo.Kirilma, v: kameralar[a].position);
                    if (GeceAcik) Gurultu(kameralar[a].position, 20f);
                    return;
                case Kom.AlarmBas: if (GeceAcik && bekci && (serbest || a == 1)) AlarmBas(v == Vector3.zero ? k.Yer : v); return;
                case Kom.AlarmKapat: if (serbest && Yakin(transform.TransformPoint(plan.alarm))) { alarmBiter = -1f; Yay(Ol.AlarmSustu, Kimse); } return;
                case Kom.BekciOl:
                    if (Bekci != Kimse || kisiler.Count < 2) { Yay(Ol.BekciOlmadi, kim); return; }
                    if (GeceAcik && k.Ekip) { Yay(Ol.BekciOlmadi, kim, 1); return; }
                    MaliBirak(k, false);
                    Bekci = kim;
                    bekciYandi = false;
                    bekciBasladi = Time.time;
                    k.Aranma = 0f;
                    civiler.Clear();
                    Yay(Ol.BekciOldu, kim);
                    return;
                case Kom.BekciBirak: if (bekci) { Bekci = Kimse; civiler.Clear(); Yay(Ol.BekciAyrildi, kim); } return;
                case Kom.Sok:
                {
                    var hedef = Bul(h);
                    if (!bekci || !serbest) return;
                    var vurdu = hedef != null && Suclu(hedef) && !hedef.Arabada && hedef.Hal == KisiHali.Serbest && (hedef.Yer - k.Yer).sqrMagnitude < 13f * 13f;
                    SokGoster(v, vurdu ? hedef.Goz : v + (hedef != null ? (hedef.Goz - v).normalized : Quaternion.Euler(0f, b / 10f, 0f) * Vector3.forward) * SokTabancasi.Menzil, vurdu);
                    if (vurdu) { Goruldu(hedef, null); Bayilt(hedef); }
                    return;
                }
                case Kom.Kelepce:
                {
                    var hedef = Bul(h);
                    if (!bekci || !serbest || hedef == null || hedef.Hal != KisiHali.Baygin || !Yakin(hedef.Yer, 3.6f)) return;
                    if (hedef.Kelepceleyen != Kimse && hedef.Kelepceleyen != kim && Time.time - hedef.KelepceSaati < 0.35f) return;
                    hedef.Kelepceleyen = kim;
                    hedef.KelepceSaati = Time.time;
                    return;
                }
                case Kom.Cirpin:
                    if (k.Hal != KisiHali.Baygin || k.Kelepceleyen == Kimse || Time.time < k.OmuzSaati) return;
                    k.OmuzSaati = Time.time + 0.115f;   // saniyede en çok dokuz basış sayılır
                    k.Kelepce = Mathf.Max(0f, k.Kelepce - 0.025f);
                    k.Kurtulma += 0.026f;
                    return;
                case Kom.Omuz:
                    if (!serbest || bekci || Time.time < k.OmuzSaati) return;
                    k.OmuzSaati = Time.time + 4f;
                    if (h == Bekci)
                    {
                        var b_ = Bul(Bekci);
                        if (b_ == null || !Yakin(b_.Yer, 4.5f)) return;
                        Kurtar(Bekci);
                        Yay(Ol.Sersem, Bekci, v: k.Yer);
                    }
                    else if (a < guvenlikler.Count && Yakin(guvenlikler[a].transform.position, 4.5f)) { Kurtar(guvenlikler[a].Kimlik); guvenlikler[a].Sersemlet(3f); k.Aranma = AranmaSuresi; }
                    Yay(Ol.Ses, Kimse, (byte)SesNo.Birak, v: k.Yer);
                    return;
                case Kom.NpcHasar: if (a < guvenlikler.Count) guvenlikler[a].UzaktanVuruldu(k, Mathf.Clamp(b / 10f, 0f, 200f)); return;
                case Kom.RusvetNpc:
                {
                    // para istemcide kesildi: olmuyorsa geri gider
                    var g = a < guvenlikler.Count ? guvenlikler[a] : null;
                    if (!serbest || g == null || !RusvetOlur(g) || rusvetAlan.Contains(a) || !Yakin(g.transform.position)) { Yay(Ol.RusvetSonuc, kim, 0, NpcRusveti); return; }
                    rusvetAlan.Add(a);
                    g.RusvetAl(RusvetSuresi);
                    if (ihanetci < 0 && Random.value < IhanetOlasiligi) { ihanetci = a; ihanetSaati = Time.time + 9f; }
                    Yay(Ol.RusvetSonuc, kim, 2, NpcRusveti);
                    return;
                }
                case Kom.RusvetTeklif:
                    if (!serbest || Bekci == Kimse || bekci || b <= 0 || teklifler.ContainsKey(kim)) { Yay(Ol.RusvetSonuc, kim, 0, b); return; }
                    teklifler[kim] = (b, Time.time + 15f);
                    Yay(Ol.RusvetTeklif, Bekci, 0, b, kim);
                    return;
                case Kom.RusvetCevap:
                    if (!bekci || !teklifler.TryGetValue(h, out var t)) return;
                    teklifler.Remove(h);
                    Yay(Ol.RusvetSonuc, h, a, t.miktar);
                    if (a == 0) return;
                    Yay(Ol.Odeme, Bekci, (byte)OdemeTuru.Rusvet, t.miktar, h);
                    BekciRusvetAldi(k);
                    return;
                case Kom.Civi:
                    if (!bekci || !serbest || !GeceAcik || civiler.Count >= EnCokCivi || !Yakin(v)) return;
                    civiler.Add((v, b / 10f));
                    Yay(Ol.Ses, Kimse, (byte)SesNo.Birak, v: v);
                    return;
                case Kom.BekciOldurdu:
                    // bekçinin kendi bilgisayarı katilini bildirir
                    var katil = Bul(h);
                    if (bekci && katil != null && katil != k) { katil.Odul += BekciBasi; katil.Ekip = true; }
                    return;
            }
        }

        public bool RusvetOlur(Guvenlik g) => GeceAcik && !g.Rusvetli && !AlarmCaliyor && g.Hal is GuvenlikHali.Devriye or GuvenlikHali.Suphe;
    }
}
