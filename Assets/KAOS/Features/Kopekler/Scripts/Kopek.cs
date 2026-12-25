using Kaos.Araclar;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Kaos.Kopekler
{
    /// <summary>
    /// Tek bir köpek. Aklı yalnızca odayı kuranda (tek başınayken bu bilgisayarda) çalışır: gezinir, gördüğü oyuncunun üstüne koşar,
    /// ölene kadar bırakmaz. Diğer bilgisayarlarda gelen yere yumuşakça taşınır. Çarpışma gövdesi yalnızca mermiyi durdurur.
    /// </summary>
    public class Kopek : MonoBehaviour
    {
        public enum Hal : byte { Sakin, Kovaliyor, Olu, Yok, Asili }

        const float YurumeHizi = 1.5f, KosmaHizi = 8.9f, AracHizi = 13f;
        const float KaraTutma = 0.8f, KaraDinlenme = 60f;
        const float Gorus = 40f, YakinGorus = 15f, SuruUzakligi = 28f;
        const float IsirmaMenzili = 1.55f, IsirmaArasi = 1.15f;
        const float YanAlan = 9f, EnYuksekBasamak = 0.65f, EnYuksekZiplama = 1.35f, Yaricap = 0.3f;
        /// <summary>Bundan uzaktaki av bu kadar süre görünmezse (arabayla kaçtı, yer altına indi) izi kaybolur.</summary>
        const float KayipUzakligi = 170f, KayipSuresi = 15f, UlasilmazSuresi = 30f;

        [SerializeField] KopekGovde govde;
        [SerializeField] Health can;
        [SerializeField] AudioSource agiz, hirilti;
        [SerializeField] AudioClip[] havlama;
        [SerializeField] AudioClip isirma, inleme;
        [SerializeField] Collider[] carpisma;
        [SerializeField, Tooltip("Kara köpek: iri ve tek başına. Tamponu yakalayınca aracı havaya savurur.")] bool kara;
        [SerializeField] float boy = 1f;

        static readonly float[] Acilar = { 0f, 28f, -28f, 55f, -55f, 85f, -85f, 120f, -120f, 160f };
        readonly RaycastHit[] vurus = new RaycastHit[16];

        Kopekler suru;
        Vector3 hedef, agYeri, agHizi, ziplaBas, ziplaSon;
        float ziplama = -1f, ziplaSaati;
        float asilmaSaati, bekle, havla, isirSaati, carpSaati, takilma, dolasma, kayip, ulasilmaz, yaraSaati = -9f, agYonu, agSaati, dusus;
        int izNo, taraf = 1;
        bool izde, bastir;

        public byte No { get; private set; }
        public Vector3 Yuva { get; private set; }
        public Hal Durum { get; private set; }
        public Av Avi { get; private set; }
        public Health Can => can;
        public bool Kara => kara;
        /// <summary>Kara köpek bir araç savurduktan sonra bir dakika kimseye dokunmaz.</summary>
        bool Dinleniyor => Time.time < dinlenSonu;
        float dinlenSonu;
        public float Olcek => transform.localScale.x;
        public Collider[] Carpisma => carpisma;
        public float Hiz { get; private set; }
        public byte IsirikSayisi { get; private set; }
        public float OlumSaati { get; private set; }
        public Vector3 Bas => transform.position + Vector3.up * 0.95f + transform.forward * 0.5f;
        public bool Canli => Durum is Hal.Sakin or Hal.Kovaliyor or Hal.Asili;
        /// <summary>Dişini geçirdiği (Asili) ya da tamponuna koştuğu araç ve tampondaki yeri.</summary>
        public Arac Tampon { get; private set; }
        public int Kanca { get; private set; }

        public void Kur(Kopekler suru, byte no, Vector3 yuva)
        {
            this.suru = suru;
            No = no;
            Yuva = yuva;
            can.Damaged += HasarAldi;
            can.Died += Ol;
            foreach (var c in carpisma) c.excludeLayers = ~0;   // kimseyi itmez, araba ona takılıp durmaz; ışınlar yine değer
            transform.localScale = Vector3.one * (kara ? boy : Mathf.Lerp(0.94f, 1.1f, Mathf.Repeat(no * 0.37f, 1f)));
            hirilti.time = Mathf.Repeat(no * 0.71f, 2.5f);
            hirilti.pitch = agiz.pitch = kara ? 0.66f : Mathf.Lerp(1.08f, 0.9f, Mathf.Repeat(no * 0.37f, 1f));
            Dogur();
        }

        /// <summary>Yuvasında sağlam olarak yeniden başlar.</summary>
        public void Dogur()
        {
            transform.SetPositionAndRotation(Yuva, Quaternion.Euler(0f, Random.value * 360f, 0f));
            agYeri = Yuva;
            agHizi = Vector3.zero;
            hedef = Yuva;
            bekle = Time.time + Random.value * 5f;
            Hiz = 0f;
            Avi = null;
            bastir = true;
            can.ResetHealth();
            bastir = false;
            govde.Diril();
            Gecis(Hal.Sakin);
        }

        void Gecis(Hal yeni)
        {
            if (yeni is not (Hal.Kovaliyor or Hal.Asili)) Tampon = null;
            if (ziplama >= 0f && yeni != Hal.Kovaliyor) { ziplama = -1f; if (ZeminBul(transform.position + Vector3.up * 0.3f, 5f, out var z)) transform.position = z.point; }
            Durum = yeni;
            var gorunur = yeni != Hal.Yok;
            if (gameObject.activeSelf != gorunur) gameObject.SetActive(gorunur);
            foreach (var c in carpisma) c.enabled = Canli;
        }

        // ------------------------------------------------------------ hasar ve ölüm
        void HasarAldi(float miktar, GameObject kaynak)
        {
            if (bastir) return;
            yaraSaati = Time.time;
            var ben = KaosPlayer.Local != null && kaynak == KaosPlayer.Local.gameObject;
            if (!suru.Patron)
            {
                if (ben) suru.HasarBildir(this, miktar);
                return;
            }
            if (ben) Saldir(suru.BenimAvim);
        }

        /// <summary>Odadaki başka bir oyuncu vurdu.</summary>
        public void UzaktanVuruldu(Av vuran, float miktar)
        {
            if (!Canli) return;
            can.TakeDamage(miktar);
            if (Canli && vuran != null) Saldir(vuran);
        }

        void Ol()
        {
            if (!Canli) return;
            OlumSaati = Time.time;
            Avi = null;
            Hiz = 0f;
            Gecis(Hal.Olu);
            govde.Ol(No % 2 == 0 ? 1f : -1f);
            hirilti.Stop();
            agiz.Stop();
            agiz.PlayOneShot(inleme, 0.9f);
        }

        public void Kaldir() => Gecis(Hal.Yok);

        // ------------------------------------------------------------ akıl (yalnızca patron)
        /// <summary>Saniyede birkaç kez: kimi görüyor?</summary>
        public void Dusun()
        {
            if (Durum == Hal.Sakin)
            {
                foreach (var a in suru.Avlar.Values)
                    if (Goruyor(a)) { Saldir(a); return; }
                return;
            }
            if (Durum == Hal.Asili)
            {
                // yalnızca ölünce, araç yanınca ya da ortada kimse kalmayınca bırakır
                if (!KopekTamponu.Tutunur(Tampon)) TamponuBirak();
                else if (!suru.Yakin(transform.position, KayipUzakligi)) Birak();
                return;
            }
            if (Durum != Hal.Kovaliyor) return;
            if (Avi.Isinlandi || !suru.Avlar.ContainsKey(Avi.Kimlik)) { Birak(); return; }
            // daha yakına gelen başka birine dönebilir
            foreach (var a in suru.Avlar.Values)
                if (a != Avi && (a.Yer - transform.position).sqrMagnitude < (Avi.Yer - transform.position).sqrMagnitude * 0.3f && Goruyor(a)) { Avi = a; izde = false; kayip = 0f; }
            Avi.Goruldu = Acik(Bas, Avi);
        }

        bool Goruyor(Av a)
        {
            var fark = a.Yer - transform.position;
            var uzak = fark.magnitude;
            if (uzak > Gorus || Kopekler.YerAlti(a.Yer) || a.Isinlandi) return false;
            if (uzak > YakinGorus && Vector3.Dot(transform.forward, fark / uzak) < -0.1f) return false;
            return Acik(Bas, a);
        }

        /// <summary>Arada duvar yok mu? Avın aracı ve canlılar engel sayılmaz.</summary>
        bool Acik(Vector3 bas, Av a)
        {
            var yon = a.Goz - bas;
            var uzak = yon.magnitude;
            if (uzak < 0.5f) return true;
            var n = Physics.RaycastNonAlloc(bas, yon / uzak, vurus, uzak - 0.3f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++) if (Engel(vurus[i].collider, a)) return false;
            return true;
        }

        bool Engel(Collider c, Av a)
        {
            if (c is CharacterController || suru.KopekMi(c)) return false;
            var g = c.attachedRigidbody;
            if (g == null) return true;
            // hafif eşyaları devirip geçer, avının aracına dayanır
            return g.mass > 60f && (a == null || a.Arac == null || g != a.Arac.Fizik.Govde) && !g.TryGetComponent<Online.UzakOyuncu>(out _);
        }

        public void Saldir(Av a, bool haber = true)
        {
            if (!Canli || a == null || Dinleniyor || Durum is Hal.Kovaliyor or Hal.Asili) return;
            Avi = a;
            a.Goruldu = true;
            izde = false;
            takilma = dolasma = kayip = ulasilmaz = 0f;
            havla = 0f;
            Gecis(Hal.Kovaliyor);
            if (!haber) return;
            foreach (var k in suru.Hepsi)
                if (k != this && k.Durum == Hal.Sakin && (k.transform.position - transform.position).sqrMagnitude < SuruUzakligi * SuruUzakligi) k.Saldir(a, false);
        }

        public void Birak()
        {
            Avi = null;
            hedef = Yuva;
            bekle = 0f;
            if (Durum is Hal.Kovaliyor or Hal.Asili) Gecis(Hal.Sakin);
        }

        /// <summary>Dişi tampondan kaydı ya da araç bitti: yeniden kovalar.</summary>
        public void TamponuBirak()
        {
            if (Durum != Hal.Asili) return;
            Tampon = null;
            isirSaati = Time.time + 1.2f;
            if (Avi == null || !suru.Avlar.ContainsKey(Avi.Kimlik)) { Birak(); return; }
            izde = false;
            takilma = dolasma = kayip = ulasilmaz = 0f;
            Gecis(Hal.Kovaliyor);
        }

        /// <summary>Tampona asılı köpek araçla birlikte gider: ağızı tamponda, ayakları yerde. Her bilgisayarda aynı çalışır.</summary>
        public void TampondaDur(float dt)
        {
            if (Tampon == null) return;
            var t = Tampon.transform;
            var ileri = Yatay(t.forward).normalized;
            transform.position = Vector3.Lerp(transform.position, KopekTamponu.Yer(Tampon, Kanca, Olcek), 1f - Mathf.Exp(-30f * dt));
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(ileri), 1f - Mathf.Exp(-14f * dt));
            Hiz = Tampon.Fizik != null ? Vector3.Dot(Tampon.Fizik.Govde.linearVelocity, ileri) : 0f;
            Yereotur(dt);
        }

        public void Yurut(float dt)
        {
            if (Durum == Hal.Kovaliyor) Kovala(dt);
            else if (Durum == Hal.Asili)
            {
                TampondaDur(dt);
                if (kara && Time.time > asilmaSaati + KaraTutma) Firlat();
            }
            else if (Durum == Hal.Sakin) Gezin(dt);
        }

        void Gezin(float dt)
        {
            var fark = Yatay(hedef - transform.position);
            var uzak = fark.magnitude;
            if (Time.time < bekle || uzak < 0.6f)
            {
                Hiz = 0f;
                govde.Kokluyor = Time.time < bekle && Mathf.Repeat(bekle * 0.37f, 1f) < 0.45f;
                if (Time.time < bekle) return;
                bekle = Time.time + Random.Range(2.5f, 8f);
                var c = Random.insideUnitCircle * YanAlan;
                hedef = Yuva + new Vector3(c.x, 0f, c.y);
                return;
            }
            govde.Kokluyor = false;
            var hizi = uzak > 25f ? 5f : YurumeHizi;   // kovalamacadan yuvasına tırısla döner
            if (Ilerle(fark / uzak, hizi, 3.5f, dt) > hizi * 0.4f) { takilma = 0f; return; }
            takilma += dt;
            if (takilma < 1.5f) return;
            takilma = 0f;
            if (uzak > 25f && !suru.Goren(transform.position) && !suru.Goren(Yuva)) { transform.position = Yuva; hedef = Yuva; }
            else if (uzak > 25f) hedef = Yuva + Quaternion.Euler(0f, Random.value * 360f, 0f) * Vector3.forward * 4f;
            else hedef = transform.position;
        }

        void Kovala(float dt)
        {
            if (ziplama >= 0f) { Zipla(dt); return; }
            var fark = Avi.Yer - transform.position;
            var araba = Avi.Arac != null;
            if (araba ? TamponaKos(dt) : Tampon != null) { if (araba) return; Tampon = null; }
            var duz = Yatay(araba ? Avi.AracYuzeyi(transform.position) - transform.position : fark);   // arabada en yakın kaporta
            var uzak = duz.magnitude;
            const float menzil = IsirmaMenzili;

            // iz kaybı: yalnızca arabayla uzaklaşan ya da yer altına inen kurtulur
            kayip = uzak > KayipUzakligi && !Avi.Goruldu ? kayip + dt : 0f;
            ulasilmaz = Kopekler.YerAlti(Avi.Yer) ? ulasilmaz + dt : 0f;
            if (kayip > KayipSuresi || ulasilmaz > UlasilmazSuresi) { Birak(); return; }

            // durana sürü hâlinde çullanırken çevresini sararlar
            var sar = !araba && !izde && uzak < 5f && Avi.Hiz.sqrMagnitude < 9f && Avi.Goruldu;
            var yan = sar ? Quaternion.Euler(0f, No * 97f, 0f) * Vector3.forward * 1.15f : Vector3.zero;
            var yetisti = sar ? Yatay(Avi.Yer + yan - transform.position).sqrMagnitude < 0.12f : uzak < menzil * 0.8f && (araba || Mathf.Abs(fark.y) < 1.5f);
            Vector3 gidis;
            if (Avi.Goruldu && !izde) gidis = Yatay((araba ? transform.position + duz : Avi.Yer) + Avi.Hiz * Mathf.Min(uzak / KosmaHizi, 0.6f) + yan - transform.position);
            else gidis = IzSur(dt);
            var hizi = araba ? (kara ? AracHizi * 1.35f : AracHizi) : KosmaHizi;
            var gitti = 0f;
            if (yetisti || gidis.sqrMagnitude < 0.04f)
            {
                Hiz = 0f;
                Don(duz, 9f, dt);
                Yereotur(dt);
            }
            else
            {
                if (Time.time > ziplaSaati && !Bos(gidis.normalized, 1.3f))
                {
                    ziplaSaati = Time.time + 0.25f;
                    if (ZiplayacakYer(gidis.normalized)) return;
                }
                gitti = Ilerle(gidis.normalized, sar ? 4.5f : hizi, 9f, dt);
                if (sar && uzak < menzil) Don(duz, 14f, dt);   // yüzü hep avında
            }

            // duvara dayandı: avın geçtiği yoldan gider, o da olmazsa kimsenin görmediği bir yerden devam eder
            takilma = !yetisti && uzak > menzil && gitti < hizi * 0.35f ? takilma + dt : Mathf.Max(0f, takilma - dt * 2f);
            if (takilma > 0.7f && !izde) { izde = true; izNo = IzeGir(); takilma = 0f; }
            dolasma = izde || !Avi.Goruldu ? dolasma + dt : 0f;
            if ((takilma > 3f || dolasma > 25f) && uzak > 14f && KestirmeBul()) { takilma = dolasma = 0f; izde = false; }

            if (!(kara && araba) && uzak < menzil && Mathf.Abs(fark.y) < 1.5f && Time.time > isirSaati && Vector3.Dot(transform.forward, duz.normalized) > 0.5f)
            {
                isirSaati = Time.time + IsirmaArasi + Random.value * 0.2f;
                Isir();
                suru.Isirdi(this, Avi, araba);
            }
        }

        /// <summary>Kara köpek: ağzındaki aracı havaya atar, sonra yuvasına döner ve bir dakika kimseye saldırmaz.</summary>
        void Firlat()
        {
            var arac = Tampon;
            if (!KopekTamponu.Tutunur(arac)) { TamponuBirak(); return; }
            suru.Firlat(this, arac);
            Tampon = null;
            Birak();
        }

        public void SavurGoster()
        {
            dinlenSonu = Time.time + KaraDinlenme;   // herkeste: odayı kuran değişse de süre sürer
            govde.Savur();
            agiz.PlayOneShot(havlama[0], 1f);
        }

        /// <summary>Tamponda boş yer varsa arkaya dolanır ve dişini geçirir. Yer yoksa ya da araç çok hızlıysa false: kaportayı ısırır.</summary>
        bool TamponaKos(float dt)
        {
            var arac = Avi.Arac;
            if (!Avi.Goruldu || izde || Time.time < isirSaati || !KopekTamponu.Tutunur(arac)) { Tampon = null; return false; }
            var hiz = arac.Fizik.Govde.linearVelocity;
            if (Tampon != arac)
            {
                Tampon = null;
                if ((arac.transform.position - transform.position).sqrMagnitude > 18f * 18f) return false;
                var yer = suru.BosKanca(arac, transform.position);
                if (yer < 0) return false;
                Tampon = arac;
                Kanca = yer;
            }
            var hedefYer = KopekTamponu.Yer(arac, Kanca, Olcek);
            var fark = Yatay(hedefYer - transform.position);
            if (fark.sqrMagnitude < 0.75f && Mathf.Abs(hedefYer.y - transform.position.y) < 1.4f)
            {
                if (hiz.magnitude > KopekTamponu.EnCokTutmaHizi * (kara ? 1.7f : 1f)) { Tampon = null; return false; }
                takilma = 0f;
                Isir();
                if (!kara) suru.Isirdi(this, Avi, true);
                asilmaSaati = Time.time;
                Gecis(Hal.Asili);
                return true;
            }
            var gidis = Yatay(KopekTamponu.Yol(arac, Kanca, transform.position, Olcek) + hiz * 0.25f - transform.position);
            var gitti = Ilerle(gidis.normalized, Mathf.Min(kara ? AracHizi * 1.35f : AracHizi, 5f + fark.magnitude * 3f + hiz.magnitude), 12f, dt);
            takilma = gitti < 1.5f ? takilma + dt : 0f;
            if (takilma < 1.2f) return true;
            takilma = 0f;                            // arkası duvara dayalı: şimdilik yandan ısırır
            isirSaati = Time.time + 1f;
            Tampon = null;
            return false;
        }

        /// <summary>Oraya düz yürüyerek varılır mı? Arada diz boyundan yüksek engel ve büyük kot farkı olmamalı.</summary>
        bool YuruyusAcik(Vector3 yer)
        {
            var bas = transform.position + Vector3.up * (EnYuksekBasamak + Yaricap);
            var yon = yer + Vector3.up * (EnYuksekBasamak + Yaricap) - bas;
            var uzak = yon.magnitude;
            if (uzak < 0.1f) return true;
            if (Mathf.Abs(yon.y) > 0.5f + uzak * 0.3f) return false;
            var n = Physics.SphereCastNonAlloc(bas, Yaricap * 0.8f, yon / uzak, vurus, uzak, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++) if (vurus[i].normal.y < 0.6f && Engel(vurus[i].collider, Avi)) return false;
            return true;
        }

        /// <summary>İzin, yürüyerek varılabilen en yakın noktası. Korkuluğun öte yanındaki yakın nokta işe yaramaz.</summary>
        int IzeGir()
        {
            var en = -1;
            var uzak = 45f * 45f;
            for (var i = Avi.IzSonu; i >= Avi.IzBasi; i--)
            {
                var u = (Avi.Iz(i) - transform.position).sqrMagnitude;
                if (u >= uzak - 1f || !YuruyusAcik(Avi.Iz(i))) continue;
                uzak = u;
                en = i;
            }
            return en >= 0 ? en : Avi.EnYakinIz(transform.position);
        }

        /// <summary>Av görünmüyor ya da araya duvar girdi: onun bastığı noktaları sırayla izler.</summary>
        Vector3 IzSur(float dt)
        {
            if (!izde) { izde = true; izNo = IzeGir(); }
            if (izNo < Avi.IzBasi) izNo = Avi.IzBasi;
            var fark = Avi.Iz(izNo) - transform.position;
            while (Yatay(fark).sqrMagnitude < 1f && izNo < Avi.IzSonu) fark = Avi.Iz(++izNo) - transform.position;
            if (Avi.Goruldu && Avi.IzSonu - izNo < 2 && Yatay(fark).sqrMagnitude < 4f) izde = false;                              // yetişti
            else if (Avi.Goruldu && YuruyusAcik(Avi.Yer)) { izde = false; dolasma = 0f; }   // görmek yetmez, arada korkuluk olabilir
            return Yatay(fark);
        }

        /// <summary>Çok takılınca izin, hiçbir oyuncunun görmediği bir noktasına geçer.</summary>
        bool KestirmeBul()
        {
            for (var i = Avi.IzSonu; i >= Avi.IzBasi; i -= 3)
            {
                var y = Avi.Iz(i);
                if (Kopekler.YerAlti(y) || (y - Avi.Yer).sqrMagnitude < 13f * 13f || suru.Goren(y) || suru.Goren(transform.position)) continue;
                if (!ZeminBul(y + Vector3.up, 2.5f, out var h)) continue;
                transform.position = h.point;
                return true;
            }
            return false;
        }

        // ------------------------------------------------------------ yürüme
        static Vector3 Yatay(Vector3 v) => new(v.x, 0f, v.z);

        void Don(Vector3 yon, float keskin, float dt)
        {
            if (yon.sqrMagnitude < 0.001f) return;
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(yon), 1f - Mathf.Exp(-keskin * dt));
        }

        /// <summary>Alçak duvar, çit, bank: arkasında ya da üstünde basacak yer varsa atlar.</summary>
        bool ZiplayacakYer(Vector3 yon)
        {
            for (var yol = 1.5f; yol < 3.6f; yol += 0.6f)
            {
                if (!ZeminBul(transform.position + yon * yol + Vector3.up * 1.9f, 4.4f, out var h)) continue;
                var fark = h.point.y - transform.position.y;
                if (fark > EnYuksekZiplama || h.normal.y < 0.7f || Kopekler.YerAlti(h.point)) continue;
                if (!Acik(transform.position + Vector3.up * 1.65f, yon, yol) || !Acik(h.point + Vector3.up * 1.75f, Vector3.down, 1.05f)) continue;
                ziplaBas = transform.position;
                ziplaSon = h.point;
                ziplama = 0f;
                return true;
            }
            return false;

            bool Acik(Vector3 bas, Vector3 dogru, float uzunluk)
            {
                var n = Physics.SphereCastNonAlloc(bas, 0.22f, dogru, vurus, uzunluk, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
                for (var i = 0; i < n; i++) if (Engel(vurus[i].collider, null)) return false;
                return true;
            }
        }

        void Zipla(float dt)
        {
            var yol = Yatay(ziplaSon - ziplaBas);
            ziplama = Mathf.Min(1f, ziplama + dt * 7f / yol.magnitude);
            var tepe = Mathf.Max(0f, ziplaSon.y - ziplaBas.y) * 0.5f + 0.95f;
            transform.position = Vector3.Lerp(ziplaBas, ziplaSon, ziplama) + Vector3.up * (4f * tepe * ziplama * (1f - ziplama));
            Don(yol, 14f, dt);
            Hiz = 7f;
            if (ziplama < 1f) return;
            ziplama = -1f;
            takilma = dusus = 0f;
        }

        /// <summary>İstenen yöne, engellerin yanından dolanarak gider. Gerçekte alınan hızı verir.</summary>
        float Ilerle(Vector3 yon, float hiz, float keskin, float dt)
        {
            // yan yana koşan köpekler üst üste binmesin
            foreach (var k in suru.Hepsi)
            {
                if (k == this || !k.Canli) continue;
                var d = Yatay(transform.position - k.transform.position);
                var u = d.sqrMagnitude;
                if (u > 0.0001f && u < 1.7f) yon += d.normalized * (1.3f - Mathf.Sqrt(u)) * 0.9f;
            }
            yon.Normalize();
            var bak = Mathf.Max(0.9f, hiz * 0.22f);
            var secilen = Vector3.zero;
            for (var i = 0; i < Acilar.Length; i++)
            {
                var y = Quaternion.Euler(0f, Acilar[i] * taraf, 0f) * yon;
                if (!Bos(y, bak)) continue;
                secilen = y;
                if (i > 0 && Acilar[i] < 0f) taraf = -taraf;   // dolanırken aynı yandan devam et
                break;
            }
            if (secilen == Vector3.zero) { Hiz = 0f; Don(yon, keskin, dt); Yereotur(dt); return 0f; }
            Don(secilen, keskin, dt);
            Hiz = Mathf.MoveTowards(Hiz, hiz * Mathf.Clamp01(0.35f + Vector3.Dot(transform.forward, secilen)), 22f * dt);
            var yol = secilen * (Hiz * dt);
            if (!ZeminBul(transform.position + yol + Vector3.up * EnYuksekBasamak, 4f, out _)) return 0f;
            transform.position += yol;
            Yereotur(dt);
            return Hiz;
        }

        bool Bos(Vector3 yon, float yol)
        {
            var bas = transform.position + Vector3.up * (EnYuksekBasamak + Yaricap);
            var n = Physics.SphereCastNonAlloc(bas, Yaricap, yon, vurus, yol, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++)
            {
                if (!Engel(vurus[i].collider, null)) continue;
                // içinden başladıysa (ağaç, tabela) çıkmasına izin ver
                if (vurus[i].distance <= 0f) { if (Vector3.Dot(vurus[i].collider.bounds.center - bas, yon) > 0f) return false; continue; }
                if (vurus[i].normal.y < 0.6f) return false;
            }
            // önü uçurum, su ya da yer altına inen merdiven mi?
            return ZeminBul(transform.position + yon * Mathf.Min(yol, 0.9f) + Vector3.up * (EnYuksekBasamak + 0.3f), 3.5f, out var z) && !Kopekler.YerAlti(z.point);
        }

        bool ZeminBul(Vector3 bas, float derin, out RaycastHit en)
        {
            en = default;
            var n = Physics.RaycastNonAlloc(bas, Vector3.down, vurus, derin, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            var bulundu = false;
            for (var i = 0; i < n; i++)
            {
                if (vurus[i].collider.attachedRigidbody != null || !Engel(vurus[i].collider, null)) continue;
                if (bulundu && vurus[i].distance >= en.distance) continue;
                en = vurus[i];
                bulundu = true;
            }
            return bulundu;
        }

        void Yereotur(float dt)
        {
            if (!ZeminBul(transform.position + Vector3.up * EnYuksekBasamak, 6f, out var h)) return;
            var y = transform.position.y;
            if (h.point.y >= y - 0.05f) { dusus = 0f; y = Mathf.Lerp(y, h.point.y, 1f - Mathf.Exp(-18f * dt)); }
            else { dusus += 20f * dt; y = Mathf.Max(h.point.y, y - Mathf.Max(dusus, 1.5f) * dt); }
            transform.position = new Vector3(transform.position.x, y, transform.position.z);
        }

        // ------------------------------------------------------------ ağ (konuk)
        public void AgdanGeldi(Vector3 yer, float yon, float hiz, Hal hal, byte isirik, float canOrani)
        {
            agSaati = Time.time;
            agYonu = yon;
            agYeri = yer;
            Hiz = hiz;
            agHizi = Quaternion.Euler(0f, yon, 0f) * Vector3.forward * hiz;
            if (hal != Durum)
            {
                if (hal == Hal.Olu && Canli) Ol();
                else if (Durum is Hal.Olu or Hal.Yok && hal is Hal.Sakin or Hal.Kovaliyor or Hal.Asili)
                {
                    // vurup öldürdüğümü patron henüz duymadı: dirilme
                    if (Durum == Hal.Olu && Time.time - OlumSaati < 1f) return;
                    Dogur();
                    agYeri = yer;
                    transform.SetPositionAndRotation(yer, Quaternion.Euler(0f, yon, 0f));
                    Gecis(hal);
                }
                else if (hal != Hal.Olu) Gecis(hal);
            }
            if ((yer - transform.position).sqrMagnitude > 36f) transform.position = yer;
            if (isirik != IsirikSayisi) { IsirikSayisi = isirik; if (Canli) IsirGoster(); }
            if (!Canli || Time.time - yaraSaati < 0.5f) return;
            var olmasi = Mathf.Max(1f, canOrani * can.Max);
            if (Mathf.Abs(olmasi - can.Current) < 1f) return;
            bastir = true;
            if (olmasi > can.Current) can.ResetHealth();
            can.TakeDamage(can.Current - olmasi);
            bastir = false;
        }

        /// <summary>Konukta: köpek bu aracın tamponunda.</summary>
        public void AgdanAsildi(Arac arac, int kanca, byte isirik, float canOrani)
        {
            Tampon = arac;
            Kanca = kanca;
            AgdanGeldi(KopekTamponu.Yer(arac, kanca, Olcek), arac.transform.eulerAngles.y, 0f, Hal.Asili, isirik, canOrani);
        }

        public void AgdaTasi(float dt)
        {
            if (!Canli) return;
            if (Durum == Hal.Asili) { TampondaDur(dt); return; }
            var y = agYeri + agHizi * Mathf.Min(Time.time - agSaati, 0.25f);
            var o = 1f - Mathf.Exp(-12f * dt);
            transform.SetPositionAndRotation(Vector3.Lerp(transform.position, y, o), Quaternion.Slerp(transform.rotation, Quaternion.Euler(0f, agYonu, 0f), o));
        }

        // ------------------------------------------------------------ görünüş ve ses
        void Isir()
        {
            IsirikSayisi++;
            IsirGoster();
        }

        void IsirGoster()
        {
            govde.Isir();
            agiz.PlayOneShot(isirma, 0.9f);
            havla = Time.time + 0.9f;
        }

        /// <param name="uzak">Kameraya uzaklık (m).</param>
        public void Goster(float uzak, Vector3 kamera, float dt)
        {
            if (Durum == Hal.Yok) return;
            var asili = Durum == Hal.Asili;
            var kizgin = Durum == Hal.Kovaliyor || asili;
            var duyulur = uzak < 55f && kizgin;
            if (duyulur != hirilti.isPlaying) { if (duyulur) hirilti.Play(); else hirilti.Stop(); }
            if (kizgin && !asili && uzak < 90f && Time.time > havla)   // ağzı tampondayken havlayamaz
            {
                if (havla > 0f || No % 2 == 0) agiz.PlayOneShot(havlama[Random.Range(0, havlama.Length)], 0.95f);
                havla = Time.time + (Random.value < 0.6f ? Random.Range(0.38f, 0.6f) : Random.Range(1.2f, 2.8f));
            }
            // yerde yatan köpeğin hareketi bitince hesap durur
            if (uzak > 110f || Durum == Hal.Olu && Time.time - OlumSaati > 1.5f && govde.Oldu) return;
            govde.Hiz = Hiz;
            govde.Ofke = kizgin ? 1f : 0f;
            govde.Asiliyor = asili;
            var bakis = Vector2.zero;
            if (Canli && uzak < 45f && kizgin && !asili)
            {
                var d = transform.InverseTransformPoint(kamera) - new Vector3(0f, 0.95f, 0.5f);
                if (d.z > 0f) bakis = new Vector2(Mathf.Clamp(Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, -45f, 45f), Mathf.Clamp(-Mathf.Atan2(d.y, d.z) * Mathf.Rad2Deg, -22f, 18f));
            }
            else if (Durum == Hal.Sakin && Hiz < 0.2f) bakis.x = Mathf.Sin(Time.time * 0.45f + No) * 32f;
            govde.Bakis = bakis;
            govde.Isle(dt);
        }

        /// <summary>Bu bilgisayarda sürülen araç çarptı mı?</summary>
        public void AracaBak(Arac a, Vector3 hiz)
        {
            var v = hiz.magnitude;
            if (!Canli || Durum == Hal.Asili || v < 3.5f || Time.time < carpSaati) return;
            if ((a.transform.position - transform.position).sqrMagnitude > 64f) return;
            foreach (var c in Physics.OverlapSphere(transform.position + Vector3.up * 0.5f, 0.5f, ~0, QueryTriggerInteraction.Ignore))
            {
                if (c.attachedRigidbody != a.Fizik.Govde) continue;
                carpSaati = Time.time + 0.6f;
                AracDunya.Instance.Ses.Carpma(transform.position + Vector3.up * 0.5f, 0.4f);
                can.TakeDamage(v * 8f, KaosPlayer.Local.gameObject);
                return;
            }
        }
    }
}
