using System;
using UnityEngine;

namespace Kaos.Araclar
{
    /// <summary>
    /// Sürüş fiziği, ArabaSumo'dan uyarlandı. Her teker kendi hızıyla döner: patinaj, kilitlenme ve drift lastiğin kaymasından
    /// doğar. Kuvvetler ağırlıkla ölçeklenir, bu yüzden hafif de ağır da aynı hissi verir. Araç dururken uyur, işlemci harcamaz.
    /// </summary>
    [RequireComponent(typeof(Rigidbody))]
    public class AracFizik : MonoBehaviour
    {
        [Serializable]
        public class Teker
        {
            public Transform gorsel;
            [Tooltip("Araç düz yolda dururken tekerlek merkezi (yerel).")] public Vector3 nokta;
            public bool on;

            [NonSerialized] public bool yerde;
            [NonSerialized] public Vector3 temas, normal;
            [NonSerialized] public float sikisma, yuk, aci, donme, devir, kayma, durus, yamuk;
            [NonSerialized] public bool kopuk;
        }

        const float YerCekimi = 13.5f;      // gerçekten biraz fazla: araç ağır hissettirir, havada asılı kalmaz
        const float OrnekKutle = 1500f;     // sumodaki sayılar bu ağırlık içindir
        const float KureYaricapi = 0.18f, IsinPayi = 0.35f;
        const float RolantiDevri = 750f, AzamiDevir = 5900f, VitesSuresi = 0.16f;
        const float KolKilidi = 0.6f;       // el freni kolu bunu geçince arka tekerler kilitlenir
        const float DriftAcisi = 38f;
        const float SavurmaGucu = 9f, SavurmaHizi = 1.5f;   // el freni çekilince arkanın savrulması (rad/s2) ve bunun çıkardığı en yüksek dönüş (rad/s)
        const float TersBekleme = 2.2f, DuzelmeSuresi = 1.1f;

        static readonly float[] TorkDevri = { 0f, 0.7f, 1.5f, 2.5f, 3.2f, 4.2f, 5.0f, 5.9f, 6.3f };
        static readonly float[] TorkOrani = { 0.6f, 0.74f, 0.88f, 0.98f, 1.0f, 0.97f, 0.89f, 0.72f, 0f };
        static readonly float[] OrtakVitesler = { 2.95f, 1.90f, 1.35f, 1.02f };

        [SerializeField] Teker[] tekerler;
        [SerializeField] float yaricap = 0.325f;
        [Header("Ortak sürüş")]
        [SerializeField, Tooltip("Açıksa araç sumodaki ortak ayarla gider, aşağıdaki Motor ve Yol tutuş sayıları kullanılmaz. Otobüs, F1 gibi özel araçta kapalı.")] bool ortakSurus;
        [SerializeField] float motorCarpani = 1f;
        [SerializeField] float tutunmaCarpani = 1f;
        [Header("Motor")]
        [SerializeField, Tooltip("Kilovat. Yüksek hızdaki çekişi belirler.")] float guc = 95f;
        [SerializeField, Tooltip("Kalkıştaki en yüksek ivme (m/s2).")] float azamiIvme = 5f;
        [SerializeField, Tooltip("m/s")] float azamiHiz = 50f;
        [SerializeField] float geriHiz = 9f;
        [SerializeField, Range(0f, 1f), Tooltip("Gücün arka tekerleklere giden payı: 0 önden çekiş, 1 arkadan itiş.")] float arkaPay;
        [SerializeField, Tooltip("Vites sayısı. Elektrikli araçta 1.")] int vitesSayisi = 5;
        [Header("Yol tutuş")]
        [SerializeField] float tutunma = 1.1f;
        [SerializeField, Tooltip("El freni çekiliyken arka lastiğin yana tutunması. 0.4 sumodaki gibidir, küçüldükçe arka daha kolay savrulur.")] float elFreniTutunma = 0.4f;
        [SerializeField] float frenIvmesi = 9.5f;
        [SerializeField] float direksiyonAcisi = 36f;
        [SerializeField, Tooltip("Dururken yayın çöktüğü miktar. Büyüdükçe araç yumuşar.")] float yaylanma = 0.10f;
        [SerializeField, Range(0.1f, 1f)] float sonum = 0.42f;
        [SerializeField, Tooltip("Viraj denge çubuğu. Büyüdükçe araç daha az yatar.")] float denge = 0.6f;
        [SerializeField, Range(0f, 0.9f), Tooltip("0: virajda gerçekteki kadar yatar. Büyüdükçe daha düz kalır ve devrilmesi zorlaşır.")] float yatmaz = 0.25f;
        [SerializeField] Vector3 agirlikMerkezi = new(0f, 0.5f, 0f);

        readonly RaycastHit[] vurus = new RaycastHit[8];
        Rigidbody rb;
        bool hazir, geri;
        int vites = 1;
        float dingil, direksiyon, kol, kilitSuresi, vitesArasi, durgun, takili, duzeliyor, vurulma = -10f;
        // araca göre bir kez hesaplanan ayar
        float olcek, kutle, enCokAci, enAzAci, tutOn, tutArka, onCekis, cikis, inis, yatis, yunuslama, sonumBas, sonumAc, cubukOn, cubukArka, surtunme, basma, tekerAtaleti, kolHizi, frenPayi;
        float[] oranlar;
        Vector3 atalet;
        // araç araca vurunca eklenen savurma, gövdeler ayrılmaya başlayınca uygulanır
        Vector3 savurma, savurmaDonme;
        int savurmaBekle;
        AracFizik sonVuran;
        float sonVuranSaati;

