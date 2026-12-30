using System;
using Kaos.Araclar;
using UnityEngine;

namespace Kaos.Online
{
    /// <summary>
    /// Odadaki başka bir oyuncunun görünen gövdesi. Gelen paketlerin arasını yumuşatır, silahını ve atışını gösterir.
    /// Üstündeki Health bir kopyadır: bu bilgisayardaki oyuncu vurunca hasar asıl sahibine gönderilir.
    /// </summary>
    public class UzakOyuncu : MonoBehaviour, IKillerName
    {
        const float Yumusatma = 14f;
        const float IsinlanmaUzakligi = 8f;
        /// <summary>Paket gecikirse en çok bu kadar süre aynı hızla ilerletilir.</summary>
        const float EnUzunTahmin = 0.25f;
        /// <summary>Vurduktan sonra kopyanın canı bu süre boyunca eski paketle geri dolmasın.</summary>
        const float VurusBekleme = 0.5f;

        KaosCharacter karakter;
        AnimationClip surus, oturma;
        CapsuleCollider govde;
        Health can;
        AudioSource ses;
        OyuncuDurumu durum;
        Vector3 hiz;
        string silah = "";
        float sonPaket, sonVurus = -99f, yatis;
        bool ilk = true, bastir, aracta;

        /// <summary>Oyuncunun kendinde olmayan silahların görünüşü: ad, gövdenin elinde duran model.</summary>
        public static readonly System.Collections.Generic.Dictionary<string, HeldModel> EkSilahlar = new();
        /// <summary>Başka özelliklerin silahlarının atış sesleri.</summary>
        public static readonly System.Collections.Generic.Dictionary<string, AudioClip> EkSesler = new();

        string IKillerName.KillerName => Ad;
        public ulong Kimlik { get; private set; }
        public KaosCharacter Karakter => karakter;
        public string Ad => durum.Ad;
        public bool Hazir => durum.Var(OyuncuDurumu.Bayrak.Hazir);
        public float CanOrani => Mathf.Clamp01(can.Current / can.Max);
        public float Sessizlik => Time.unscaledTime - sonPaket;
        /// <summary>Mikrofonundan gelen ses.</summary>
        public SesOynatici Konusma { get; private set; }
        public bool Susturuldu { get; set; }
        public Vector3 BasUstu => aracta ? transform.position + Vector3.up * 1.7f : karakter.Head.position + Vector3.up * 0.42f;

        /// <summary>Bu bilgisayardaki oyuncu onu vurdu: kimlik, hasar.</summary>
        public event Action<ulong, float> Vuruldu;
        public Func<short, Arac> AracBul { get; set; }
        public Func<string, AudioClip> SilahSesiBul { get; set; }

        public static UzakOyuncu Olustur(ulong kimlik, KaosCharacter prefab, AnimationClip surus, AnimationClip oturma, OyuncuDurumu durum)
        {
            var obje = new GameObject($"Uzak Oyuncu ({durum.Ad})");
            obje.transform.SetPositionAndRotation(durum.Yer, Quaternion.Euler(0f, durum.Yon, 0f));
            var u = obje.AddComponent<UzakOyuncu>();
            u.Kimlik = kimlik;
            u.surus = surus;
            u.oturma = oturma;
            u.Kur(prefab);
            u.durum.Atis = durum.Atis;
            u.Guncelle(durum);
            return u;
        }

        void Kur(KaosCharacter prefab)
        {
            karakter = Instantiate(prefab, transform);
            karakter.transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
            // Pozu ağdan gelen bilgiyle biz veriyoruz, kendi hareketine bakıp ikinci kez hesaplamasın
            karakter.enabled = false;
            govde = gameObject.AddComponent<CapsuleCollider>();
            govde.radius = 0.36f;
            var rb = gameObject.AddComponent<Rigidbody>();
            rb.isKinematic = true;
            can = gameObject.AddComponent<Health>();
            can.Damaged += HasarAldi;
            ses = gameObject.AddComponent<AudioSource>();
            ses.playOnAwake = false;
            ses.spatialBlend = 1f;
            ses.minDistance = 4f;
            ses.maxDistance = 180f;
            ses.dopplerLevel = 0f;
            Konusma = SesOynatici.Olustur(transform, true);
        }

        /// <summary>Oyuncunun seçtiği karakteri giydirir (Kaos.Karakter).</summary>
        public KaosCharacter KarakterDegistir(KaosCharacter prefab)
        {
            var eski = karakter;
            karakter = Instantiate(prefab, transform);
            karakter.transform.SetLocalPositionAndRotation(eski.transform.localPosition, eski.transform.localRotation);
            karakter.enabled = false;
            karakter.SelfDriven = false;
            eski.MoveAttached(karakter);
            eski.gameObject.SetActive(false);
            Destroy(eski.gameObject);
            SilahiTazele();
            return karakter;
        }

        void HasarAldi(float miktar, GameObject kaynak)
        {
            // Yalnızca benim verdiğim hasar gönderilir; patlama gibi ortak olayları herkes kendi oyuncusu için hesaplar
            if (bastir || KaosPlayer.Local == null || kaynak != KaosPlayer.Local.gameObject) return;
            sonVurus = Time.time;
            Vuruldu?.Invoke(Kimlik, miktar);
        }

