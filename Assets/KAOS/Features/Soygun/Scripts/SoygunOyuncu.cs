using System;
using Kaos.Araclar;
using Kaos.Kumarhane;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Soygun
{
    /// <summary>Bu bilgisayardaki oyuncunun yaptıkları ve başına gelenler: basılı tutulan işler, yük, bayılma, kelepçe, bekçi araçları.</summary>
    public partial class Soygun
    {
        class Is { public string yazi; public float sure, gecen, sesSaati; public Vector3 yer; public Action bitti; public AudioClip ses; public Func<bool> surer; public Action herAn; }

        Is is_;
        KaosPlayer dinlenen;
        Vector3 sonYer;
        KisiHali sonHal;
        bool panoAcik, kameradayim, eldeMal, elBos, bekciyim;
        int bakilanKamera;
        Transform acikPano;
        float baygin, sersem, komutSaati, rusvetBekler, sonrakiDarbe;
        int teklifMiktari = 500, bekleyenPara;
        (ulong kim, int miktar, float bitis) gelenTeklif;
        ulong sonVuran = Kimse;
        float sonVuranSaati, bekciDonus;
        Vector3 kamYerel;
        Quaternion kamYerelYon;
        float kamFov;
        bool kamTasindi;
        Arac patlak;
        readonly System.Collections.Generic.HashSet<int> gecilenCivi = new();
        Minimap.Minimap.Isaret gorulenIsaret;

        void OyuncuKur() { }

        void OyuncuBitir()
        {
            KamerayiGeriKoy();
            if (dinlenen != null) { dinlenen.Health.Damaged -= Vuruldum; dinlenen.enabled = true; }
            foreach (var i in new[] { binaIsareti, aliciIsareti, gorulenIsaret }) if (i != null) Minimap.Minimap.Sil(i);
        }

        void OyuncuGuncelle(KaosPlayer p, float dt)
        {
            KamerayiGeriKoy();
            if (dinlenen != p)
            {
                if (dinlenen != null) dinlenen.Health.Damaged -= Vuruldum;
                dinlenen = p;
                p.Health.Damaged += Vuruldum;
                sonYer = p.transform.position;
            }
            var tus = Keyboard.current;
            if (tus == null) return;
            if (bekleyenPara > 0 && Time.time > rusvetBekler) ParaIade();

            TakimiCikar();
            HaliUygula(p, tus, dt);
            RoluUygula(p);
            YukuUygula(p, dt);
            AracaBak(p);
            sonYer = p.transform.position;

            if (p.Health.IsDead) { is_ = null; Kalkis(p); return; }
            if (kameradayim) { KameraTuslari(p, tus); return; }
            var acik = !p.MenuOpen && Cursor.lockState == CursorLockMode.Locked;
            IsiSurdur(p, tus, dt, acik);
            if (!acik) return;
            Tuslar(p, tus);
            if (panoAcik) PanoTuslari(p, tus);
        }

        void Vuruldum(float miktar, GameObject kaynak)
        {
            var u = kaynak != null ? kaynak.GetComponentInParent<Online.UzakOyuncu>() : null;
            if (u == null) return;
            sonVuran = u.Kimlik;
            sonVuranSaati = Time.time;
        }

        // ------------------------------------------------------------ basılı tutulan işler
        void IsBasla(string yazi, float sure, Vector3 yer, Action bitti, AudioClip ses = null, Func<bool> surer = null, Action herAn = null) =>
            is_ = new Is { yazi = yazi, sure = sure, yer = yer, bitti = bitti, ses = ses, surer = surer, herAn = herAn };

        void IsiSurdur(KaosPlayer p, Keyboard tus, float dt, bool acik)
        {
            if (is_ == null) return;
            var i = is_;
            if (!acik || !tus.eKey.isPressed || BenKisi.Hal == KisiHali.Baygin || BenKisi.Arabada || (p.transform.position - i.yer).sqrMagnitude > 3.4f * 3.4f || i.surer != null && !i.surer()) { is_ = null; return; }
            i.gecen += dt;
            i.herAn?.Invoke();
            if (i.ses != null && Time.time >= i.sesSaati) { i.sesSaati = Time.time + i.ses.length; Cal(i.ses, i.yer, 0.55f); }
            if (i.gecen < i.sure) return;
            is_ = null;
            i.bitti?.Invoke();
        }

        // ------------------------------------------------------------ kapı
        public string KapiYazisi(SoygunKapi k)
        {
            if (BenKisi == null || BenKisi.Hal == KisiHali.Baygin) return null;
            if (k.Tur == KapiTuru.Hucre)
                return BenKisi.Hal == KisiHali.Hucrede ? null : k.Acik ? null : HucredeVar ? BenBekci ? "Nezaretteki var" : "Nezaret kapısını zorla (basılı tut)" : null;
            if (k.Acik) return $"{k.Ad}: kapat";
            if (BenBekci) return k.Kilitli ? $"{k.Ad} (kilitli): aç   ·   K: kilidi aç" : $"{k.Ad}: aç   ·   K: kilitle";
            if (!k.Kilitli) return $"{k.Ad}: aç";
            if (k.Tur == KapiTuru.Acil) return k.IcTarafta(KaosPlayer.Local.transform.position) ? "Acil çıkış: aç" : "Acil çıkış yalnızca içeriden açılır";
            if (k.Tur == KapiTuru.Kasa) return !GeceAcik ? null : BenKisi.Kart ? "Kartı okut (basılı tut)" : Matkap >= 0f ? null : "Matkabı kur (basılı tut, gürültülü)";
            return $"{k.Ad} kilitli: maymuncukla aç (basılı tut)";
        }

        bool HucredeVar { get { foreach (var k in kisiler) if (k.Hal == KisiHali.Hucrede) return true; return false; } }

        public void KapiKullan(SoygunKapi k)
        {
            if (string.IsNullOrEmpty(KapiYazisi(k))) return;
            if (k.Tur == KapiTuru.Hucre)
            {
                if (!BenBekci) IsBasla("Nezaret kapısı zorlanıyor", 6f, k.Yeri, () => Komut(Kom.Kapi, k.No, 2), sesler.maymuncuk, () => HucredeVar && !k.Acik);
                return;
            }
            if (k.Acik || BenBekci || !k.Kilitli) { Komut(Kom.Kapi, k.No); return; }
            if (k.Tur == KapiTuru.Acil) { if (k.IcTarafta(KaosPlayer.Local.transform.position)) Komut(Kom.Kapi, k.No); return; }
            if (k.Tur == KapiTuru.Kasa)
            {
                if (BenKisi.Kart) IsBasla("Kart okunuyor", 2f, k.Yeri, () => Komut(Kom.Kapi, k.No), null, () => !k.Acik);
                else IsBasla("Matkap kuruluyor", 3f, k.Yeri, () => Komut(Kom.Matkap), null, () => Matkap < 0f);
                return;
            }
            IsBasla("Kilit açılıyor", 5f, k.Yeri, () => Komut(Kom.Kapi, k.No, 2), sesler.maymuncuk, () => k.Kilitli && !k.Acik);
        }

        void MatkabaDokun()
        {
            if (!MatkapSikisti || BenBekci) return;
            IsBasla("Matkap düzeltiliyor", 3f, matkap.transform.position, () => Komut(Kom.Matkap), null, () => MatkapSikisti);
        }

        void AlarmDugmesi()
        {
            if (BenBekci) { if (GeceAcik && !AlarmCaliyor) Komut(Kom.AlarmBas); }
            else if (AlarmCaliyor) IsBasla("Alarm susturuluyor", 4f, transform.TransformPoint(plan.alarm), () => Komut(Kom.AlarmKapat), null, () => AlarmCaliyor);
        }

        // ------------------------------------------------------------ mal
        string MalYazisi(Mal m)
        {
            if (BenKisi == null || BenKisi.Hal == KisiHali.Baygin) return null;
            if (BenBekci) return m.Hal == MalHali.Yerde ? $"{m.Bilgi.Ad}: yerine geri koy" : null;
            if (m.Hal == MalHali.Yerinde && !GeceAcik || TasinanMali(BenKisi.Kimlik) != null) return null;
            if (m.Hal == MalHali.Tasinan) return m.Bilgi.IkiKisilik && m.Yardimci == Kimse ? $"{m.Bilgi.Ad}: ucundan tut" : null;
            return $"{m.Bilgi.Ad} al ({Ekran.Sayi(m.Deger)})";
        }

        void MaliKullan(Mal m)
        {
            if (string.IsNullOrEmpty(MalYazisi(m))) return;
            if (BenBekci || m.Hal != MalHali.Yerinde) { Komut(Kom.Al, m.No); return; }
            IsBasla($"{m.Bilgi.Ad} alınıyor", m.Bilgi.IkiKisilik ? 2.5f : 0.8f, m.Konum, () => Komut(Kom.Al, m.No), null, () => m.Hal == MalHali.Yerinde);
        }

        public string TasimaIpucu
        {
            get
            {
                var m = BenKisi != null ? TasinanMali(BenKisi.Kimlik) : null;
                if (m == null) return null;
                var bagaj = YakinArac(KaosPlayer.Local) != null;
                var yuk = m.Bilgi.IkiKisilik ? m.Yardimci == Kimse ? "   ·   çok ağır, bir arkadaş ucundan tutabilir" : "   ·   iki kişi taşıyorsunuz" : "";
                return $"{m.Bilgi.Ad} ({Ekran.Sayi(m.Deger)})   ·   Z: {(bagaj ? "bagaja koy" : "bırak")}{yuk}";
            }
        }

        /// <summary>Bagajı kullanılabilecek en yakın araç.</summary>
        static Arac YakinArac(KaosPlayer p)
        {
            if (p == null) return null;
            Arac en = null;
            var uzak = 3.9f;
            foreach (var a in BagajliAraclar())
            {
                if (a.Yandi) continue;
                var y = a.transform.InverseTransformPoint(p.transform.position);
                if (Mathf.Abs(y.y) > 2.5f) continue;
                var u = new Vector2(Mathf.Max(0f, Mathf.Abs(y.x) - 0.9f), Mathf.Max(0f, Mathf.Abs(y.z) - 2f)).magnitude;
                if (u >= Mathf.Min(uzak, 1.9f)) continue;
                uzak = u;
                en = a;
            }
            return en;
        }

        // ------------------------------------------------------------ alıcı ve öteki kişiler
        string AliciYazisi()
        {
            if (BenKisi == null || BenBekci) return null;
            var t = SatilikToplam(BenKisi.Kimlik);
            return t > 0 ? $"Alıcı: hepsini sat ({Ekran.Sayi(t)})" : "Alıcı: \"Malı getir, parayı al.\"";
        }

        public string GuvenlikYazisi(Guvenlik g)
        {
            if (BenKisi == null || BenBekci || BenKisi.Hal != KisiHali.Serbest || g.Hal == GuvenlikHali.Baygin) return null;
            if (g.Hal == GuvenlikHali.Kelepce) return "Omuz at";
            if (g.Rusvetli) return "\"Ben bir şey görmedim.\"";
            return RusvetOlur(g) ? $"Rüşvet ver ({Ekran.Sayi(NpcRusveti)})" : null;
        }

        public void GuvenlikKullan(Guvenlik g)
        {
            if (BenBekci || BenKisi.Hal != KisiHali.Serbest) return;
            if (g.Hal == GuvenlikHali.Kelepce) { Komut(Kom.Omuz, g.No); return; }
            if (!RusvetOlur(g) || bekleyenPara > 0) return;
            if (!Cuzdan.ParaHarca(NpcRusveti)) { Mesaj("Cebinde rüşvet verecek para yok", Ekran.Kirmizi); return; }
            bekleyenPara = NpcRusveti;
            rusvetBekler = Time.time + 6f;
            Komut(Kom.RusvetNpc, g.No);
        }

        string KisiYazisi(Kisi k)
        {
            if (BenKisi == null || BenKisi.Hal != KisiHali.Serbest || k.Arabada || k.Olu) return null;
            if (BenBekci) return k.Hal == KisiHali.Baygin ? $"{k.Ad}: kelepçele (basılı tut)" : null;
            if (k.Kimlik != Bekci) return null;
            if (KelepceVar) return $"{k.Ad}: omuz at";
            return GeceAcik ? $"{k.Ad} bekçi: {Ekran.Sayi(teklifMiktari)} rüşvet teklif et   ·   X: miktar" : null;
        }

        bool KelepceVar { get { foreach (var k in kisiler) if (k.Hal == KisiHali.Baygin && k.Kelepce > 0.01f) return true; return false; } }

        void KisiyiKullan(Kisi k)
        {
            if (string.IsNullOrEmpty(KisiYazisi(k))) return;
            if (BenBekci)
            {
                if (sersem > 0f) return;
                IsBasla("Kelepçe takılıyor", 99f, k.Yer, null, sesler.kelepce, () => k.Hal == KisiHali.Baygin && sersem <= 0f && (k.Yer - KaosPlayer.Local.transform.position).sqrMagnitude < 3.4f * 3.4f, () =>
                {
                    if (Time.time < komutSaati) return;
                    komutSaati = Time.time + 0.1f;
                    Komut(Kom.Kelepce, 0, 0, k.Kimlik);
                });
                return;
            }
            if (KelepceVar) { Komut(Kom.Omuz, 255, 0, k.Kimlik); return; }
            if (bekleyenPara > 0) return;
            if (!Cuzdan.ParaHarca(teklifMiktari)) { Mesaj("O kadar nakdin yok", Ekran.Kirmizi); return; }
            bekleyenPara = teklifMiktari;
            rusvetBekler = Time.time + 20f;
            Mesaj($"{k.Ad} kişisine {Ekran.Sayi(teklifMiktari)} teklif ettin", Color.white);
            Komut(Kom.RusvetTeklif, 0, teklifMiktari);
        }

        void ParaIade()
        {
            Cuzdan.ParaEkle(bekleyenPara);
            bekleyenPara = 0;
        }

        // ------------------------------------------------------------ tuşlar
        void Tuslar(KaosPlayer p, Keyboard tus)
        {
            if (BenKisi.Hal != KisiHali.Serbest || BenKisi.Arabada || sersem > 0f) return;
            if (tus.xKey.wasPressedThisFrame) teklifMiktari = teklifMiktari switch { 500 => 1000, 1000 => 2000, 2000 => 3000, _ => 500 };
            if (tus.zKey.wasPressedThisFrame) ZTusu(p);
            if (!bekciyim) return;
            if (tus.kKey.wasPressedThisFrame && p.Target is SoygunKapi k && k.Tur != KapiTuru.Hucre) Komut(Kom.Kapi, k.No, 1);
            if (tus.tKey.wasPressedThisFrame)
            {
                if (p.Weapons.Carried is SokTabancasi) p.Weapons.Release(true);
                else if (p.Weapons.Carried == null) p.Weapons.Carry(sokPrefab);
            }
            if (gelenTeklif.miktar > 0 && Time.time < gelenTeklif.bitis)
            {
                var kabul = tus.yKey.wasPressedThisFrame;
                if (kabul || tus.nKey.wasPressedThisFrame)
                {
                    Komut(Kom.RusvetCevap, kabul ? 1 : 0, 0, gelenTeklif.kim);
                    gelenTeklif = default;
                }
            }
        }

        void ZTusu(KaosPlayer p)
        {
            var arac = YakinArac(p);
            if (TasinanMali(BenKisi.Kimlik) != null)
            {
                if (arac == null) { Komut(Kom.Birak); return; }
                Tanit(arac);
                Komut(Kom.Bagaja, 0, arac.ParkYeri);
                return;
            }
            if (arac != null && BagajDolu((short)arac.ParkYeri) > 0) { Komut(Kom.Bagajdan, 0, arac.ParkYeri); return; }
            if (!bekciyim || !GeceAcik) return;
            if (civiler.Count >= EnCokCivi) { Mesaj("İki çivili şeridini de serdin", Ekran.Soluk); return; }
            var yer = p.transform.position + p.transform.forward * 2f;
            if (Physics.Raycast(yer + Vector3.up * 1.2f, Vector3.down, out var h, 4f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) Komut(Kom.Civi, 0, Mathf.RoundToInt(p.transform.eulerAngles.y * 10f), 0, h.point + Vector3.up * 0.01f);
        }

        /// <summary>Odadakiler de görsün diye aracı kayda geçirir.</summary>
        void Tanit(Arac a)
        {
            if (ag != null && ag.Bagli && a != null && a.ParkYeri >= 0 && (AracDunya.Instance == null || !AracDunya.Instance.Uzaktan.Contains(a))) ag.AracAl(a);
        }

        // ------------------------------------------------------------ yük ve araç
        /// <summary>Yükle halatla uçulmaz: takım çıkar. Yerde ve nezarette de öyle.</summary>
        void TakimiCikar()
        {
            if (!Kasnak.KasnakTakimi.Giyili) return;
            var yuk = TasinanMali(BenKisi.Kimlik) != null;
            if (!yuk && BenKisi.Hal == KisiHali.Serbest) return;
            Kasnak.KasnakTakimi.Ornek.Cikar();
            if (yuk) Mesaj("Elin doluyken halatla uçulmaz", Ekran.Soluk);
        }

        void YukuUygula(KaosPlayer p, float dt)
        {
            var m = TasinanMali(BenKisi.Kimlik);
            var tasiyor = m != null && !p.Health.IsDead;
            if (tasiyor && BenKisi.Arabada)
            {
                if (Time.time > komutSaati) { komutSaati = Time.time + 0.5f; Tanit(Arac.Surulen); Komut(Kom.Bagaja, 0, BenKisi.AracNo); }
            }
            else if (tasiyor && !(p.Weapons.Carried is TasinanMal)) p.Weapons.Carry(tasinanPrefab);
            if (!tasiyor && eldeMal && p.Weapons.Carried is TasinanMal) p.Weapons.Release(BenKisi.Hal == KisiHali.Serbest);
            eldeMal = tasiyor;
            if (!tasiyor || !p.ControlEnabled || p.IsSeated || !p.enabled) return;

            // ağır yük yavaşlatır: bu karede gidilenin bir kısmı geri alınır
            var carpan = m.Bilgi.IkiKisilik && m.Yardimci != Kimse ? 0.8f : m.Bilgi.Hiz;
            var git = Vector3.ProjectOnPlane(p.transform.position - sonYer, Vector3.up);
            if (carpan >= 1f || git.sqrMagnitude > 1f || git.sqrMagnitude < 1e-8f) return;
            if (p.TryGetComponent<CharacterController>(out var c) && c.enabled) c.Move(-git * (1f - carpan));
        }

        void AracaBak(KaosPlayer p)
        {
            var a = Arac.Surulen;
            if (a == null) { patlak = null; gecilenCivi.Clear(); return; }
            var f = a.Fizik;
            for (var i = 0; i < civiler.Count; i++)
            {
                if (gecilenCivi.Contains(i) || (civiler[i].yer - a.transform.position).sqrMagnitude > 25f) continue;
                var yon = Quaternion.Inverse(Quaternion.Euler(0f, civiler[i].yon, 0f));
                var y = yon * (a.transform.position - civiler[i].yer);
                if (Mathf.Abs(y.x) > 2.9f || Mathf.Abs(y.z) > 1.7f || Mathf.Abs(y.y) > 1.5f || Mathf.Abs(f.Hiz) < 1.5f) continue;
                gecilenCivi.Add(i);
                patlak = a;
                for (var t = 0; t < Mathf.Min(4, f.Tekerler.Length); t++) f.TekerYamult(t, 0.75f);
                Cal(sesler.lastik, a.transform.position, 1f);
                Mesaj("Lastikler patladı!", Ekran.Kirmizi);
            }
            if (patlak != a) return;
            var hiz = f.Govde.linearVelocity;
            const float sinir = 11.5f;   // patlak lastikle saatte kırk küsur
            if (hiz.magnitude > sinir) f.Govde.linearVelocity = Vector3.Lerp(hiz, hiz.normalized * sinir, 1f - Mathf.Exp(-2.2f * Time.deltaTime));
        }

        /// <summary>Çarpma yalnızca aracı yönetenin bilgisayarında ölçülür, bagajdaki mal için patrona bildirilir.</summary>
        void Carpildi(AracHasar h, Darbe d)
        {
            if (Time.time < sonrakiDarbe || d.Siddet < 0.12f || BenKisi == null || !h.TryGetComponent<Arac>(out var a) || BagajDolu((short)a.ParkYeri) == 0) return;
            sonrakiDarbe = Time.time + 0.4f;
            Komut(Kom.Darbe, Mathf.RoundToInt(Mathf.Clamp01(d.Siddet) * 255f), a.ParkYeri);
        }

        // ------------------------------------------------------------ bayılma, nezaret
        void HaliUygula(KaosPlayer p, Keyboard tus, float dt)
        {
            sersem = Mathf.Max(0f, sersem - dt);
            var hal = p.Health.IsDead ? KisiHali.Serbest : BenKisi.Hal;
            if (hal != sonHal)
            {
                if (hal == KisiHali.Baygin) { p.Stand(); KameradanKalk(p); baygin = 0f; is_ = null; panoAcik = false; p.enabled = false; EliBosalt(p); }
                else if (sonHal == KisiHali.Baygin) Kalkis(p);
                if (hal == KisiHali.Hucrede)
                {
                    KameradanKalk(p);
                    p.Teleport(transform.TransformPoint(plan.hucre) + Vector3.up * 0.05f, Quaternion.Euler(0f, transform.eulerAngles.y + 160f, 0f));
                    EliBosalt(p);
                }
                else if (sonHal == KisiHali.Hucrede) ElimiBosalt();
                sonHal = hal;
            }
            if (hal != KisiHali.Baygin) return;
            // yerde: gövde yatar, kamera yana devrilir, tuşlar yalnızca çırpınmaya yarar
            baygin = Mathf.MoveTowards(baygin, 1f, dt * 3.5f);
            var o = Mathf.SmoothStep(0f, 1f, baygin);
            p.Motor.Tick(new MoveInput { SpeedMultiplier = 1f, Crouch = true });
            p.CameraRig.Tick(0f);
            var k = p.View.transform;
            k.localPosition = Vector3.Lerp(k.localPosition, new Vector3(0.1f, 0.34f, 0f), o);
            k.localRotation = Quaternion.Slerp(k.localRotation, Quaternion.Euler(-14f, 0f, 62f), o) * Quaternion.Euler(0f, 0f, Mathf.Sin(Time.time * 31f) * 2.2f * (1f - Mathf.Clamp01(BayginlikSuresi - BenKisi.Sure)));
            p.Character.Pose(new CharacterPose { Grounded = true });
            p.Character.transform.localRotation = Quaternion.Euler(-90f * o, 0f, 0f);
            if (BenKisi.Kelepce > 0f && !p.MenuOpen && tus.spaceKey.wasPressedThisFrame) Komut(Kom.Cirpin);
        }

        void EliBosalt(KaosPlayer p)
        {
            if (p.Weapons.Carried == null || p.Weapons.Carried is SokTabancasi or TasinanMal) p.Weapons.Carry(tasinanPrefab);
            elBos = true;
        }

        void ElimiBosalt()
        {
            var p = KaosPlayer.Local;
            if (elBos && p != null && p.Weapons.Carried is TasinanMal) p.Weapons.Release(true);
            elBos = false;
        }

        void Kalkis(KaosPlayer p)
        {
            if (!p.enabled) p.enabled = true;
            if (baygin <= 0f) return;
            baygin = 0f;
            p.Character.transform.localRotation = Quaternion.identity;
            if (BenKisi.Hal != KisiHali.Hucrede) ElimiBosalt();
        }

        // ------------------------------------------------------------ bekçi
        void RoluUygula(KaosPlayer p)
        {
            var ben = BenBekci;
            if (ben != bekciyim)
            {
                bekciyim = ben;
                if (!ben)
                {
                    KameradanKalk(p);
                    if (p.Weapons.Carried is SokTabancasi) p.Weapons.Release(true);
                    gelenTeklif = default;
                }
            }
            if (ben && p.Health.IsDead && sonVuran != Kimse && Time.time - sonVuranSaati < 6f)
            {
                Komut(Kom.BekciOldurdu, 0, 0, sonVuran);
                sonVuran = Kimse;
                bekciDonus = Time.time + BekciDonus;
            }
            // haritada kaçanın yalnızca son görüldüğü yer çıkar
            Kisi kacan = null;
            if (ben) foreach (var k in kisiler) if (k.Aranma > 0f && (kacan == null || k.Aranma > kacan.Aranma)) kacan = k;
            if (kacan != null && gorulenIsaret == null) gorulenIsaret = Minimap.Minimap.Ekle(kacan.SonGorulen, Minimap.Simge.Nokta, "Son görülen", new Color(1f, 0.25f, 0.2f), true);
            else if (kacan == null && gorulenIsaret != null) { Minimap.Minimap.Sil(gorulenIsaret); gorulenIsaret = null; }
            if (kacan != null) gorulenIsaret.Yer = kacan.SonGorulen;
        }

        /// <summary>Şok tabancası ateşlendi: menzilde oyuncu varsa patrona sorulur.</summary>
        public void SokAt(Ray isin, Vector3 namlu)
        {
            var p = KaosPlayer.Local;
            ulong hedef = Kimse;
            if (p.RaycastPastSelf(isin.origin, isin.direction, out var h, SokTabancasi.Menzil + 2.5f))
            {
                var u = h.collider.GetComponentInParent<Online.UzakOyuncu>();
                if (u != null) hedef = u.Kimlik;
            }
            Komut(Kom.Sok, 0, Mathf.RoundToInt(p.transform.eulerAngles.y * 10f), hedef, namlu);
        }

        void KameralaraOtur()
        {
            if (!BenBekci || kameradayim) return;
            kameradayim = true;
            panoAcik = false;
            is_ = null;
            KaosPlayer.Local.enabled = false;
            KaosPlayer.Local.Motor.Stop();
        }

        void KameradanKalk(KaosPlayer p)
        {
            if (!kameradayim) return;
            kameradayim = false;
            KamerayiGeriKoy();
            p.enabled = true;
        }

        void KameraTuslari(KaosPlayer p, Keyboard tus)
        {
            if (tus.eKey.wasPressedThisFrame || tus.escapeKey.wasPressedThisFrame || !BenBekci) { KameradanKalk(p); return; }
            var n = kameralar.Length;
            if (tus.dKey.wasPressedThisFrame || tus.rightArrowKey.wasPressedThisFrame) bakilanKamera = (bakilanKamera + 1) % n;
            if (tus.aKey.wasPressedThisFrame || tus.leftArrowKey.wasPressedThisFrame) bakilanKamera = (bakilanKamera + n - 1) % n;
            for (var i = 0; i < Mathf.Min(9, n); i++) if (tus[Key.Digit1 + i].wasPressedThisFrame) bakilanKamera = i;
            if (tus.kKey.wasPressedThisFrame && KameradakiKapi is { } k) Komut(Kom.UzaktanKilit, k.No);
            if (tus.spaceKey.wasPressedThisFrame && GeceAcik && !AlarmCaliyor) Komut(Kom.AlarmBas, 1, 0, 0, kameralar[bakilanKamera].position + kameralar[bakilanKamera].forward * 5f - Vector3.up * 2f);
        }

        /// <summary>Bakılan kameranın ortasına en yakın kapı.</summary>
        SoygunKapi KameradakiKapi
        {
            get
            {
                SoygunKapi en = null;
                var aci = 40f;
                var c = kameralar[bakilanKamera];
                if ((KirikKamera >> bakilanKamera & 1) != 0) return null;
                foreach (var k in kapilar)
                {
                    if (k.Tur is KapiTuru.Es or KapiTuru.Hucre) continue;
                    var f = k.Yeri - c.position;
                    var a = Vector3.Angle(c.forward, f);
                    if (a >= aci || f.sqrMagnitude > 34f * 34f || !guvenlikler[0].Acik(c.position, k.Yeri - f.normalized * 0.4f)) continue;
                    aci = a;
                    en = k;
                }
                return en;
            }
        }

        void KamerayiTasi(KaosPlayer p)
        {
            if (!kameradayim) return;
            var k = p.View.transform;
            kamYerel = k.localPosition;
            kamYerelYon = k.localRotation;
            kamFov = p.View.fieldOfView;
            kamTasindi = true;
            var c = kameralar[bakilanKamera];
            k.SetPositionAndRotation(c.position + c.forward * 0.35f, c.rotation * Quaternion.Euler(0f, Mathf.Sin(Time.time * 0.45f) * 14f, 0f));
            p.View.fieldOfView = 78f;
            // eldeki eşya kamera görüntüsüne girmez
            p.View.GetComponentsInChildren(true, eldekiler);
            foreach (var r in eldekiler) r.forceRenderingOff = true;
        }
        readonly System.Collections.Generic.List<Renderer> eldekiler = new();

        void KamerayiGeriKoy()
        {
            if (!kamTasindi || dinlenen == null) return;
            kamTasindi = false;
            dinlenen.View.transform.SetLocalPositionAndRotation(kamYerel, kamYerelYon);
            dinlenen.View.fieldOfView = kamFov;
            foreach (var r in eldekiler) if (r != null) r.forceRenderingOff = false;
            eldekiler.Clear();
        }

        // ------------------------------------------------------------ pano
        int panoKaresi;
        void PanoyuAc()
        {
            panoAcik = true;
            panoKaresi = Time.frameCount;
            acikPano = null;
            foreach (var t in panolar) if (acikPano == null || (t.position - KaosPlayer.Local.transform.position).sqrMagnitude < (acikPano.position - KaosPlayer.Local.transform.position).sqrMagnitude) acikPano = t;
        }

        void PanoTuslari(KaosPlayer p, Keyboard tus)
        {
            if (acikPano == null || (acikPano.position - p.transform.position).sqrMagnitude > 4.5f * 4.5f) { panoAcik = false; return; }
            if (tus.eKey.wasPressedThisFrame && Time.frameCount != panoKaresi) { panoAcik = false; return; }
            if (tus.yKey.wasPressedThisFrame) Komut(bekciyim ? Kom.BekciBirak : Kom.BekciOl);
        }

        // ------------------------------------------------------------ olaylar
        AudioClip SesAl(SesNo n) => n switch { SesNo.Telsiz => sesler.telsiz, SesNo.Kirilma => sesler.kirilma, SesNo.Birak => sesler.birak, SesNo.KapiKapat => sesler.kapiKapat, _ => sesler.lastik };

        string Isim(ulong id) => id == Ben ? "Sen" : Bul(id)?.Ad ?? "Güvenlik";

        void OlayGeldi(Ol ol, ulong kim, byte a, int b, ulong h, Vector3 v, Vector3 w)
        {
            var p = KaosPlayer.Local;
            if (p == null || BenKisi == null) return;
            var ben = kim == Ben;
            var ilgili = BenBekci || BenKisi.Ekip;
            switch (ol)
            {
                case Ol.Ses: Cal(SesAl((SesNo)a), v, 0.8f); break;
                case Ol.Goruldu: if (ben) { p.Sounds.Play(sesler.fark, 0.7f); Mesaj("Görüldün! Kaç ya da izini kaybettir", Ekran.Kirmizi); } else if (BenBekci) Mesaj($"{Isim(kim)} görüldü", Ekran.Altin); break;
                case Ol.Kacti: if (ben) Mesaj("İzini kaybettirdin", Ekran.Yesil); else if (BenBekci) Mesaj($"{Isim(kim)} gözden kayboldu", Ekran.Soluk); break;
                case Ol.Alarm: if (ilgili || Yakinda) Mesaj("ALARM ÇALIYOR! Destek yolda", Ekran.Kirmizi); break;
                case Ol.AlarmSustu: if (ilgili) Mesaj("Alarm sustu", Color.white); break;
                case Ol.Bayildi: if (!ben && ilgili) Mesaj($"{Isim(kim)} şok yedi, yerde!", BenBekci ? Ekran.Altin : Ekran.Kirmizi); break;
                case Ol.Yakalandi:
                    Cal(sesler.kelepce, Bul(kim)?.Yer ?? transform.position, 1f);
                    if (ben) Mesaj("Yakalandın. Arkadaşların nezaret kapısını kırabilir", Ekran.Kirmizi);
                    else Mesaj(h == Ben ? $"{Isim(kim)} kelepçelendi" : $"{Isim(kim)} yakalandı, nezarette", BenBekci ? Ekran.Yesil : Ekran.Kirmizi);
                    break;
                case Ol.Salindi:
                    if (!ben) break;
                    p.Teleport(transform.TransformPoint(plan.birak) + Vector3.up * 0.1f, Quaternion.Euler(0f, transform.eulerAngles.y + 180f, 0f));
                    Mesaj("Serbest bırakıldın", Color.white);
                    break;
                case Ol.Kurtarildi: Mesaj(ben ? "Kapı kırıldı, kaç!" : $"{Isim(kim)} nezaretten kaçtı", BenBekci ? Ekran.Kirmizi : Ekran.Yesil); break;
                case Ol.Sok: SokCiz(v, w); break;
                case Ol.Hasar: if (ben && a < guvenlikler.Count && BenKisi.Hal == KisiHali.Serbest) p.Health.TakeDamage(b / 10f, guvenlikler[a].gameObject); break;
                case Ol.Sersem:
                    if (!ben) break;
                    sersem = 2.2f;
                    is_ = null;
                    if (v != Vector3.zero) p.Motor.AddVelocity((p.transform.position - v).normalized * 6f + Vector3.up * 1.5f);
                    Mesaj("Omuz yedin!", Ekran.Kirmizi);
                    break;
                case Ol.Odeme: Odendi((OdemeTuru)a, ben, kim, b, h, p); break;
                case Ol.Hasarlandi:
                    if (a < mallar.Count && ilgili && !BenBekci) Mesaj($"{mallar[a].Bilgi.Ad} hasar gördü: -{Ekran.Sayi(b)}", Ekran.Kirmizi);
                    if (a < mallar.Count && mallar[a].Tur is MalTuru.Vazo) Cal(sesler.kirilma, v, 0.5f);
                    break;
                case Ol.BagajDolu: if (ben) Mesaj("Bagajda yer kalmadı", Ekran.Kirmizi); break;
                case Ol.KartAlindi: if (ben) { p.Sounds.Play(sesler.fark, 0.6f); Mesaj("Kasa kartı sende: kasa dairesi sessizce açılır", Ekran.Yesil); } else if (BenKisi.Ekip) Mesaj($"Kasa kartı {Isim(kim)} oyuncusunda", Ekran.Yesil); break;
                case Ol.KameraGordu: if (BenBekci) Mesaj($"Kamera {a + 1} ({plan.kameralar[a].ad}): hareket var", Ekran.Altin); else if (ben) Mesaj("Kameraya yakalandın, güvenlik bakmaya geliyor", Ekran.Kirmizi); break;
                case Ol.MatkapSikisti: if (BenKisi.Ekip) Mesaj("Matkap sıkıştı, başına dön", Ekran.Kirmizi); break;
                case Ol.KasaAcildi: if (ilgili) Mesaj("Kasa dairesi açıldı", BenBekci ? Ekran.Kirmizi : Ekran.Yesil); break;
                case Ol.Destek: if (ilgili) Mesaj("Destek güvenlik geldi", BenBekci ? Ekran.Yesil : Ekran.Kirmizi); break;
                case Ol.Ihanet: if (BenKisi.Ekip) Mesaj("Rüşvet yiyen güvenlik sizi sattı!", Ekran.Kirmizi); break;
                case Ol.GeceBasladi: Mesaj("Gece oldu: panoda yeni işler var", Ekran.Altin); break;
                case Ol.BekciOldu: Mesaj(ben ? "Bu gecenin bekçisi sensin. T: şok tabancası, Z: çivili şerit, güvenlik odasında kameralar" : $"Bu gece bekçi: {Isim(kim)}", Ekran.Altin); panoAcik &= !ben; break;
                case Ol.BekciOlmadi: if (ben) Mesaj(a == 1 ? "Bu gece soyguna karıştın, bekçi olamazsın" : Bekci != Kimse ? "Bu gecenin bekçisi belli" : "Bekçilik için odada en az iki kişi olmalı", Ekran.Kirmizi); break;
                case Ol.BekciAyrildi: Mesaj(ben ? "Bekçiliği bıraktın" : "Bekçi işi bıraktı", Color.white); break;
                case Ol.BekciDondu: if (ben) { p.Teleport(transform.TransformPoint(plan.ekran + new Vector3(2.5f, 0f, 0f) - Vector3.up * plan.ekran.y) + Vector3.up * 0.1f, Quaternion.identity); Mesaj("Göreve döndün", Color.white); } break;
                case Ol.RusvetTeklif: if (ben) { gelenTeklif = (h, b, Time.time + 14f); p.Sounds.Play(sesler.fark, 0.6f); } break;
                case Ol.RusvetSonuc:
                    if (!ben || bekleyenPara == 0) break;
                    if (a == 0) { ParaIade(); Mesaj("Rüşvet kabul edilmedi, para cebinde", Ekran.Kirmizi); }
                    else { bekleyenPara = 0; Mesaj(a == 2 ? "Güvenlik parayı aldı, bir dakika görmezden gelecek" : "Bekçi parayı aldı. Sözünü tutar mı bilinmez", Ekran.Yesil); }
                    break;
                case Ol.MaasYandi: if (ben) Mesaj("Rüşvet alırken görüldün: bu gecenin maaşı yandı", Ekran.Kirmizi); break;
            }
        }

        void Odendi(OdemeTuru tur, bool ben, ulong kim, int miktar, ulong h, KaosPlayer p)
        {
            if (!ben)
            {
                if (tur == OdemeTuru.Geri && BenKisi.Ekip) Mesaj("Bekçi bir malı yerine koydu", Ekran.Kirmizi);
                return;
            }
            if (miktar > 0) { Cuzdan.ParaEkle(miktar); p.Sounds.Play(sesler.para, 0.8f); }
            var s = Ekran.Sayi(miktar);
            Mesaj(tur switch
            {
                OdemeTuru.Satis => h > 1 ? $"Mal satıldı: payına {s} düştü ({h} kişi)" : $"Mal satıldı: +{s}",
                OdemeTuru.Maas => miktar == 0 ? "Gece bitti, maaş yok" : Satilan == 0 ? $"Kimse bir şey satamadı: maaş ve ödül +{s}" : $"Gece bitti: maaş +{s}",
                OdemeTuru.Yakalama => $"Yakalama ödülü: +{s}",
                OdemeTuru.Geri => $"Malı geri koydun: +{s}",
                _ => $"{Isim(h)} parayı verdi: +{s}",
            }, miktar > 0 ? Ekran.Yesil : Ekran.Kirmizi);
        }
    }
}