        /// <summary>-1..1. Eksi değer geri vitestir.</summary>
        public float Gaz { get; set; }
        public float Fren { get; set; }
        public float Direksiyon { get; set; }
        public bool ElFreni { get; set; }
        /// <summary>İçinde sürücü var mı? Yoksa araç frende bekler ve durunca uyur.</summary>
        public bool Suruluyor { get; set; }

        public Rigidbody Govde => rb;
        public Teker[] Tekerler => tekerler;
        public float Yaricap => yaricap;
        /// <summary>İleri yöndeki hız, m/s. Geri giderken eksi.</summary>
        public float Hiz { get; private set; }
        /// <summary>Burnun baktığı yön ile gidilen yön arasındaki açı (derece).</summary>
        public float KaymaAcisi { get; private set; }
        public float DireksiyonAcisi => direksiyon;
        public int YerdekiTeker { get; private set; }
        /// <summary>Motor devri, 0 rölanti - 1 kırmızı çizgi.</summary>
        public float Devir { get; private set; }
        /// <summary>0 geri, 1..n ileri.</summary>
        public int Vites => geri ? 0 : vites;
        public float AzamiHiz => ortakSurus ? 50f : azamiHiz;
        public int VitesSayisi => ortakSurus ? OrtakVitesler.Length : vitesSayisi;
        /// <summary>Son fizik adımındaki ivme (dünya, m/s2). Kamera ve sürücünün başı bununla savrulur.</summary>
        public Vector3 Ivme { get; private set; }
        /// <summary>Fizik çözülmeden önceki hız. Çarpma anında aracın gerçek hızı budur.</summary>
        public Vector3 OncekiHiz { get; private set; }
        public Vector3 OncekiDonme { get; private set; }

        /// <summary>Motorun gücü: 1 sağlam, 0 çalışmıyor. Hasar sistemi yazar.</summary>
        public float MotorSagligi { get; set; } = 1f;

        /// <summary>Aracı arkadan çeken şeyin istediği hız (m/s) ve aracın gücüyle yarışan en büyük ivmesi (m/s2). 0: çeken yok. Fren ve el freni tutmaz.</summary>
        public float CekilmeHizi { get; set; }
        public float CekilmeGucu { get; set; }

        /// <summary>Yamulan teker aracı yana çeker ve az tutunur. miktar 0-1. Sıra: ön sol, ön sağ, arka sol, arka sağ.</summary>
        public void TekerYamult(int teker, float miktar) => tekerler[teker].yamuk = Mathf.Clamp01(miktar);

        /// <summary>Teker koptu: o köşe yere sürtünür. Görünen tekeri gizlemek ve enkazı atmak çağırana kalır.</summary>
        public void TekerKopar(int teker) => tekerler[teker].kopuk = true;

        public bool TekerKopuk(int teker) => tekerler[teker].kopuk;

        /// <summary>Bütün hasar etkilerini siler.</summary>
        public void Onar()
        {
            MotorSagligi = 1f;
            foreach (var t in tekerler) { t.yamuk = 0f; t.kopuk = false; }
        }

        void Awake() => Hazirla();

        void Hazirla()
        {
            if (hazir) return;
            hazir = true;
            rb = GetComponent<Rigidbody>();
            float onZ = 0f, arkaZ = 0f;
            foreach (var t in tekerler) if (t.on) onZ = t.nokta.z; else arkaZ = t.nokta.z;
            dingil = onZ - arkaZ;
            kutle = rb.mass;
            olcek = kutle / OrnekKutle;
            Ayarla();

            rb.useGravity = false;
            rb.linearDamping = 0f;
            rb.angularDamping = 0.05f;
            rb.automaticCenterOfMass = false;
            rb.centerOfMass = agirlikMerkezi;
            rb.automaticInertiaTensor = false;
            rb.inertiaTensor = atalet;
            rb.inertiaTensorRotation = Quaternion.identity;
            rb.maxAngularVelocity = 12f;
            rb.maxLinearVelocity = Mathf.Max(75f, AzamiHiz * 1.2f);
            rb.maxDepenetrationVelocity = 7f;
            rb.solverIterations = 10;
            rb.solverVelocityIterations = 4;

            // her tekerleğin dururken taşıdığı yük, ağırlık merkezinin yerinden çıkar
            var onPay = (agirlikMerkezi.z - arkaZ) / dingil;
            foreach (var t in tekerler)
            {
                t.durus = kutle * YerCekimi * 0.5f * (t.on ? onPay : 1f - onPay);
                t.sikisma = inis;
            }
        }