        public void Guncelle(OyuncuDurumu yeni)
        {
            var atti = yeni.Atis != durum.Atis;
            durum = yeni;
            sonPaket = Time.unscaledTime;
            // Bindiği araç park yerine dönüp kapandıysa onunla birlikte görünmez kalmasın (kapalıyken LateUpdate çalışmaz)
            if (!gameObject.activeInHierarchy) Bindir(null);
            karakter.Act(yeni.Var(OyuncuDurumu.Bayrak.Suruyor) ? surus : yeni.Var(OyuncuDurumu.Bayrak.Oturuyor) ? oturma : null);
            SilahGoster(yeni.Silah);
            CaniEsitle(yeni.Can);
            if (atti && !ilk) AtisGoster();
        }

        void CaniEsitle(float yeni)
        {
            if (Time.time - sonVurus < VurusBekleme || Mathf.Approximately(yeni, can.Current)) return;
            bastir = true;
            if (yeni > can.Current) can.ResetHealth();
            can.TakeDamage(can.Current - yeni);
            bastir = false;
        }

        /// <summary>Başka bir özellik elindekini geçici değiştirdiyse kendi silahını geri verir.</summary>
        public void SilahiTazele()
        {
            var ad = silah;
            silah = null;
            SilahGoster(ad ?? "");
        }

        void SilahGoster(string ad)
        {
            if (ad == silah) return;
            silah = ad;
            HeldModel model = null;
            foreach (var s in KaosPlayer.Local.Weapons.All) if (s.DisplayName == ad) model = s.BodyModel;
            if (model == null) EkSilahlar.TryGetValue(ad, out model);
            karakter.Hold(model);
        }

        void AtisGoster()
        {
            var klip = SilahSesiBul?.Invoke(silah);
            foreach (var s in KaosPlayer.Local.Weapons.All) if (s.DisplayName == silah && s.ShotSound is { } atis) klip = atis;
            if (klip != null) ses.PlayOneShot(klip, 0.8f);
            var yon = Quaternion.Euler(durum.Egim, durum.Yon, 0f) * Vector3.forward;
            var goz = transform.position + Vector3.up * (durum.Var(OyuncuDurumu.Bayrak.Egik) ? 1.05f : 1.65f);
            var bas = goz + yon * 0.6f;
            var fx = KaosPlayer.Local.Fx;
            if (Physics.Raycast(bas, yon, out var h, 500f, ~0, QueryTriggerInteraction.Ignore))
            {
                fx.Tracer(karakter.RightHand.position + yon * 0.4f, h.point);
                fx.Impact(h.point, h.normal);
            }
            else fx.Tracer(karakter.RightHand.position + yon * 0.4f, bas + yon * 500f);
        }

        void LateUpdate()
        {
            var dt = Time.deltaTime;
            if (dt <= 0f) return;

            var suruyor = durum.Var(OyuncuDurumu.Bayrak.Suruyor);
            var arac = suruyor ? AracBul?.Invoke(durum.AracNo) : null;
            Bindir(arac);
            if (!aracta) Yuru(dt, suruyor);

            var egik = durum.Var(OyuncuDurumu.Bayrak.Egik) || durum.Var(OyuncuDurumu.Bayrak.Kayiyor);
            // Ölen yere yığılır, yeniden doğana kadar mermiyi de durdurmaz
            var olu = can.IsDead;
            yatis = Mathf.MoveTowards(yatis, olu ? 1f : 0f, dt * (olu ? 2.5f : 100f));
            if (!aracta) karakter.transform.SetLocalPositionAndRotation(Vector3.up * (0.12f * yatis), Quaternion.Euler(-90f * Mathf.SmoothStep(0f, 1f, yatis), 0f, 0f));
            govde.enabled = !suruyor && !olu;
            govde.height = egik ? 1.2f : 1.8f;
            govde.center = Vector3.up * (govde.height * 0.5f + 0.02f);

            var oturuyor = suruyor || durum.Var(OyuncuDurumu.Bayrak.Oturuyor);
            karakter.Pose(new CharacterPose
            {
                Velocity = oturuyor ? Vector3.zero : hiz,
                Grounded = durum.Var(OyuncuDurumu.Bayrak.Yerde),
                Crouching = durum.Var(OyuncuDurumu.Bayrak.Egik),
                Sliding = durum.Var(OyuncuDurumu.Bayrak.Kayiyor),
                LookPitch = durum.Egim,
            });
        }

        /// <summary>Sürücüyü aracın koltuğuna oturtur, inince geri alır.</summary>
        void Bindir(Arac arac)
        {
            var koltuk = arac != null ? arac.Surucu : null;
            if (transform.parent == koltuk) return;
            transform.SetParent(koltuk, false);
            aracta = koltuk != null;
            transform.localScale = Vector3.one;
            if (aracta) transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
            else ilk = true;
        }

        void Yuru(float dt, bool suruyor)
        {
            var hedef = durum.Yer + durum.Hiz * Mathf.Min(Sessizlik, EnUzunTahmin);
            var yon = Quaternion.Euler(0f, durum.Yon, 0f);
            if (ilk || (hedef - transform.position).sqrMagnitude > IsinlanmaUzakligi * IsinlanmaUzakligi)
            {
                ilk = false;
                transform.SetPositionAndRotation(hedef, yon);
                hiz = durum.Hiz;
                return;
            }
            var oran = 1f - Mathf.Exp(-Yumusatma * dt);
            transform.SetPositionAndRotation(Vector3.Lerp(transform.position, hedef, oran), Quaternion.Slerp(transform.rotation, yon, oran));
            hiz = Vector3.Lerp(hiz, suruyor ? Vector3.zero : durum.Hiz, oran);
        }
    }
}
