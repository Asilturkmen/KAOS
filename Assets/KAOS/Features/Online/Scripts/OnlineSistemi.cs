using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using Kaos.Araclar;
using Unity.Collections;
using Unity.Netcode;
using Unity.Netcode.Transports.UTP;
using Unity.Services.Authentication;
using Unity.Services.Core;
using Unity.Services.Multiplayer;
using UnityEngine;

namespace Kaos.Online
{
    /// <summary>
    /// Online oda (Unity Relay, en çok 4 kişi): oda kurma, kodla ya da listeden girme, lobi, mesajların dağıtımı.
    /// Herkes kendi oyuncusunu ve sürdüğü aracı yönetir, hâlini saniyede 20 kez gönderir; odayı kuran, mesajları diğerlerine iletir.
    /// Ekran kısmı OnlineEkran.cs, araçlar OnlineAraclar.cs içinde.
    /// </summary>
    public partial class OnlineSistemi : MonoBehaviour
    {
        enum Tur : byte { Durum, Arac, AracBitti, AracHasari, Hasar, Oldum, Basla, Ozel, Ses, Ezik }

        [Serializable]
        class SilahSesi
        {
            public string ad;
            public AudioClip klip;
        }

        const string Mesaj = "kaos";
        const string SurumAnahtari = "surum";
        /// <summary>Netcode bağlantı sürümü: sürüm kontrolü olmayan eski yapılar (0) yeni odaya hiç giremez.</summary>
        const ushort AgSurumu = 1;
        const string AdAnahtari = "kaos.online.ad";
        const ulong Herkes = ulong.MaxValue;
        const int EnCokOyuncu = 4;
        const int EnBuyukPaket = 1000;
        const float GondermeAraligi = 1f / 20f;
        const float KopmaSuresi = 4f;
        const float GeriSayim = 3f;

        [SerializeField] KaosCharacter karakterPrefab;
        [SerializeField] AnimationClip surusKlibi, oturmaKlibi;
        [SerializeField] SilahSesi[] silahSesleri;

        readonly Dictionary<ulong, UzakOyuncu> uzaklar = new();
        readonly Dictionary<ulong, (int vurdu, int oldu)> skor = new();
        readonly List<ulong> silinecek = new();
        NetworkManager ag;
        ISession oda;
        OnlineAraclar araclar;
        KaosPlayer dinlenen;
        Weapon sonSilah;
        string ad, kod = "", bilgi = "";
        float girisSaati = -99f;
        float sonrakiGonderme, baslamaSaati = -1f, sonVurulma = -99f;
        ulong sonVuran;
        int sonMermi;
        byte atis;
        bool mesgul, hazir, listede;

        ulong Ben => ag.LocalClientId;
        bool Kurucu => ag.IsServer;

        void Start()
        {
            Ornek = this;
            KaosMenu.SayfaEkle("Online", Panel);
            ad = PlayerPrefs.GetString(AdAnahtari, "Oyuncu");
            araclar = new OnlineAraclar(this);
            SesBasla();
            // Kapalı objede kurulur ki NetworkManager uyandığında ayarı hazır olsun
            var obje = new GameObject("Online Ag");
            obje.SetActive(false);
            var tasiyici = obje.AddComponent<UnityTransport>();
            ag = obje.AddComponent<NetworkManager>();
            ag.NetworkConfig = new NetworkConfig { NetworkTransport = tasiyici, EnableSceneManagement = false, ProtocolVersion = AgSurumu };
            obje.SetActive(true);
            AracHasar.Carpildi += EzikGonder;
        }

        void OnDestroy()
        {
            AracHasar.Carpildi -= EzikGonder;
            if (dinlenen != null) dinlenen.Health.Died -= Oldum;
            if (oda != null) _ = Sessizce(oda.LeaveAsync());
            if (ag != null) Destroy(ag.gameObject);
            mikrofon.Kapat();
        }

        // ------------------------------------------------------------ oda
        static async Task Hazirlan()
        {
            if (UnityServices.State != ServicesInitializationState.Initialized) await UnityServices.InitializeAsync();
            if (!AuthenticationService.Instance.IsSignedIn) await AuthenticationService.Instance.SignInAnonymouslyAsync();
        }

        void OdaKur()
        {
            var isim = $"{OyuncuDurumu.AdDuzelt(ad)} odası";
            Baglan("Oda kuruluyor...", async () =>
                await MultiplayerService.Instance.CreateSessionAsync(new SessionOptions
                {
                    Name = isim,
                    MaxPlayers = EnCokOyuncu,
                    IsPrivate = !listede,
                    SessionProperties = new Dictionary<string, SessionProperty> { [SurumAnahtari] = new SessionProperty(OyunSurumu.Kod, VisibilityPropertyOptions.Public) },
                }.WithRelayNetwork()));
        }

