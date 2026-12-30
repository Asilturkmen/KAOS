using System;
using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using Random = UnityEngine.Random;

namespace Kaos.Araclar
{
    /// <summary>
    /// Çalınıp sürülebilen araç. E ile binilir ve inilir. W/S gaz ve fren, A/D direksiyon, Space el freni,
    /// H korna, L far, C kamera, R ters dönen aracı düzeltir, F otobüsün kapıları.
    /// </summary>
    [RequireComponent(typeof(AracFizik), typeof(Health))]
    public class Arac : MonoBehaviour, IInteractable, IKillerName
    {
        [Serializable]
        public class Kapi
        {
            public Transform mentese;
            public float aciklik;
            [Tooltip("Kapıya takılı ayna, onunla birlikte açılır.")] public Transform ayna;
            [NonSerialized] public Vector3 aynaYeri;
        }

        [SerializeField] string ad = "Araba";
        [SerializeField] Transform surucu;
        [SerializeField] Transform goz;
        [SerializeField, Tooltip("İnilecek yerler, sırayla denenir.")] Transform[] inis;
        [SerializeField] Transform direksiyon;
        [SerializeField] float direksiyonEgimi = 62f;
        [SerializeField] Transform gosterge;
        [SerializeField] Kapi[] kapilar;
        [SerializeField, Tooltip("Otobüs gibi, sürücü inse de F ile açılan kapılar.")] bool yolcuKapisi;
        [SerializeField] GameObject farIsigi;
        [SerializeField] GameObject stopIsigi;
        [SerializeField] Renderer[] boyali;
        [Header("Kamera")]
        [SerializeField] float kameraUzakligi = 6f;
        [SerializeField] float kameraYuksekligi = 1.6f;
        [Header("Ses")]
        [SerializeField, Tooltip("Devir devir kaydedilmiş motor sesi. Boşsa motorSesi tek başına perdesi değiştirilerek çalar.")] MotorKatmanlari motorKatmanlari;
        [SerializeField] AudioClip motorSesi;
        [SerializeField] Vector2 motorPerdesi = new(0.55f, 2.6f);
        [SerializeField] AudioClip korna;
        [SerializeField] AudioClip kapiAcSesi;
        [SerializeField] AudioClip kapiSesi;

        const float EnCokKazaPayi = 0.2f / 3f;

        float[] kapiAcisi;
        bool kapiAcik;
        float yenidenBin;
        float binisSaati;
        float carpmaSaati, kazaBitis, kazaPayi;
        float kazasiz = -1f;
        Coroutine binis;
        Material[][] asilMalzeme;
        AracHasar hasar;   // F1 gibi ezilmeyen araçta yok

        /// <summary>Oyuncunun şu an sürdüğü araç, yoksa null.</summary>
        public static Arac Surulen { get; private set; }

        public AracFizik Fizik { get; private set; }
        public Health Can { get; private set; }
        public string Ad => ad;
        public Transform Goz => goz;
        public Transform Surucu => surucu;
        /// <summary>Torpidodaki göstergenin yeri. F1 gibi kendi ekranı olan araçta boş.</summary>
        public Transform Gosterge => gosterge;
        public Transform Direksiyon => direksiyon;
        public float DireksiyonEgimi => direksiyonEgimi;
        string IKillerName.KillerName => "Patlayan araç";
        public float DireksiyonYaricapi => yolcuKapisi ? 0.24f : 0.185f;
        public float KameraUzakligi => kameraUzakligi;
        public float KameraYuksekligi => kameraYuksekligi;
        public MotorKatmanlari MotorKatmanlari => motorKatmanlari;
        public AudioClip MotorSesi => motorSesi;
        public Vector2 MotorPerdesi => motorPerdesi;
        public AudioClip Korna => korna;
        public bool YolcuKapisi => yolcuKapisi;
        public bool MotorAcik { get; private set; }
        public bool Farlar { get; private set; }
        public bool KornaCaliyor { get; private set; }
        /// <summary>Daha önce çalındıysa marşı hemen alır.</summary>
        public bool Calindi { get; private set; }
        public bool Yandi { get; private set; }
        public float AlarmBitis { get; private set; }
        /// <summary>Park listesindeki sırası, AracDunya kullanır.</summary>
        public int ParkYeri { get; set; } = -1;
        public int Tip { get; set; }
        /// <summary>Online oyunda başkası sürüyor: binilemez.</summary>
        public bool Mesgul { get; set; }
        /// <summary>Bu araca özel tuşun ipucu satırındaki yazısı, örneğin "F tavan".</summary>
        public string EkTus { get; set; }
        /// <summary>Uçak gibi kendi göstergesi ve sürüşü olan araç: ortak gösterge çizilmez, R ile düzeltilmez.</summary>
        public bool OzelSurus { get; set; }
        /// <summary>E ile inilemez (havadaki uçak: E dümendir, kendi atlama tuşu vardır).</summary>
        public bool CikisKapali { get; set; }

