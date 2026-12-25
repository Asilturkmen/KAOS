using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Soygun
{
    /// <summary>
    /// Bilgisayarın yönettiği güvenlik görevlisi. Aklı yalnızca patronda çalışır: devriye gezer, şüphelenir, kovalar, şok tabancasıyla
    /// düşürür, kelepçeler. Öldürülemez, vurulunca yirmi saniye baygın kalır. Ötekilerde gelen yere yumuşakça taşınır.
    /// </summary>
    public class Guvenlik : MonoBehaviour, IKillerName, IInteractable
    {
        string IKillerName.KillerName => "Güvenlik";
        public string Prompt => s != null ? s.GuvenlikYazisi(this) : null;
        public void Interact(KaosPlayer player) => s.GuvenlikKullan(this);
        public const float BayginSuresi = 20f;
        const float YurumeHizi = 1.9f, AramaHizi = 3.8f, KosmaHizi = 7.3f;
        const float SokMenzili = 6.5f, NisanSuresi = 0.7f, SokDolma = 8f, CopHasari = 9f;
        static readonly float[] Acilar = { 0f, 30f, -30f, 60f, -60f, 90f, -90f, 130f, -130f };

        [SerializeField] CharacterController govde;
        [SerializeField] CapsuleCollider kapsul;
        [SerializeField] Health can;

        readonly Dictionary<ulong, float> fark = new();
        readonly List<int> yol = new();
        readonly RaycastHit[] vurus = new RaycastHit[12];
        Soygun s;
        KaosCharacter karakter;
        Kisi hedef;
        Vector3 hedefYer, agYeri, nisanYeri, sonYer;
        float agYonu, dusunSaati, yolSaati, dusme, bekle, kayip, nisan = -1f, sokHazir, copSaati, sersemBiter, dirilme, takilma, yatis, kizmaSaati;
        int devriye, devriyeSira, aranan;
        bool bastir;

        public byte No { get; private set; }
        public GuvenlikHali Hal { get; private set; }
        /// <summary>En çok kimi ne kadar fark etti, 0-1.</summary>
        public float Fark { get; private set; }
        public float RusvetBiter { get; private set; } = -1f;
        public bool Rusvetli => Time.time < RusvetBiter;
        public bool Nisanliyor => nisan >= 0f;
        public bool Ayakta => Hal is not (GuvenlikHali.Yok or GuvenlikHali.Baygin or GuvenlikHali.Sersem);
        public ulong Kimlik => Soygun.NpcKimligi(No);
        public Vector3 Bas => transform.position + Vector3.up * 1.62f;
        public Transform BasKemigi => karakter.Head;
        public CharacterController Govde => govde;

        public void Kur(Soygun soygun, byte no, KaosCharacter prefab)
        {
            s = soygun;
            No = no;
            karakter = Insanlar.Insanlar.Yarat(prefab, transform, no * 3 + 1, Insanlar.Grup.Koruma);
            Kumarhane.Kiyafet.Koruma.Giydir(karakter);
            Physics.IgnoreCollision(govde, kapsul);
            Yoksay();
            can.Damaged += Vuruldu;
            can.Died += () => { if (s.Patron && !bastir) Dustu(); };
            Patronluk(s.Patron);
        }

        public void Patronluk(bool patron)
        {
            govde.enabled = patron;
            kapsul.enabled = !patron;
            if (patron) Yoksay();
        }

        /// <summary>Kapılar ve iş arkadaşları yolunu tıkamaz. Gövde kapanıp açılınca Unity bunu unutur, yeniden söylenir.</summary>
        void Yoksay()
        {
            if (!govde.enabled) return;
            foreach (var k in s.Kapilar) Physics.IgnoreCollision(govde, k.Kutu);
            foreach (var g in s.Guvenlikler) if (g != this && g.govde.enabled) Physics.IgnoreCollision(govde, g.govde);
        }

        public void Basla(Vector3 yer, int devriyeNo, bool kosarak, Vector3 kosulan)
        {
            Isinla(yer);
            devriye = devriyeNo;
            devriyeSira = 0;
            fark.Clear();
            hedef = null;
            nisan = -1f;
            RusvetBiter = -1f;
            Canlan();
            Gec(GuvenlikHali.Devriye);
            if (kosarak) Duydu(kosulan);
        }

        void Canlan()
        {
            bastir = true;
            can.ResetHealth();
            bastir = false;
        }

        void Isinla(Vector3 yer)
        {
            var acik = govde.enabled;
            govde.enabled = false;
            transform.position = yer + Vector3.up * 0.05f;
            govde.enabled = acik;
            Yoksay();
            agYeri = sonYer = transform.position;
            yol.Clear();
            dusme = takilma = 0f;
        }

        void Gec(GuvenlikHali yeni)
        {
            if (Hal == yeni) return;
            Hal = yeni;
            yolSaati = 0f;
            if (yeni != GuvenlikHali.Kovala) nisan = -1f;
        }

        // ------------------------------------------------------------ hasar
        void Vuruldu(float miktar, GameObject kaynak)
        {
            if (bastir) return;
            var ben = KaosPlayer.Local != null && kaynak == KaosPlayer.Local.gameObject;
            if (s.Patron) { if (ben) Kizdir(s.BenKisi); return; }
            // kopyada can tutulmaz: hasar patrona gider
            Canlan();
            if (ben) s.NpcHasariGonder(No, miktar);
        }

        public void UzaktanVuruldu(Kisi vuran, float miktar)
        {
            if (Hal is GuvenlikHali.Yok or GuvenlikHali.Baygin) return;
            Kizdir(vuran);
            can.TakeDamage(miktar);
        }

        Kisi sonVuran;
        void Kizdir(Kisi vuran)
        {
            sonVuran = vuran;
            kizmaSaati = Time.time;
            RusvetBiter = -1f;
            if (vuran == null || vuran.Kimlik == s.Bekci || !Ayakta) return;
            fark[vuran.Kimlik] = 1f;
            Gordu(vuran);
        }

        void Dustu()
        {
            KelepceyiBirak();
            Gec(GuvenlikHali.Baygin);
            dirilme = Time.time + BayginSuresi;
            s.GuvenlikDustu(this, Time.time - kizmaSaati < 1f ? sonVuran : null);
        }

        /// <summary>Omuz yedi ya da kelepçelediği kişi kurtuldu.</summary>
        public void Sersemlet(float sure)
        {
            if (Hal is GuvenlikHali.Baygin or GuvenlikHali.Yok) return;
            KelepceyiBirak();
            Gec(GuvenlikHali.Sersem);
            sersemBiter = Time.time + sure;
        }

        void KelepceyiBirak()
        {
            if (hedef != null && hedef.Kelepceleyen == Kimlik) hedef.Kelepceleyen = Soygun.Kimse;
        }

        public void RusvetAl(float sure)
        {
            RusvetBiter = Time.time + sure;
            KelepceyiBirak();
            hedef = null;
            fark.Clear();
            Gec(GuvenlikHali.Devriye);
        }

        public void Kaldir()
        {
            KelepceyiBirak();
            Gec(GuvenlikHali.Yok);
        }

        // ------------------------------------------------------------ algı (patron)
        public void Duydu(Vector3 yer)
        {
            if (Rusvetli || Hal is not (GuvenlikHali.Devriye or GuvenlikHali.Suphe)) return;
            hedefYer = yer;
            aranan = 0;
            bekle = 0f;
            Gec(GuvenlikHali.Suphe);
            yolSaati = 0f;
        }

        public void Gordu(Kisi k)
        {
            k.SonGorulen = k.Yer;
            s.Goruldu(k, this);
            if (hedef != null && hedef != k && Hal == GuvenlikHali.Kelepce) return;
            if (Hal == GuvenlikHali.Kovala && hedef != null && hedef != k && (hedef.Yer - transform.position).sqrMagnitude < (k.Yer - transform.position).sqrMagnitude) return;
            hedef = k;
            kayip = 0f;
            if (Hal != GuvenlikHali.Kelepce) Gec(GuvenlikHali.Kovala);
        }

        /// <summary>Arada duvar yok mu? Kişiler engel sayılmaz.</summary>
        public bool Acik(Vector3 bas, Vector3 son, Kisi k = null)
        {
            var yon = son - bas;
            var uzak = yon.magnitude;
            if (uzak < 0.4f) return true;
            var n = Physics.RaycastNonAlloc(bas, yon / uzak, vurus, uzak - 0.2f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++) if (Engel(vurus[i].collider, k)) return false;
            return true;
        }

        static bool Engel(Collider c, Kisi k)
        {
            if (c is CharacterController || c.GetComponentInParent<Guvenlik>() != null) return false;
            var g = c.attachedRigidbody;
            if (g == null) return true;
            if (g.TryGetComponent<Online.UzakOyuncu>(out _)) return false;
            return g.mass > 60f && (k == null || !k.Arabada || (g.position - k.Yer).sqrMagnitude > 9f);
        }

        bool Goruyor(Kisi k, float carpan = 1f)
        {
            var f = k.Yer - transform.position;
            var d = f.magnitude;
            var menzil = (k.Arabada ? 26f : k.Egik ? 8.5f : 15f) * carpan;
            if (d > menzil) return false;
            if (d > 2.2f && carpan <= 1f && Vector3.Angle(transform.forward, new Vector3(f.x, 0f, f.z)) > 58f) return false;
            return Acik(Bas, k.Goz, k);
        }

        void Dusun(float dt)
        {
            Fark = 0f;
            if (Rusvetli) return;
            foreach (var k in s.Kisiler)
            {
                fark.TryGetValue(k.Kimlik, out var f);
                if (!s.Suclu(k)) { if (f > 0f) fark[k.Kimlik] = 0f; continue; }
                var d = Vector3.Distance(k.Yer, transform.position);
                if (Goruyor(k))
                {
                    f += dt * Mathf.Lerp(2.6f, 0.75f, d / 15f) * (k.Egik ? 0.6f : 1f) * (s.AlarmCaliyor ? 2f : 1f);
                    if (f >= 1f || Hal == GuvenlikHali.Kovala && hedef == k) { f = 1f; Gordu(k); }
                    else if (f > 0.4f && Hal is GuvenlikHali.Devriye or GuvenlikHali.Suphe) Duydu(k.Yer);
                }
                else
                {
                    f = Mathf.Max(0f, f - dt * 0.3f);
                    // koşan ayak sesi
                    if (!k.Arabada && k.Hiz > 5.5f && d < 7.5f && Mathf.Abs(k.Yer.y - transform.position.y) < 1.5f) Duydu(k.Yer);
                }
                fark[k.Kimlik] = f;
                Fark = Mathf.Max(Fark, f);
            }
        }

        // ------------------------------------------------------------ davranış (patron)
        public void Yurut(float dt)
        {
            if (Hal == GuvenlikHali.Yok) return;
            if (Hal == GuvenlikHali.Baygin)
            {
                Dus(dt);
                if (Time.time < dirilme) return;
                Canlan();
                Gec(GuvenlikHali.Devriye);
                if (sonVuran != null) Duydu(sonVuran.SonGorulen == Vector3.zero ? transform.position : sonVuran.SonGorulen);
                return;
            }
            if (Hal == GuvenlikHali.Sersem)
            {
                Dus(dt);
                if (Time.time > sersemBiter) { fark.Clear(); Gec(hedef != null && hedef.Hal != KisiHali.Hucrede ? GuvenlikHali.Kovala : GuvenlikHali.Devriye); }
                return;
            }
            if (Time.time >= dusunSaati)
            {
                Dusun(0.12f);
                dusunSaati = Time.time + 0.12f;
            }
            switch (Hal)
            {
                case GuvenlikHali.Devriye: Gez(dt); break;
                case GuvenlikHali.Suphe: Ara(dt); break;
                case GuvenlikHali.Kovala: Kovala(dt); break;
                case GuvenlikHali.Kelepce: Kelepcele(dt); break;
            }
        }

        void Gez(float dt)
        {
            var d = s.Plan.devriyeler[devriye % s.Plan.devriyeler.Length].noktalar;
            var yer = s.Nokta(d[devriyeSira % d.Length]);
            if (Time.time < bekle) { Dus(dt); return; }
            if (!Git(yer, YurumeHizi, dt)) return;
            devriyeSira++;
            if (Random.value < 0.35f) bekle = Time.time + Random.Range(1.2f, 3.5f);
        }

        void Ara(float dt)
        {
            if (Time.time < bekle)
            {
                transform.Rotate(0f, Mathf.Sin(Time.time * 1.7f + No) * 75f * dt, 0f);
                Dus(dt);
                return;
            }
            if (!Git(hedefYer, s.AlarmCaliyor ? KosmaHizi * 0.8f : AramaHizi, dt)) return;
            if (++aranan > (s.AlarmCaliyor ? 4 : 2)) { Gec(GuvenlikHali.Devriye); return; }
            bekle = Time.time + 1.8f;
            hedefYer = s.Nokta(s.YakinNokta(transform.position, aranan));
        }

        void Kovala(float dt)
        {
            if (hedef == null || hedef.Olu || hedef.Hal == KisiHali.Hucrede || hedef.Kimlik == s.Bekci || !s.Kisiler.Contains(hedef)) { Birak(); return; }
            var goruyor = Goruyor(hedef, hedef.Arabada ? 1.6f : 1.8f);
            if (goruyor)
            {
                kayip = 0f;
                hedef.SonGorulen = hedef.Yer;
                s.Goruldu(hedef, this);
            }
            else kayip += dt;
            var yer = goruyor ? hedef.Yer : hedef.SonGorulen;
            var uzak = Vector3.ProjectOnPlane(yer - transform.position, Vector3.up).magnitude;
            var evden = Vector3.Distance(transform.position, s.transform.position);
            if (kayip > 7f || evden > 130f || hedef.Arabada && uzak > 40f)
            {
                var son = hedef.SonGorulen;
                Birak();
                if (evden < 130f) Duydu(son);
                return;
            }
            if (hedef.Hal == KisiHali.Baygin && uzak < 1.5f && goruyor)
            {
                if (hedef.Kelepceleyen == Soygun.Kimse) Gec(GuvenlikHali.Kelepce);
                Bak(hedef.Yer, dt);
                Dus(dt);
                return;
            }

            if (nisan >= 0f)
            {
                // nişan alırken yavaşlar; yana kaçan ya da araya engel sokan kurtulur
                nisan += dt;
                Bak(hedef.Yer, dt * 0.5f);
                Dus(dt);
                if (nisan < NisanSuresi) return;
                nisan = -1f;
                sokHazir = Time.time + SokDolma;
                var yon = Vector3.ProjectOnPlane(nisanYeri - transform.position, Vector3.up).normalized;
                var kayma = Vector3.ProjectOnPlane(hedef.Yer - transform.position, Vector3.up);
                var yan = Vector3.ProjectOnPlane(kayma, yon).magnitude;
                var vurdu = goruyor && hedef.Hal == KisiHali.Serbest && !hedef.Arabada && kayma.magnitude < SokMenzili + 2.5f && yan < 1.5f;
                s.SokGoster(Bas + transform.forward * 0.4f - Vector3.up * 0.25f, vurdu ? hedef.Goz : Bas + yon * SokMenzili, vurdu);
                if (vurdu) s.Bayilt(hedef);
                return;
            }
            if (goruyor && hedef.Hal == KisiHali.Serbest && !hedef.Arabada && Time.time > hedef.Dokunulmaz)
            {
                if (uzak < SokMenzili && Time.time > sokHazir)
                {
                    nisan = 0f;
                    nisanYeri = hedef.Yer;
                    return;
                }
                if (uzak < 1.6f && Time.time > copSaati && Time.time < sokHazir - 0.6f)
                {
                    copSaati = Time.time + 1.3f;
                    s.CopVur(hedef, CopHasari, this);
                }
            }
            if (uzak > 1.15f) Git(yer, KosmaHizi, dt);
            else { Bak(yer, dt); Dus(dt); }
        }

        void Birak()
        {
            KelepceyiBirak();
            hedef = null;
            Gec(GuvenlikHali.Devriye);
        }

        void Kelepcele(float dt)
        {
            Dus(dt);
            if (hedef == null || hedef.Hal != KisiHali.Baygin || hedef.Olu || Vector3.Distance(hedef.Yer, transform.position) > 2.4f || hedef.Kelepceleyen != Soygun.Kimse && hedef.Kelepceleyen != Kimlik)
            {
                KelepceyiBirak();
                Gec(GuvenlikHali.Kovala);
                return;
            }
            Bak(hedef.Yer, dt);
            hedef.Kelepceleyen = Kimlik;
            hedef.KelepceSaati = Time.time;
        }

        // ------------------------------------------------------------ yürüme (patron)
        void Bak(Vector3 yer, float dt)
        {
            var f = Vector3.ProjectOnPlane(yer - transform.position, Vector3.up);
            if (f.sqrMagnitude > 0.01f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(f), 1f - Mathf.Exp(-10f * dt));
        }

        void Dus(float dt) => Oynat(Vector3.zero, dt);

        void Oynat(Vector3 hiz, float dt)
        {
            if (!govde.enabled) { govde.enabled = true; Yoksay(); }   // yeni doğdu
            dusme = govde.isGrounded ? -2f : dusme - 22f * dt;
            govde.Move((hiz + Vector3.up * dusme) * dt);
            if (transform.position.y < -30f) Isinla(s.Nokta(s.YakinNokta(s.transform.position, 0)));
        }

        /// <summary>Hedefe yürür: önü açıksa dümdüz, değilse plandaki noktalardan. Varınca true.</summary>
        bool Git(Vector3 yer, float hiz, float dt)
        {
            var fark_ = Vector3.ProjectOnPlane(yer - transform.position, Vector3.up);
            if (fark_.magnitude < 0.5f) { Dus(dt); return true; }
            if (Time.time >= yolSaati)
            {
                yolSaati = Time.time + 0.4f;
                yol.Clear();
                if (!Bos(transform.position, yer)) s.YolBul(transform.position, yer, yol, this);
            }
            var ara = yer;
            while (yol.Count > 0)
            {
                ara = s.Nokta(yol[0]);
                if (Vector3.ProjectOnPlane(ara - transform.position, Vector3.up).magnitude > 0.45f) break;
                yol.RemoveAt(0);
                ara = yer;
            }
            var yon = Vector3.ProjectOnPlane(ara - transform.position, Vector3.up).normalized;
            if (yol.Count == 0) yon = Dolas(yon, Mathf.Min(1.3f, fark_.magnitude));
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(yon), 1f - Mathf.Exp(-9f * dt));
            Oynat(yon * hiz, dt);
            s.KapidanGecir(this, ara);

            var gitti = Vector3.ProjectOnPlane(transform.position - sonYer, Vector3.up).magnitude;
            sonYer = transform.position;
            takilma = gitti < hiz * dt * 0.3f ? takilma + dt : Mathf.Max(0f, takilma - dt * 2f);
            if (takilma < 2.5f) return false;
            // eşyaya takıldı: kimse görmüyorsa en yakın noktadan sürer, görüyorsa oraya varmış sayılır
            takilma = 0f;
            if (!s.GorenVar(transform.position)) Isinla(s.Nokta(s.YakinNokta(transform.position, 0)));
            return true;
        }

        Vector3 Dolas(Vector3 yon, float uzak)
        {
            foreach (var a in Acilar)
            {
                var y = Quaternion.Euler(0f, a, 0f) * yon;
                if (Bos(transform.position, transform.position + y * uzak)) return y;
            }
            return yon;
        }

        /// <summary>İki nokta arasında gövdenin geçeceği kadar boşluk var mı?</summary>
        public bool Bos(Vector3 a, Vector3 b)
        {
            var f = b - a;
            var uzak = f.magnitude;
            if (uzak > 32f || Mathf.Abs(f.y) > 1.2f) return false;
            if (uzak < 0.05f) return true;
            var n = Physics.CapsuleCastNonAlloc(a + Vector3.up * 0.75f, a + Vector3.up * 1.45f, 0.3f, f / uzak, vurus, uzak, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++) if (Engel(vurus[i].collider, null) && vurus[i].collider.GetComponent<SoygunKapi>() == null) return false;   // kapılar önünde açılır
            return true;
        }

        // ------------------------------------------------------------ ağ ve görünüş
        public void AgdanGeldi(Vector3 yer, float yon, GuvenlikHali hal, float farkOrani, bool nisanli, bool rusvetli)
        {
            var ilk = Hal == GuvenlikHali.Yok && hal != GuvenlikHali.Yok;
            agYeri = yer;
            agYonu = yon;
            Hal = hal;
            Fark = farkOrani;
            nisan = nisanli ? 0f : -1f;
            RusvetBiter = rusvetli ? Time.time + 1f : -1f;
            if (ilk || (transform.position - yer).sqrMagnitude > 64f) transform.position = yer;
        }

        public void Goster(float dt, bool gorunur)
        {
            if (!s.Patron)
            {
                var oran = 1f - Mathf.Exp(-12f * dt);
                transform.SetPositionAndRotation(Vector3.Lerp(transform.position, agYeri, oran), Quaternion.Slerp(transform.rotation, Quaternion.Euler(0f, agYonu, 0f), oran));
                kapsul.enabled = Hal is not (GuvenlikHali.Yok or GuvenlikHali.Baygin);
            }
            else if (Hal == GuvenlikHali.Yok && govde.enabled) govde.enabled = false;
            var goster = gorunur && Hal != GuvenlikHali.Yok;
            if (karakter.gameObject.activeSelf != goster) karakter.gameObject.SetActive(goster);
            if (!goster) return;
            var yerde = Hal == GuvenlikHali.Baygin;
            yatis = Mathf.MoveTowards(yatis, yerde ? 1f : 0f, dt * 2.6f);
            var y = Mathf.SmoothStep(0f, 1f, yatis);
            var diz = Hal == GuvenlikHali.Kelepce ? 0.35f : 0f;
            karakter.transform.SetLocalPositionAndRotation(Vector3.up * (0.12f * y - diz * 0.4f), Quaternion.Euler(-90f * y + 28f * diz, 0f, Hal == GuvenlikHali.Sersem ? Mathf.Sin(Time.time * 14f) * 6f : 0f));
        }
    }
}