        void KodlaGir()
        {
            var temiz = kod.Trim().ToUpperInvariant();
            if (temiz.Length == 0) bilgi = "Önce oda kodunu yaz.";
            else Baglan("Odaya giriliyor...", () => MultiplayerService.Instance.JoinSessionByCodeAsync(temiz));
        }

        void ListedenGir(string id) => Baglan("Odaya giriliyor...", () => MultiplayerService.Instance.JoinSessionByIdAsync(id));

        async void OdalariAra()
        {
            if (mesgul) return;
            mesgul = true;
            bilgi = "Odalar aranıyor...";
            odalar.Clear();
            try
            {
                await Hazirlan();
                var sonuc = await MultiplayerService.Instance.QuerySessionsAsync(new QuerySessionsOptions { Count = 5 });
                var baska = 0;
                foreach (var o in sonuc.Sessions)
                {
                    if (o.AvailableSlots <= 0) continue;
                    if (Surum(o.Properties) == OyunSurumu.Kod) odalar.Add(o);
                    else baska++;
                }
                bilgi = odalar.Count > 0 ? "" : baska > 0 ? $"Açık odalarda oyunun başka sürümü var. Sende {OyunSurumu.Kod}." : "Açık oda yok.";
            }
            catch (Exception hata)
            {
                Debug.LogWarning($"[KAOS] Odalar alınamadı: {hata}");
                bilgi = HataYazisi(hata);
            }
            finally
            {
                mesgul = false;
            }
        }

        async void Baglan(string yazi, Func<Task<ISession>> islem)
        {
            if (mesgul || oda != null) return;
            mesgul = true;
            bilgi = yazi;
            ad = OyuncuDurumu.AdDuzelt(ad);
            PlayerPrefs.SetString(AdAnahtari, ad);
            try
            {
                await Hazirlan();
                var yeni = await islem();
                if (this == null)
                {
                    // Beklerken oyun kapandı ya da sahne değişti
                    _ = Sessizce(yeni.LeaveAsync());
                    return;
                }
                var oninki = Surum(yeni.Properties);
                if (oninki != OyunSurumu.Kod)
                {
                    _ = Sessizce(yeni.LeaveAsync());
                    bilgi = $"Bu odada oyunun başka sürümü var ({oninki}), sende {OyunSurumu.Kod}. Herkes aynı sürümü açsın.";
                    return;
                }
                OdayaGirildi(yeni);
            }
            catch (Exception hata)
            {
                Debug.LogWarning($"[KAOS] Online bağlantı kurulamadı: {hata}");
                bilgi = HataYazisi(hata);
            }
            finally
            {
                mesgul = false;
            }
        }

        void OdayaGirildi(ISession yeni)
        {
            oda = yeni;
            girisSaati = Time.unscaledTime;
            hazir = false;
            bilgi = "";
            skor.Clear();
            odalar.Clear();
            ag.CustomMessagingManager.RegisterNamedMessageHandler(Mesaj, MesajGeldi);
        }

        async void Ayril()
        {
            if (mesgul || oda == null) return;
            mesgul = true;
            var eski = oda;
            Temizle("Odadan çıktın.");
            await Sessizce(eski.LeaveAsync());
            mesgul = false;
        }

        void Temizle(string neden)
        {
            oda = null;
            bilgi = neden;
            baslamaSaati = -1f;
            foreach (var u in uzaklar.Values) if (u != null) Destroy(u.gameObject);
            uzaklar.Clear();
            araclar.Temizle();
        }

        static async Task Sessizce(Task is_)
        {
            try { await is_; }
            catch (Exception hata) { Debug.LogWarning($"[KAOS] Odadan çıkarken: {hata.Message}"); }
        }

        static string Surum(IReadOnlyDictionary<string, SessionProperty> ozellikler) =>
            ozellikler != null && ozellikler.TryGetValue(SurumAnahtari, out var s) ? s.Value : "eski";

        static string HataYazisi(Exception hata)
        {
            if (string.IsNullOrEmpty(Application.cloudProjectId)) return "Proje henüz Unity Cloud'a bağlı değil.";
            if (hata is SessionException s && (s.Error == SessionError.SessionNotFound || s.Error == SessionError.InvalidSessionIdentifier)) return "Bu kodla açık bir oda yok.";
            return Application.internetReachability == NetworkReachability.NotReachable ? "İnternet bağlantısı yok." : $"Bağlanamadı, tekrar dene. Arkadaşınla aynı sürümde olun (sende {OyunSurumu.Kod}). Ayrıntısı konsolda.";
        }