        public string Prompt => Yandi || Mesgul || Surulen != null ? null : Calindi ? $"Bin: {ad}" : $"Çal: {ad}";

        void Awake() => Hazirla();

        void Hazirla()
        {
            if (Fizik != null) return;
            Fizik = GetComponent<AracFizik>();
            Can = GetComponent<Health>();
            TryGetComponent(out hasar);
            kapiAcisi = new float[kapilar.Length];
            foreach (var k in kapilar) if (k.ayna != null) k.aynaYeri = k.ayna.localPosition;
            Can.Damaged += (m, _) => sonHasar = m;
            Can.Died += Tutus;
            farIsigi.SetActive(false);
            stopIsigi.SetActive(false);
        }

        /// <summary>Havuzdan çıkan aracı boyar, onarır ve park yerine koyar.</summary>
        public void Kur(Material boya, Vector3 yer, Quaternion yon)
        {
            Hazirla();
            if (asilMalzeme != null) for (var i = 0; i < boyali.Length; i++) boyali[i].sharedMaterials = asilMalzeme[i];
            asilMalzeme = null;
            foreach (var r in boyali)
            {
                var m = r.sharedMaterials;
                for (var i = 0; i < m.Length; i++) if (m[i].name.StartsWith("Boya")) m[i] = boya;
                r.sharedMaterials = m;
            }
            CancelInvoke(nameof(Patla));   // eski yangının zamanlayıcısı onarılmış aracı patlatmasın
            Yaniyor = false;
            Calindi = Yandi = Farlar = KornaCaliyor = MotorAcik = kapiAcik = false;
            AlarmBitis = 0f;
            farIsigi.SetActive(false);
            stopIsigi.SetActive(false);
            for (var i = 0; i < kapilar.Length; i++) { kapiAcisi[i] = 0f; KapiCevir(kapilar[i], 0f); }
            if (Can.Current < Can.Max) Can.ResetHealth();
            if (hasar != null) hasar.Onar();
            Fizik.Suruluyor = false;
            Fizik.Govde.interpolation = RigidbodyInterpolation.None;
            Fizik.Govde.collisionDetectionMode = CollisionDetectionMode.Discrete;
            Fizik.Yerlestir(yer, yon);
        }

        /// <summary>Garajdan çağrılan araç: anahtarı üstündedir, alarm çalmaz ve park yerinde sayılmaz.</summary>
        public void Cagrildi() => Calindi = true;

        // ------------------------------------------------------------ binme ve inme
        public void Interact(KaosPlayer player)
        {
            if (Yandi || Mesgul || Surulen != null || Time.time < yenidenBin) return;
            Surulen = this;
            binisSaati = Time.time;
            player.Health.Died += OyuncuOldu;
            var bakis = player.View.transform;
            AracDunya.Instance.Kamera.Basla(this, bakis.position, bakis.rotation, player.View);
            player.ControlEnabled = false;
            Fizik.Suruluyor = true;
            Fizik.Govde.interpolation = RigidbodyInterpolation.Interpolate;
            Fizik.Govde.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic;
            Fizik.Govde.WakeUp();
            binis = StartCoroutine(Binis());
        }

        IEnumerator Binis()
        {
            var ses = AracDunya.Instance.Ses;
            kapiAcik = true;
            ses.Cal(kapiAcSesi, transform.position);
            yield return new WaitForSeconds(0.45f);
            AracDunya.Instance.SurucuKoy(this);
            yield return new WaitForSeconds(0.2f);
            kapiAcik = false;
            yield return new WaitForSeconds(0.22f);
            ses.Cal(kapiSesi, transform.position);
            if (!Calindi)
            {
                if (Random.value < 0.3f && !yolcuKapisi) AlarmBitis = Time.time + 7f;
                ses.Mars(this);
                yield return new WaitForSeconds(0.85f);
            }
            Calindi = true;
            MotorAcik = true;
            binis = null;
        }

