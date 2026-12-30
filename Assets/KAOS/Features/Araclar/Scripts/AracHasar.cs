using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Kaos.Araclar
{
    public enum ParcaTuru { Sabit, Kaput, Bagaj, Tampon, Kapi, Ayna, Cam }

    /// <summary>Bir darbe: AracHasar.Vur'un aldıkları (yer ve yön araca göre).</summary>
    public struct Darbe
    {
        public Vector3 Yer, Yon, Yayilim, Savrulma;
        public float Siddet;
    }

    /// <summary>
    /// Aracın ezilmesi ve parçalanması. Çarpma sertliğini eziğe, kırılan cama, gevşeyen ve kopan parçaya, yamulan tekere
    /// çevirir. Çarpmamış araçta kapalıdır, hiç iş yapmaz. Ayrı parçası olmayan modelde yalnızca gövde ezilir, camlar ve
    /// tekerler kopar. Parça listesini AracKur doldurur.
    /// </summary>
    [RequireComponent(typeof(Arac))]
    [DefaultExecutionOrder(50)]
    public class AracHasar : MonoBehaviour
    {
        [Serializable]
        public class Parca
        {
            public MeshFilter gorsel;
            public ParcaTuru tur;
            [Tooltip("Cam malzemesinin sırası, yoksa -1.")] public int cam = -1;
        }

        enum Hal { Saglam, Gevsek, Kopuk }

        /// <summary>Gevşeme ve kopma eşikleri (birikmiş darbe), darbenin eriştiği uzaklık, kütle.</summary>
        readonly struct Direnc
        {
            public readonly float gevsek, kopuk, enAzMenzil, enCokMenzil, kutle;
            public Direnc(float gevsek, float kopuk, float enAzMenzil, float enCokMenzil, float kutle) { this.gevsek = gevsek; this.kopuk = kopuk; this.enAzMenzil = enAzMenzil; this.enCokMenzil = enCokMenzil; this.kutle = kutle; }
        }

        static readonly Dictionary<ParcaTuru, Direnc> Direncler = new()
        {
            [ParcaTuru.Tampon] = new(0.30f, 0.60f, 0.6f, 1.4f, 8f),
            [ParcaTuru.Kaput] = new(0.40f, 0.70f, 0.7f, 1.9f, 16f),
            [ParcaTuru.Bagaj] = new(0.40f, 0.70f, 0.7f, 1.9f, 14f),
            [ParcaTuru.Kapi] = new(0.40f, 0.72f, 0.7f, 1.7f, 22f),
            [ParcaTuru.Ayna] = new(99f, 0.22f, 0.9f, 2.4f, 1.5f),
        };

        const float EnAzDarbe = 1.5f, TamDarbe = 23.5f;      // m/s: ezik bırakan en hafif darbe ve en sert ezik
        const float ZeminDarbe = 4.5f;                       // sert iniş ve takla
        const float CamDirenci = 0.22f;
        const int PatlamaParcasi = 5;

        /// <summary>Bir camın parçalarından biri: ön cam, tek bir yan cam gibi.</summary>
        sealed class Pano { public int[] ucgen; public Bounds kutu; }

        sealed class Durum
        {
            public Parca tanim;
            public Renderer ciz;
            public Transform t;
            public AracEzilme.Parca ez;
            public Vector3 yer;
            public Bounds icKutu, kutu;         // mesh'e ve araca göre
            public Hal hal;
            public float asinma;
            public Pano[] camlar;
            public float[] camAsinma;
            // menteşe
            public Vector3 eksen, kol, mil;
            public float acan, enCok, aci, hiz;
            // kopma: önce sallanır, kısa süre sonra düşer
            public bool kopacak;
            public float kopmaSaati;
            public Vector3 savrulma;
            // mermi araması: asıl mesh herkesle ortak, ezilen kopya bu parçanındır
            public Mesh asil;
            public Ag kopya;
            public Mesh kopyaAgi;
            public float kopyaSaati;
        }

        static readonly Dictionary<Mesh, Pano[]> panolar = new();
        static readonly Dictionary<(Mesh, bool), Bounds> kutular = new();
        static readonly List<Vector3> koseler = new();
        static readonly List<int> ucgenler = new();

        [SerializeField] Parca[] parcalar;
        [SerializeField, Tooltip("Araç ezilince çizilmeyen orta model.")] Renderer orta;

        Arac arac;
        AracFizik fizik;
        AracEzilme ezilme;
        AracEzilme.Olcu olcu;
        Bounds govde;
        Durum[] durumlar;
        Renderer[] tekerler;
        readonly float[] tekerAsinma = new float[4];
        LODGroup lod;
        LOD[] saglamLod, hasarliLod;
        bool hasarli;
        int kopacak, gevsek;
        float sonDarbe, sonSiddet, tikirtiSaati, kivilcimSaati;
        Vector3 oncekiHiz, ivme;

        /// <summary>Son onarımdan beri hasar aldı mı?</summary>
        public bool Hasarli => hasarli;
        /// <summary>Kopmuş gövde parçası sayısı (camlar ve tekerler hariç).</summary>
        public int KopukParca { get; private set; }
        public int KirikCam { get; private set; }

        void Hazirla()
        {
            if (durumlar != null) return;
            arac = GetComponent<Arac>();
            fizik = GetComponent<AracFizik>();
            lod = GetComponent<LODGroup>();
            var ilk = true;
            foreach (var k in GetComponents<BoxCollider>())
            {
                var b = new Bounds(k.center, k.size);
                if (ilk) govde = b; else govde.Encapsulate(b);
                ilk = false;
            }
            olcu = new AracEzilme.Olcu(govde);
            ezilme = new AracEzilme(olcu);
            var liste = new List<Durum>();
            foreach (var p in parcalar)
            {
                var m = p.gorsel != null ? p.gorsel.sharedMesh : null;
                if (m == null || !m.isReadable) continue;
                var d = new Durum { tanim = p, t = p.gorsel.transform, ciz = p.gorsel.GetComponent<Renderer>(), yer = p.gorsel.transform.localPosition, asil = m };
                var kapi = p.tur == ParcaTuru.Kapi;
                if (!kutular.TryGetValue((m, kapi), out d.icKutu)) kutular[(m, kapi)] = d.icKutu = Enkaz.Kutu(m, kapi ? 0.6f : 100f);
                d.kutu = new Bounds(d.icKutu.center + d.yer, d.icKutu.size);
                d.ez = ezilme.Tani(p.gorsel, d.yer, d.kutu);
                Mentese(d);
                liste.Add(d);
            }
            durumlar = liste.ToArray();
            tekerler = new Renderer[fizik.Tekerler.Length];
            for (var i = 0; i < tekerler.Length; i++) tekerler[i] = fizik.Tekerler[i].gorsel.GetComponent<Renderer>();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            panolar.Clear();
            kutular.Clear();
            aglar.Clear();
        }

        static void Mentese(Durum d)
        {
            var c = d.icKutu.center;
            switch (d.tanim.tur)
            {
                case ParcaTuru.Kaput:
                case ParcaTuru.Bagaj:
                    d.eksen = Vector3.right;
                    d.kol = new Vector3(0f, 0f, c.z * 2f);
                    d.acan = -Mathf.Sign(c.z);
                    d.enCok = 58f;
                    break;
                case ParcaTuru.Kapi:
                    d.eksen = Vector3.up;
                    d.kol = new Vector3(0f, 0f, c.z * 2f);
                    d.acan = Mathf.Sign(d.kutu.center.x) * Mathf.Sign(c.z);
                    d.enCok = 68f;
                    break;
                case ParcaTuru.Tampon:
                    d.eksen = Vector3.forward;
                    d.enCok = 11f;
                    break;
            }
        }

        // ------------------------------------------------------------ darbe
        /// <summary>Bu bilgisayardaki bir çarpışma ezik bıraktı (online bunu odadakilere gönderir).</summary>
        public static event System.Action<AracHasar, Darbe> Carpildi;

        /// <summary>Arac çarpışmada çağırır. Sertlik, çarpmanın yarattığı hız değişimiyle ölçülür.</summary>
        public void Carp(Collision c)
        {
            var diger = c.rigidbody;
            Hazirla();
            if (AracDunya.Instance != null && AracDunya.Instance.Uzaktan.Contains(arac)) return;   // kopyanın eziği sahibinden gelir
            var asilKutle = fizik.Govde.mass;
            var kutle = asilKutle;
            if (diger != null && !diger.isKinematic)
            {
                if (diger.mass < 40f) return;                                   // enkaz ve ufak eşya sacı ezmez
                kutle = Mathf.Sqrt(kutle * Mathf.Min(kutle, diger.mass));       // otobüs az yavaşlar ama vurulan yeri yine ezilir
            }
            var darbe = c.impulse.magnitude / kutle;
            var n = c.contactCount;
            if (darbe < EnAzDarbe || n == 0) return;
            Vector3 az = Vector3.positiveInfinity, cok = Vector3.negativeInfinity;
            var dunyaYon = Vector3.zero;
            for (var i = 0; i < n; i++)
            {
                var t = c.GetContact(i);
                var p = transform.InverseTransformPoint(t.point);
                az = Vector3.Min(az, p);
                cok = Vector3.Max(cok, p);
                dunyaYon += t.normal;
            }
            if (dunyaYon.sqrMagnitude < 0.01f) return;
            dunyaYon.Normalize();
            // sürterek gelen darbe sacı geldiği yöne doğru iter
            var gelis = c.relativeVelocity;
            if (Vector3.Dot(gelis, dunyaYon) < 0f) gelis = -gelis;
            var kayan = Vector3.ProjectOnPlane(gelis, dunyaYon) / Mathf.Max(1f, gelis.magnitude);
            var yon = transform.InverseTransformDirection((dunyaYon + kayan * 0.5f).normalized);
            var esik = diger == null && dunyaYon.y > 0.75f ? ZeminDarbe : EnAzDarbe;
            var siddet = Mathf.Clamp01((darbe - esik) / (TamDarbe - EnAzDarbe));
            if (siddet < 0.03f) return;
            // aynı çarpışmanın süren teması yeni ezik sayılmaz, daha sertse sayılır
            if (Time.time < sonDarbe + 0.12f && siddet < sonSiddet * 1.25f) return;
            sonDarbe = Time.time;
            sonSiddet = siddet;
            // Kopan parça çözümden önceki hızı bir ölçüde korur: araç durur, kaput gitmeye devam eder. Duvardan ise geri seker
            var kaybedilen = c.impulse.magnitude / asilKutle * -dunyaYon;
            Genislet(c.collider, transform.InverseTransformDirection(dunyaYon), ref az, ref cok);
            var yer = (az + cok) * 0.5f;
            var yayilim = (cok - az) * 0.5f;
            var savrulma = kaybedilen * (diger != null ? 0.45f : -0.12f);
            Vur(yer, yon, siddet, yayilim, savrulma);
            Carpildi?.Invoke(this, new Darbe { Yer = yer, Yon = yon, Siddet = siddet, Yayilim = yayilim, Savrulma = savrulma });
        }

        /// <summary>
        /// Hızlı çarpmada fizik yalnızca tek köşeden temas bildirebilir. Çarpılan şeyin aracın o yüzünü ne kadar kapladığını
        /// ışınlarla bulur: duvar bütün burnu, direk yalnızca değdiği yeri ezer.
        /// </summary>
        void Genislet(Collider diger, Vector3 yon, ref Vector3 az, ref Vector3 cok)
        {
            if (Mathf.Abs(yon.y) > 0.6f) return;
            var yan = Mathf.Abs(yon.z) > Mathf.Abs(yon.x) ? 0 : 2;
            var boy = govde.extents[2 - yan] + 0.4f;
            for (var i = -2; i <= 2; i++)
            {
                var p = govde.center;
                p[yan] += govde.extents[yan] * 0.42f * i;
                if (!diger.Raycast(new Ray(transform.TransformPoint(p), transform.TransformDirection(-yon)), out var h, boy)) continue;
                var v = transform.InverseTransformPoint(h.point);
                az = Vector3.Min(az, v);
                cok = Vector3.Max(cok, v);
            }
        }

        /// <summary>Araca bir darbe işler. Yer ve yön araca göredir, yön sacın itildiği taraf, siddet 0-1.</summary>
        /// <param name="yayilim">Temas yüzeyinin yarı boyu: duvara düz giren araç yalnızca ortasından ezilmez.</param>
        /// <param name="savrulma">Bu darbede kopan parçaların araca göre fazladan hızı (dünya).</param>
        public void Vur(Vector3 yer, Vector3 yon, float siddet, Vector3 yayilim = default, Vector3 savrulma = default)
        {
            Hazirla();
            HasarliGorun();
            yer = govde.ClosestPoint(yer);
            yayilim -= yon * Vector3.Dot(yayilim, yon);
            var e = 0;
            for (var i = 1; i < 3; i++) if (Mathf.Abs(yayilim[i]) > Mathf.Abs(yayilim[e])) e = i;
            var kenar = Vector3.zero;
            kenar[e] = Mathf.Abs(yayilim[e]) * 0.62f;
            var genis = kenar[e] > olcu.Yaricap(siddet) * 0.3f;
            if (!genis) kenar = Vector3.zero;

            var ezik = new Ezik { yer = yer, yon = yon, siddet = siddet, tohum = Random.value * 90f };
            ezilme.Ez(ezik);
            if (genis)
            {
                ezik.siddet = siddet * 0.9f;
                ezik.yer = yer + kenar;
                ezilme.Ez(ezik);
                ezik.yer = yer - kenar;
                ezilme.Ez(ezik);
            }
            ezilme.Basla();

            float Uzaklik(Bounds b)
            {
                var u = b.SqrDistance(yer);
                if (genis) u = Mathf.Min(u, b.SqrDistance(yer + kenar), b.SqrDistance(yer - kenar));
                return Mathf.Sqrt(u);
            }

            foreach (var d in durumlar)
            {
                if (d.hal == Hal.Kopuk || d.kopacak) continue;
                if (Direncler.TryGetValue(d.tanim.tur, out var r))
                {
                    var pay = siddet * Mathf.Clamp01(1f - Uzaklik(d.kutu) / Mathf.Lerp(r.enAzMenzil, r.enCokMenzil, siddet));
                    if (pay > 0.04f) d.asinma += pay;
                    if (d.asinma >= r.gevsek && d.hal == Hal.Saglam) Gevset(d, yer, siddet);
                    if (d.asinma >= r.kopuk) Koparacak(d, d.tanim.tur == ParcaTuru.Ayna ? 0.03f : Random.Range(0.06f, 0.4f), savrulma);
                }
                if (d.tanim.cam >= 0 && siddet > 0.2f) CamlariYipra(d, siddet, Uzaklik);
            }
            TekerleriYipra(siddet, yer, kenar);
            if (yer.z - govde.center.z > govde.extents.z * 0.5f) fizik.MotorSagligi = Mathf.Max(0.35f, fizik.MotorSagligi - Mathf.Max(0f, siddet - 0.3f) * 0.075f);
            if (siddet > 0.25f && Enkaz.Instance != null) Enkaz.Instance.SacSac(transform.TransformPoint(yer), transform.TransformDirection(yon), fizik.Govde.linearVelocity * 0.5f, Mathf.InverseLerp(0.25f, 1f, siddet));
            if (siddet > 0.35f) AracDunya.Instance.Efekt.Toz(transform.TransformPoint(yer), fizik.Govde.linearVelocity, siddet);
            enabled = true;
        }

        void Koparacak(Durum d, float sure, Vector3 savrulma)
        {
            d.kopacak = true;
            d.kopmaSaati = Time.time + sure;
            d.savrulma = savrulma;
            kopacak++;
        }

        void Gevset(Durum d, Vector3 darbe, float siddet)
        {
            d.hal = Hal.Gevsek;
            gevsek++;
            d.aci = 0f;
            d.hiz = d.acan * Mathf.Lerp(30f, d.tanim.tur == ParcaTuru.Kapi ? 180f : 380f, siddet);
            if (d.tanim.tur == ParcaTuru.Kapi) KapiylaGidenler(d);
            if (d.tanim.tur != ParcaTuru.Tampon) return;
            // tampon vurulan ucundan sarkar, öteki ucundan tutunur
            var tutan = darbe.x > 0f ? -1f : 1f;
            d.mil = d.icKutu.center + Vector3.right * (tutan * d.icKutu.extents.x * 0.85f);
            d.kol = Vector3.right * (-tutan * 0.7f);
            d.acan = tutan;
        }

        /// <summary>Kapı yerinden oynayınca köşesindeki ayna düşer, üstündeki yazı (taksi, güvenlik) dökülür.</summary>
        void KapiylaGidenler(Durum kapi)
        {
            foreach (var d in durumlar)
            {
                if (d.tanim.tur == ParcaTuru.Ayna && d.hal == Hal.Saglam && !d.kopacak && d.yer.x * kapi.kutu.center.x > 0f && Mathf.Abs(d.yer.z - kapi.yer.z) < 0.4f) Koparacak(d, 0.05f, Vector3.zero);
                if (d.t.name != "Ek") continue;
                var m = ezilme.Kopya(d.ez);
                var alan = kapi.kutu;
                alan.Expand(new Vector3(0.12f, 0.05f, 0.05f));
                m.GetVertices(koseler);
                for (var alt = 0; alt < m.subMeshCount; alt++)
                {
                    m.GetTriangles(ucgenler, alt);
                    for (var i = ucgenler.Count - 3; i >= 0; i -= 3)
                        if (alan.Contains((koseler[ucgenler[i]] + koseler[ucgenler[i + 1]] + koseler[ucgenler[i + 2]]) / 3f)) ucgenler.RemoveRange(i, 3);
                    m.SetTriangles(ucgenler, alt, false);
                }
            }
        }

        /// <summary>Uzaktan sağlam görünmesin diye ezilen araç, seçilemeyecek kadar uzaklaşana dek yakın modelle çizilir.</summary>
        void HasarliGorun()
        {
            if (hasarli) return;
            hasarli = true;
            if (lod == null || orta == null) return;
            if (saglamLod == null)
            {
                saglamLod = lod.GetLODs();
                var yakin = saglamLod[0];
                yakin.screenRelativeTransitionHeight = saglamLod[1].screenRelativeTransitionHeight * 0.5f;   // 60 m yerine 120 m
                hasarliLod = new[] { yakin, saglamLod[2] };
            }
            orta.enabled = false;
            lod.SetLODs(hasarliLod);
        }

        // ------------------------------------------------------------ mermi
        sealed class Ag { public Vector3[] v; public int[][] t; }
        static readonly Dictionary<Mesh, Ag> aglar = new();

        static Ag AgOku(Mesh m)
        {
            var a = new Ag { v = m.vertices, t = new int[m.subMeshCount][] };
            for (var s = 0; s < a.t.Length; s++) a.t[s] = m.GetTriangles(s);
            return a;
        }

        static Ag AgAl(Durum d)
        {
            var m = d.tanim.gorsel.sharedMesh;
            if (m == d.asil)
            {
                d.kopya = null;
                d.kopyaAgi = null;
                return aglar.TryGetValue(m, out var a) ? a : aglar[m] = AgOku(m);
            }
            if (d.kopya == null || d.kopyaAgi != m) (d.kopya, d.kopyaAgi, d.kopyaSaati) = (AgOku(m), m, Time.time);
            else if (Time.time > d.kopyaSaati + 1.5f) (d.kopya.v, d.kopyaSaati) = (m.vertices, Time.time);   // ezildikçe köşeler kayar
            return d.kopya;
        }

        /// <summary>
        /// Mermiyi aracın çizilen yüzeyinde bulur ve işler: cam ilk mermide çatlar, ikincide dökülür; sac hafifçe göçer.
        /// Çarpışma kutusu gövdeden taşkın olduğu için iz doğrudan ona konursa havada dururdu. Yüzeyi ıskalarsa false.
        /// </summary>
        public bool Kursun(Vector3 yer, Vector3 yon, out Vector3 nokta, out Vector3 normal, out Transform parca, out bool cam, out bool kirildi)
        {
            Hazirla();
            nokta = yer; normal = -yon; parca = transform; cam = kirildi = false;
            Durum bulunan = null;
            var en = 3.2f; var bas = yer - yon * 0.6f; var ucgen = 0;
            foreach (var d in durumlar)
            {
                if (d.hal == Hal.Kopuk) continue;
                Vector3 o = d.t.InverseTransformPoint(bas), r = d.t.InverseTransformDirection(yon);
                if (!d.icKutu.IntersectRay(new Ray(o, r), out var uk) && !d.icKutu.Contains(o) || uk > en) continue;
                var a = AgAl(d);
                for (var s = 0; s < a.t.Length; s++)
                {
                    var t = a.t[s];
                    var camMi = s == d.tanim.cam;
                    for (var i = 0; i < t.Length; i += 3)
                    {
                        Vector3 p0 = a.v[t[i]], e1 = a.v[t[i + 1]] - p0, e2 = a.v[t[i + 2]] - p0, h = Vector3.Cross(r, e2);
                        var b = Vector3.Dot(e1, h);
                        if (b > -1e-9f && b < 1e-9f) continue;
                        var f = 1f / b; var w = o - p0; var u = f * Vector3.Dot(w, h);
                        if (u < 0f || u > 1f) continue;
                        var q = Vector3.Cross(w, e1); var k = f * Vector3.Dot(r, q);
                        if (k < 0f || u + k > 1f) continue;
                        var uz = f * Vector3.Dot(e2, q);
                        if (uz <= 0f || uz >= en) continue;
                        if (camMi && KirikMi(d, t[i])) continue;   // dökülmüş camdan mermi geçer
                        en = uz; bulunan = d; cam = camMi; ucgen = t[i];
                        nokta = d.t.TransformPoint(o + r * uz);
                        normal = d.t.TransformDirection(Vector3.Cross(e1, e2)).normalized;
                    }
                }
            }
            if (bulunan == null) return false;
            if (Vector3.Dot(normal, yon) > 0f) normal = -normal;
            parca = bulunan.t;
            HasarliGorun();
            if (cam)
            {
                CamHazirla(bulunan);
                for (var i = 0; i < bulunan.camlar.Length; i++)
                {
                    if (Array.IndexOf(bulunan.camlar[i].ucgen, ucgen) < 0) continue;
                    bulunan.camAsinma[i] += CamDirenci * 0.55f;
                    if (bulunan.camAsinma[i] < CamDirenci) break;
                    CamDok(bulunan, i, 0.8f);
                    CamSil(bulunan);
                    kirildi = true;
                    foreach (Transform c in bulunan.t) if (c.name == "İz" && (c.position - nokta).sqrMagnitude < 2.2f) c.gameObject.SetActive(false);
                    break;
                }
                return true;
            }
            ezilme.Ez(new Ezik { yer = transform.InverseTransformPoint(nokta), yon = transform.InverseTransformDirection(yon), siddet = 0.055f, tohum = Random.value * 90f });
            ezilme.Basla();
            enabled = true;
            return true;
        }

        static bool KirikMi(Durum d, int kose)
        {
            if (d.camlar == null) return false;
            for (var i = 0; i < d.camlar.Length; i++) if (d.camAsinma[i] >= CamDirenci && Array.IndexOf(d.camlar[i].ucgen, kose) >= 0) return true;
            return false;
        }

        // ------------------------------------------------------------ cam
        void CamlariYipra(Durum d, float siddet, Func<Bounds, float> uzaklik)
        {
            CamHazirla(d);
            var kirildi = false;
            for (var i = 0; i < d.camlar.Length; i++)
            {
                if (d.camAsinma[i] >= CamDirenci) continue;
                var b = d.camlar[i].kutu;
                b.center += d.yer;
                d.camAsinma[i] += siddet * Mathf.Clamp01(1f - uzaklik(b) / Mathf.Lerp(2.2f, 3.7f, siddet));
                if (d.camAsinma[i] < CamDirenci) continue;
                CamDok(d, i, 1f);
                kirildi = true;
            }
            if (kirildi) CamSil(d);
        }

        static void CamHazirla(Durum d)
        {
            if (d.camlar != null) return;
            var m = d.ez.Sik;
            if (!panolar.TryGetValue(m, out d.camlar)) panolar[m] = d.camlar = Panolar(m, d.tanim.cam);
            d.camAsinma = new float[d.camlar.Length];
        }

        void CamDok(Durum d, int i, float guc)
        {
            KirikCam++;
            if (Enkaz.Instance == null) return;
            var b = d.camlar[i].kutu;
            var yari = b.extents;
            var yerel = b.center + d.yer;
            Vector3 en, yukari, disari;
            if (yari.x < yari.z) { disari = Vector3.right * Mathf.Sign(yerel.x); en = Vector3.forward * yari.z; yukari = Vector3.up * yari.y - disari * yari.x; }
            else { disari = Vector3.forward * Mathf.Sign(yerel.z - govde.center.z); en = Vector3.right * yari.x; yukari = Vector3.up * yari.y - disari * yari.z; }
            Enkaz.Instance.CamSac(d.t.TransformPoint(b.center), transform.TransformDirection(disari), transform.TransformDirection(en), transform.TransformDirection(yukari), fizik.Govde.linearVelocity, guc);
        }

        /// <summary>Kırılan camların üçgenlerini mesh kopyasından çıkarır.</summary>
        void CamSil(Durum d)
        {
            ucgenler.Clear();
            for (var i = 0; i < d.camlar.Length; i++) if (d.camAsinma[i] < CamDirenci) ucgenler.AddRange(d.camlar[i].ucgen);
            ezilme.Kopya(d.ez).SetTriangles(ucgenler, d.tanim.cam, false);
        }

        /// <summary>Cam alt mesh'ini birbirine değmeyen camlara ayırır. Her model için bir kez hesaplanır.</summary>
        static Pano[] Panolar(Mesh m, int alt)
        {
            m.GetVertices(koseler);
            var t = m.GetTriangles(alt);
            var ust = new Dictionary<Vector3Int, Vector3Int>();
            Vector3Int Bul(Vector3Int a) { while (ust[a] != a) a = ust[a] = ust[ust[a]]; return a; }
            Vector3Int Yer(int i) { var v = koseler[t[i]] * 500f; var k = Vector3Int.RoundToInt(v); ust.TryAdd(k, k); return k; }
            for (var i = 0; i < t.Length; i += 3)
            {
                var a = Bul(Yer(i));
                ust[Bul(Yer(i + 1))] = a;
                ust[Bul(Yer(i + 2))] = Bul(a);
            }
            var gruplar = new Dictionary<Vector3Int, List<int>>();
            for (var i = 0; i < t.Length; i += 3)
            {
                var a = Bul(Yer(i));
                if (!gruplar.TryGetValue(a, out var g)) gruplar[a] = g = new List<int>();
                g.Add(t[i]);
                g.Add(t[i + 1]);
                g.Add(t[i + 2]);
            }
            var son = new List<Pano>();
            foreach (var g in gruplar.Values)
            {
                var b = new Bounds(koseler[g[0]], Vector3.zero);
                foreach (var i in g) b.Encapsulate(koseler[i]);
                son.Add(new Pano { ucgen = g.ToArray(), kutu = b });
            }
            return son.ToArray();
        }

        // ------------------------------------------------------------ teker
        void TekerleriYipra(float siddet, Vector3 yer, Vector3 kenar)
        {
            if (siddet < 0.45f) return;
            var menzil = Mathf.Lerp(0.9f, 1.9f, siddet) * olcu.olcek;
            var guc = Mathf.Clamp01((siddet - 0.4f) / 0.45f);
            int en = -1;
            for (var i = 0; i < tekerler.Length; i++)
            {
                if (fizik.TekerKopuk(i)) continue;
                var m = fizik.Tekerler[i].nokta;
                var u = Mathf.Min(Vector3.Distance(m, yer), Vector3.Distance(m, yer + kenar), Vector3.Distance(m, yer - kenar));
                var yakin = Mathf.Clamp01(1f - u / menzil);
                if (yakin <= 0f) continue;
                tekerAsinma[i] += yakin * guc * 1.3f * Random.Range(0.85f, 1.15f);
                fizik.TekerYamult(i, tekerAsinma[i]);
                var kopar = tekerAsinma[i] >= 1.15f;   // ilk sert kazada yamulur, ikincisinde kopar
                if (kopar && (en < 0 || tekerAsinma[i] > tekerAsinma[en])) en = i;   // bir çarpmada en çok bir teker kopar
            }
            if (en >= 0) TekerKopar(en, fizik.Govde.linearVelocity * 0.8f + transform.right * (Mathf.Sign(fizik.Tekerler[en].nokta.x) * 3f) + Vector3.up * 2.5f);
        }

        void TekerKopar(int i, Vector3 hiz)
        {
            fizik.TekerKopar(i);
            var r = tekerler[i];
            r.enabled = false;
            if (Enkaz.Instance == null) return;
            var m = r.GetComponent<MeshFilter>().sharedMesh;
            Enkaz.Instance.Birak(m, null, r.sharedMaterials, r.transform.position, r.transform.rotation, m.bounds, hiz, transform.right * (hiz.magnitude / fizik.Yaricap * 0.6f) + Random.insideUnitSphere * 3f, 18f * olcu.olcek, true, fizik.Govde);
        }

        // ------------------------------------------------------------ kopma
        void Kopar(Durum d, Vector3 hiz, Vector3 donus)
        {
            if (d.hal == Hal.Gevsek) gevsek--;
            if (d.kopacak) { d.kopacak = false; kopacak--; }
            var saglamdi = d.hal == Hal.Saglam;
            d.hal = Hal.Kopuk;
            if (saglamdi && d.tanim.tur == ParcaTuru.Kapi) KapiylaGidenler(d);
            KopukParca++;
            d.t.GetPositionAndRotation(out var yer, out var yon);
            var kopya = ezilme.Ayir(d.ez);
            d.ciz.enabled = false;
            var m = kopya != null ? kopya : d.tanim.gorsel.sharedMesh;
            if (Enkaz.Instance == null) { if (kopya != null) Destroy(kopya); return; }
            var kutu = kopya != null ? Enkaz.Kutu(kopya, d.tanim.tur == ParcaTuru.Kapi ? 0.6f : 100f) : d.icKutu;
            Enkaz.Instance.Birak(m, kopya, d.ciz.sharedMaterials, yer, yon, kutu, hiz, donus, Direncler[d.tanim.tur].kutle * olcu.olcek, false, fizik.Govde);
        }

        /// <summary>Can bitince: kalan camlar dökülür, kalan parçalardan birkaçı ve bir teker savrulur.</summary>
        public void Patla()
        {
            Hazirla();
            HasarliGorun();
            var g = fizik.Govde;
            var merkez = transform.TransformPoint(govde.center);
            foreach (var d in durumlar)
            {
                if (d.hal == Hal.Kopuk || d.tanim.cam < 0) continue;
                CamHazirla(d);
                var kirildi = false;
                for (var i = 0; i < d.camlar.Length; i++)
                {
                    if (d.camAsinma[i] >= CamDirenci) continue;
                    d.camAsinma[i] = CamDirenci;
                    CamDok(d, i, 2.2f);
                    kirildi = true;
                }
                if (kirildi) CamSil(d);
            }
            Vector3 Savur(Vector3 yer) => g.linearVelocity * 0.5f + (yer - merkez).normalized * Random.Range(4f, 8f) + Vector3.up * Random.Range(5f, 9f);
            var hak = PatlamaParcasi;
            var bas = Random.Range(0, Mathf.Max(1, durumlar.Length));
            for (var i = 0; i < durumlar.Length && hak > 0; i++)
            {
                var d = durumlar[(bas + i) % durumlar.Length];
                if (d.hal == Hal.Kopuk || !Direncler.ContainsKey(d.tanim.tur)) continue;
                hak--;
                Kopar(d, Savur(transform.TransformPoint(d.kutu.center)), Random.insideUnitSphere * 12f);
            }
            var t = Random.Range(0, tekerler.Length);
            if (!fizik.TekerKopuk(t)) TekerKopar(t, Savur(tekerler[t].transform.position));
            if (Enkaz.Instance != null) Enkaz.Instance.SacSac(merkez, Vector3.up, g.linearVelocity * 0.5f, 1f);
            enabled = true;
        }

        // ------------------------------------------------------------ her kare (yalnızca hasarlı araçta)
        void FixedUpdate()
        {
            if (gevsek == 0 || fizik.Govde.IsSleeping()) return;
            // Gevşek parça aracın ivmesiyle savrulur, hızla giderken kaput rüzgârla kalkar
            var dt = Time.fixedDeltaTime;
            var g = fizik.Govde;
            var hiz = g.linearVelocity;
            ivme = Vector3.Lerp(ivme, (hiz - oncekiHiz) / dt, 1f - Mathf.Exp(-dt * 12f));
            oncekiHiz = hiz;
            var cekim = transform.InverseTransformDirection(Vector3.down * 11f - Vector3.ClampMagnitude(ivme, 60f) * 0.8f);
            var donus = transform.InverseTransformDirection(g.angularVelocity);
            foreach (var d in durumlar)
            {
                if (d.hal != Hal.Gevsek) continue;
                var tampon = d.tanim.tur == ParcaTuru.Tampon;
                var kol = Quaternion.AngleAxis(d.aci, d.eksen) * d.kol;
                var tork = Vector3.Dot(Vector3.Cross(kol, cekim), d.eksen) / Mathf.Max(0.3f, kol.sqrMagnitude);
                if (d.tanim.tur == ParcaTuru.Kaput) tork += d.acan * Mathf.Clamp01((fizik.Hiz - 9f) / 16f) * (d.aci * d.acan > 2f ? 46f : 15f);
                tork -= Vector3.Dot(donus, d.eksen) * 1.5f;
                if (tampon) tork -= d.aci * 0.9f;
                else if (d.tanim.tur == ParcaTuru.Kaput && d.aci * d.acan > 35f && fizik.Hiz > 14f && !d.kopacak && (d.asinma += dt * 0.07f) >= Direncler[ParcaTuru.Kaput].kopuk) Koparacak(d, 0f, Vector3.zero);   // rüzgâr söker
                d.hiz = (d.hiz + tork * Mathf.Rad2Deg * dt) * Mathf.Exp(-dt * (tampon ? 3.5f : 1.1f));
                d.aci += d.hiz * dt;
                var acik = d.aci * d.acan;
                if (acik >= 0f && acik <= d.enCok) continue;
                d.aci = d.acan * Mathf.Clamp(acik, 0f, d.enCok);
                Tikirda(d, Mathf.Abs(d.hiz));
                d.hiz *= -0.32f;
            }
            Surt(dt);
        }

        /// <summary>Gevşek parça yerine çarptıkça ses verir ve yıpranır, sonunda kendiliğinden düşer.</summary>
        void Tikirda(Durum d, float hiz)
        {
            if (hiz < 90f) return;
            d.asinma += (hiz - 90f) * 0.00012f;
            if (Time.time > tikirtiSaati)
            {
                tikirtiSaati = Time.time + 0.14f;
                AracDunya.Instance.Ses.Carpma(d.t.position, Mathf.Clamp01(hiz / 900f) * 0.35f);
            }
            if (d.asinma >= Direncler[d.tanim.tur].kopuk && !d.kopacak) Koparacak(d, 0f, Vector3.zero);
        }

        /// <summary>Sarkan tampon yere sürter, kıvılcım çıkarır ve bir süre sonra kopar.</summary>
        void Surt(float dt)
        {
            var v = Mathf.Abs(fizik.Hiz);
            if (v < 5f || fizik.YerdekiTeker == 0) return;
            foreach (var d in durumlar)
            {
                if (d.hal != Hal.Gevsek || d.kopacak || d.tanim.tur != ParcaTuru.Tampon) continue;
                d.asinma += v * dt * 0.0012f;
                if (d.asinma >= Direncler[ParcaTuru.Tampon].kopuk) { Koparacak(d, 0f, Vector3.zero); continue; }
                if (Time.time < kivilcimSaati || KaosPlayer.Local == null) continue;
                kivilcimSaati = Time.time + Random.Range(0.04f, 0.12f);
                var uc = new Vector3(d.icKutu.center.x - d.acan * d.icKutu.extents.x * 0.9f, d.icKutu.min.y, d.icKutu.center.z);
                KaosPlayer.Local.Fx.Impact(d.t.TransformPoint(uc), (Vector3.up - transform.forward * Mathf.Sign(fizik.Hiz)).normalized, 3);
            }
        }

        void LateUpdate()
        {
            ezilme.Topla();
            if (kopacak > 0)
                foreach (var d in durumlar)
                {
                    if (!d.kopacak || Time.time < d.kopmaSaati) continue;
                    // Menteşesinden sallandığı hızla, aracın hızını taşıyarak ayrılır
                    var g = fizik.Govde;
                    var yer = d.t.TransformPoint(d.icKutu.center);
                    var disari = (yer - transform.TransformPoint(govde.center)).normalized;
                    var sallanma = transform.TransformDirection(d.eksen * (d.hiz * Mathf.Deg2Rad));
                    Kopar(d, g.GetPointVelocity(yer) + d.savrulma + Vector3.Cross(sallanma, yer - d.t.position) + disari * Random.Range(0.6f, 1.8f) + Vector3.up * Random.Range(1.2f, 2.6f), sallanma + g.angularVelocity + Random.insideUnitSphere * 3f);
                    AracDunya.Instance.Ses.Carpma(yer, 0.22f);
                }
            if (gevsek > 0 && !fizik.Govde.IsSleeping())
                foreach (var d in durumlar)
                {
                    if (d.hal != Hal.Gevsek) continue;
                    var donme = Quaternion.AngleAxis(d.aci, d.eksen);
                    d.t.SetLocalPositionAndRotation(d.yer + d.mil - donme * d.mil, donme);
                }
            if (gevsek == 0 && kopacak == 0 && !ezilme.Mesgul) enabled = false;
        }

        // ------------------------------------------------------------ onarım
        /// <summary>Aracı yeni gibi yapar: ezik, kırık cam, kopuk parça ve teker kalmaz. Havuzdan çıkan araçta çağrılır.</summary>
        public void Onar()
        {
            if (!hasarli)
            {
                if (durumlar == null) StartCoroutine(Isit());
                return;
            }
            hasarli = false;
            ezilme.Onar();
            foreach (var d in durumlar)
            {
                d.hal = Hal.Saglam;
                d.kopacak = false;
                d.asinma = d.aci = d.hiz = 0f;
                if (d.camAsinma != null) Array.Clear(d.camAsinma, 0, d.camAsinma.Length);
                d.mil = Vector3.zero;
                d.ciz.enabled = true;
                d.t.SetLocalPositionAndRotation(d.yer, Quaternion.identity);
                (d.kopya, d.kopyaAgi) = (null, null);
                foreach (Transform c in d.t) if (c.name == "İz") c.gameObject.SetActive(false);   // mermi delikleri ve çatlaklar
            }
            foreach (var r in tekerler) r.enabled = true;
            Array.Clear(tekerAsinma, 0, tekerAsinma.Length);
            kopacak = gevsek = KopukParca = KirikCam = 0;
            sonDarbe = sonSiddet = 0f;
            if (saglamLod != null) { orta.enabled = true; lod.SetLODs(saglamLod); }
            fizik.Onar();
            enabled = false;
        }

        /// <summary>Modelin ezilecek mesh'leri ilk çarpmada değil, araç dünyaya gelirken hazırlanır. Model başına bir kez iş yapar.</summary>
        IEnumerator Isit()
        {
            yield return null;
            Hazirla();
            foreach (var d in durumlar)
            {
                if (AracEzilme.Hazir(d.tanim.gorsel.sharedMesh)) continue;
                yield return null;
                if (hasarli) yield break;
                AracEzilme.Sik(d.tanim.gorsel.sharedMesh);
                if (d.tanim.cam >= 0) CamHazirla(d);
            }
        }

        void OnDestroy() => ezilme?.Dispose();
    }
}