        void Ayarla()
        {
            kolHizi = 12f;   // sumoda 3,9. Aniden çekince arka tekerler 0,05 saniyede kilitlenir
            if (ortakSurus)
            {
                agirlikMerkezi = new Vector3(0f, 0.56f, 0.03f);
                atalet = new Vector3(2900f, 3000f, 680f) * olcek;
                enCokAci = 37f; enAzAci = 8.5f;
                tutOn = 1.10f * tutunmaCarpani; tutArka = 1.06f * tutunmaCarpani;
                onCekis = 0.18f;
                cikis = 0.17f; inis = 0.20f;
                yatis = 1f; yunuslama = 1.45f;
                sonumBas = 0.26f; sonumAc = 0.42f;
                cubukOn = 4200f * olcek; cubukArka = 2200f * olcek;
                surtunme = 1.5f * olcek; basma = 1.2f * olcek;
                frenPayi = 1.15f;
                // farklı yarıçaptaki teker de aynı hızı ve çekişi versin
                oranlar = Array.ConvertAll(OrtakVitesler, v => v * 3.42f * yaricap / 0.34f);
                return;
            }
            var b = Boyut();
            atalet = new Vector3(b.z * b.z + b.y * b.y, b.z * b.z + b.x * b.x, b.x * b.x + b.y * b.y) * (kutle / 12f);
            enCokAci = direksiyonAcisi; enAzAci = Mathf.Min(8.5f, 450f / azamiHiz);
            tutOn = tutunma * 0.85f; tutArka = tutOn * 0.97f;   // yer çekimi arttığı için
            onCekis = 1f - arkaPay;
            cikis = 0.13f; inis = yaylanma;
            yatis = 1f - yatmaz; yunuslama = 1f;
            sonumBas = sonum * 0.8f; sonumAc = sonum;
            cubukOn = cubukArka = denge * kutle * YerCekimi * 0.25f / yaylanma;
            surtunme = guc * 960f / (azamiHiz * azamiHiz * azamiHiz); basma = 0.002f * kutle;
            frenPayi = frenIvmesi / YerCekimi;
            oranlar = new float[vitesSayisi];
            for (var i = 0; i < vitesSayisi; i++)
            {
                var hiz = azamiHiz * Mathf.Lerp(0.2f, 1.06f, vitesSayisi > 1 ? (float)i / (vitesSayisi - 1) : 1f);
                oranlar[i] = AzamiDevir / 9.5493f * yaricap / hiz;
            }
        }

        /// <summary>Çarpışma kutularının toplam boyutu.</summary>
        Vector3 Boyut()
        {
            var b = new Bounds();
            var ilk = true;
            foreach (var c in GetComponents<BoxCollider>())
            {
                var k = new Bounds(c.center, c.size);
                if (ilk) b = k; else b.Encapsulate(k);
                ilk = false;
            }
            return ilk ? new Vector3(1.8f, 1.4f, 4.6f) : b.size;
        }

        /// <summary>Aracı yere koyar ve uyutur. Oyuncu dokunana kadar fizik hesabı yapmaz.</summary>
        public void Yerlestir(Vector3 yer, Quaternion yon)
        {
            Hazirla();
            transform.SetPositionAndRotation(yer, yon);
            rb.position = yer;
            rb.rotation = yon;
            if (!rb.isKinematic) rb.linearVelocity = rb.angularVelocity = Vector3.zero;
            Gaz = Fren = Direksiyon = direksiyon = Hiz = KaymaAcisi = kol = vitesArasi = takili = duzeliyor = 0f;
            Ivme = OncekiHiz = OncekiDonme = savurma = savurmaDonme = Vector3.zero;
            savurmaBekle = 0;
            vites = 1;
            geri = false;
            foreach (var t in tekerler) { t.sikisma = inis; t.aci = t.devir = t.kayma = 0f; Goster(t); }
            rb.Sleep();
        }

        void FixedUpdate()
        {
            var cekiliyor = CekilmeHizi > 0f && !rb.isKinematic;
            if (cekiliyor && rb.IsSleeping()) rb.WakeUp();
            if (rb.IsSleeping() && !Suruluyor) return;
            var dt = Time.fixedDeltaTime;
            if (savurmaBekle > 0 && --savurmaBekle == 0 && !rb.isKinematic)
            {
                rb.linearVelocity += savurma;
                rb.angularVelocity += savurmaDonme;
                savurma = savurmaDonme = Vector3.zero;
            }
            var don = rb.rotation;
            var yukari = don * Vector3.up;
            var ileri = don * Vector3.forward;
            var sag = don * Vector3.right;
            var hizi = rb.linearVelocity;
            var donme = rb.angularVelocity;
            var merkez = rb.position + don * agirlikMerkezi;
            var surat = hizi.magnitude;
            Ivme = (hizi - OncekiHiz) / dt;
            OncekiHiz = hizi;
            OncekiDonme = donme;
            Hiz = Vector3.Dot(hizi, ileri);
            var yanHiz = Vector3.Dot(hizi, sag);
            KaymaAcisi = surat > 2f ? Mathf.Atan2(yanHiz, Mathf.Abs(Hiz) + 0.5f) * Mathf.Rad2Deg : 0f;

            var gaz = Suruluyor ? Mathf.Abs(Gaz) : 0f;
            var fren = Suruluyor ? Fren : 1f;
            if (Gaz < 0f && Hiz < 1.2f) geri = true;
            else if (Gaz > 0f && Hiz > -1.2f) geri = false;
            if (!ortakSurus && geri && Hiz < -geriHiz) gaz = 0f;
            if (cekiliyor) fren = 0f;
            var elFreni = ElFreni && !cekiliyor;
            kol = Mathf.MoveTowards(kol, elFreni ? 1f : 0f, (elFreni ? kolHizi : 9f) * dt);
            var kilitli = kol >= KolKilidi;
            kilitSuresi = kilitli ? kilitSuresi + dt : 0f;

            var istenenAci = DireksiyonCevir(dt);
            Suspansiyon(don, yukari, hizi, donme, merkez, dt);
            if (rb.isKinematic)   // online oyunda başkasının sürdüğü araç: yalnızca tekerler döner
            {
                foreach (var t in tekerler) { t.devir = Hiz / yaricap; t.kayma = 0f; }
                return;
            }

            var tork = Motor(gaz, kilitli, dt, out var motorFreni, out var oran);
            var kuvvet = Vector3.down * (YerCekimi * kutle);
            var moment = Vector3.zero;
            var fark = Mathf.Clamp((tekerler[2].devir - tekerler[3].devir) * 45f, -700f, 700f) * olcek;   // sınırlı kaydırmalı diferansiyel
            var izin = 1f + 0.35f * (0.35f + 0.65f / (1f + Mathf.Abs(Hiz) / 7f));                         // kalkışta izin verilen patinaj
            for (var i = 0; i < tekerler.Length; i++)
                Lastik(tekerler[i], i, don, yukari, ileri, hizi, donme, merkez, tork, motorFreni, oran, fark, izin, fren, kilitli, surat, dt, ref kuvvet, ref moment);

            kuvvet -= hizi * (surat * surtunme);
            if (YerdekiTeker > 0) kuvvet -= yukari * (Hiz * Hiz * basma);
            Yardimlar(istenenAci, gaz, fren, kilitli, surat, hizi, donme, yukari, ileri, sag, ref kuvvet, ref moment);
            if (cekiliyor && YerdekiTeker > 0)
            {
                var geriye = -Vector3.ProjectOnPlane(ileri, Vector3.up).normalized;
                kuvvet += geriye * (kutle * Mathf.Clamp((Hiz + CekilmeHizi) * 16f, 0f, CekilmeGucu));
            }
            rb.AddForce(kuvvet);
            rb.AddTorque(moment);
            if (Suruluyor) KendiniDuzelt(yukari, ileri, hizi, surat, dt);
            Uyu(dt);
        }

