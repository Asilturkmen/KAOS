using System;
using UnityEngine;

namespace Kaos.Araclar
{
    /// <summary>
    /// Sürüş fiziği. Her tekerlek yere ışın atar: yay ve amortisör gövdeyi taşır, lastik ise yana ve öne tutunur.
    /// Tutunma sınırı aşılınca araç kayar, el freni arkayı bırakır. Araç dururken uyur, işlemci harcamaz.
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

        const float G = 9.81f;
        const float Cikis = 0.13f;      // tekerleğin gövdeye doğru girebildiği yol
        const float IsinPayi = 0.35f;

        [SerializeField] Teker[] tekerler;
        [SerializeField] float yaricap = 0.325f;
        [Header("Motor")]
        [SerializeField, Tooltip("Kilovat. Yüksek hızdaki çekişi belirler.")] float guc = 95f;
        [SerializeField, Tooltip("Kalkıştaki en yüksek ivme (m/s2).")] float azamiIvme = 5f;
        [SerializeField, Tooltip("m/s")] float azamiHiz = 50f;
        [SerializeField] float geriHiz = 9f;
        [SerializeField, Range(0f, 1f), Tooltip("Gücün arka tekerleklere giden payı: 0 önden çekiş, 1 arkadan itiş.")] float arkaPay;
        [SerializeField, Tooltip("Vites sayısı. Elektrikli araçta 1.")] int vitesSayisi = 5;
        [Header("Yol tutuş")]
        [SerializeField] float tutunma = 1.1f;
        [SerializeField, Tooltip("El freni çekiliyken arka lastiğin yana tutunması.")] float elFreniTutunma = 0.42f;
        [SerializeField] float frenIvmesi = 9.5f;
        [SerializeField] float direksiyonAcisi = 36f;
        [SerializeField, Tooltip("Dururken yayın çöktüğü miktar. Büyüdükçe araç yumuşar.")] float yaylanma = 0.10f;
        [SerializeField, Range(0.1f, 1f)] float sonum = 0.42f;
        [SerializeField, Tooltip("Viraj denge çubuğu. Büyüdükçe araç daha az yatar.")] float denge = 0.6f;
        [SerializeField, Range(0f, 0.9f), Tooltip("0: virajda gerçekteki kadar yatar. Büyüdükçe daha düz kalır ve devrilmesi zorlaşır.")] float yatmaz = 0.25f;
        [SerializeField] Vector3 agirlikMerkezi = new(0f, 0.5f, 0f);

        readonly RaycastHit[] vurus = new RaycastHit[1];
        Rigidbody rb;
        float dingil, iz, direksiyon, durgun, vitesArasi;
        int vites;
        bool hazir;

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
        public int Vites => Gaz < 0f || Hiz < -0.5f ? 0 : vites + 1;
        public float AzamiHiz => azamiHiz;
        public int VitesSayisi => vitesSayisi;