        /// <summary>Oyuncuyu boş bir yana indirir. Araç hızlıysa oyuncu savrularak iner.</summary>
        public void In()
        {
            var player = Birak();
            var hiz = Fizik.Govde.linearVelocity;
            var yer = InisYeri();
            player.Teleport(yer, Quaternion.Euler(0f, transform.eulerAngles.y, 0f));
            player.ControlEnabled = true;
            if (hiz.sqrMagnitude > 9f) player.Motor.AddVelocity(hiz * 0.7f + Vector3.up * 2f);
            AracDunya.Instance.Ses.Cal(kapiSesi, transform.position);
        }

        /// <summary>Aracı havaya savurur. Kaporta ezilir ama inene kadar kaza canını azaltmaz, bu yüzden patlamaz.</summary>
        public void Firlat(Vector3 hiz, Vector3 donme, float kazasizSure)
        {
            kazasiz = Time.time + kazasizSure;
            Fizik.Firlat(hiz, donme);
        }

        KaosPlayer Birak()
        {
            var player = KaosPlayer.Local;
            if (binis != null) StopCoroutine(binis);
            binis = null;
            player.Health.Died -= OyuncuOldu;
            Surulen = null;
            yenidenBin = Time.time + 0.5f;
            MotorAcik = KornaCaliyor = kapiAcik = false;
            Fizik.Gaz = Fizik.Direksiyon = Fizik.Fren = 0f;
            Fizik.ElFreni = Fizik.Suruluyor = false;
            stopIsigi.SetActive(false);
            Fizik.Govde.interpolation = RigidbodyInterpolation.None;
            AracDunya.Instance.SurucuKaldir();
            AracDunya.Instance.Kamera.Bitir();
            return player;
        }

        // KaosPlayer öleni zaten başlangıca götürür, burada yalnızca kontrol geri verilir
        void OyuncuOldu() => Birak().ControlEnabled = true;