        float DireksiyonCevir(float dt)
        {
            var v = Mathf.Abs(Hiz);
            var enCok = Mathf.Max(enAzAci, enCokAci / (1f + Mathf.Pow(v / 12.5f, 1.5f)));
            var istenen = Direksiyon * enCok;
            var hedef = istenen;
            // Araç kayarken tekerlekler gidilen yöne döner, toparlamak kolaylaşır
            if (Hiz > 3f) hedef += Mathf.Clamp(KaymaAcisi, -45f, 45f) * 0.62f * Mathf.Clamp01((Hiz - 3f) / 6f);
            direksiyon = Mathf.MoveTowards(direksiyon, Mathf.Clamp(hedef, -enCokAci - 3f, enCokAci + 3f), 230f * dt);
            return istenen;
        }

        void Suspansiyon(Quaternion don, Vector3 yukari, Vector3 hizi, Vector3 donme, Vector3 merkez, float dt)
        {
            YerdekiTeker = 0;
            var tam = cikis + inis;
            var boy = IsinPayi + tam;
            foreach (var t in tekerler)
            {
                // Kopan tekerin yerinde fren diski kalır, köşe o kadar çöker
                var r = t.kopuk ? yaricap * 0.5f : yaricap;
                var kure = Mathf.Min(KureYaricapi, r * 0.9f);
                var bas = rb.position + don * (t.nokta + Vector3.up * (cikis - (r - kure) + IsinPayi));
                t.yerde = EnYakin(Physics.SphereCastNonAlloc(bas, kure, -yukari, vurus, boy, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore), out var h);
                var uzaklik = h.distance;
                if (t.yerde && Vector3.Dot(h.normal, yukari) < 0.35f)
                {
                    // Yandaki duvara değdi, tam altına bak
                    t.yerde = EnYakin(Physics.RaycastNonAlloc(bas, -yukari, vurus, boy + kure, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore), out h);
                    uzaklik = h.distance - kure;
                }
                t.sikisma = t.yerde ? Mathf.Max(0f, boy - uzaklik) : 0f;
                t.yuk = 0f;
                if (!t.yerde) continue;
                t.temas = h.point;
                t.normal = h.normal;
                YerdekiTeker++;
            }
            for (var i = 0; i < tekerler.Length; i++)
            {
                var t = tekerler[i];
                if (!t.yerde) continue;
                var yay = t.durus / inis;
                var kritik = 2f * Mathf.Sqrt(yay * t.durus / YerCekimi);
                var kapanma = -Vector3.Dot(hizi + Vector3.Cross(donme, t.temas - merkez), t.normal);
                var f = yay * Mathf.Min(t.sikisma, tam) + kritik * (kapanma > 0f ? sonumBas : sonumAc) * kapanma;
                var dayanma = t.sikisma - (tam - 0.05f);
                if (dayanma > 0f) f += 4.5e6f * olcek * dayanma * dayanma + kritik * 0.35f * Mathf.Max(0f, kapanma);
                f += (t.sikisma - tekerler[i ^ 1].sikisma) * (t.on ? cubukOn : cubukArka);
                t.yuk = Mathf.Clamp(f, 0f, t.durus * 9f);
            }
        }

        /// <summary>Işının aracın kendisi dışında değdiği en yakın yer.</summary>
        bool EnYakin(int say, out RaycastHit en)
        {
            en = default;
            var bulundu = false;
            for (var i = 0; i < say; i++)
            {
                if (vurus[i].distance <= 0f || vurus[i].rigidbody == rb || bulundu && vurus[i].distance >= en.distance) continue;
                en = vurus[i];
                bulundu = true;
            }
            return bulundu;
        }

