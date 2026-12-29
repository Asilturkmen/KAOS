using System.Collections.Generic;
using Kaos.Araclar;
using Kaos.Kampus;
using Kaos.Online;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Kaos.Bmw
{
    /// <summary>
    /// Kampüste piyasa yapan BMW'ler: yol ağında kendi kendine gezer, gaz keser, korna çalar, içinden müzik yükselir.
    /// Her biri gerçek bir Arac'tır: E ile çalınır, ezilir, yanar. Oyunculardan uzaktakiler fiziksiz kayar.
    /// Online oyunda odayı kuran sürer.
    /// </summary>
    public class BmwTrafik : MonoBehaviour
    {
        const int Sayi = 4;
        const float FizikYakin = 130f, FizikUzak = 160f, SesUzak = 170f;

        [SerializeField] Arac prefab;
        [SerializeField] Material[] boyalar;
        [SerializeField] AudioClip[] muzikler;
        [SerializeField] TextAsset yollar;
        [SerializeField] KaosCharacter surucu;
        [SerializeField] AnimationClip surusKlibi;
        [SerializeField] MotorKatmanlari motor;
        [Header("Sıradan trafik")]
        [SerializeField] Arac[] sivil;
        [SerializeField] Material[] sivilBoya;
        [SerializeField] MotorKatmanlari sivilMotor;
        [SerializeField, Tooltip("Oda kuranla katılanda aynı olmalı: araçlar sıra numarasıyla eşitlenir.")] int sivilSayi = 10;

        public class Araba
        {
            public Arac arac;
            public Material boya;
            public KaosCharacter surucu;
            public AudioSource muzik, korna, tek;
            public AudioLowPassFilter suzgec;
            public readonly AudioSource[] egzoz = new AudioSource[3];
            public readonly float[] devirler = new float[3];
            public readonly List<Vector3> rota = new();
            public YolAgi.Serit serit;
            public int sira, deneme, patlak;
            public bool alinmis, uzak, sivil;
            public MotorKatmanlari motor;
            public int kornaSayisi;
            public float gezinti, hiz, engel = 100f, taramaSaati, sikisma, geri, gidilen, bekleme, devrik;
            public float terk, yanma = -1f, gazlama, gazlamaSaati, devir = 900f, gaz, patlakSaati, kornaBitis, kornaSaati;
            public bool engelCanli;
            public Vector3 sonYer;
        }

        public readonly List<Araba> Arabalar = new();
        readonly List<Arac> araclar = new();
        readonly RaycastHit[] isabetler = new RaycastHit[12];
        YolAgi yol;
        Camera kam;

        void Start()
        {
            if (AracDunya.Instance == null) { enabled = false; return; }
            yol = new YolAgi(yollar.text);
            var toplam = Sayi + (sivil != null && sivil.Length > 0 ? sivilSayi : 0);
            for (var i = 0; i < toplam; i++)
            {
                var halk = i >= Sayi;
                // ilki oyuncunun yakınından geçsin ki hemen görülsün
                Yer(i == 0 ? 45f : 120f, i == 0 ? 130f : 2000f, out var serit, out var n);
                var yer = serit.n[n];
                var a = Instantiate(halk ? sivil[i % sivil.Length] : prefab, yer, Yon(serit, n), transform);
                a.name = halk ? "Trafik " + (i - Sayi + 1) : "BMW " + (i + 1);
                a.ParkYeri = TrafikAraclari.Ilk - i;
                var b = new Araba { arac = a, sivil = halk, motor = halk ? sivilMotor : motor, boya = halk ? sivilBoya[(i * 7 + 3) % sivilBoya.Length] : boyalar[i % boyalar.Length], gezinti = halk ? Random.Range(7.5f, 11f) : Random.Range(9f, 13f) };
                Koy(b, serit, n);
                SesKur(b, halk ? null : muzikler[i % muzikler.Length]);
                b.surucu = Insanlar.Insanlar.Yarat(surucu, a.Surucu, Insanlar.Insanlar.Siradaki());
                b.surucu.SelfDriven = false;
                Arabalar.Add(b);
                araclar.Add(a);
                if (!halk) Minimap.Minimap.Ekle(a.transform, Minimap.Simge.Araba, "BMW", new Color(0.35f, 0.65f, 1f));
            }
            TrafikAraclari.Hepsi = araclar;
            TrafikAraclari.Bul = no => TrafikAraclari.Ilk - no >= 0 && TrafikAraclari.Ilk - no < araclar.Count ? araclar[TrafikAraclari.Ilk - no] : null;
            TrafikAraclari.Kur = (a, yer, yon) => { var b = Arabalar.Find(x => x.arac == a); if (b == null) return; a.Kur(b.boya, yer, yon); b.alinmis = false; };
        }

        void OnDestroy()
        {
            TrafikAraclari.Hepsi = null;
            TrafikAraclari.Bul = null;
            TrafikAraclari.Kur = null;
        }

        static OnlineSistemi Ag => OnlineSistemi.Ornek != null && OnlineSistemi.Ornek.Bagli ? OnlineSistemi.Ornek : null;

        static bool OyuncuYakin(Vector3 yer, float uzaklik)
        {
            var p = KaosPlayer.Local;
            return p != null && (p.transform.position - yer).sqrMagnitude < uzaklik * uzaklik || Ag != null && Ag.OyuncuYakin(yer, uzaklik);
        }

        bool Gorunur(Vector3 yer)
        {
            if (kam == null) return false;
            var v = kam.WorldToViewportPoint(yer + Vector3.up);
            return v.z > 0f && v.z < 120f && v.x > 0f && v.x < 1f && v.y > 0f && v.y < 1f;
        }

        static Quaternion Yon(YolAgi.Serit s, int n)
        {
            var fark = n + 1 < s.n.Length ? s.n[n + 1] - s.n[n] : s.n[n] - s.n[n - 1];
            return AracDunya.ZeminYonu(s.n[n], Quaternion.LookRotation(Duz(fark)));
        }

        /// <summary>Oyuncudan en az/en çok bu kadar uzakta, başka BMW'nin olmadığı bir yol noktası.</summary>
        void Yer(float enAz, float enCok, out YolAgi.Serit serit, out int n)
        {
            serit = null;
            n = 0;
            for (var d = 0; d < 80; d++)
            {
                serit = yol.Seritler[Random.Range(0, yol.Seritler.Count)];
                n = Random.Range(0, serit.n.Length - 1);
                var p = serit.n[n];
                if (OyuncuYakin(p, enAz) || d < 60 && !OyuncuYakin(p, enCok)) continue;
                if (Arabalar.TrueForAll(b => (b.arac.transform.position - p).sqrMagnitude > 400f)) return;
            }
        }

        void Koy(Araba b, YolAgi.Serit serit, int n)
        {
            b.arac.Kur(b.boya, serit.n[n], Yon(serit, n));
            b.serit = serit;
            b.rota.Clear();
            for (var i = n; i < serit.n.Length; i++) b.rota.Add(serit.n[i]);
            b.sira = b.deneme = 0;
            b.sikisma = b.geri = b.hiz = 0f;
            b.yanma = -1f;
            b.alinmis = b.uzak = false;
            b.sonYer = serit.n[n];
        }

        void Yenile(Araba b)
        {
            if (Ag != null) Ag.AracAl(b.arac);
            Yer(150f, 2000f, out var serit, out var n);
            Koy(b, serit, n);
        }

        /// <summary>Bu aracı şu an yapay zekâ mı sürüyor?</summary>
        bool Surerim(Araba b) => !b.alinmis && !b.arac.Yandi && b.arac != Arac.Surulen && !AracDunya.Instance.Uzaktan.Contains(b.arac) && (Ag == null || Ag.OdaSahibi);

        void Update()
        {
            if (kam == null || !kam.isActiveAndEnabled) kam = Camera.main;
            var dt = Time.deltaTime;
            if (dt <= 0f) return;
            foreach (var b in Arabalar)
            {
                var a = b.arac;
                var yer = a.transform.position;
                var surat = Vector3.Distance(yer, b.sonYer) / dt;
                b.sonYer = yer;
                if (a == Arac.Surulen || a.Mesgul) { b.alinmis = true; b.terk = Time.time; }
                else if (b.alinmis && surat is > 2f and < 60f && AracDunya.Instance.Uzaktan.Contains(a) && Ag != null && !Ag.OdaSahibi) b.alinmis = false;
                if (!a.Yandi) b.yanma = -1f;
                else if (b.yanma < 0f) b.yanma = Time.time;
                var sahip = Ag == null || Ag.OdaSahibi;
                if (sahip && a != Arac.Surulen && !a.Mesgul && (b.alinmis && Time.time > b.terk + 45f || b.yanma >= 0f && Time.time > b.yanma + 30f) && !OyuncuYakin(yer, 90f)) Yenile(b);
                Sesler(b, surat, dt);
            }
        }

        void LateUpdate()
        {
            if (kam == null) return;
            foreach (var b in Arabalar)
            {
                var gorunsun = !b.alinmis && !b.arac.Yandi && (b.arac.transform.position - kam.transform.position).sqrMagnitude < 90f * 90f;
                if (b.surucu.gameObject.activeSelf != gorunsun) b.surucu.gameObject.SetActive(gorunsun);
                if (!gorunsun) continue;
                b.surucu.Act(surusKlibi);
                b.surucu.Pose(new CharacterPose { Grounded = true });
            }
        }

        // ------------------------------------------------------------ sürüş
        void FixedUpdate()
        {
            var dt = Time.fixedDeltaTime;
            foreach (var b in Arabalar)
            {
                var a = b.arac;
                var g = a.Fizik.Govde;
                if (!Surerim(b))
                {
                    // odaya sonradan giren: sürüşü bırak; kopyaysa gövdeye karışma
                    if (a != Arac.Surulen && !AracDunya.Instance.Uzaktan.Contains(a))
                    {
                        if (g.isKinematic) g.isKinematic = false;
                        if (!b.alinmis) { a.Fizik.Suruluyor = false; a.Fizik.Gaz = a.Fizik.Direksiyon = 0f; }
                    }
                    continue;
                }
                b.uzak = !OyuncuYakin(a.transform.position, b.uzak ? FizikYakin : FizikUzak);
                Ilerlet(b);
                if (b.uzak) Kaydir(b, dt);
                else Sur(b, dt);
            }
        }

        /// <summary>Rotada geçilen noktaları atar, önde en az 40 m yol bulundurur.</summary>
        void Ilerlet(Araba b)
        {
            var p = b.arac.transform.position;
            while (b.sira + 1 < b.rota.Count && Duz(b.rota[b.sira + 1] - p).sqrMagnitude <= Duz(b.rota[b.sira] - p).sqrMagnitude) b.sira++;
            if (b.sira > 20) { b.rota.RemoveRange(0, b.sira); b.sira = 0; }
            while (b.rota.Count - b.sira < 16)
            {
                b.serit = yol.Sonraki(b.serit);
                for (var i = 1; i < b.serit.n.Length; i++) b.rota.Add(b.serit.n[i]);
            }
        }

        static Vector3 Duz(Vector3 v) => new(v.x, 0f, v.z);

        static Vector3 Ileride(Araba b, float uzaklik)
        {
            // uzaklık arabanın parça üstündeki yerinden ölçülür; yoksa uzun parçada hedef arabada kalır
            if (b.sira + 1 < b.rota.Count)
            {
                var d = b.rota[b.sira + 1] - b.rota[b.sira];
                uzaklik += Mathf.Clamp(Vector3.Dot(b.arac.transform.position - b.rota[b.sira], d.normalized), 0f, d.magnitude);
            }
            for (var i = b.sira; i + 1 < b.rota.Count; i++)
            {
                var u = Vector3.Distance(b.rota[i], b.rota[i + 1]);
                if (u >= uzaklik) return Vector3.Lerp(b.rota[i], b.rota[i + 1], uzaklik / u);
                uzaklik -= u;
            }
            return b.rota[^1];
        }

        /// <summary>Uzaktaki araba: fizik ve ışın yok, yol üstünde kayar.</summary>
        void Kaydir(Araba b, float dt)
        {
            var g = b.arac.Fizik.Govde;
            if (!g.isKinematic)
            {
                g.interpolation = RigidbodyInterpolation.None;
                g.isKinematic = true;
                b.arac.Fizik.Suruluyor = false;
            }
            b.hiz = b.gezinti;
            // parça parça ilerler: ilerideki tek noktaya gitmek, yolun geri döndüğü yerde arabayı olduğu yerde tutar
            var yeni = b.arac.transform.position;
            var kalan = b.gezinti * dt;
            while (b.sira + 2 < b.rota.Count)
            {
                var u = Vector3.Distance(yeni, b.rota[b.sira + 1]);
                if (u > kalan) break;
                yeni = b.rota[++b.sira];
                kalan -= u;
            }
            var hedef = b.rota[b.sira + 1];
            var yon = Duz(hedef - yeni);
            yeni = Vector3.MoveTowards(yeni, hedef, kalan);
            yeni.y = KampusKotu.Yukseklik(yeni);
            var don = yon.sqrMagnitude > 0.01f ? AracDunya.ZeminYonu(yeni, Quaternion.LookRotation(yon)) : b.arac.transform.rotation;
            b.arac.transform.SetPositionAndRotation(yeni, don);
            g.position = yeni;
            g.rotation = don;
        }

        void Sur(Araba b, float dt)
        {
            var a = b.arac;
            var f = a.Fizik;
            var g = f.Govde;
            var t = a.transform;
            if (g.isKinematic)
            {
                g.isKinematic = false;
                g.interpolation = RigidbodyInterpolation.Interpolate;
                g.linearVelocity = t.forward * b.hiz;
                g.angularVelocity = Vector3.zero;
            }
            f.Suruluyor = true;
            f.ElFreni = false;
            var v = Vector3.Dot(g.linearVelocity, t.forward);
            b.hiz = v;

            // direksiyon: ilerideki noktaya yay çiz (saf takip)
            var L = 4.5f + Mathf.Abs(v) * 0.45f;
            var yerel = t.InverseTransformPoint(Ileride(b, L));
            var aci = Mathf.Atan2(yerel.x, yerel.z);
            var teker = Mathf.Atan(5.4f * Mathf.Sin(aci) / Mathf.Max(3f, new Vector2(yerel.x, yerel.z).magnitude)) * Mathf.Rad2Deg;
            var enCok = Mathf.Max(8.5f, 37f / (1f + Mathf.Pow(Mathf.Abs(v) / 12.5f, 1.5f)));
            var yon = Mathf.Clamp(teker / enCok, -1f, 1f);

            // hız: viraja göre kıs
            var istenen = b.gezinti + (Mathf.Repeat(Time.time + b.gezinti * 7f, 23f) < 5f ? 7f : 0f);
            var simdi = Duz(Ileride(b, 3f) - b.rota[b.sira]);
            for (var u = 8f; u <= 28f; u += 10f)
            {
                var egim = Vector3.Angle(simdi, Duz(Ileride(b, u + 3f) - Ileride(b, u)));
                istenen = Mathf.Min(istenen, Mathf.Lerp(istenen, 5f + (u - 8f) * 0.25f, egim / 70f));
            }
            if (Mathf.Abs(aci) > 0.6f) istenen = Mathf.Min(istenen, 4f);

            if (Time.time >= b.taramaSaati) Tara(b, v, aci);
            istenen = Mathf.Min(istenen, Mathf.Max(0f, (b.engel - 1.5f) * 0.9f));

            float gaz, fren = 0f;
            var fark = istenen - v;
            if (fark > 0f) gaz = Mathf.Clamp01(fark / 4f);
            else { gaz = 0f; fren = Mathf.Clamp01(-fark / 4f); }
            if (istenen < 0.4f && v < 0.8f) fren = 1f;

            // takılma: önünde canlı biri varsa bekler ve korna çalar, yoksa geri alıp yeniden dener
            if (b.engelCanli && b.engel < 6f && v < 0.8f)
            {
                b.bekleme += dt;
                if (b.bekleme > 2f) { b.bekleme = -3f; Korna(b, 0.5f); if (++b.kornaSayisi >= 3) { b.kornaSayisi = 0; b.geri = 1.6f; b.deneme++; } }
            }
            else
            {
                b.bekleme = 0f;
                if (Mathf.Abs(v) > 3f) b.kornaSayisi = 0;
                if (b.geri <= 0f && Mathf.Abs(v) < 0.6f) b.sikisma += dt;
                else b.sikisma = Mathf.Max(0f, b.sikisma - dt);
            }
            if (b.sikisma > 3f) { b.sikisma = 0f; b.geri = 1.6f; b.deneme++; }
            if (b.geri > 0f)
            {
                b.geri -= dt;
                gaz = -0.7f;
                fren = 0f;
                yon = -yon;
                b.taramaSaati = 0f;
            }
            b.gidilen += Mathf.Abs(v) * dt;
            if (b.gidilen > 40f) { b.gidilen = 0f; b.deneme = 0; }
            b.devrik = t.up.y < 0.4f ? b.devrik + dt : 0f;
            var kayboldu = Duz(b.rota[b.sira] - t.position).sqrMagnitude > 15f * 15f;
            var zemininAltinda = t.position.y < KampusKotu.Yukseklik(t.position) - 3f;
            if ((b.deneme >= 3 || b.devrik > 4f || kayboldu || zemininAltinda) && !Gorunur(t.position) && !OyuncuYakin(t.position, 25f)) { Yenile(b); return; }

            f.Gaz = gaz;
            f.Fren = fren;
            f.Direksiyon = yon;
            b.gaz = Mathf.Abs(gaz);
            a.Direksiyon.localRotation = Quaternion.Euler(-a.DireksiyonEgimi, 0f, 0f) * Quaternion.Euler(0f, f.DireksiyonAcisi * 5f, 0f);
        }

        /// <summary>Ön tamponun önünü yoklar.</summary>
        void Tara(Araba b, float v, float aci)
        {
            b.taramaSaati = Time.time + 0.15f;
            var t = b.arac.transform;
            var yon = Quaternion.AngleAxis(aci * 0.6f * Mathf.Rad2Deg, t.up) * t.forward;
            var n = Physics.BoxCastNonAlloc(t.position + t.up * 0.8f + t.forward * 2.4f, new Vector3(0.95f, 0.35f, 0.15f), yon, isabetler, t.rotation,
                3f + Mathf.Abs(v) * 1.2f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            b.engel = 100f;
            b.engelCanli = false;
            for (var i = 0; i < n; i++)
            {
                var h = isabetler[i];
                if (h.rigidbody == b.arac.Fizik.Govde || h.distance >= b.engel || h.normal.y > 0.7f && h.distance > 0f) continue;
                b.engel = h.distance;
                b.engelCanli = h.rigidbody != null || h.collider is CharacterController || h.collider.GetComponentInParent<Health>() != null;
            }
        }

        // ------------------------------------------------------------ ses
        void SesKur(Araba b, AudioClip sarki)
        {
            AudioSource Kaynak(string ad, Vector3 yer, float yakin, float uzak, bool dongu)
            {
                var s = new GameObject(ad).AddComponent<AudioSource>();
                s.transform.SetParent(b.arac.transform, false);
                s.transform.localPosition = yer;
                s.playOnAwake = false;
                s.loop = dongu;
                s.spatialBlend = 1f;
                s.rolloffMode = AudioRolloffMode.Linear;
                s.minDistance = yakin;
                s.maxDistance = uzak;
                s.dopplerLevel = 0f;
                return s;
            }
            var kabin = new Vector3(0f, 0.9f, 0f);
            if (sarki)
            {
                b.muzik = Kaynak("Muzik", kabin, 5f, 140f, true);
                b.muzik.clip = sarki;
                b.muzik.priority = 80;
                b.suzgec = b.muzik.gameObject.AddComponent<AudioLowPassFilter>();
            }
            b.korna = Kaynak("BmwKorna", kabin, 6f, 150f, true);
            b.korna.clip = b.arac.Korna;
            b.tek = Kaynak("Patlak", new Vector3(0f, 0.3f, -2.3f), 6f, 150f, false);
            var mk = b.motor;
            var katman = new[] { mk.rolanti, mk.gazli[Mathf.Min(1, mk.gazli.Length - 1)], mk.gazli[Mathf.Max(0, mk.gazli.Length - 2)] };
            for (var i = 0; i < 3; i++)
            {
                b.egzoz[i] = Kaynak("Egzoz", new Vector3(0f, 0.3f, -2.3f), 6f, SesUzak, true);
                b.egzoz[i].clip = katman[i].klip;
                b.devirler[i] = katman[i].devir;
            }
            b.gazlamaSaati = Time.time + Random.Range(3f, 10f);
            b.kornaSaati = Time.time + Random.Range(10f, 40f);
        }

        static void Korna(Araba b, float sure) => b.kornaBitis = Time.time + sure;

        static void Ayarla(AudioSource s, float siddet)
        {
            s.volume = siddet;
            if (siddet > 0.005f) { if (!s.isPlaying) { s.time = s.loop ? Random.value * s.clip.length : 0f; s.Play(); } }
            else if (s.isPlaying) s.Stop();
        }

        void Sesler(Araba b, float surat, float dt)
        {
            var a = b.arac;
            var u = kam != null ? Vector3.Distance(kam.transform.position, a.transform.position) : SesUzak;
            var duyulur = u < SesUzak && !a.Yandi;
            var icinde = a == Arac.Surulen;

            // müzik dışarıdan boğuk (camlar kapalı), uzaklaştıkça yalnız bas kalır
            if (b.muzik)
            {
                Ayarla(b.muzik, duyulur ? icinde ? 0.45f : 0.95f : 0f);
                b.suzgec.cutoffFrequency = icinde ? 22000f : Mathf.Lerp(1500f, 350f, Mathf.InverseLerp(4f, 90f, u));
            }

            // motor: sürücüsü yapay zekâysa burada, oyuncuysa araç sistemi çalar
            var yapay = duyulur && !b.alinmis;
            if (yapay && !b.sivil && Time.time > b.gazlamaSaati && u < 80f)
            {
                b.gazlamaSaati = Time.time + Random.Range(5f, 13f);
                b.gazlama = Random.Range(0.7f, 1.3f);
                b.patlak = Random.Range(2, 6);
                b.patlakSaati = Time.time + b.gazlama;
            }
            b.gazlama -= dt;
            var devir = 900f + (surat < 0.5f ? 0f : 900f + Mathf.Repeat(surat, 7f) * 380f + Mathf.Min(surat, 20f) * 40f);
            if (b.gazlama > 0f) devir = 5200f + Mathf.Sin(b.gazlama * 14f) * 600f;
            b.devir = Mathf.Lerp(b.devir, devir, 1f - Mathf.Exp(-(devir > b.devir ? 9f : 3.5f) * dt));
            var ana = (yapay ? (b.gazlama > 0f ? 1f : 0.5f + 0.3f * b.gaz) : 0f) * (b.sivil ? 0.34f : 1f);
            var alt = b.devir < b.devirler[1] ? 0 : 1;
            var gecis = Mathf.Clamp01(Mathf.Log(b.devir / b.devirler[alt]) / Mathf.Log(b.devirler[alt + 1] / b.devirler[alt]));
            for (var i = 0; i < 3; i++)
            {
                b.egzoz[i].pitch = Mathf.Clamp(b.devir / b.devirler[i], 0.4f, 2.4f);
                Ayarla(b.egzoz[i], ana * (i == alt ? Mathf.Sqrt(1f - gecis) : i == alt + 1 ? Mathf.Sqrt(gecis) : 0f));
            }

            if (yapay && !b.sivil && b.patlak > 0 && Time.time > b.patlakSaati && motor.patlaklar.Length > 0)
            {
                b.patlak--;
                b.patlakSaati = Time.time + Random.Range(0.06f, 0.2f);
                b.tek.pitch = Random.Range(0.85f, 1.15f);
                b.tek.PlayOneShot(motor.patlaklar[Random.Range(0, motor.patlaklar.Length)], 0.8f);
            }

            if (yapay && !b.sivil && Time.time > b.kornaSaati)
            {
                b.kornaSaati = Time.time + Random.Range(20f, 60f);
                if (u < 60f) Korna(b, 0.55f);
            }
            var kalan = b.kornaBitis - Time.time;
            Ayarla(b.korna, yapay && kalan > 0f && (kalan < 0.2f || kalan > 0.3f) ? 0.8f : 0f);
        }
    }
}