        /// <summary>Motorun gücü: 1 sağlam, 0 çalışmıyor. Hasar sistemi yazar.</summary>
        public float MotorSagligi { get; set; } = 1f;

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
            rb.centerOfMass = agirlikMerkezi;
            rb.maxAngularVelocity = 6f;
            float onZ = 0f, arkaZ = 0f;
            foreach (var t in tekerler)
            {
                if (t.on) onZ = t.nokta.z; else arkaZ = t.nokta.z;
                iz = Mathf.Max(iz, Mathf.Abs(t.nokta.x) * 2f);
            }
            dingil = onZ - arkaZ;
            // her tekerleğin dururken taşıdığı yük, ağırlık merkezinin yerinden çıkar
            var onPay = (agirlikMerkezi.z - arkaZ) / dingil;
            foreach (var t in tekerler)
            {
                t.durus = rb.mass * G * 0.5f * (t.on ? onPay : 1f - onPay);
                t.sikisma = yaylanma;
            }
        }

        /// <summary>Aracı yere koyar ve uyutur. Oyuncu dokunana kadar fizik hesabı yapmaz.</summary>
        public void Yerlestir(Vector3 yer, Quaternion yon)
        {
            Hazirla();
            transform.SetPositionAndRotation(yer, yon);
            rb.position = yer;
            rb.rotation = yon;
            if (!rb.isKinematic) rb.linearVelocity = rb.angularVelocity = Vector3.zero;
            Gaz = Fren = Direksiyon = direksiyon = Hiz = KaymaAcisi = 0f;
            vites = 0;
            foreach (var t in tekerler) { t.sikisma = yaylanma; t.aci = t.devir = t.kayma = 0f; Goster(t); }
            rb.Sleep();
        }

        void FixedUpdate()
        {
            if (rb.IsSleeping() && !Suruluyor) return;
            var dt = Time.fixedDeltaTime;
            var yukari = transform.up;
            var ileri = transform.forward;
            var hizi = rb.linearVelocity;
            Hiz = Vector3.Dot(hizi, ileri);
            var yan = Vector3.Dot(hizi, transform.right);
            KaymaAcisi = hizi.sqrMagnitude > 9f ? Mathf.Atan2(yan, Mathf.Abs(Hiz)) * Mathf.Rad2Deg : 0f;

            DireksiyonCevir(dt);
            Suspansiyon(yukari, ileri, dt);
            var cekis = MotorKuvveti(dt);
            foreach (var t in tekerler) if (t.yerde) Lastik(t, yukari, ileri, cekis, dt);
            HavaDirenci(hizi, yukari);
            SavrulmaOnle(yukari, dt);
            Uyu(dt);
        }

        void DireksiyonCevir(float dt)
        {
            // Hızlandıkça direksiyon, lastiğin tutabileceği dönüşle sınırlanır
            var v = Mathf.Max(Mathf.Abs(Hiz), 1f);
            var sinir = Mathf.Clamp(Mathf.Atan(dingil * tutunma * G * 0.95f / (v * v)) * Mathf.Rad2Deg + 5f, 6f, direksiyonAcisi);
            var hedef = Direksiyon * sinir;
            // Araç kayarken tekerlekler gidilen yöne döner, toparlamak kolaylaşır
            if (Hiz > 5f && Mathf.Abs(KaymaAcisi) > 3f) hedef += Mathf.Clamp(KaymaAcisi * 0.6f, -24f, 24f);
            hedef = Mathf.Clamp(hedef, -direksiyonAcisi, direksiyonAcisi);
            var birak = Mathf.Abs(hedef) < Mathf.Abs(direksiyon) || hedef * direksiyon < 0f;
            direksiyon = Mathf.MoveTowards(direksiyon, hedef, (birak ? 190f : Mathf.Lerp(120f, 60f, v / 40f)) * dt);
        }

        void Suspansiyon(Vector3 yukari, Vector3 ileri, float dt)
        {
            YerdekiTeker = 0;
            var tam = Cikis + yaylanma;
            foreach (var t in tekerler)
            {
                var ust = transform.TransformPoint(t.nokta + Vector3.up * Cikis);
                var en = float.MaxValue;
                // Yuvarlak tekerleği üç ışın temsil eder, kaldırıma tırmanış yumuşak olur
                for (var s = -1; s <= 1; s++)
                {
                    var dz = s * 0.62f * yaricap;
                    var dus = Mathf.Sqrt(yaricap * yaricap - dz * dz);
                    var bas = ust + ileri * dz + yukari * IsinPayi;
                    if (Physics.RaycastNonAlloc(bas, -yukari, vurus, IsinPayi + tam + dus, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) == 0) continue;
                    if (vurus[0].rigidbody == rb) continue;
                    var l = vurus[0].distance - IsinPayi - dus;
                    if (l >= en) continue;
                    en = l;
                    t.temas = vurus[0].point;
                    t.normal = Vector3.Dot(vurus[0].normal, yukari) > 0.4f ? vurus[0].normal : yukari;
                }
                var onceki = t.sikisma;
                t.yerde = en < tam;
                t.sikisma = t.yerde ? Mathf.Min(tam - en, tam + 0.1f) : Mathf.MoveTowards(onceki, 0f, 2f * dt);
                t.yuk = 0f;
                if (!t.yerde) continue;
                YerdekiTeker++;
                var sertlik = t.durus / yaylanma;
                var hiz = Mathf.Clamp((t.sikisma - onceki) / dt, -1.8f, 1.8f);
                var amort = 2f * sonum * Mathf.Sqrt(sertlik * t.durus / G);
                t.yuk = sertlik * t.sikisma + amort * hiz;
                if (t.sikisma > tam) t.yuk += sertlik * 6f * (t.sikisma - tam);
            }
            for (var i = 0; i + 1 < tekerler.Length; i += 2)   // sol-sağ çiftler
            {
                var a = tekerler[i];
                var b = tekerler[i + 1];
                if (!a.yerde && !b.yerde) continue;
                var fark = (a.sikisma - b.sikisma) * denge * a.durus / yaylanma;
                if (a.yerde) a.yuk += fark;
                if (b.yerde) b.yuk -= fark;
            }
            foreach (var t in tekerler)
            {
                if (!t.yerde) continue;
                t.yuk = Mathf.Clamp(t.yuk, 0f, t.durus * 4f);
                rb.AddForceAtPosition(t.normal * t.yuk, t.temas);
            }
        }

        /// <summary>Motorun toplam çekişi (Newton) ve ses için devir.</summary>
        float MotorKuvveti(float dt)
        {
            var v = Mathf.Abs(Hiz);
            float VitesHizi(int i) => azamiHiz * Mathf.Lerp(0.2f, 1.06f, vitesSayisi > 1 ? (float)i / (vitesSayisi - 1) : 1f);
            vitesArasi -= dt;
            if (Hiz > 0f && vitesArasi <= 0f)
            {
                if (vites < vitesSayisi - 1 && v > VitesHizi(vites) * 0.94f) { vites++; vitesArasi = 0.22f; }
                else if (vites > 0 && v < VitesHizi(vites - 1) * 0.66f) { vites--; vitesArasi = 0.12f; }
            }
            var oran = Mathf.Clamp01(v / VitesHizi(Hiz < -0.5f ? 0 : vites));
            var hedef = Mathf.Lerp(0.12f, 1f, oran);
            if (YerdekiTeker == 0 || v < 3f) hedef = Mathf.Max(hedef, Mathf.Abs(Gaz) * (YerdekiTeker == 0 ? 0.95f : 0.5f));
            foreach (var t in tekerler) if (t.kayma > 1f && Mathf.Abs(Gaz) > 0.5f) hedef = Mathf.Max(hedef, 0.72f);
            Devir = Mathf.Lerp(Devir, hedef, 1f - Mathf.Exp(-(vitesArasi > 0f ? 16f : 9f) * dt));

            if (Gaz == 0f || Gaz < 0f && Hiz < -geriHiz) return 0f;
            var kuvvet = Mathf.Min(rb.mass * azamiIvme, guc * 1000f / Mathf.Max(v, 1f));
            return Gaz * kuvvet * (vitesArasi > 0f ? 0.35f : 1f) * (Gaz < 0f ? 0.7f : 1f);
        }

        void Lastik(Teker t, Vector3 yukari, Vector3 ileri, float cekis, float dt)
        {
            var hiz = rb.GetPointVelocity(t.temas);
            var aci = t.on ? Ackermann(t) : 0f;
            var f = Vector3.ProjectOnPlane(Quaternion.AngleAxis(aci, yukari) * ileri, t.normal).normalized;
            var s = Vector3.Cross(t.normal, f);
            var vf = Vector3.Dot(hiz, f);
            var vs = Vector3.Dot(hiz, s);
            var kutle = t.yuk / G;
            var enCok = tutunma * t.yuk;
            var kilitli = !t.on && ElFreni;

            // Yana tutunma: küçük açıda artar, 7 dereceyi geçince lastik bırakmaya başlar
            var x = Mathf.Atan2(Mathf.Abs(vs), Mathf.Abs(vf) + 0.6f) * Mathf.Rad2Deg / 7f;
            var egri = x < 1f ? x * (2f - x) : Mathf.Lerp(1f, 0.84f, (x - 1f) / 3f);
            var yan = Mathf.Min(egri * enCok * (kilitli ? elFreniTutunma : 1f), Mathf.Abs(vs) * kutle / dt * 0.55f);

            // Öne: motor ve fren
            var pay = (t.on ? 1f - arkaPay : arkaPay) * 0.5f;
            var one = kilitli ? 0f : cekis * pay;
            var fren = Mathf.Max(Suruluyor ? Fren : 1f, 0f) * frenIvmesi * kutle * (t.on ? 1.15f : 0.85f);
            if (kilitli) fren = enCok * 0.7f;
            if (Suruluyor && Gaz == 0f && Fren == 0f) fren += kutle * 0.45f;   // motor freni
            var frenKuvveti = -Mathf.Sign(vf) * Mathf.Min(fren, Mathf.Abs(vf) * kutle / dt * 0.6f);
            var patinaj = Mathf.Abs(one) > enCok * 0.98f;
            if (!ElFreni) one = Mathf.Clamp(one, -enCok * 0.86f, enCok * 0.86f);   // çekiş kontrolü, gazla spin atmayı önler
            one = Mathf.Clamp(one + frenKuvveti, -enCok, enCok);
            yan = Mathf.Min(yan, Mathf.Sqrt(Mathf.Max(enCok * enCok - one * one * 0.8f, enCok * enCok * 0.05f)));

            // Kuvvet yerden biraz yukarı uygulanır, araç virajda yatar ama kolay devrilmez
            var nokta = t.temas + yukari * (agirlikMerkezi.y * yatmaz);
            rb.AddForceAtPosition(f * one - s * (Mathf.Sign(vs) * yan), nokta);

            t.kayma = Mathf.Max(Mathf.Abs(vs) > 1.2f ? Mathf.Abs(vs) * Mathf.Clamp01(x - 0.75f) : 0f, patinaj ? 3f : 0f);
            if (kilitli || Suruluyor && Fren > 0.9f && Mathf.Abs(vf) > 9f) t.kayma = Mathf.Max(t.kayma, Mathf.Abs(vf) * (kilitli ? 0.5f : 0.2f));
            t.devir = kilitli ? 0f : vf / yaricap + (patinaj ? Mathf.Sign(cekis) * 18f : 0f);
        }

        /// <summary>İçteki tekerlek dıştakinden çok döner.</summary>
        float Ackermann(Teker t)
        {
            if (Mathf.Abs(direksiyon) < 0.05f) return direksiyon;
            var r = dingil / Mathf.Tan(direksiyon * Mathf.Deg2Rad);
            return Mathf.Atan(dingil / (r - t.nokta.x)) * Mathf.Rad2Deg;
        }

        void HavaDirenci(Vector3 hizi, Vector3 yukari)
        {
            var v = hizi.magnitude;
            if (v > 0.5f) rb.AddForce(-hizi / v * (guc * 1000f / (azamiHiz * azamiHiz * azamiHiz) * v * v * 0.96f + (YerdekiTeker > 0 ? rb.mass * 0.1f : 0f)));
            if (YerdekiTeker > 0) rb.AddForce(-yukari * (rb.mass * 0.002f * v * v));
            else rb.AddTorque(Vector3.Cross(yukari, Vector3.up) * (rb.mass * 1.6f) - rb.angularVelocity * (rb.mass * 0.35f));   // havada kendini düzeltir
        }

        /// <summary>El freni çekilmedikçe araç, lastiğin izin verdiğinden hızlı dönmez.</summary>
        void SavrulmaOnle(Vector3 yukari, float dt)
        {
            if (!Suruluyor || ElFreni || YerdekiTeker < 3 || Mathf.Abs(Hiz) < 6f) return;
            var w = Vector3.Dot(rb.angularVelocity, yukari);
            var fazla = Mathf.Abs(w) - tutunma * G * 1.1f / Mathf.Abs(Hiz);
            if (fazla > 0f) rb.AddTorque(-yukari * (Mathf.Sign(w) * Mathf.Min(fazla, 2f) * 9f * dt), ForceMode.VelocityChange);
        }

        void Uyu(float dt)
        {
            durgun = !Suruluyor && rb.linearVelocity.sqrMagnitude < 0.006f && rb.angularVelocity.sqrMagnitude < 0.006f ? durgun + dt : 0f;
            if (durgun < 0.5f) return;
            durgun = 0f;
            rb.Sleep();
        }

        void Update()
        {
            if (!Suruluyor && rb.IsSleeping()) return;
            foreach (var t in tekerler)
            {
                if (!t.yerde) t.devir = Mathf.Lerp(t.devir, Gaz * 60f, Time.deltaTime * 1.5f);
                t.donme = Mathf.Repeat(t.donme + t.devir * Mathf.Rad2Deg * Time.deltaTime, 360f);
                t.aci = t.on ? Ackermann(t) : 0f;
                Goster(t);
            }
        }

        void Goster(Teker t)
        {
            var hedef = t.nokta.y + Mathf.Clamp(t.sikisma, 0f, yaylanma + Cikis) - yaylanma;
            var yer = t.gorsel.localPosition;
            yer = new Vector3(t.nokta.x, Mathf.Lerp(yer.y, hedef, Suruluyor ? 1f - Mathf.Exp(-30f * Time.deltaTime) : 1f), t.nokta.z);
            t.gorsel.SetLocalPositionAndRotation(yer, Quaternion.Euler(0f, t.aci, 0f) * Quaternion.Euler(t.donme, 0f, 0f) * (t.nokta.x < 0f ? Quaternion.Euler(0f, 180f, 0f) : Quaternion.identity));
        }
    }
}