        /// <summary>Tekerlere giden toplam tork (Nm), motor freni ve o anki dişli oranı.</summary>
        float Motor(float gaz, bool kilitli, float dt, out float motorFreni, out float oran)
        {
            var arka = (tekerler[2].devir + tekerler[3].devir) * 0.5f;
            var on = (tekerler[0].devir + tekerler[1].devir) * 0.5f;
            var teker = Mathf.Abs(Mathf.Lerp(arka, on, onCekis)) * 9.5493f;
            VitesSec(gaz, Mathf.Min(teker, Mathf.Abs(Hiz) / yaricap * 9.5493f * 1.2f + 90f), kilitli, dt);
            oran = geri ? oranlar[0] * 0.98f : oranlar[vites - 1];
            var devir = teker * oran;
            var motorDevri = Mathf.Max(devir, Mathf.Lerp(RolantiDevri, 2700f, gaz));
            var kesme = (devir > AzamiDevir ? 0f : gaz) * MotorSagligi * (vitesArasi > 0f ? 0.1f : 1f) * (kilitli ? 0.25f : 1f);
            float tork;
            if (ortakSurus)
            {
                tork = kesme * 470f * olcek * motorCarpani * TorkEgrisi(motorDevri) * oran;
                motorFreni = (1f - gaz) * 55f * olcek * Mathf.Clamp01(devir / 1500f) * oran;
            }
            else
            {
                tork = kesme * Mathf.Min(kutle * azamiIvme, guc * 1000f / Mathf.Max(Mathf.Abs(Hiz), 1f)) * yaricap;
                motorFreni = (1f - gaz) * 0.6f * kutle * yaricap * Mathf.Clamp01(Mathf.Abs(Hiz) / 3f);
            }
            var hedef = Mathf.Lerp(0.12f, 1f, Mathf.InverseLerp(RolantiDevri, AzamiDevir, motorDevri));
            Devir = Mathf.Lerp(Devir, Suruluyor ? hedef : 0f, 1f - Mathf.Exp(-(vitesArasi > 0f ? 16f : 12f) * dt));
            return geri ? -tork : tork;
        }

        void VitesSec(float gaz, float teker, bool kilitli, float dt)
        {
            vitesArasi -= dt;
            if (geri || kilitli || vitesArasi > 0f) return;
            var devir = teker * oranlar[vites - 1];
            if (vites < oranlar.Length && devir > Mathf.Lerp(3300f, 5350f, gaz)) { vites++; vitesArasi = VitesSuresi; }
            else if (vites > 1 && devir < Mathf.Lerp(1500f, 2500f, gaz) && devir * oranlar[vites - 2] / oranlar[vites - 1] < 4815f) vites--;
        }

        static float TorkEgrisi(float devir)
        {
            var x = devir * 0.001f;
            for (var i = 1; i < TorkDevri.Length; i++)
                if (x <= TorkDevri[i]) return Mathf.Lerp(TorkOrani[i - 1], TorkOrani[i], (x - TorkDevri[i - 1]) / (TorkDevri[i] - TorkDevri[i - 1]));
            return 0f;
        }

