using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Kaos.Online;
using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Ekor'un altındaki kumarhanenin merkezi: masalar, çipler, silah yasağı, çalışanlar ve bunların online eşitlenmesi.
    /// Oyunları patron yürütür: tek başına oynarken bu bilgisayar, odada odayı kuran. Prefab KAOS > Kumarhaneyi Kur ile üretilir,
    /// kökü Ekor'un köküyle aynı yerdedir (x yol boyunca, z yoldan içeri).
    /// </summary>
    public class Kumarhane : MonoBehaviour
    {
        enum Tur : byte { Otur, Kalk, Komut, Durum, Ode, Profil }

        class Kisilik
        {
            public string Kod = "";
            public int Kiyafet;
            public UzakOyuncu Giyen;
            public int Giydigi;
        }

        const string RekorAnahtari = "kaos.kumarhane.rekor";
        const float FuayeZ = 33.6f;

        [SerializeField] MasaYeri[] masalar;
        [SerializeField] Tezgah[] tezgahlar;
        [SerializeField] VipKapisi vipKapisi;
        [SerializeField] Dukkan dukkan;
        [SerializeField] Tahsildar tahsildar;
        [SerializeField] Gorevli girisKorumasi, masaKorumasi;
        [SerializeField, Tooltip("Yalnızca yer altındayken açık olanlar: çalışanlar, lambalar, çark.")] GameObject icerisi;
        [SerializeField] BosEl bosEl;
        [SerializeField] KaosCharacter karakter;
        [SerializeField] AnimationClip oturma;
        [SerializeField] Material kartMalzemesi, esyaMalzemesi;
        [SerializeField, Tooltip("500, 100, 50, 10")] Mesh[] pullar;
        [SerializeField] TextAsset vipListesi;
        [SerializeField] TextMesh zenginAdi, zenginCipi;

        readonly Dictionary<ulong, Kisilik> kisiler = new();
        readonly List<ulong> silinecek = new();
        OnlineSistemi ag;
        bool bagli, yasakta;
        string mesaj = "";
        float mesajBiter, profilSaati;
        int sonServet = int.MinValue, sonKiyafet = -1, rekorGunu, rekor;
        string rekorAdi = "";

        public static Kumarhane Ornek { get; private set; }
        public bool Patron { get; private set; } = true;
        /// <summary>Masalardaki kimliğim: odadaki numaram, tek başınayken 0.</summary>
        public long Ben { get; private set; }
        public Vip Vip { get; private set; }
        public Dukkan Dukkan => dukkan;
        public AnimationClip OturmaKlibi => oturma;
        public Material KartMalzemesi => kartMalzemesi;
        public Material EsyaMalzemesi => esyaMalzemesi;
        public Mesh[] PulModelleri => pullar;
        public IReadOnlyList<MasaYeri> Masalar => masalar;
        string Adim => ag != null ? ag.Adim : "Sen";
        static int Bugun => int.Parse(DateTime.Now.ToString("yyyyMMdd"));

        void Awake()
        {
            transform.position += Vector3.up * Kampus.KampusKotu.Yukseklik(transform.position);
            Ornek = this;
        }

        void Start()
        {
            Cuzdan.Yukle();
            Vip = new Vip(vipListesi);
            Ekran.Kartlar = kartMalzemesi.mainTexture;
            for (var i = 0; i < masalar.Length; i++) masalar[i].Kur(i);
            tahsildar.Kur();
            RekorOku(PlayerPrefs.GetString(RekorAnahtari, ""));
            RekorYaz();
        }

        void OnApplicationQuit() => Cuzdan.Kaydet();

        void OnDestroy()
        {
            if (ag != null) ag.OzelGeldi -= Geldi;
        }

        /// <summary>Kumarhaneye bir insan koyar.</summary>
        public KaosCharacter Kisi(Transform ust, AnimationClip klip, Insanlar.Grup grup = Insanlar.Grup.Sivil, int? tohum = null)
        {
            var k = Insanlar.Insanlar.Yarat(karakter, ust, tohum ?? Insanlar.Insanlar.Siradaki(), grup);
            k.Act(klip);
            return k;
        }

        public void Mesaj(string s)
        {
            mesaj = s;
            mesajBiter = Time.time + 4f;
        }

        // ------------------------------------------------------------ her kare
        void Update()
        {
            var p = KaosPlayer.Local;
            if (p == null) return;
            BaglantiyiIzle();
            dukkan.SilahlariVer(p);
            Cuzdan.Guncelle(Time.deltaTime);

            var kam = Camera.main;
            var gorunur = kam != null && transform.InverseTransformPoint(kam.transform.position).y < -3f;
            if (icerisi.activeSelf != gorunur) icerisi.SetActive(gorunur);
            SilahYasagi(p);
            foreach (var t in tezgahlar) t.Guncelle();
            foreach (var m in masalar)
            {
                m.Yurut(Time.realtimeSinceStartupAsDouble);
                m.Guncelle(gorunur);
            }
            if (gorunur) vipKapisi.Guncelle();
            tahsildar.Guncelle();
            Profil();
        }

        /// <summary>Kapıdan içeride silah yok. Elde fincan gibi bir şey varsa kalır, bırakınca el boş olur.</summary>
        void SilahYasagi(KaosPlayer p)
        {
            var yer = transform.InverseTransformPoint(p.transform.position);
            var icerde = yer.y < -5f && yer.z > FuayeZ && yer.z < 100f && yer.x is > -5f and < 50f && p.ControlEnabled;
            if (icerde != yasakta)
            {
                yasakta = icerde;
                if (icerde) girisKorumasi.Soyle("Hoş geldin. Silahlar bende kalsın, çıkışta alırsın.", 5f);
                else if (p.Weapons.Carried is BosEl) p.Weapons.Release(true);
                else p.Weapons.Release();
            }
            if (!icerde || p.Weapons.Carried != null) return;
            p.Weapons.Carry(bosEl);
            SilahlariGizle();
        }

        public void SilahlariGizle() => KaosPlayer.Local.Character.Stow(Enumerable.Empty<HeldModel>());

        // ------------------------------------------------------------ bağlantı
        void BaglantiyiIzle()
        {
            if (ag == null)
            {
                ag = OnlineSistemi.Ornek;
                if (ag == null) return;
                ag.OzelGeldi += Geldi;
            }
            var b = ag.Bagli;
            var patron = !b || ag.OdaSahibi;
            var ben = b ? (long)ag.Kimligim : 0;
            if (patron != Patron || ben != Ben)
            {
                // odaya konuk girdim ya da ayrıldım: buradaki masalar kapanır, ortadaki çip geri gelir
                Patron = patron;
                Ben = ben;
                foreach (var m in masalar) m.Sifirla();
            }
            if (b != bagli)
            {
                bagli = b;
                kisiler.Clear();
                sonServet = int.MinValue;
                dukkan.BaglantiDegisti();
            }
            if (!b) return;
            silinecek.Clear();
            foreach (var id in kisiler.Keys) if (!ag.Digerleri.ContainsKey(id)) silinecek.Add(id);
            foreach (var id in silinecek) kisiler.Remove(id);
            foreach (var (id, u) in ag.Digerleri)
            {
                if (!kisiler.TryGetValue(id, out var k))
                {
                    // yeni gelen: ona beni ve masaları anlat
                    kisiler[id] = k = new Kisilik();
                    ProfilGonder(id);
                    if (Patron) foreach (var m in masalar) DurumGonder(m, id);
                }
                if (u == null || k.Giyen == u && k.Giydigi == k.Kiyafet) continue;
                Kiyafet.Hepsi[k.Kiyafet].Giydir(u.Karakter);
                k.Giyen = u;
                k.Giydigi = k.Kiyafet;
            }
        }

        public bool Odada(long kim) => bagli && ag.Digerleri.ContainsKey((ulong)kim);

        public IEnumerable<Transform> VipOyuncular()
        {
            if (!bagli) yield break;
            foreach (var (id, k) in kisiler) if (Vip.Listede(k.Kod) && ag.Digerleri.TryGetValue(id, out var u) && u != null) yield return u.transform;
        }

        static byte[] Paket(Tur tur, Action<BinaryWriter> yaz)
        {
            using var s = new MemoryStream();
            using var y = new BinaryWriter(s);
            y.Write((byte)tur);
            yaz(y);
            y.Flush();
            return s.ToArray();
        }

        void Patrona(byte[] veri) => ag.OzelGonder(Unity.Netcode.NetworkManager.ServerClientId, veri);

        public void Otur(MasaYeri m, int koltuk)
        {
            if (Patron) m.Oyun.Otur(Ben, Adim, koltuk);
            else Patrona(Paket(Tur.Otur, y => { y.Write((byte)m.No); y.Write((byte)koltuk); }));
        }

        public void Kalk(MasaYeri m)
        {
            if (Patron) m.Oyun.Kalk(Ben);
            else Patrona(Paket(Tur.Kalk, y => y.Write((byte)m.No)));
        }

        public void Komut(MasaYeri m, byte komut, int deger, int ek)
        {
            if (Patron) m.Oyun.Komut(Ben, komut, deger, ek);
            else Patrona(Paket(Tur.Komut, y => { y.Write((byte)m.No); y.Write(komut); y.Write(deger); y.Write(ek); }));
        }

        public void DurumGonder(MasaYeri m)
        {
            if (bagli) foreach (var id in kisiler.Keys) DurumGonder(m, id);
        }

        void DurumGonder(MasaYeri m, ulong kime) => ag.OzelGonder(kime, Paket(Tur.Durum, y => { y.Write((byte)m.No); y.Write(m.DurumYaz((long)kime)); }));

        public void Ode(MasaYeri m, long kim, int odenen, int kapanan)
        {
            // pokerde yığın baştan sona masadadır, kalkınca hesap tümüyle kapanır
            if (m is MasaPoker && kapanan != odenen) kapanan = int.MaxValue;
            if (kim == Ben) Cuzdan.MasadanGeldi(m.No, odenen, kapanan);
            else if (kim > 0 && bagli) ag.OzelGonder((ulong)kim, Paket(Tur.Ode, y => { y.Write((byte)m.No); y.Write(odenen); y.Write(kapanan); }));
        }

        void Geldi(ulong kimden, byte[] veri)
        {
            try
            {
                using var o = new BinaryReader(new MemoryStream(veri));
                var tur = (Tur)o.ReadByte();
                if (tur == Tur.Profil) { ProfilGeldi(kimden, o); return; }
                var no = o.ReadByte();
                if (no >= masalar.Length) return;
                var m = masalar[no];
                var patrondan = !Patron && kimden == Unity.Netcode.NetworkManager.ServerClientId;
                switch (tur)
                {
                    case Tur.Durum when patrondan:
                        m.DurumOku(veri, 2);
                        break;
                    case Tur.Ode when patrondan:
                        Cuzdan.MasadanGeldi(no, Mathf.Max(0, o.ReadInt32()), Mathf.Max(0, o.ReadInt32()));
                        break;
                    case Tur.Otur when Patron && ag.Digerleri.TryGetValue(kimden, out var u) && u != null:
                        if (!m.VipMi || kisiler.TryGetValue(kimden, out var k) && Vip.Listede(k.Kod)) m.Oyun.Otur((long)kimden, u.Ad, o.ReadByte());
                        break;
                    case Tur.Kalk when Patron:
                        m.Oyun.Kalk((long)kimden);
                        break;
                    case Tur.Komut when Patron:
                        m.Oyun.Komut((long)kimden, o.ReadByte(), o.ReadInt32(), o.ReadInt32());
                        break;
                }
            }
            catch (Exception hata) when (hata is IOException or ArgumentException or IndexOutOfRangeException)
            {
                Debug.LogWarning($"[Kumarhane] Bozuk paket: {hata.Message}");
            }
        }

        // ------------------------------------------------------------ profil ve günün zengini
        void Profil()
        {
            var servet = Cuzdan.Servet;
            if (rekorGunu != Bugun) { rekorGunu = Bugun; rekor = 0; rekorAdi = ""; }
            if (servet > rekor) { rekor = servet; rekorAdi = Adim; RekorYaz(); }
            if (!bagli || Time.unscaledTime < profilSaati || servet == sonServet && Cuzdan.Kiyafet == sonKiyafet) return;
            profilSaati = Time.unscaledTime + 2f;
            sonServet = servet;
            sonKiyafet = Cuzdan.Kiyafet;
            ProfilGonder(OnlineSistemi.Hepsi);
        }

        void ProfilGonder(ulong hedef) => ag.OzelGonder(hedef, Paket(Tur.Profil, y =>
        {
            y.Write(Vip.Kodum);
            y.Write((byte)Cuzdan.Kiyafet);
            y.Write(rekorGunu);
            y.Write(rekor);
            y.Write(rekorAdi);
        }));

        void ProfilGeldi(ulong kimden, BinaryReader o)
        {
            if (!kisiler.TryGetValue(kimden, out var k)) kisiler[kimden] = k = new Kisilik();
            k.Kod = o.ReadString();
            k.Kiyafet = Mathf.Clamp(o.ReadByte(), 0, Kiyafet.Hepsi.Length - 1);
            int gun = o.ReadInt32(), n = o.ReadInt32();
            var ad = OyuncuDurumu.AdDuzelt(o.ReadString());
            if (gun != Bugun || n <= rekor) return;
            rekor = n;
            rekorAdi = ad;
            RekorYaz();
        }

        void RekorOku(string s)
        {
            rekorGunu = Bugun;
            var a = s.Split('|');
            if (a.Length == 3 && a[0] == rekorGunu.ToString() && int.TryParse(a[1], out rekor)) rekorAdi = a[2];
        }

        void RekorYaz()
        {
            PlayerPrefs.SetString(RekorAnahtari, $"{rekorGunu}|{rekor}|{rekorAdi}");
            zenginAdi.text = rekorAdi;
            zenginCipi.text = rekor > 0 ? Ekran.Sayi(rekor) : "";
        }

        // ------------------------------------------------------------ ekran
        void OnGUI()
        {
            var p = KaosPlayer.Local;
            if (p == null || Vip == null || !Ekran.Basla()) return;
            tahsildar.Ciz(Camera.main);
            if (icerisi.activeSelf && p.ControlEnabled)
            {
                var kam = p.View;
                girisKorumasi.Ciz(kam);
                masaKorumasi.Ciz(kam);
                vipKapisi.Ciz(kam);
                if (!p.MenuOpen)
                {
                    foreach (var t in tezgahlar) t.Ciz();
                    foreach (var m in masalar) if (m.Oturuyor) m.Ciz();
                }
            }
            if (!p.MenuOpen && (yasakta || Cuzdan.Borc > 0)) CuzdanCiz();
            if (Time.time < mesajBiter)
            {
                var en = Ekran.Genislik(mesaj, 18) + 40f;
                var r = new Rect((Ekran.En - en) / 2f, 150f, en, 36f);
                Ekran.Kutu(r);
                Ekran.Yaz(r, mesaj, 18, Color.white, TextAnchor.MiddleCenter);
            }
            Ekran.Bitir();
        }

        void CuzdanCiz()
        {
            var borc = Cuzdan.Borc > 0;
            var r = new Rect(24f, borc ? 562f : 588f, 220f, borc ? 82f : 56f);
            Ekran.Kutu(r);
            Ekran.Yaz(new Rect(r.x + 12f, r.y + 4f, 100f, 26f), "Çip", 16, Ekran.Soluk);
            Ekran.Yaz(new Rect(r.x + 12f, r.y + 4f, 196f, 26f), Ekran.Sayi(Cuzdan.Cip), 20, Ekran.Altin, TextAnchor.MiddleRight, true);
            Ekran.Yaz(new Rect(r.x + 12f, r.y + 28f, 100f, 24f), "Para", 14, Ekran.Soluk);
            Ekran.Yaz(new Rect(r.x + 12f, r.y + 28f, 196f, 24f), Ekran.Sayi(Cuzdan.Para), 16, Color.white, TextAnchor.MiddleRight);
            if (borc)
            {
                var s = Mathf.CeilToInt(Cuzdan.BorcKalan);
                Ekran.Yaz(new Rect(r.x + 12f, r.y + 52f, 196f, 24f), $"Borç ({(s > 0 ? $"{s / 60}:{s % 60:00}" : "süresi geçti")})", 14, Ekran.Kirmizi);
                Ekran.Yaz(new Rect(r.x + 12f, r.y + 52f, 196f, 24f), Ekran.Sayi(Cuzdan.Borc), 16, Ekran.Kirmizi, TextAnchor.MiddleRight);
            }
            var gecen = Time.unscaledTime - Cuzdan.FarkSaati;
            if (gecen < 2f && Cuzdan.SonFark != 0)
            {
                var c = Cuzdan.SonFark > 0 ? Ekran.Yesil : Ekran.Kirmizi;
                c.a = Mathf.Clamp01(2f - gecen);
                Ekran.Yaz(new Rect(r.xMax + 10f, r.y + 2f - gecen * 8f, 140f, 28f), Ekran.Fark(Cuzdan.SonFark), 20, c, TextAnchor.MiddleLeft, true);
            }
        }
    }
}