        // ------------------------------------------------------------ her kare
        void Update()
        {
            SesGuncelle();
            if (oda == null || mesgul) return;
            if (!ag.IsListening)
            {
                var eski = oda;
                Temizle("Bağlantı koptu ya da oda kapandı.");
                _ = Sessizce(eski.LeaveAsync());
                return;
            }

            silinecek.Clear();
            foreach (var (id, u) in uzaklar) if (u == null || u.Sessizlik > KopmaSuresi) silinecek.Add(id);
            foreach (var id in silinecek) Sil(id);

            var oyuncu = KaosPlayer.Local;
            if (oyuncu == null || !ag.IsConnectedClient) return;
            if (dinlenen != oyuncu)
            {
                dinlenen = oyuncu;
                oyuncu.Health.Died += Oldum;
            }
            AtisSay(oyuncu.Weapons.Current);
            araclar.Guncelle();
            if (baslamaSaati > 0f && Time.time >= baslamaSaati) TuruBaslat(oyuncu);

            if (Time.unscaledTime < sonrakiGonderme) return;
            sonrakiGonderme = Time.unscaledTime + GondermeAraligi;
            var durum = OyuncuDurumu.Yerel(ad, hazir, atis);
            Gonder(Tur.Durum, Herkes, durum.Yaz, false);
        }

        void FixedUpdate()
        {
            if (oda != null) araclar.Fizik();
        }

        /// <summary>Şarjördeki mermi azaldıysa ateş edilmiştir; diğerleri sayaç değişince atışı gösterir.</summary>
        void AtisSay(Weapon silah)
        {
            if (silah != null && silah == sonSilah && silah.FiresBullets && silah.Ammo < sonMermi) atis++;
            sonSilah = silah;
            sonMermi = silah != null ? silah.Ammo : 0;
        }

        // ------------------------------------------------------------ mesajlar
        void Gonder(Tur tur, ulong hedef, Action<FastBufferWriter> yaz, bool kesin)
        {
            if (!ag.IsConnectedClient) return;
            using var yazici = new FastBufferWriter(EnBuyukPaket, Allocator.Temp);
            yazici.WriteValueSafe((byte)tur);
            yazici.WriteValueSafe(Ben);
            yazici.WriteValueSafe(hedef);
            yaz?.Invoke(yazici);
            var yol = kesin ? NetworkDelivery.ReliableSequenced : NetworkDelivery.UnreliableSequenced;
            if (!Kurucu) ag.CustomMessagingManager.SendNamedMessage(Mesaj, NetworkManager.ServerClientId, yazici, yol);
            else Ilet(yazici, Ben, hedef, yol);
        }

        void Ilet(FastBufferWriter yazici, ulong kimden, ulong hedef, NetworkDelivery yol)
        {
            foreach (var id in ag.ConnectedClientsIds)
                if (id != kimden && id != Ben && (hedef == Herkes || hedef == id)) ag.CustomMessagingManager.SendNamedMessage(Mesaj, id, yazici, yol);
        }

        void MesajGeldi(ulong gonderen, FastBufferReader okuyucu)
        {
            if (oda == null) return;
            okuyucu.ReadValueSafe(out byte turNo);
            okuyucu.ReadValueSafe(out ulong kimden);
            okuyucu.ReadValueSafe(out ulong hedef);
            var tur = (Tur)turNo;
            if (Kurucu)
            {
                // Kimse başkasının yerine konuşamasın: kimliği paketten değil bağlantıdan al
                kimden = gonderen;
                if (tur == Tur.Basla || okuyucu.Length > EnBuyukPaket) return;
                var yer = okuyucu.Position;
                var boy = okuyucu.Length - yer;
                var govde = new byte[boy];
                if (boy > 0) okuyucu.ReadBytesSafe(ref govde, boy);
                okuyucu.Seek(yer);
                using var yazici = new FastBufferWriter(EnBuyukPaket + 32, Allocator.Temp);
                yazici.WriteValueSafe(turNo);
                yazici.WriteValueSafe(kimden);
                yazici.WriteValueSafe(hedef);
                if (boy > 0) yazici.WriteBytesSafe(govde, boy);
                Ilet(yazici, kimden, hedef, tur is Tur.Durum or Tur.Arac or Tur.Ses ? NetworkDelivery.UnreliableSequenced : NetworkDelivery.ReliableSequenced);
            }
            if (kimden == Ben || hedef != Herkes && hedef != Ben || KaosPlayer.Local == null) return;

            switch (tur)
            {
                case Tur.Durum:
                    if (OyuncuDurumu.Oku(okuyucu, out var durum)) DurumGeldi(kimden, durum);
                    break;
                case Tur.Arac:
                    if (AracDurumu.Oku(okuyucu, out var arac)) araclar.Geldi(kimden, arac);
                    break;
                case Tur.AracBitti:
                    okuyucu.ReadValueSafe(out short biten);
                    araclar.Bitti(kimden, biten);
                    break;
                case Tur.AracHasari:
                    okuyucu.ReadValueSafe(out short vurulan);
                    if (HasarOku(okuyucu, out var aracHasari)) araclar.HasarGeldi(vurulan, aracHasari);
                    break;
                case Tur.Hasar:
                    if (HasarOku(okuyucu, out var hasar)) HasarGeldi(kimden, hasar);
                    break;
                case Tur.Oldum:
                    okuyucu.ReadValueSafe(out ulong vuran);
                    OlumYaz(kimden, vuran);
                    break;
                case Tur.Basla:
                    if (kimden == NetworkManager.ServerClientId) GeriSay();
                    break;
                case Tur.Ozel:
                    OzelOku(kimden, okuyucu);
                    break;
                case Tur.Ses:
                    SesOku(kimden, okuyucu);
                    break;
                case Tur.Ezik:
                    EzikOku(okuyucu);
                    break;
            }
        }