        void Lastik(Teker t, int sira, Quaternion don, Vector3 yukari, Vector3 ileri, Vector3 hizi, Vector3 donme, Vector3 merkez, float tork, float motorFreni, float oran,
            float fark, float izin, float fren, bool kilitli, float surat, float dt, ref Vector3 kuvvet, ref Vector3 moment)
        {
            var pay = (t.on ? onCekis : 1f - onCekis) * 0.5f;
            var agirlik = t.durus / YerCekimi;
            var hafif = 1.3f * olcek * yaricap * yaricap / 0.1156f;
            var ataleti = t.on ? hafif : hafif + (ortakSurus ? 0.05f * olcek * oran * oran : 0.03f * kutle * yaricap * yaricap);
            var cekis = t.kopuk ? 0f : tork * pay;
            if (!t.on && !t.kopuk) cekis += sira == 2 ? -fark : fark;
            var durdur = motorFreni * pay;

            if (!t.yerde || t.yuk <= 0f)
            {
                durdur += (fren * 900f + (t.on ? 0f : kol * 2500f) + 4f) * olcek;
                t.devir = Mathf.Clamp(Mathf.MoveTowards(t.devir + cekis / ataleti * dt, 0f, durdur / ataleti * dt), -300f, 300f);
                t.kayma = 0f;
                return;
            }

            var aci = (t.on ? direksiyon : 0f) + Yamukluk(t);
            var f = Vector3.ProjectOnPlane(Quaternion.AngleAxis(aci, yukari) * ileri, t.normal).normalized;
            var s = Vector3.Cross(t.normal, f);
            var hiz = hizi + Vector3.Cross(donme, t.temas - merkez);
            var boyuna = Vector3.Dot(hiz, f);
            var yana = Vector3.Dot(hiz, s);

            var tutus = (t.on ? tutOn : tutArka) * (1f - 0.35f * t.yamuk) * Mathf.Clamp(1f - 0.1f * (t.yuk / t.durus - 1f), 0.6f, 1.15f);
            if (t.kopuk) tutus = 0.8f;   // çıplak disk yere sürtünür
            else if (!t.on && kilitli) tutus *= Mathf.Clamp(elFreniTutunma / 0.4f, 0.5f, 1.5f);
            var enCok = tutus * t.yuk;

            // Çekiş ve fren yardımı: gücü lastiğin taşıyabileceği yere kadar kısar
            cekis = Mathf.Clamp(cekis, -enCok * yaricap * izin, enCok * yaricap * izin);
            durdur += Mathf.Min(fren * kutle * YerCekimi * frenPayi * (t.on ? 0.62f : 0.38f) * 0.5f * yaricap, enCok * yaricap * 0.97f);
            // Yavaşken el freni dört tekeri de tutar, araç yere yapışır. Hızlıyken yalnız arka kilitlenir, drift atar
            if (t.on && kilitli) durdur += enCok * yaricap * 2f * Mathf.Clamp01((6f - surat) / 2.5f);
            if (!t.on && kol > 0f) durdur += enCok * yaricap * (kilitli ? 2.5f : 0.55f * kol / KolKilidi);
            if (t.kopuk) durdur = enCok * yaricap * 4f;

            // Boyuna ve yana kayma tek vektör olarak çözülür. Teker hızı örtük hesaplandığı için düşük hızda titremez
            var baz = Mathf.Max(Mathf.Abs(boyuna), 4f);
            var boyOlcek = 1f / (baz * 0.11f);
            var yanKayma = yana / (baz * 0.149451f);   // tan(8,5°)
            var adim = dt / ataleti;
            var bas = t.devir;
            float katilik = 0f, kayma = 0f;
            for (var i = 0; i < 3; i++)
            {
                var boyKayma = (t.devir * yaricap - boyuna) * boyOlcek;
                kayma = Mathf.Max(Mathf.Sqrt(boyKayma * boyKayma + yanKayma * yanKayma), 1e-4f);
                katilik = enCok * TutusEgrisi(kayma) / kayma;
                var bolen = 1f + adim * katilik * boyOlcek * yaricap * yaricap;
                var sonraki = (bas + adim * (cekis + katilik * boyOlcek * yaricap * boyuna)) / bolen;
                var tut = adim * durdur / bolen;
                t.devir = Mathf.Abs(sonraki) <= tut ? 0f : sonraki - Mathf.Sign(sonraki) * tut;
            }
            t.devir = Mathf.Clamp(t.devir, -300f, 300f);
            var one = katilik * boyOlcek * (t.devir * yaricap - boyuna);
            var yan = -katilik * yanKayma;
            // Bir adımda duracağından fazla yavaşlatma: düşük hızda ileri geri titremeyi önler
            if (one * boyuna < 0f && one * cekis <= 0f)
            {
                var dur = Mathf.Abs(boyuna) * agirlik / dt * 0.9f;
                one = Mathf.Clamp(one, -dur, dur);
            }
            var yanDur = Mathf.Abs(yana) * agirlik / dt * 0.5f;
            yan = Mathf.Clamp(yan, -yanDur, yanDur);

            var boyunaKuvvet = f * one;
            var yanaKuvvet = s * yan;
            var yukseklik = Vector3.Dot(merkez - t.temas, yukari);
            kuvvet += boyunaKuvvet + yanaKuvvet + t.normal * t.yuk;
            moment += Vector3.Cross(t.temas + yukari * (yukseklik * (1f - yunuslama)) - merkez, boyunaKuvvet);
            moment += Vector3.Cross(t.temas + yukari * (yukseklik * (1f - yatis)) - merkez, yanaKuvvet);
            moment += Vector3.Cross(rb.position + don * t.nokta - merkez, t.normal * t.yuk);

            var sekme = new Vector2(t.devir * yaricap - boyuna, yana).magnitude;
            t.kayma = kayma > 1.2f || t.kopuk && surat > 2f ? sekme * 0.6f : 0f;
        }

        /// <summary>Yamulan tekerin fazladan baktığı açı: içe döner ve döndükçe yalpalar.</summary>
        static float Yamukluk(Teker t) => t.yamuk <= 0f ? 0f : t.yamuk * ((t.nokta.x > 0f ? -5f : 5f) + 2f * Mathf.Sin(t.donme * Mathf.Deg2Rad));

        /// <summary>Kaymaya göre tutuş: 1'de tepe yapar, sonra kayma tutuşuna iner.</summary>
        static float TutusEgrisi(float x) => x <= 1f ? x * (1.5f - 0.5f * x * x) : 0.8f + 0.2f * Mathf.Exp((1f - x) / 2.2f);

