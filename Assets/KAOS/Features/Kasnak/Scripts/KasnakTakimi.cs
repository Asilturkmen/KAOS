using Kaos.Araclar;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Kasnak
{
    /// <summary>
    /// Kasnak Takımı: belinde iki halat kasnağı ve hava tüpü olan sırt takımı. G giydirir ve çıkarır. Kancalar binalara saplanır, halat
    /// oyuncuyu sarkaç gibi taşır, gaz ileri iter. Hareketi oyuncunun kendi motoru yapar; burada yalnızca hız verilir.
    /// </summary>
    [DefaultExecutionOrder(-20)]
    public class KasnakTakimi : MonoBehaviour
    {
        const float Menzil = 95f, YerCekimi = 22f, EnHizli = 40f, SerbestHiz = 24f;
        const float Cekis = 15f, GazCekisi = 36f, SerbestGaz = 25f, Kaldirma = 0.6f;
        const float GazHarcama = 13f, YerdeDolma = 45f, HavadaDolma = 7f, AtilmaBedeli = 12f;

        [SerializeField] CiftPala pala;
        [SerializeField] GameObject takimModeli, kancaUcu;
        [SerializeField] Material halat;
        [SerializeField] AudioClip firlat, saplan, birak, gaz, makara, ruzgar, giy;

        readonly Kanca[] kancalar = new Kanca[2];   // 0 sol, 1 sağ
        readonly RaycastHit[] onizleme = new RaycastHit[2];
        readonly bool[] onizlemeVar = new bool[2];
        readonly float[] yasak = new float[2], kapali = new float[2];   // yan başına: yeniden atma yasağı, halatın önünün kapalı kaldığı süre
        readonly Vector3[] duvarYonleri = new Vector3[4];
        KaosPlayer oyuncu;
        Transform takim;
        AudioSource gazSesi, makaraSesi, ruzgarSesi;
        HandItem sonEldeki;
        Quaternion govdeYonu = Quaternion.identity;
        Vector3 govdeYeri;
        float tank = 100f, yerdeydi, sus, atilma, giyildi, basladi, onizlemeSaati, yatis, dipteSure, takilmaSure;
        int onizlemeYani;
        bool paliIstiyor, gazAcik, govdeEgik;
        GUIStyle yazi;

        public static KasnakTakimi Ornek { get; private set; }
        public static bool Giyili { get; private set; }
        /// <summary>Kancaya asılı ya da gazla havada.</summary>
        public static bool Ucuyor { get; private set; }
        /// <summary>Hızla açılan görüş açısı (derece).</summary>
        public static float GorusEki { get; private set; }

        public Kanca Sol => kancalar[0];
        public Kanca Sag => kancalar[1];
        public bool GazAcik => gazAcik;
        public float Tank => tank;
        public GameObject TakimModeli => takimModeli;
        public GameObject KancaUcu => kancaUcu;
        public Material Halat => halat;
        public CiftPala Pala => pala;
        public bool PalaElde => oyuncu != null && oyuncu.Weapons.Carried is CiftPala;

        void Awake()
        {
            Ornek = this;
            Giyili = Ucuyor = false;
            GorusEki = 0f;
            for (var i = 0; i < 2; i++) kancalar[i] = new Kanca(transform, kancaUcu, halat);
            AudioSource Dongu(AudioClip k)
            {
                var s = gameObject.AddComponent<AudioSource>();
                (s.clip, s.loop, s.playOnAwake, s.volume, s.spatialBlend) = (k, true, false, 0f, 0f);
                return s;
            }
            (gazSesi, makaraSesi, ruzgarSesi) = (Dongu(gaz), Dongu(makara), Dongu(ruzgar));
        }

        void OnDestroy()
        {
            Giyili = Ucuyor = false;
            GorusEki = 0f;
        }

        // ------------------------------------------------------------ giyme
        public void Giy()
        {
            if (Giyili) return;
            Giyili = true;
            paliIstiyor = true;
            giyildi = Time.time;
            tank = 100f;
            oyuncu.Sounds.Play(giy, 0.8f, 0f);
            TakimiTak();
            if (oyuncu.Weapons.Carried == null) oyuncu.Weapons.Carry(pala);
        }

        public void Cikar()
        {
            if (!Giyili) return;
            Giyili = false;
            foreach (var k in kancalar) k.Birak();
            oyuncu.Sounds.Play(giy, 0.7f, 0.1f);
            if (takim != null) Destroy(takim.gameObject);
            if (PalaElde) oyuncu.Weapons.Release(true);
            GovdeyiDuzelt();
        }

        void TakimiTak()
        {
            takim = Instantiate(takimModeli).transform;
            oyuncu.Character.Attach(takim, Vector3.zero, Quaternion.identity);
        }

        // ------------------------------------------------------------ her kare
        void Update()
        {
            if (oyuncu == null)
            {
                oyuncu = KaosPlayer.Local;
                if (oyuncu == null) return;
                basladi = Time.time;
            }
            var k = Keyboard.current;
            var m = Mouse.current;
            var dt = Time.deltaTime;
            if (k == null || m == null || dt <= 0f) return;
            var olu = oyuncu.Health.IsDead;
            var ayakta = !olu && oyuncu.ControlEnabled && Arac.Surulen == null && oyuncu.TryGetComponent<CharacterController>(out var kapsul) && kapsul.enabled;
            var acik = ayakta && !oyuncu.MenuOpen && Cursor.lockState == CursorLockMode.Locked;

            if (acik && k.gKey.wasPressedThisFrame)
            {
                if (!Giyili) Giy();
                else if (PalaElde || oyuncu.Weapons.Carried != null) Cikar();
                else paliIstiyor = true;   // elinde silah varken G palaları geri alır
            }
            if (Giyili) ElleriYonet(k, acik);

            gazAcik = false;
            if (!Giyili || !ayakta)
            {
                foreach (var h in kancalar) h.Birak();
                Ucuyor = false;
            }
            else
            {
                KancalariYonet(k, m, acik);
                Uc(k, acik, dt);
            }
            var bas = GovdeOrtasi;
            for (var i = 0; i < 2; i++)
                if (kancalar[i].Ilerle(bas, dt)) oyuncu.Sounds.Play(saplan, 0.55f, 0.1f);
            Sesler(dt);
        }

        /// <summary>Rakam, H ya da fare tekeri silaha geçirir; takım sırtta kalır ve Q, E kancaları silahla da çalışır.</summary>
        void ElleriYonet(Keyboard k, bool acik)
        {
            var w = oyuncu.Weapons;
            if (takim == null) TakimiTak();
            if (acik && PalaElde)
            {
                var gec = k.hKey.wasPressedThisFrame || !Mathf.Approximately(Mouse.current.scroll.ReadValue().y, 0f);
                for (var i = 0; i < Mathf.Min(9, w.All.Count); i++) gec |= k[Key.Digit1 + i].wasPressedThisFrame;
                if (gec)
                {
                    paliIstiyor = false;
                    w.Release();   // aynı karede PlayerWeapons istenen silahı çeker
                }
            }
            if (paliIstiyor && w.Carried == null) w.Carry(pala);
            if (w.InHand == sonEldeki) return;
            sonEldeki = w.InHand;
            oyuncu.Character.Stow(System.Array.Empty<HeldModel>());   // sırtta takım var, silahlar onun içinden geçmesin
        }

        Vector3 GovdeOrtasi => oyuncu.transform.position + Vector3.up * 1.05f;

        // ------------------------------------------------------------ kancalar
        void KancalariYonet(Keyboard k, Mouse m, bool acik)
        {
            var ikisi = acik && PalaElde && m.rightButton.isPressed;
            var hiz = oyuncu.Motor.Velocity;
            for (var i = 0; i < 2; i++)
            {
                var h = kancalar[i];
                var tus = i == 0 ? k.qKey : k.eKey;
                var basildi = acik && tus.wasPressedThisFrame && (i == 0 || oyuncu.Target == null);
                var tutuyor = ikisi || acik && tus.isPressed && (basildi || !h.Bos);
                if (!tutuyor)
                {
                    if (!h.Bos) Birak(h);
                    continue;
                }
                if (h.Takili)
                {
                    var fark = h.Yer - GovdeOrtasi;
                    var duz = Vector3.ProjectOnPlane(fark, Vector3.up);
                    var gidis = Vector3.ProjectOnPlane(hiz, Vector3.up);
                    // Yanından geçilen kanca geri çekmesin: kendiliğinden bırakır, sağ tık basılıysa öndekine yeniden atılır
                    if (fark.magnitude > Menzil + 25f || gidis.magnitude > 9f && fark.magnitude > 4f && Vector3.Dot(duz.normalized, gidis.normalized) < -0.2f) Birak(h);
                    else if (OnuKapali(h, i)) { Birak(h); yasak[i] = Time.time + 0.7f; }
                    continue;
                }
                if (!h.Bos || Time.time < sus || ikisi && Time.time < yasak[i] || !basildi && h.BosSure < 0.1f) continue;
                if (!Hedef(i, ikisi, out var v)) continue;
                kapali[i] = 0f;
                h.At(HalatAgzi(i), v);
                oyuncu.Sounds.Play(firlat, 0.5f, 0.1f);
            }

            if (Time.time < onizlemeSaati) return;
            onizlemeSaati = Time.time + 0.06f;
            onizlemeYani ^= 1;
            onizlemeVar[onizlemeYani] = kancalar[onizlemeYani].Bos && Hedef(onizlemeYani, PalaElde, out onizleme[onizlemeYani]);
        }

        /// <summary>Halat bina köşesinin arkasında kaldıysa oyuncuyu duvara çeker; bir süre öyle kalırsa bırakılır.</summary>
        bool OnuKapali(Kanca h, int i)
        {
            var fark = h.Yer - GovdeOrtasi;
            var u = fark.magnitude;
            var kapaliMi = u > 4f && oyuncu.RaycastPastSelf(GovdeOrtasi, fark / u, out _, u - 2f);
            kapali[i] = kapaliMi ? kapali[i] + Time.deltaTime : 0f;
            return kapali[i] > 0.22f;
        }

        void Birak(Kanca h)
        {
            h.Birak();
            oyuncu.Sounds.Play(birak, 0.35f, 0.1f);
        }

        /// <summary>
        /// Kancanın saplanacağı yer. Bakılan yerde bina varsa oraya (iki kanca iki yanına), yoksa o yandaki en uygun cepheye atılır.
        /// </summary>
        bool Hedef(int yan, bool cift, out RaycastHit en)
        {
            var kam = oyuncu.View.transform;
            var s = yan == 0 ? -1f : 1f;
            var goz = kam.position;
            if (oyuncu.RaycastPastSelf(goz, kam.forward, out var orta, Menzil) && Uygun(orta))
            {
                en = orta;
                if (!cift) return true;
                var aci = Mathf.Atan2(Mathf.Clamp(orta.distance * 0.16f, 1.2f, 5f), orta.distance) * Mathf.Rad2Deg;
                if (oyuncu.RaycastPastSelf(goz, kam.rotation * Quaternion.Euler(0f, s * aci, 0f) * Vector3.forward, out var yanda, Menzil) && Uygun(yanda) && Mathf.Abs(yanda.distance - orta.distance) < 14f) en = yanda;
                return true;
            }
            en = default;
            var enIyi = float.MinValue;
            var yatay = Quaternion.LookRotation(Vector3.ProjectOnPlane(kam.forward, Vector3.up).sqrMagnitude > 0.01f ? Vector3.ProjectOnPlane(kam.forward, Vector3.up) : kam.up);
            var egim = Mathf.Clamp(oyuncu.CameraRig.Pitch, -45f, 15f);
            foreach (var y in Yanlar)
                foreach (var d in oyuncu.Motor.IsGrounded ? Dikler : HavadaDikler)
                {
                    var yon = yatay * Quaternion.Euler(egim - d, s * y, 0f) * Vector3.forward;
                    if (!oyuncu.RaycastPastSelf(goz, yon, out var h, Menzil) || !Uygun(h)) continue;
                    var puan = Mathf.Clamp(h.point.y - goz.y, -6f, 22f) * 0.9f - Mathf.Abs(h.distance - 34f) * 0.28f - Mathf.Abs(y - 16f) * 0.35f - Mathf.Abs(d - 9f) * 0.25f;
                    if (puan <= enIyi) continue;
                    enIyi = puan;
                    en = h;
                }
            return enIyi > float.MinValue;
        }

        static readonly float[] Yanlar = { 5f, 12f, 20f, 31f, 45f }, Dikler = { 1f, 8f, 16f, 27f }, HavadaDikler = { -26f, -15f, -7f, 1f, 9f, 20f };

        /// <summary>Düz zemin sayılmaz; duvar, çatı kenarı, ağaç, direk, araç olur.</summary>
        bool Uygun(RaycastHit h) => h.distance > (Ucuyor ? 9f : 3.5f) && (h.normal.y < 0.7f || h.point.y > oyuncu.transform.position.y + 2.5f || h.rigidbody != null);

        // ------------------------------------------------------------ uçuş
        void Uc(Keyboard k, bool acik, float dt)
        {
            var motor = oyuncu.Motor;
            var yerde = motor.IsGrounded;
            if (yerde) yerdeydi = Time.time;
            var havada = Time.time > yerdeydi + 0.12f;
            var kam = oyuncu.View.transform;
            var v = motor.Velocity;
            var degisti = false;
            var takili = 0;
            var ort = Vector3.zero;
            foreach (var h in kancalar)
                if (h.Takili) { takili++; ort += (h.Yer - GovdeOrtasi).normalized; }
            if (takili > 0) ort.Normalize();
            var gazIstek = acik && k.leftShiftKey.isPressed && tank > 0f && (takili > 0 || havada);

            if (takili > 0)
            {
                degisti = true;
                if (yerde) v.y = Mathf.Max(ort.y > -0.1f ? 7.5f : 0f, 0f);
                v.y += YerCekimi * Kaldirma * dt;
                var pay = 1f / takili;
                foreach (var h in kancalar)
                {
                    if (!h.Takili) continue;
                    var fark = h.Yer - GovdeOrtasi;
                    if (fark.magnitude > 3f) v += fark.normalized * (Cekis * pay * dt);
                }
                if (gazIstek)
                {
                    v += (ort * 0.6f + kam.forward * 0.55f).normalized * (GazCekisi * dt);
                    v.y += 4f * dt;
                }
            }
            else if (gazIstek)
            {
                degisti = true;
                // Halatsız gaz süzülmeye yarar, asıl hız halattan gelir
                var onceki = v.magnitude;
                v += (kam.forward * SerbestGaz + Vector3.up * 13f) * dt;
                if (v.magnitude > SerbestHiz) v = Vector3.ClampMagnitude(v, Mathf.Max(SerbestHiz, onceki - 4f * dt));
            }
            gazAcik = gazIstek;

            // Kancanın dibine varınca ileri basılıysa takılı kalmaz: bırakır, hafifçe sıçrar, sağ tık sıradakine atar
            var dipte = takili > 0;
            foreach (var h in kancalar) if (h.Takili && (h.Yer - GovdeOrtasi).sqrMagnitude > 11f) dipte = false;
            dipteSure = dipte && acik && k.wKey.isPressed ? dipteSure + dt : 0f;
            if (dipteSure > 0.18f)
            {
                dipteSure = 0f;
                Kes(0.16f);
                v = new Vector3(v.x, Mathf.Max(v.y, 7f), v.z);
                takili = 0;
            }

            // Duvara sürtünürken hız ölmez: cepheden hafifçe açılıp kayar. Saçak altında kalırsa kendini duvardan iter, çatı korkuluğuna dayanırsa üstünden atlar
            if (takili > 0 && havada && Duvar(out var dn))
            {
                v -= dn * Mathf.Min(0f, Vector3.Dot(v, dn));
                v += (dn * 16f + Vector3.up * 5f) * dt;
            }
            takilmaSure = takili > 0 && acik && k.wKey.isPressed && motor.Velocity.magnitude < 6f ? takilmaSure + dt : Mathf.Max(0f, takilmaSure - dt);
            if (takilmaSure > 0.3f)
            {
                takilmaSure = 0f;
                var duvarda = Duvar(out dn);
                for (var i = 0; i < 2; i++)
                    if (kancalar[i].Takili && duvarda && Vector3.Dot(kancalar[i].Yer - GovdeOrtasi, dn) < 0f) yasak[i] = Time.time + 1.1f;
                Kes(0.35f);
                takili = 0;
                var ileri = Vector3.ProjectOnPlane(kam.forward, Vector3.up).normalized;
                if (!havada) v = ileri * 9f + Vector3.up * 10f;
                else if (duvarda) v = dn * 9f + Vector3.ProjectOnPlane(kam.forward, dn).normalized * 6f + Vector3.up * 5f;
                else v = ileri * 6f + Vector3.up * 7f;
            }

            if (acik && k.spaceKey.wasPressedThisFrame && havada) degisti |= Sicra(ref v, takili, kam, k);
            degisti |= Tirman(ref v, k, acik, havada);

            if (takili > 0) Halatlar(ref v, gazIstek, dt);
            if (degisti)
            {
                var hiz = v.magnitude;
                if (hiz > 28f) v *= Mathf.Exp(-0.5f * (hiz - 28f) / 16f * dt);
                Ver(Vector3.ClampMagnitude(v, EnHizli));
            }

            tank = Mathf.Clamp(tank + (gazAcik ? -GazHarcama : yerde ? YerdeDolma : HavadaDolma) * dt, 0f, 100f);
            Ucuyor = !yerde && (takili > 0 || gazAcik || Ucuyor);
            GorusEki = PlayerView.Damp(GorusEki, Ucuyor ? 20f * Mathf.InverseLerp(10f, 38f, v.magnitude) : 0f, 5f, dt);
        }

        /// <summary>Motorun hızını olduğu gibi değiştirir.</summary>
        void Ver(Vector3 v)
        {
            oyuncu.Motor.Stop();
            oyuncu.Motor.AddVelocity(v);
        }

        /// <summary>Halat uzamaz: boyundan dışarı giden hız silinir, kalan hız sarkaca döner. Gaz ve makara boyu kısaltır.</summary>
        void Halatlar(ref Vector3 v, bool gazli, float dt)
        {
            for (var tur = 0; tur < 2; tur++)
                foreach (var h in kancalar)
                {
                    if (!h.Takili) continue;
                    var fark = h.Yer - GovdeOrtasi;
                    var u = fark.magnitude;
                    if (u < 0.01f) continue;
                    var n = fark / u;
                    if (tur == 0)
                    {
                        h.Boy = Mathf.Min(h.Boy, u + 0.2f) - (gazli ? 13f : 3.5f) * dt;
                        h.Boy = Mathf.Max(h.Boy, 1.4f);
                    }
                    var disari = -Vector3.Dot(v, n);
                    if (u > h.Boy)
                    {
                        if (disari > 0f) v += n * disari;
                        if (tur == 0) v += n * Mathf.Min((u - h.Boy) * 5f, 9f) * Mathf.Clamp01(dt * 12f);
                    }
                    if (u < 2.6f) v *= Mathf.Exp(-4f * dt);   // dibine gelince asılı durur
                }
        }

        /// <summary>Havada Space: duvardaysa duvardan sıçrar, halattaysa bırakıp fırlar, boştaysa havayla atılır.</summary>
        bool Sicra(ref Vector3 v, int takili, Transform kam, Keyboard k)
        {
            if (Duvar(out var n))
            {
                Kes(0.22f);
                v = Vector3.ProjectOnPlane(v, n) * 0.85f + n * 6.5f + Vector3.up * Mathf.Max(0f, 10.5f - Mathf.Max(0f, v.y) * 0.5f) + Vector3.ProjectOnPlane(kam.forward, n) * 3f;
                oyuncu.Sounds.Play(gaz, 0.35f, 0.1f);
                return true;
            }
            if (takili > 0)
            {
                Kes(0.3f);
                v += Vector3.up * 6.5f + kam.forward * 4f;
                return true;
            }
            if (tank < AtilmaBedeli || Time.time < atilma) return false;
            atilma = Time.time + 0.55f;
            tank -= AtilmaBedeli;
            var x = (k.dKey.isPressed ? 1f : 0f) - (k.aKey.isPressed ? 1f : 0f);
            var z = (k.wKey.isPressed ? 1f : 0f) - (k.sKey.isPressed ? 1f : 0f);
            var yon = x != 0f || z != 0f ? oyuncu.transform.TransformDirection(new Vector3(x, 0f, z).normalized) : kam.forward;
            v.y = Mathf.Max(v.y, 0f) + 5f;
            v += yon * 11f;
            oyuncu.Sounds.Play(firlat, 0.4f, 0.1f);
            return true;
        }

        void Kes(float sure)
        {
            sus = Time.time + sure;
            foreach (var h in kancalar) if (!h.Bos) Birak(h);
        }

        bool Duvar(out Vector3 normal)
        {
            var o = oyuncu.transform;
            (duvarYonleri[0], duvarYonleri[1], duvarYonleri[2], duvarYonleri[3]) = (o.forward, o.right, -o.right, -o.forward);
            foreach (var y in duvarYonleri)
                if (oyuncu.RaycastPastSelf(GovdeOrtasi, y, out var h, 1.0f) && Mathf.Abs(h.normal.y) < 0.35f && h.rigidbody == null)
                {
                    normal = Vector3.ProjectOnPlane(h.normal, Vector3.up).normalized;
                    return true;
                }
            normal = default;
            return false;
        }

        /// <summary>Çatı kenarına gelince W ile üstüne çıkar.</summary>
        bool Tirman(ref Vector3 v, Keyboard k, bool acik, bool havada)
        {
            if (!acik || !havada || !k.wKey.isPressed || v.y > 9f) return false;
            var o = oyuncu.transform;
            var duvar = oyuncu.RaycastPastSelf(o.position + Vector3.up * 0.25f, o.forward, out var a, 0.95f) && a.normal.y < 0.35f && a.rigidbody == null
                || oyuncu.RaycastPastSelf(o.position + Vector3.up * 1.3f, o.forward, out a, 0.95f) && a.normal.y < 0.35f && a.rigidbody == null;
            if (!duvar || oyuncu.RaycastPastSelf(o.position + Vector3.up * 2.35f, o.forward, out _, 1.4f)) return false;
            v = new Vector3(v.x * 0.6f, Mathf.Max(v.y, 7.5f), v.z * 0.6f) + o.forward * 1.2f;
            return true;
        }

        // ------------------------------------------------------------ ses ve görüntü
        void Sesler(float dt)
        {
            var hiz = Giyili ? oyuncu.Motor.Velocity.magnitude : 0f;
            var bagli = kancalar[0].Takili || kancalar[1].Takili;
            Ses(gazSesi, gazAcik ? 0.5f : 0f, 0.9f + 0.25f * Mathf.InverseLerp(5f, 40f, hiz), 12f, dt);
            Ses(makaraSesi, bagli ? gazAcik ? 0.3f : 0.12f : 0f, 0.7f + 0.8f * Mathf.InverseLerp(4f, 40f, hiz), 10f, dt);
            Ses(ruzgarSesi, Ucuyor ? 0.55f * Mathf.InverseLerp(9f, 40f, hiz) : 0f, 0.8f + 0.5f * Mathf.InverseLerp(9f, 42f, hiz), 5f, dt);
        }

        static void Ses(AudioSource s, float siddet, float perde, float hiz, float dt)
        {
            s.volume = PlayerView.Damp(s.volume, siddet, hiz, dt);
            s.pitch = PlayerView.Damp(s.pitch, perde, 6f, dt);
            if (s.volume > 0.01f) { if (!s.isPlaying) s.Play(); }
            else if (s.isPlaying && siddet <= 0f) s.Stop();
        }

        /// <summary>Halatın çıktığı yer: birinci şahısta ekranın alt köşeleri, dışarıdan belindeki kasnaklar.</summary>
        Vector3 HalatAgzi(int yan)
        {
            var s = yan == 0 ? -1f : 1f;
            if (UcuncuSahis.UcuncuSahis.Acik && takim != null) return takim.TransformPoint(new Vector3(s * 0.255f, -0.335f, 0.06f));
            return oyuncu.View.transform.TransformPoint(new Vector3(s * 0.30f, -0.46f, 0.22f));
        }

        void LateUpdate()
        {
            if (oyuncu == null) return;
            var dt = Time.deltaTime;
            for (var i = 0; i < 2; i++) kancalar[i].Ciz(HalatAgzi(i), dt);
            if (!oyuncu.ControlEnabled || oyuncu.Health.IsDead || dt <= 0f)
            {
                govdeEgik = false;
                govdeYonu = Quaternion.identity;
                return;
            }

            // Kamera ve gövde dönüşe yatar
            var yerel = oyuncu.transform.InverseTransformDirection(oyuncu.Motor.Velocity);
            var yan = 0f;
            foreach (var h in kancalar) if (h.Takili) yan += Mathf.Clamp(oyuncu.transform.InverseTransformPoint(h.Yer).x / 20f, -1f, 1f);
            yatis = PlayerView.Damp(yatis, Ucuyor ? Mathf.Clamp(-yan * 5f - yerel.x * 0.18f, -9f, 9f) : 0f, 5f, dt);
            if (Mathf.Abs(yatis) > 0.02f && !UcuncuSahis.UcuncuSahis.Acik) oyuncu.View.transform.localRotation *= Quaternion.Euler(0f, 0f, yatis);

            var hedef = Ucuyor
                ? Quaternion.Euler(Mathf.Clamp(yerel.z * 1.9f, -25f, 62f) * (UcuncuSahis.UcuncuSahis.Acik ? 1f : 0.35f), 0f, Mathf.Clamp(-yerel.x * 1.6f + yatis * 1.5f, -35f, 35f))
                : Quaternion.identity;
            govdeYonu = Quaternion.Slerp(govdeYonu, hedef, 1f - Mathf.Exp(-7f * dt));
            var g = oyuncu.Character.transform;
            if (Quaternion.Angle(govdeYonu, Quaternion.identity) < 0.3f) { GovdeyiDuzelt(); return; }
            if (!govdeEgik) govdeYeri = g.localPosition;
            govdeEgik = true;
            var bel = Vector3.up * 1.0f;
            g.SetLocalPositionAndRotation(govdeYeri + bel - govdeYonu * bel, govdeYonu);
        }

        void GovdeyiDuzelt()
        {
            govdeYonu = Quaternion.identity;
            if (!govdeEgik) return;
            govdeEgik = false;
            if (oyuncu.ControlEnabled) oyuncu.Character.transform.SetLocalPositionAndRotation(govdeYeri, Quaternion.identity);
        }

        // ------------------------------------------------------------ gösterge
        void OnGUI()
        {
            if (oyuncu == null || oyuncu.MenuOpen || !oyuncu.ControlEnabled || oyuncu.Health.IsDead || Event.current.type != EventType.Repaint) return;
            yazi ??= new GUIStyle(GUI.skin.label) { fontSize = 14, alignment = TextAnchor.MiddleCenter, wordWrap = false };
            var o = Screen.height / 720f;
            var eski = GUI.matrix;
            GUI.matrix = Matrix4x4.Scale(new Vector3(o, o, 1f));
            var en = Screen.width / o;
            if (!Giyili)
            {
                if (Time.time - basladi < 25f && !KaosMenu.AnaMenu) Ipucu(en, "G   Kasnak Takımı'nı giy");
            }
            else
            {
                var kam = oyuncu.View;
                for (var i = 0; i < 2; i++)
                {
                    var h = kancalar[i];
                    if (h.Bos && !onizlemeVar[i]) continue;
                    var p = kam.WorldToScreenPoint(h.Bos ? onizleme[i].point : h.Yer);
                    if (p.z <= 0f) continue;
                    var r = h.Takili ? 6f : 8f;
                    var renk = i == 0 ? new Color(1f, 0.55f, 0.2f, h.Bos ? 0.55f : 1f) : new Color(0.3f, 0.85f, 0.9f, h.Bos ? 0.55f : 1f);
                    GUI.DrawTexture(new Rect(p.x / o - r, (Screen.height - p.y) / o - r, r * 2f, r * 2f), Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, renk, h.Takili ? 0f : 2f, r);
                }
                var gx = en * 0.5f - 70f;
                Arayuz.Doldur(new Rect(gx - 3f, 611f, 146f, 11f), new Color(0.05f, 0.06f, 0.09f, 0.65f), 5f);
                Arayuz.Doldur(new Rect(gx, 614f, 140f * tank / 100f, 5f), tank < 20f ? new Color(1f, 0.3f, 0.2f) : gazAcik ? Arayuz.Vurgu : new Color(0.3f, 0.85f, 0.9f), 2.5f);
                if (Time.time - giyildi < 18f) Ipucu(en, "Sağ tık kancalar   ·   Shift gaz   ·   Space fırla, duvardan sıçra   ·   Sol tık pala", "Q E tek kanca   ·   1-9 silah   ·   G çıkar");
            }
            GUI.matrix = eski;
        }

        void Ipucu(float en, params string[] satir)
        {
            var g = 0f;
            foreach (var s in satir) g = Mathf.Max(g, yazi.CalcSize(new GUIContent(s)).x + 28f);
            var y = 696f - 22f * satir.Length;
            Arayuz.Doldur(new Rect((en - g) * 0.5f, y - 2f, g, 22f * satir.Length + 4f), new Color(0.05f, 0.06f, 0.09f, 0.72f), 8f);
            for (var i = 0; i < satir.Length; i++) GUI.Label(new Rect((en - g) * 0.5f, y + i * 22f, g, 22f), satir[i], yazi);
        }
    }
}
