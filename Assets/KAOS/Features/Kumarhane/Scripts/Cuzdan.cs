using System;
using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Oyuncunun parası, çipi, borcu ve aldıkları; kendi bilgisayarında saklanır. Masaya giden çip Masada'ya yazılır: bağlantı
    /// koparsa ya da oyun kapanırsa oradan geri döner.
    /// </summary>
    public static class Cuzdan
    {
        public const int Baslangic = 5000, Kredi = 2000, KrediGeri = 2400, KrediSiniri = 200;
        public const float KrediSuresi = 600f;
        const string On = "kaos.kumarhane.";

        static readonly int[] masada = new int[8];
        static float kaydetSaati;
        static bool degisti;

        public static int Para { get; private set; }
        public static int Cip { get; private set; }
        public static int Borc { get; private set; }
        /// <summary>Borcu ödemek için kalan oyun süresi.</summary>
        public static float BorcKalan { get; private set; }
        public static int Alinanlar { get; private set; }
        public static int Kiyafet { get; private set; }
        /// <summary>Son çip değişimi, ekranda bir süre görünür.</summary>
        public static int SonFark { get; private set; }
        public static float FarkSaati { get; private set; } = -99f;

        public static int MasadakiToplam { get { var t = 0; foreach (var m in masada) t += m; return t; } }
        public static int Servet => Para + Cip + MasadakiToplam - Borc;
        public static bool SuresiGecti => Borc > 0 && BorcKalan <= 0f;
        public static bool KrediVerilir => Borc == 0 && Para + Cip + MasadakiToplam < KrediSiniri;

        public static void Yukle()
        {
            Para = PlayerPrefs.GetInt(On + "para", Baslangic);
            Cip = PlayerPrefs.GetInt(On + "cip", 0) + PlayerPrefs.GetInt(On + "masada", 0);
            Borc = PlayerPrefs.GetInt(On + "borc", 0);
            BorcKalan = PlayerPrefs.GetFloat(On + "borckalan", 0f);
            Alinanlar = PlayerPrefs.GetInt(On + "alinan", 0);
            Kiyafet = PlayerPrefs.GetInt(On + "kiyafet", 0);
            Array.Clear(masada, 0, masada.Length);
            degisti = true;
        }

        public static void Guncelle(float dt)
        {
            if (Borc > 0 && BorcKalan > 0f) { BorcKalan = Mathf.Max(0f, BorcKalan - dt); degisti = true; }
            if (degisti && Time.unscaledTime > kaydetSaati) Kaydet();
        }

        public static void Kaydet()
        {
            degisti = false;
            kaydetSaati = Time.unscaledTime + 3f;
            PlayerPrefs.SetInt(On + "para", Para);
            PlayerPrefs.SetInt(On + "cip", Cip);
            PlayerPrefs.SetInt(On + "masada", MasadakiToplam);
            PlayerPrefs.SetInt(On + "borc", Borc);
            PlayerPrefs.SetFloat(On + "borckalan", BorcKalan);
            PlayerPrefs.SetInt(On + "alinan", Alinanlar);
            PlayerPrefs.SetInt(On + "kiyafet", Kiyafet);
            PlayerPrefs.Save();
        }

        static void CipOynat(int fark)
        {
            if (fark == 0) return;
            Cip += fark;
            SonFark = Time.unscaledTime - FarkSaati < 0.4f ? SonFark + fark : fark;
            FarkSaati = Time.unscaledTime;
            degisti = true;
        }

        // ------------------------------------------------------------ masa
        /// <summary>Çipi masaya koyar. Yetmiyorsa hiçbir şey yapmaz.</summary>
        public static bool MasayaKoy(int masa, int n)
        {
            if (n <= 0 || n > Cip) return false;
            CipOynat(-n);
            masada[masa] += n;
            return true;
        }

        public static void MasadanGeldi(int masa, int odenen, int kapanan)
        {
            masada[masa] = Mathf.Max(0, masada[masa] - kapanan);
            CipOynat(odenen);
            degisti = true;
        }

        public static void MasadakiniYaz(int masa, int n)
        {
            if (masada[masa] == n) return;
            masada[masa] = n;
            degisti = true;
        }

        /// <summary>Masa yok oldu: ortada kalan çip geri gelir.</summary>
        public static void Iade(int masa)
        {
            CipOynat(masada[masa]);
            masada[masa] = 0;
        }

        // ------------------------------------------------------------ kasa
        public static int CipAl(int n)
        {
            n = Mathf.Min(n, Para);
            Para -= n;
            CipOynat(n);
            return n;
        }

        public static int Bozdur()
        {
            var n = Cip;
            Para += n;
            CipOynat(-n);
            return n;
        }

        public static bool KrediAl()
        {
            if (!KrediVerilir) return false;
            Borc = KrediGeri;
            BorcKalan = KrediSuresi;
            CipOynat(Kredi);
            return true;
        }

        public static bool BorcOde()
        {
            if (Borc == 0 || Cip + Para < Borc) return false;
            Kes();
            return true;
        }

        /// <summary>Tahsildar yakaladı: ne varsa alır, kalan borç dayağa sayılır. Aldığını döndürür.</summary>
        public static int Haciz() => Kes();

        static int Kes()
        {
            var c = Mathf.Min(Cip, Borc);
            var p = Mathf.Min(Para, Borc - c);
            CipOynat(-c);
            Para -= p;
            Borc = 0;
            BorcKalan = 0f;
            degisti = true;
            return c + p;
        }

        // ------------------------------------------------------------ kumarhane dışındaki işler (soygun gibi)
        public static void ParaEkle(int n)
        {
            Para += Mathf.Max(0, n);
            Kaydet();
        }

        /// <summary>Nakit öder. Yetmiyorsa hiçbir şey yapmaz.</summary>
        public static bool ParaHarca(int n)
        {
            if (n <= 0 || n > Para) return false;
            Para -= n;
            Kaydet();
            return true;
        }

        // ------------------------------------------------------------ dükkân
        public static bool Var(int urun) => (Alinanlar >> urun & 1) != 0;

        public static bool SatinAl(int urun, int fiyat)
        {
            if (Var(urun) || Cip < fiyat) return false;
            CipOynat(-fiyat);
            Alinanlar |= 1 << urun;
            Kaydet();
            return true;
        }

        public static void Giy(int kiyafet)
        {
            Kiyafet = kiyafet;
            degisti = true;
        }
    }
}
