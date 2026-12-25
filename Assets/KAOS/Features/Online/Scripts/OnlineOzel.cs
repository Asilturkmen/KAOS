using System;
using System.Collections.Generic;
using Unity.Netcode;

namespace Kaos.Online
{
    /// <summary>
    /// Başka özelliklerin (kumarhane gibi) odadan yararlandığı kapı: kendi baytlarını gönderir, gelenleri OzelGeldi ile alır.
    /// </summary>
    public partial class OnlineSistemi
    {
        public const ulong Hepsi = Herkes;
        public const int EnBuyukOzel = 900;

        public static OnlineSistemi Ornek { get; private set; }

        /// <summary>Kimden, ne. Kimliği odayı kuran bağlantıdan doğrular, başkasının yerine gönderilemez.</summary>
        public event Action<ulong, byte[]> OzelGeldi;

        public bool Bagli => oda != null && !mesgul && ag != null && ag.IsListening && ag.IsConnectedClient;
        public string Adim => OyuncuDurumu.AdDuzelt(ad);
        /// <summary>Odadaki öteki oyuncular.</summary>
        public IReadOnlyDictionary<ulong, UzakOyuncu> Digerleri => uzaklar;

        /// <summary>Kesin ve sıralı ulaşır.</summary>
        public void OzelGonder(ulong hedef, byte[] veri)
        {
            if (!Bagli || veri.Length > EnBuyukOzel || hedef == Ben) return;
            Gonder(Tur.Ozel, hedef, y => { y.WriteValueSafe((ushort)veri.Length); y.WriteBytesSafe(veri, veri.Length); }, true);
        }

        void OzelOku(ulong kimden, FastBufferReader o)
        {
            o.ReadValueSafe(out ushort n);
            if (n > EnBuyukOzel || n > o.Length - o.Position) return;
            var veri = new byte[n];
            if (n > 0) o.ReadBytesSafe(ref veri, n);
            OzelGeldi?.Invoke(kimden, veri);
        }
    }

    /// <summary>
    /// Haritadaki park yerlerinden gelmeyen, bir oyuncuya ait araçlar. Numaraları -10'dan küçüktür: -(10 + sahibinin kimliği).
    /// </summary>
    /// <summary>Kendi kendine gezen araçlar (Features/Bmw): numaraları Ilk ve altıdır, odayı kuran sürer.</summary>
    public static class TrafikAraclari
    {
        public const short Ilk = -1000;
        public static System.Collections.Generic.IReadOnlyList<Kaos.Araclar.Arac> Hepsi;
        public static System.Func<short, Kaos.Araclar.Arac> Bul;
        public static System.Action<Kaos.Araclar.Arac, UnityEngine.Vector3, UnityEngine.Quaternion> Kur;
    }

    public static class OzelAraclar
    {
        public const short Ilk = -10;
        /// <summary>Bu bilgisayardaki oyuncunun aracı, yoksa null.</summary>
        public static Araclar.Arac Benim;
        /// <summary>Numarası verilen aracı bulur ya da yaratır.</summary>
        public static Func<short, Araclar.Arac> Bul;
        /// <summary>Yanmış aracı verilen yerde yeniler.</summary>
        public static Action<Araclar.Arac, UnityEngine.Vector3, UnityEngine.Quaternion> Kur;
        /// <summary>Park listesinde olmayan, herkeste aynı yerde duran araçlar (F1, E93, F-16). Numara ya Ilk'ten büyük ya trafiktekilerden küçük olmalı.</summary>
        public static readonly System.Collections.Generic.Dictionary<short, Araclar.Arac> Sabit = new();
    }
}