        /// <summary>Sürüş yardımları: savrulmayı bastırır, gazla drifti taşır, havada dönüşü oyuncuya verir.</summary>
        void Yardimlar(float istenenAci, float gaz, float fren, bool kilitli, float surat, Vector3 hizi, Vector3 donme, Vector3 yukari, Vector3 ileri, Vector3 sag, ref Vector3 kuvvet, ref Vector3 moment)
        {
            var drift = Mathf.Clamp01((Mathf.Abs(KaymaAcisi) - 9f) / 14f);
            if (YerdekiTeker >= 3 && Mathf.Abs(Hiz) > 2.5f)
            {
                // Araç direksiyonun istediği kadar döner, kendi kendine savrulmaz. Drift'te geri çekilir
                var olasi = tutOn * YerCekimi / Mathf.Max(Mathf.Abs(Hiz), 1f);
                var istenen = Mathf.Clamp(Hiz * Mathf.Tan(istenenAci * Mathf.Deg2Rad) / dingil, -olasi, olasi);
                var guclu = 0.34f * (kilitli ? 0f : 1f - 0.8f * drift);
                moment += yukari * ((istenen - Vector3.Dot(donme, yukari)) * guclu * atalet.y * 6f);
                // El freni aniden çekilince arka, direksiyonun tersine savrulur
                if (kilitli && kilitSuresi < 0.22f && ortakSurus && Hiz > 5f) moment += yukari * (Direksiyon * SavurmaGucu * Mathf.Clamp01(SavurmaHizi - Vector3.Dot(donme, yukari) * Mathf.Sign(Direksiyon)) * atalet.y);
                if (surat > 4f)
                {
                    if (gaz > 0.2f) kuvvet += hizi / surat * (3800f * olcek * gaz * drift * Mathf.Clamp01(1.4f - surat / 26f));
                    if (!kilitli && Hiz > 0f) moment += yukari * DriftiTut(donme, yukari, hizi, kuvvet, surat);
                }
            }
            else if (YerdekiTeker >= 3 && gaz < 0.05f && surat < 0.6f && (fren > 0f || kol > 0.2f))
            {
                // Park: fren çekiliyken yokuşta sürünmesin
                var zemin = Vector3.zero;
                foreach (var t in tekerler) if (t.yerde) zemin += t.normal;
                zemin.Normalize();
                kuvvet += Vector3.ProjectOnPlane(Vector3.up * (YerCekimi * kutle), zemin) - Vector3.ProjectOnPlane(hizi, zemin) * (kutle * 6f);
            }

            if (YerdekiTeker == 0)
            {
                var egim = !Suruluyor ? 0f : Gaz != 0f ? Gaz : Fren > 0.9f ? -Mathf.Sign(Hiz) : 0f;
                moment += sag * ((egim * 2.4f - Vector3.Dot(donme, sag) * 0.55f) * atalet.x);
                moment -= yukari * (Vector3.Dot(donme, yukari) * 0.55f * atalet.y);
                moment -= ileri * (((Suruluyor ? Direksiyon : 0f) * 2.9f + Vector3.Dot(donme, ileri) * 0.55f) * atalet.z);
            }
            else if (Time.time > vurulma + 1f && yukari.y > 0.25f)
            {
                // Yalnız dönüşten devrilmesin; çarpılınca devrilebilir
                var yatma = sag.y;
                moment -= ileri * (Mathf.Sign(yatma) * Mathf.Max(0f, Mathf.Abs(yatma) - 0.12f) * 14f * atalet.z);
            }
        }

        /// <summary>Drift açısı sınırı geçince gövdeyi gidiş yönüne çeker ve dönüşü yolun eğriliğine uydurur: spin atmaz.</summary>
        float DriftiTut(Vector3 donme, Vector3 yukari, Vector3 hizi, Vector3 kuvvet, float surat)
        {
            var miktar = Mathf.Abs(KaymaAcisi);
            var etki = Mathf.Clamp01((miktar - DriftAcisi * 0.5f) / (DriftAcisi * 0.5f));
            if (etki <= 0f) return 0f;
            var asan = Mathf.Min(Mathf.Max(0f, miktar - DriftAcisi), 30f);
            var yol = Vector3.Dot(Vector3.Cross(hizi, kuvvet), yukari) / (kutle * surat * surat);
            return atalet.y * (Mathf.Sign(KaymaAcisi) * asan * Mathf.Deg2Rad * 16f - (Vector3.Dot(donme, yukari) - yol) * etki * 4.5f);
        }

        /// <summary>Ters kalan ya da karnı bir yere oturan araç birkaç saniye sonra zıplayıp kendini düzeltir.</summary>
        void KendiniDuzelt(Vector3 yukari, Vector3 ileri, Vector3 hizi, float surat, float dt)
        {
            if (duzeliyor > 0f)
            {
                duzeliyor -= dt;
                if (duzeliyor <= 0f || yukari.y > 0.94f && duzeliyor < DuzelmeSuresi - 0.3f) { duzeliyor = takili = 0f; return; }
                var eksen = Vector3.Cross(yukari, Vector3.up);
                eksen = eksen.sqrMagnitude < 0.01f ? ileri : eksen.normalized;
                var aci = Mathf.Acos(Mathf.Clamp(yukari.y, -1f, 1f));
                rb.angularVelocity = Vector3.Lerp(rb.angularVelocity, eksen * Mathf.Min(6.5f, aci / Mathf.Max(duzeliyor * 0.55f, 0.08f)), 0.3f);
                return;
            }
            var ayakta = 0;
            foreach (var t in tekerler) if (t.yerde && t.normal.y > 0.35f) ayakta++;
            var ters = yukari.y < 0.42f && ayakta < 2 && surat < 4f;
            var oturmus = YerdekiTeker <= 2 && surat < 1.2f && Mathf.Abs(Gaz) > 0.25f;
            takili = ters || oturmus ? takili + dt : Mathf.Max(0f, takili - 2f * dt);
            if (takili < TersBekleme) return;
            duzeliyor = DuzelmeSuresi;
            var it = ters ? Vector3.zero : Vector3.ProjectOnPlane(ileri, Vector3.up).normalized * (Mathf.Sign(Gaz) * 3.5f);
            rb.linearVelocity = new Vector3(hizi.x * 0.4f + it.x, Mathf.Sqrt(2f * YerCekimi * (ters ? 1.15f : 0.6f)), hizi.z * 0.4f + it.z);
        }

        // ------------------------------------------------------------ araç araca vurunca savrulma
        void OnCollisionEnter(Collision c)
        {
            vurulma = Time.time;
            var o = c.rigidbody != null ? c.rigidbody.GetComponent<AracFizik>() : null;
            if (o == null || rb.isKinematic || o == sonVuran && Time.time < sonVuranSaati + 0.35f) return;
            sonVuran = o;
            sonVuranSaati = Time.time;
            var n = c.GetContact(0);
            Savur(o, n.point, n.normal);
        }

