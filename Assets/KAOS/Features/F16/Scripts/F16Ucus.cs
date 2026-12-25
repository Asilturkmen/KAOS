using System.Collections;
using Kaos.Araclar;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.F16
{
    /// <summary>
    /// F-16'nın uçuşu. Yerdeyken ortak araç fiziği sürer (tekerlekler, fren, çarpma); havalanınca bu bileşen hızı ve dönüşü kendisi verir.
    /// Kumanda War Thunder'daki fareyle nişan gibidir: fare serbest bir nişan yönünü oynatır, kamera onu yumuşakça izler, uçak burnunu
    /// oraya kendisi getirir. W S gaz (sonunda art yakıcı), A D yatış, Q E dümen, Space yerden roketle kalkış, J basılı tutunca atlama.
    /// </summary>
    [RequireComponent(typeof(Arac)), DefaultExecutionOrder(-50)]
    public class F16Ucus : MonoBehaviour
    {
        const float EnAzHiz = 48f, Seyir = 125f, YakiciHiz = 185f;
        const float KalkisHizi = 46f, KendiKalkar = 64f, RoketSuresi = 1.5f;
        const float NisanAcisi = 21f, KameraHizi = 5.5f, AtlamaSuresi = 0.6f;
        const float YerCekimi = 13.5f;   // AracFizik'teki değer; havada karşılanır
        public const float Sinir = 1350f, Tavan = 950f;

        readonly RaycastHit[] vurus = new RaycastHit[8];
        Arac arac;
        Rigidbody rb;
        Quaternion kol = Quaternion.identity;   // kameranın yönü, nişanı gecikmeyle izler
        Vector2 serbest, elle;
        float cBasildi, jBasildi;
        float roketBitis = -1f, kalkisSaati, yerSaati, binis;
        Vector3 donus;
        bool surulen;

        public Arac Arac => arac;
        public bool Havada { get; private set; }
        public bool Rokette => Time.time < roketBitis;
        /// <summary>0..1, havadaki gaz kolu.</summary>
        public float GazKolu { get; private set; }
        public bool Yakici { get; private set; }
        /// <summary>Zeminden yükseklik, metre.</summary>
        public float Yukseklik { get; private set; }
        /// <summary>Oyuncunun nişan dairesi: uçak burnunu buraya getirir.</summary>
        public Vector3 Nisan { get; private set; } = Vector3.forward;
        /// <summary>Kameranın yönü. C basılıyken serbestçe çevrilir, uçağın yolunu etkilemez.</summary>
        public Quaternion Bakis => kol * Quaternion.Euler(serbest.y, serbest.x, 0f);
        public bool SerbestBakis { get; private set; }
        /// <summary>Atlama tuşu ne kadar basılı tutuldu, 0..1.</summary>
        public float Atlama => jBasildi / AtlamaSuresi;
        public bool SinirDisi { get; private set; }
        /// <summary>Gövdenin dönme isteği (x yunuslama, y sapma, z yatış), -1..1. Kanatçıklar bunu gösterir.</summary>
        public Vector3 Kumanda { get; private set; }
        public float Hiz => rb.linearVelocity.magnitude;
        /// <summary>Çok yakında yere ya da dağa çarpacak.</summary>
        public bool CarpmaUyarisi { get; private set; }

        void Awake()
        {
            arac = GetComponent<Arac>();
            arac.OzelSurus = true;
        }

        void Start() => rb = arac.Fizik.Govde;

        static bool Acik => KaosPlayer.Local != null && !KaosPlayer.Local.MenuOpen && Cursor.lockState == CursorLockMode.Locked;

        void Update()
        {
            var icinde = Arac.Surulen == arac;
            if (icinde != surulen)
            {
                surulen = icinde;
                if (icinde) Bindi();
                else Indi();
            }
            if (!icinde) return;
            var k = Keyboard.current;
            var m = Mouse.current;
            if (k == null || m == null) return;
            arac.CikisKapali = Havada;
            KolIzle();
            if (!Acik) { Yakici = SerbestBakis = false; elle = Vector2.zero; jBasildi = 0f; return; }
            var d = m.delta.ReadValue() * (0.1f * KaosSettings.Sensitivity);
            // C: kısa basış kamera değiştirir, basılı tutmak serbest bakış
            if (k.cKey.wasPressedThisFrame) cBasildi = Time.time;
            SerbestBakis = k.cKey.isPressed && Time.time > cBasildi + 0.2f;
            if (k.cKey.wasReleasedThisFrame && Time.time <= cBasildi + 0.2f) AracDunya.Instance.Kamera.Degistir();
            if (SerbestBakis) serbest = new Vector2(Mathf.Clamp(serbest.x + d.x, -170f, 170f), Mathf.Clamp(serbest.y - d.y, -70f, 70f));
            else
            {
                serbest = Vector2.Lerp(serbest, Vector2.zero, 1f - Mathf.Exp(-9f * Time.deltaTime));
                // Nişan kameranın eksenlerinde oynar: tepe üstü geçerken de fare ekranda gittiği yöne götürür
                var n = Quaternion.AngleAxis(d.x, kol * Vector3.up) * Quaternion.AngleAxis(-d.y, kol * Vector3.right) * Nisan;
                Nisan = Vector3.RotateTowards(kol * Vector3.forward, n, NisanAcisi * Mathf.Deg2Rad, 0f).normalized;   // ekrandan çıkmasın
            }
            if (Havada)
            {
                elle = new Vector2((k.dKey.isPressed ? 1f : 0f) - (k.aKey.isPressed ? 1f : 0f), (k.eKey.isPressed ? 1f : 0f) - (k.qKey.isPressed ? 1f : 0f));
                var ws = (k.wKey.isPressed ? 1f : 0f) - (k.sKey.isPressed ? 1f : 0f);
                GazKolu = Mathf.Clamp01(GazKolu + ws * 0.7f * Time.deltaTime);
            }
            else
            {
                elle = Vector2.zero;
                if (k.spaceKey.wasPressedThisFrame && arac.MotorAcik && !Rokette) Roketle();
            }
            Yakici = arac.MotorAcik && (k.leftShiftKey.isPressed || Havada && k.wKey.isPressed && GazKolu >= 1f);
            jBasildi = Havada && k.jKey.isPressed ? jBasildi + Time.deltaTime : 0f;
            if (jBasildi < AtlamaSuresi) return;
            jBasildi = 0f;
            arac.In();
        }

        /// <summary>Kamera nişanı arkadan yumuşakça izler. Dik bakarken kendi üstünü korur, ters dönmez.</summary>
        void KolIzle()
        {
            var ust = Mathf.Abs(Nisan.y) > 0.9f ? kol * Vector3.up : Vector3.up;
            kol = Quaternion.Slerp(kol, Quaternion.LookRotation(Nisan, ust), 1f - Mathf.Exp(-KameraHizi * Time.deltaTime));
        }

        /// <summary>Nişanı en az bu kadar yukarı kaldırır (kalkışta).</summary>
        void NisanKaldir(float y)
        {
            if (Nisan.y >= y) return;
            var duz = Vector3.ProjectOnPlane(Nisan, Vector3.up).normalized;
            Nisan = (duz * Mathf.Sqrt(1f - y * y) + Vector3.up * y).normalized;
        }

        void Bindi()
        {
            var ileri = Vector3.ProjectOnPlane(transform.forward, Vector3.up);
            Nisan = ileri.sqrMagnitude > 0.01f ? ileri.normalized : Vector3.forward;
            NisanKaldir(0.03f);
            kol = Quaternion.LookRotation(Nisan);
            serbest = elle = Vector2.zero;
            jBasildi = 0f;
            GazKolu = 0.7f;
            Havada = false;
            roketBitis = -1f;
            binis = Time.time;
        }

        void Indi()
        {
            Yakici = SerbestBakis = false;
            arac.CikisKapali = false;
            jBasildi = 0f;
            var p = KaosPlayer.Local;
            if (p != null && !p.Health.IsDead && Yukseklik > 12f)
            {
                // Koltuk yukarı fırlar; uçak arkadan gelip kendi pilotuna çarpmasın
                StartCoroutine(Carpmasin(p.GetComponent<CharacterController>()));
                p.Teleport(transform.position + transform.up * 5.5f, Quaternion.Euler(0f, transform.eulerAngles.y, 0f));
                p.Motor.Stop();
                Parasut.Ac(p, Vector3.ClampMagnitude(rb.linearVelocity * 0.3f, 25f) + Vector3.up * 17f);
            }
            Havada = false;
            roketBitis = -1f;
            Kumanda = Vector3.zero;
        }

        IEnumerator Carpmasin(Collider pilot)
        {
            var govde = GetComponentsInChildren<Collider>();
            foreach (var c in govde) Physics.IgnoreCollision(c, pilot, true);
            yield return new WaitForSeconds(5f);
            foreach (var c in govde) if (c != null && pilot != null) Physics.IgnoreCollision(c, pilot, false);
        }

        /// <summary>Pist gerekmesin: kısa süreli roketlerle dik açıyla havalanır.</summary>
        void Roketle()
        {
            roketBitis = Time.time + RoketSuresi;
            Kalk();
            NisanKaldir(0.31f);
        }

        void Kalk()
        {
            Havada = true;
            kalkisSaati = Time.time;
            GazKolu = Mathf.Max(GazKolu, 0.7f);
            donus = Vector3.zero;
        }

        void FixedUpdate()
        {
            Yukseklik = Olc();
            if (Arac.Surulen != arac || arac.Yandi || rb.isKinematic) return;
            var f = arac.Fizik;
            var dt = Time.fixedDeltaTime;
            if (!Havada) { Yerde(f); return; }
            f.Gaz = f.Fren = f.Direksiyon = 0f;
            f.ElFreni = false;
            rb.AddForce(Vector3.up * YerCekimi, ForceMode.Acceleration);
            if (Rokette)
            {
                var duz = Vector3.ProjectOnPlane(transform.forward, Vector3.up).normalized;
                var it = (duz + Vector3.up * 0.85f).normalized;
                rb.linearVelocity = Vector3.MoveTowards(rb.linearVelocity, it * 72f, 52f * dt);
                Dondur(Quaternion.LookRotation(it) * Vector3.forward, 0f, 0.8f, dt);
                return;
            }

            // tekerler yere değdi ve yükselmiyor: indi
            if (f.YerdekiTeker >= 2 && Time.time > kalkisSaati + 1f && rb.linearVelocity.y < 1.5f)
            {
                yerSaati += dt;
                if (yerSaati > 0.12f) { Havada = false; yerSaati = 0f; return; }
            }
            else yerSaati = 0f;

            var hedef = Hedef(out var duzTut);
            Dondur(hedef, duzTut, 1f, dt);
            var v = rb.linearVelocity;
            var surat = Mathf.Max(v.magnitude, 1f);
            var burun = transform.forward;
            var istenen = Yakici ? YakiciHiz : Mathf.Lerp(EnAzHiz, Seyir, GazKolu);
            // Gaz kısıkken yere yaklaşınca hava freni açılır: kısa alana inebilsin
            var inis = duzTut > 0f && GazKolu < 0.4f && !Yakici;
            if (inis) istenen = 36f;
            surat = Mathf.MoveTowards(surat, istenen, (surat < istenen ? Yakici ? 34f : 17f : inis ? 20f : 13f) * dt);
            surat = Mathf.Max(surat - (burun.y * 7f + Mathf.Abs(donus.x) * 9f) * dt, 35f);   // tırmanış ve sert dönüş hız yer
            var gidis = Vector3.RotateTowards(v.sqrMagnitude > 1f ? v.normalized : burun, burun, 2.6f * dt, 0f);
            // Yere yakın ve yavaşken yumuşak iner
            if (duzTut > 0f) gidis.y = -Mathf.Lerp(1.3f, 4.5f, Yukseklik / 9f) / surat;
            rb.linearVelocity = gidis.normalized * surat;
        }

        /// <summary>Uçağın dönmesi gereken yön. Haritanın kenarında, tavanda ve inişte oyuncunun isteğini düzeltir.</summary>
        Vector3 Hedef(out float duzTut)
        {
            var h = Nisan;
            var yer = transform.position;
            var duz = new Vector3(yer.x, 0f, yer.z);
            SinirDisi = duz.magnitude > Sinir;
            if (SinirDisi)
            {
                h = Vector3.Slerp(h, (-duz.normalized + Vector3.up * (yer.y < 500f ? 0.25f : 0f)).normalized, Mathf.InverseLerp(Sinir, Sinir + 120f, duz.magnitude) * 0.9f + 0.1f);
                Nisan = Vector3.RotateTowards(Nisan, -duz.normalized, 80f * Mathf.Deg2Rad * Time.fixedDeltaTime, 0f);
            }
            if (yer.y > Tavan) h = Vector3.Slerp(h, new Vector3(h.x, -0.15f, h.z).normalized, Mathf.InverseLerp(Tavan, Tavan + 60f, yer.y));
            duzTut = Yukseklik < 9f && h.y < 0f && Hiz < 95f && Time.time > kalkisSaati + 2f ? 1f : 0f;
            if (duzTut > 0f) h = new Vector3(h.x, Mathf.Clamp(h.y, 0.03f, 0.08f), h.z).normalized;   // burnu hafif kalkık
            return h.normalized;
        }

        void Dondur(Vector3 hedef, float duzTut, float guc, float dt)
        {
            var yerel = transform.InverseTransformDirection(hedef);
            var aci = Vector3.Angle(transform.forward, hedef);
            // Hedef arkada kalınca en güçlü eksenden, yani yunuslamadan dönsün
            var yunus = -Mathf.Clamp(yerel.y * 4.5f + (yerel.z < 0f ? 1f : 0f), -1f, 1f);
            var sapma = Mathf.Clamp(yerel.x * 4.5f, -1f, 1f);
            var duzelt = Mathf.Clamp(transform.right.y * 1.6f + (transform.up.y < 0f ? 1f : 0f), -1f, 1f);
            var yatis = Mathf.Lerp(duzelt, Mathf.Clamp(yerel.x * 3.5f, -1f, 1f), Mathf.InverseLerp(1.5f, 14f, aci) * (1f - duzTut));
            // Elle verilen yatış ve dümen otomatiğin önüne geçer
            if (elle.x != 0f && duzTut <= 0f) yatis = elle.x;
            if (elle.y != 0f) sapma = elle.y;
            var k = new Vector3(yunus, sapma, yatis);
            Kumanda = Vector3.Lerp(Kumanda, k, 1f - Mathf.Exp(-10f * dt));
            var istek = new Vector3(k.x * 1.15f, k.y * 0.32f, -k.z * 3.4f) * (guc * Mathf.Lerp(0.7f, 1f, Mathf.InverseLerp(40f, 95f, Hiz)));
            donus = Vector3.Lerp(donus, istek, 1f - Mathf.Exp(-5.5f * dt));
            rb.angularVelocity = transform.rotation * donus;
        }

        void Yerde(AracFizik f)
        {
            var hiz = f.Hiz;
            f.ElFreni = false;
            if (Yakici && f.YerdekiTeker >= 2 && hiz < 90f) rb.AddForce(transform.forward * 22f, ForceMode.Acceleration);
            if (f.Fren > 0f && hiz > 8f && f.YerdekiTeker >= 2) rb.AddForce(-rb.linearVelocity.normalized * 9f, ForceMode.Acceleration);   // hava freni
            Kumanda = new Vector3(hiz > 30f ? -0.6f : 0f, f.Direksiyon, 0f);
            if (f.YerdekiTeker < 2 || transform.up.y < 0.7f) return;
            if (hiz > KendiKalkar || hiz > KalkisHizi && Nisan.y > 0.05f)
            {
                if (f.Gaz <= 0f && !Yakici) return;   // iniş koşusunda yeniden havalanmasın
                Kalk();
                NisanKaldir(0.14f);
                rb.linearVelocity += Vector3.up * 5f;
            }
        }

        float Olc()
        {
            if (rb == null) rb = arac.Fizik.Govde;
            var bas = transform.position + Vector3.up * 1.5f;
            var y = Zemin(bas, Vector3.down, 1500f, out var h) ? h.distance - 1.5f : Mathf.Max(0f, transform.position.y);
            var v = rb.linearVelocity;
            CarpmaUyarisi = Havada && !Rokette && Time.time > kalkisSaati + 2.5f && Zemin(bas, v.normalized, v.magnitude * 2.2f, out var e) && Vector3.Dot(v, -e.normal) > 7f;
            return y;
        }

        bool Zemin(Vector3 bas, Vector3 dogrultu, float boy, out RaycastHit en)
        {
            en = default;
            var var_ = false;
            var n = Physics.RaycastNonAlloc(bas, dogrultu, vurus, boy, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++)
                if (vurus[i].rigidbody == null && !(vurus[i].collider is CharacterController) && (!var_ || vurus[i].distance < en.distance)) { en = vurus[i]; var_ = true; }
            return var_;
        }

        void OnCollisionEnter(Collision c)
        {
            if (arac.Yandi || rb == null || rb.isKinematic || Rokette || Time.time < binis + 1f) return;
            var o = c.collider.GetComponentInParent<Health>();
            if (o != null && o.GetComponent<Arac>() == null) return;   // insana ya da köpeğe çarpınca uçak kırılmaz
            var hiz = c.relativeVelocity.magnitude;
            var dik = Mathf.Abs(Vector3.Dot(c.relativeVelocity, c.GetContact(0).normal));
            // Kalkıştan hemen sonra dal ve direk sıyırınca bağışlar
            if (dik < (Time.time < kalkisSaati + 3f ? 45f : 13f) || hiz < 20f) return;
            arac.Can.TakeDamage(arac.Can.Max, surulen ? KaosPlayer.Local.gameObject : gameObject);
        }
    }
}