        static bool HasarOku(FastBufferReader okuyucu, out float miktar)
        {
            okuyucu.ReadValueSafe(out miktar);
            if (float.IsNaN(miktar) || miktar <= 0f) return false;
            miktar = Mathf.Min(miktar, 1000f);
            return true;
        }

        void DurumGeldi(ulong kimden, OyuncuDurumu durum)
        {
            if (uzaklar.TryGetValue(kimden, out var u) && u != null)
            {
                u.Guncelle(durum);
                return;
            }
            u = UzakOyuncu.Olustur(kimden, karakterPrefab, surusKlibi, oturmaKlibi, durum);
            u.Vuruldu += (id, miktar) => Gonder(Tur.Hasar, id, y => y.WriteValueSafe(miktar), true);
            u.AracBul = araclar.Bul;
            u.SilahSesiBul = SesBul;
            uzaklar[kimden] = u;
            Minimap.Minimap.Ekle(u.transform, Minimap.Simge.Nokta, durum.Ad, new Color(0.3f, 0.85f, 1f), true);
        }

        AudioClip SesBul(string silahAdi)
        {
            if (UzakOyuncu.EkSesler.TryGetValue(silahAdi, out var ek)) return ek;
            foreach (var s in silahSesleri) if (silahAdi.EndsWith(s.ad)) return s.klip;   // "Altın Tüfek" de tüfektir
            return silahSesleri.Length > 0 ? silahSesleri[0].klip : null;
        }

        void Sil(ulong id)
        {
            if (uzaklar.TryGetValue(id, out var u) && u != null) Destroy(u.gameObject);
            uzaklar.Remove(id);
            skor.Remove(id);
        }

        // ------------------------------------------------------------ araçların gönderdikleri
        public ulong Kimligim => Ben;
        public bool OdaSahibi => Kurucu;
        /// <summary>Odadaki eski olaylar (patlamış araçlar) ilk saniyelerde topluca gelir.</summary>
        public bool YeniGirdim => Time.unscaledTime - girisSaati < 4f;
        /// <summary>Numarası (Arac.ParkYeri) verilen eşitlenen araç, yoksa null.</summary>
        public Arac AracBul(short no) => araclar?.Bul(no);
        /// <summary>Kimsenin sürmediği aracı bu bilgisayar üstlenir.</summary>
        public void AracAl(Arac a) => araclar?.Al(a);
        /// <summary>Aracı başka bir oyuncu yanına çağırdı, artık onundur.</summary>
        public void AracDevret(short no, ulong kime) => araclar?.Devret(no, kime);
        /// <summary>Başka bir oyuncu bu noktaya yakın mı?</summary>
        public bool OyuncuYakin(Vector3 yer, float uzaklik)
        {
            foreach (var u in uzaklar.Values) if (u != null && (u.transform.position - yer).sqrMagnitude < uzaklik * uzaklik) return true;
            return false;
        }

        public void AracGonder(AracDurumu d) => Gonder(Tur.Arac, Herkes, d.Yaz, false);
        public void AracBittiGonder(short no) => Gonder(Tur.AracBitti, Herkes, y => y.WriteValueSafe(no), true);