        /// <summary>Aracı verilen hız ve dönüşle havaya atar. Birkaç saniye devrilmesine izin verilir.</summary>
        public void Firlat(Vector3 hiz, Vector3 donme)
        {
            if (rb.isKinematic) return;
            rb.WakeUp();
            rb.linearVelocity = hiz;
            rb.angularVelocity = donme;
            vurulma = Time.time + 2.5f;
        }

        /// <summary>Hızlı gelen sert vurur, burun sağlamdır, yandan ve arkadan yiyen çok savrulur ve devrilir. yon: karşıdan bu araca.</summary>
        void Savur(AracFizik o, Vector3 nokta, Vector3 yon)
        {
            var kapanma = Vector3.Dot(o.NoktaHizi(nokta) - NoktaHizi(nokta), yon);
            if (kapanma < 2.5f) return;
            var duz = Vector3.ProjectOnPlane(yon, Vector3.up);
            var it = duz.sqrMagnitude > 0.04f ? duz.normalized : yon;
            bool oBurun = o.BurunMu(nokta, yon), benBurun = BurunMu(nokta, -yon);
            var oHiz = Mathf.Max(0f, Vector3.Dot(o.OncekiHiz, it));
            var benHiz = Mathf.Max(0f, -Vector3.Dot(OncekiHiz, it));
            var yan = Mathf.Abs(Vector3.Dot(transform.right, it));
            yan *= yan;
            var kazanc = oBurun ? benBurun ? 0.34f * Mathf.Clamp(oHiz / Mathf.Max(oHiz + benHiz, 0.1f) * 2f, 0.25f, 1.75f) : 0.62f : benBurun ? 0f : 0.12f;
            // Ağır olan sert vurur, hafif olan çok uçar
            var savrulus = Mathf.Min(kazanc * Mathf.Max(0f, Mathf.Min(oHiz, kapanma) - 3.5f) * Mathf.Clamp(Mathf.Sqrt(o.kutle / kutle), 0.4f, 1.6f), 19f);
            if (savrulus > 0f)
            {
                var dalma = benBurun ? Mathf.Min(kapanma * 0.075f, 2.9f) : savrulus * 0.11f;
                savurma += it * savrulus + Vector3.up * (savrulus * Mathf.Lerp(0.14f, 0.36f, yan));
                savurmaDonme += Vector3.Cross(Vector3.up, it) * (yan * 0.44f * savrulus) + transform.right * ((1f - yan) * dalma);
            }
            else if (benBurun)
            {
                savurma -= it * (Mathf.Min(benHiz, kapanma) * 0.10f);
                savurmaDonme += transform.right * Mathf.Min(kapanma * 0.07f, 2.9f);
            }
            savurma = Vector3.ClampMagnitude(savurma, 26f);
            savurmaDonme = Vector3.ClampMagnitude(savurmaDonme, 11f);
            savurmaBekle = 3;   // hemen uygulanırsa iç içe duran gövdeler çözülürken söner
        }

        Vector3 NoktaHizi(Vector3 p) => OncekiHiz + Vector3.Cross(OncekiDonme, p - rb.worldCenterOfMass);

        bool BurunMu(Vector3 nokta, Vector3 karsi) => transform.InverseTransformPoint(nokta).z > tekerler[0].nokta.z && Vector3.Dot(transform.forward, karsi) > 0.5f;

        void Uyu(float dt)
        {
            durgun = !Suruluyor && CekilmeHizi <= 0f && rb.linearVelocity.sqrMagnitude < 0.006f && rb.angularVelocity.sqrMagnitude < 0.006f ? durgun + dt : 0f;
            if (durgun < 0.5f) return;
            durgun = 0f;
            Ivme = OncekiHiz = OncekiDonme = Vector3.zero;
            rb.Sleep();
        }

        // ------------------------------------------------------------ görünen tekerler
        void Update()
        {
            if (!Suruluyor && rb.IsSleeping()) return;
            foreach (var t in tekerler)
            {
                t.donme = Mathf.Repeat(t.donme + t.devir * Mathf.Rad2Deg * Time.deltaTime, 360f);
                t.aci = (t.on ? Ackermann(t) : 0f) + Yamukluk(t);
                Goster(t);
            }
        }

        /// <summary>İçteki tekerlek dıştakinden çok döner.</summary>
        float Ackermann(Teker t)
        {
            if (Mathf.Abs(direksiyon) < 0.05f) return direksiyon;
            var r = dingil / Mathf.Tan(direksiyon * Mathf.Deg2Rad);
            return Mathf.Atan(dingil / (r - t.nokta.x)) * Mathf.Rad2Deg;
        }

        void Goster(Teker t)
        {
            var hedef = t.nokta.y + Mathf.Clamp(t.sikisma, 0f, inis + Mathf.Min(cikis, 0.13f)) - inis;
            var yer = t.gorsel.localPosition;
            yer = new Vector3(t.nokta.x, Mathf.Lerp(yer.y, hedef, Suruluyor ? 1f - Mathf.Exp(-30f * Time.deltaTime) : 1f), t.nokta.z);
            var yat = t.yamuk * (t.nokta.x > 0f ? 14f : -14f);   // yamulan teker üstten içe yatar
            t.gorsel.SetLocalPositionAndRotation(yer, Quaternion.Euler(0f, t.aci, yat) * Quaternion.Euler(t.donme, 0f, 0f) * (t.nokta.x < 0f ? Quaternion.Euler(0f, 180f, 0f) : Quaternion.identity));
        }
    }
}