        Vector3 InisYeri()
        {
            foreach (var n in inis)
            {
                var p = n.position;
                if (Physics.Raycast(p + Vector3.up * 1.2f, Vector3.down, out var h, 4f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) p = h.point;
                var bas = p + Vector3.up * 0.45f;
                if (!Physics.CheckCapsule(bas, p + Vector3.up * 1.5f, 0.32f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)
                    && !Physics.Linecast(transform.position + Vector3.up * 1.2f + (p - transform.position) * 0.55f, p + Vector3.up * 1.2f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) return p + Vector3.up * 0.05f;
            }
            return transform.position + Vector3.up * (goz.localPosition.y + 1.6f);   // iki yan da kapalıysa üstüne çıkar
        }

        // ------------------------------------------------------------ sürüş
        void Update()
        {
            KapilariOynat();
            if (Surulen != this) { if (Farlar || AlarmBitis > 0f) IsikYak(); return; }
            var player = KaosPlayer.Local;
            var k = Keyboard.current;
            if (k == null) return;
            var acik = !player.MenuOpen;
            Sur(acik && MotorAcik ? Eksen(k.wKey, k.sKey) : 0f, acik ? Eksen(k.dKey, k.aKey) : 0f, acik && k.spaceKey.isPressed);
            KornaCaliyor = acik && k.hKey.isPressed;
            if (!acik) return;
            if (k.lKey.wasPressedThisFrame) Farlar = !Farlar;
            if (k.cKey.wasPressedThisFrame && !OzelSurus) AracDunya.Instance.Kamera.Degistir();
            if (k.rKey.wasPressedThisFrame && (!OzelSurus || Fizik.YerdekiTeker > 0 || Fizik.Govde.linearVelocity.sqrMagnitude < 9f)) Duzelt();
            if (yolcuKapisi && k.fKey.wasPressedThisFrame && binis == null) { kapiAcik = !kapiAcik; AracDunya.Instance.Ses.Cal(kapiAcSesi, transform.position); }
            if (k.eKey.wasPressedThisFrame && !CikisKapali && Time.time > binisSaati + 0.7f) In();
        }

        static float Eksen(UnityEngine.InputSystem.Controls.KeyControl arti, UnityEngine.InputSystem.Controls.KeyControl eksi) => (arti.isPressed ? 1f : 0f) - (eksi.isPressed ? 1f : 0f);

        /// <summary>Aracı sürer. gaz -1..1: ters yöne giderken önce fren yapar. Yapay zekâ da bunu çağırabilir.</summary>
        public void Sur(float gaz, float yon, bool elFreni)
        {
            var v = Fizik.Hiz;
            var frenle = gaz > 0f && v < -1f || gaz < 0f && v > 1f;
            Fizik.Gaz = frenle ? 0f : gaz;
            Fizik.Fren = frenle ? 1f : 0f;
            if (!MotorAcik) Fizik.Fren = 0.4f;
            Fizik.Direksiyon = yon;
            Fizik.ElFreni = elFreni;
            direksiyon.localRotation = Quaternion.Euler(-direksiyonEgimi, 0f, 0f) * Quaternion.Euler(0f, Fizik.DireksiyonAcisi * 5f, 0f);
            IsikYak();
        }

        void IsikYak()
        {
            var alarm = Time.time < AlarmBitis;
            if (!alarm) AlarmBitis = 0f;
            var yanSon = alarm && Mathf.Repeat(Time.time * 2f, 1f) < 0.5f;
            Ac(farIsigi, Farlar || yanSon);
            Ac(stopIsigi, Farlar || yanSon || Surulen == this && (Fizik.Fren > 0.5f || Fizik.ElFreni));
        }

        static void Ac(GameObject o, bool acik) { if (o.activeSelf != acik) o.SetActive(acik); }

        void KapilariOynat()
        {
            for (var i = 0; i < kapilar.Length; i++)
            {
                var hedef = kapiAcik ? kapilar[i].aciklik : 0f;
                if (kapiAcisi[i] == hedef) continue;
                kapiAcisi[i] = Mathf.MoveTowards(kapiAcisi[i], hedef, (yolcuKapisi ? 130f : 230f) * Time.deltaTime);
                KapiCevir(kapilar[i], kapiAcisi[i]);
            }
        }

        static void KapiCevir(Kapi k, float aci)
        {
            var don = Quaternion.Euler(0f, aci, 0f);
            k.mentese.localRotation = don;
            if (k.ayna != null) k.ayna.SetLocalPositionAndRotation(k.mentese.localPosition + don * (k.aynaYeri - k.mentese.localPosition), don);
        }

        /// <summary>Ters dönen ya da sıkışan aracı olduğu yerde tekerlekleri üstüne koyar.</summary>
        void Duzelt()
        {
            if (Fizik.Govde.linearVelocity.magnitude > 5f && transform.up.y > 0.5f) return;
            var ileri = Vector3.ProjectOnPlane(transform.forward, Vector3.up);
            if (ileri.sqrMagnitude < 0.01f) ileri = Vector3.ProjectOnPlane(transform.up, Vector3.up);
            var g = Fizik.Govde;
            g.position += Vector3.up * 0.9f;
            g.rotation = Quaternion.LookRotation(ileri);
            g.linearVelocity = g.angularVelocity = Vector3.zero;
        }

        // ------------------------------------------------------------ hasar
        void OnCollisionEnter(Collision c)
        {
            if (Yandi) return;
            var darbe = c.impulse.magnitude / Fizik.Govde.mass;   // hızdaki ani değişim, m/s
            var nokta = c.GetContact(0);
            var kaynak = Surulen == this ? KaosPlayer.Local.gameObject : gameObject;
            var can = c.collider.GetComponentInParent<Health>();
            if (can != null && can.GetComponent<Arac>() == null && c.relativeVelocity.magnitude > 3f)
            {
                can.TakeDamage(c.relativeVelocity.magnitude * 7f, kaynak);
                AracDunya.Instance.Ses.Carpma(nokta.point, 0.4f);
                return;
            }
            if (hasar != null) hasar.Carp(c);
            if (darbe < 1.2f || Time.time < carpmaSaati) return;
            carpmaSaati = Time.time + 0.12f;
            AracDunya.Instance.Ses.Carpma(nokta.point, Mathf.Clamp01(darbe / 9f));
            if (Surulen == this) AracDunya.Instance.Kamera.Sars(darbe);
            if (darbe > 2.5f && KaosPlayer.Local != null) KaosPlayer.Local.Fx.Impact(nokta.point, nokta.normal, Mathf.Min(24, Mathf.RoundToInt(darbe * 3f)));
            if (darbe > 4f) KazaHasari(darbe, kaynak);
        }

        /// <summary>
        /// Kaza hasarı hızla artar ama doyar: araç hiçbir hızda tek çarpmada bitmez. En sert kaza canın on beşte birini götürür,
        /// aynı kazada art arda gelen darbeler de bu payı aşamaz.
        /// </summary>
        void KazaHasari(float darbe, GameObject kaynak)
        {
            if (Time.time < kazasiz) return;
            if (Time.time > kazaBitis) kazaPayi = 0f;
            kazaBitis = Time.time + 1.2f;
            var pay = Mathf.Min(EnCokKazaPayi * (1f - Mathf.Exp(-(darbe - 3f) / 14f)), EnCokKazaPayi - kazaPayi);
            if (pay <= 0f) return;
            kazaPayi += pay;
            Can.TakeDamage(Can.Max * pay, kaynak);
        }

        const float YanmaSuresi = 4.5f;
        float sonHasar;

        /// <summary>Canı bitti, alev aldı ama henüz patlamadı.</summary>
        public bool Yaniyor { get; private set; }
        /// <summary>Patlamaya kalan süre (sn), yalnızca yanarken.</summary>
        public float PatlamayaKalan => Mathf.Max(0f, patlamaAni - Time.time);
        float patlamaAni;

        /// <summary>Can bitince araç önce alev alır: içindeki atlayabilsin, yanındaki kaçabilsin. Roket ve bomba gibi tek büyük darbede hemen patlar.</summary>
        void Tutus()
        {
            if (Yandi || Yaniyor) return;
            if (!UzaktanHasar && sonHasar > Can.Max * 0.4f) { Patla(); return; }
            Yaniyor = true;
            patlamaAni = Time.time + YanmaSuresi;
            Fizik.MotorSagligi = 0.2f;
            AracDunya.Instance.Efekt.Izle(this);
            AracDunya.Instance.Ses.Yangin(this);
            CancelInvoke(nameof(Patla));
            Invoke(nameof(Patla), YanmaSuresi);
        }

        /// <summary>Online: hasar ağdan toplu geliyor. Büyüklüğüne bakıp patlatma, patladığını sahibi bildirir.</summary>
        public bool UzaktanHasar { get; set; }

        /// <summary>Online kopya: sahibinde patladıysa hemen patlar, sahibinde canı varsa yanlış başlayan yangın söner.</summary>
        public void SahibineUy(bool sahibindeYandi, bool sahibindeSaglam)
        {
            if (Yandi) return;
            if (sahibindeYandi) { Patla(); return; }
            if (!Yaniyor || !sahibindeSaglam) return;
            CancelInvoke(nameof(Patla));
            Yaniyor = false;
            Fizik.MotorSagligi = 1f;
        }

        /// <summary>Online: odaya girmeden önce patlamış araç. Patlamayı yeniden yaşatmadan enkaz olur.</summary>
        public void EnkazOl()
        {
            if (Yandi) return;
            CancelInvoke(nameof(Patla));
            Yaniyor = Farlar = false;
            Yandi = true;
            Karart();
            AracDunya.Instance.EnkazSay(this);
        }

        void Karart()
        {
            asilMalzeme = new Material[boyali.Length][];
            for (var i = 0; i < boyali.Length; i++)
            {
                asilMalzeme[i] = boyali[i].sharedMaterials;
                var m = new Material[asilMalzeme[i].Length];
                Array.Fill(m, AracDunya.Instance.YanikMalzeme);
                boyali[i].sharedMaterials = m;
            }
        }

        void Patla()
        {
            if (Yandi) return;
            CancelInvoke(nameof(Patla));
            Yaniyor = false;
            Yandi = true;
            var icinde = Surulen == this;
            if (icinde)
            {
                // Kaza aracı kırar, sürücünün canını götürmez: patlamadan savrularak kurtulur
                In();
                var p = KaosPlayer.Local;
                p.Motor.AddVelocity((p.transform.position - transform.position).normalized * 7f + Vector3.up * 8f);
            }
            Farlar = false;
            AlarmBitis = 0f;
            farIsigi.SetActive(false);
            stopIsigi.SetActive(false);
            Karart();
            var g = Fizik.Govde;
            g.WakeUp();
            g.AddForce(Vector3.up * 5.5f, ForceMode.VelocityChange);
            g.AddTorque(Random.insideUnitSphere * 2.2f, ForceMode.VelocityChange);
            AracDunya.Instance.Patlat(this, icinde ? KaosPlayer.Local.Health : null);
            if (hasar != null) hasar.Patla();
        }

        void OnDestroy()
        {
            if (Surulen == this) Surulen = null;
        }
    }
}