        public void AracHasariGonder(ulong sahip, short no, float miktar) => Gonder(Tur.AracHasari, sahip, y =>
        {
            y.WriteValueSafe(no);
            y.WriteValueSafe(miktar);
        }, true);

        // ------------------------------------------------------------ kaporta ezikleri
        /// <summary>Ezik, aracın fiziği kimdeyse onda hesaplanır ve herkese gönderilir.</summary>
        void EzikGonder(AracHasar hasar, Darbe e)
        {
            if (!Bagli) return;
            var arac = hasar.GetComponent<Arac>();
            if (arac != null && araclar.Benimki(arac)) Gonder(Tur.Ezik, Herkes, y => { y.WriteValueSafe((short)arac.ParkYeri); DarbeYaz(y, e); }, true);
        }

        void EzikOku(FastBufferReader o)
        {
            o.ReadValueSafe(out short no);
            if (DarbeOku(o, out var e)) araclar.EzikGeldi(no, e);
        }

        static void DarbeYaz(FastBufferWriter y, Darbe e)
        {
            y.WriteValueSafe(e.Yer);
            y.WriteValueSafe(e.Yon);
            y.WriteValueSafe(e.Siddet);
            y.WriteValueSafe(e.Yayilim);
            y.WriteValueSafe(e.Savrulma);
        }

        static bool DarbeOku(FastBufferReader o, out Darbe e)
        {
            e = default;
            o.ReadValueSafe(out e.Yer);
            o.ReadValueSafe(out e.Yon);
            o.ReadValueSafe(out e.Siddet);
            o.ReadValueSafe(out e.Yayilim);
            o.ReadValueSafe(out e.Savrulma);
            if (!OyuncuDurumu.Saglam(e.Yer) || !OyuncuDurumu.Saglam(e.Yon) || !OyuncuDurumu.Saglam(e.Yayilim) || !OyuncuDurumu.Saglam(e.Savrulma) || !OyuncuDurumu.Saglam(e.Siddet)) return false;
            e.Siddet = Mathf.Clamp01(e.Siddet);
            e.Yayilim = Vector3.ClampMagnitude(e.Yayilim, 8f);
            e.Savrulma = Vector3.ClampMagnitude(e.Savrulma, 30f);
            return true;
        }

        // ------------------------------------------------------------ vurma ve tur
        void HasarGeldi(ulong kimden, float miktar)
        {
            sonVuran = kimden;
            sonVurulma = Time.time;
            KaosPlayer.Local.Health.TakeDamage(miktar, uzaklar.TryGetValue(kimden, out var u) && u != null ? u.gameObject : null);
        }

        void Oldum()
        {
            if (oda == null) return;
            // Kendi kendine ölen (düşme, patlama) kimseye puan yazdırmaz
            var vuran = Time.time - sonVurulma < 6f ? sonVuran : Ben;
            sonVurulma = -99f;
            Gonder(Tur.Oldum, Herkes, y => y.WriteValueSafe(vuran), true);
            OlumYaz(Ben, vuran);
        }

        void OlumYaz(ulong olen, ulong vuran)
        {
            var o = skor.GetValueOrDefault(olen);
            skor[olen] = (o.vurdu, o.oldu + 1);
            if (vuran == olen)
            {
                Duyur($"{AdiniBul(olen)} kendini harcadı");
                return;
            }
            var v = skor.GetValueOrDefault(vuran);
            skor[vuran] = (v.vurdu + 1, v.oldu);
            Duyur($"{AdiniBul(vuran)}  >  {AdiniBul(olen)}");
        }

        string AdiniBul(ulong id) => id == Ben ? ad : uzaklar.TryGetValue(id, out var u) && u != null ? u.Ad : "Biri";

        void OyunuBaslat()
        {
            Gonder(Tur.Basla, Herkes, null, true);
            GeriSay();
        }

        void GeriSay()
        {
            baslamaSaati = Time.time + GeriSayim;
            KaosPlayer.Local.SetMenu(false);
        }

        void TuruBaslat(KaosPlayer oyuncu)
        {
            baslamaSaati = -1f;
            hazir = false;
            skor.Clear();
            sonVurulma = -99f;
            if (Arac.Surulen != null) Arac.Surulen.In();
            oyuncu.Health.ResetHealth();
            oyuncu.Weapons.RefillAll();
            var dogus = KaosGame.Instance.RandomSpawn();
            // Aynı noktaya düşenler iç içe girmesin
            var yan = Quaternion.Euler(0f, 90f * Ben, 0f) * Vector3.forward * 0.8f;
            oyuncu.Teleport(dogus.position + yan, dogus.rotation);
        }
    }
}
