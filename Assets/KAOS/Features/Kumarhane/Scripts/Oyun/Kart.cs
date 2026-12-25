using System;
using System.Collections.Generic;
using System.Security.Cryptography;

namespace Kaos.Kumarhane
{
    /// <summary>Hilesiz, tekrar etmeyen rastgelelik. Kalan yöntemi küçük sayıları kayırmasın diye taşan değerler atılır.</summary>
    public class Zar
    {
        readonly RandomNumberGenerator kaynak = RandomNumberGenerator.Create();
        readonly byte[] tampon = new byte[4096];
        int yer = 4096;

        /// <summary>0 ile n-1 arasında, hepsi eşit olasılıklı.</summary>
        public int At(int n)
        {
            var sinir = uint.MaxValue - uint.MaxValue % (uint)n;
            while (true)
            {
                if (yer + 4 > tampon.Length) { kaynak.GetBytes(tampon); yer = 0; }
                var x = BitConverter.ToUInt32(tampon, yer);
                yer += 4;
                if (x < sinir) return (int)(x % (uint)n);
            }
        }

        public double Oran() => At(1 << 24) / (double)(1 << 24);
    }

    /// <summary>Kart 0-51 arası bir sayıdır: değer = k % 13 (0 = iki, 12 = as), renk = k / 13 (maça, kupa, karo, sinek).</summary>
    public static class Kart
    {
        public const byte Kapali = 255;
        static readonly string[] Degerler = { "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A" };

        public static int Deger(byte k) => k % 13;
        public static int Renk(byte k) => k / 13;
        public static string Yazi(byte k) => k == Kapali ? "?" : Degerler[k % 13] + "♠♥♦♣"[k / 13];
    }

    /// <summary>Bir ya da birkaç desteden oluşan, üstten çekilen karışık kart yığını.</summary>
    public class Deste
    {
        readonly byte[] kartlar;
        readonly Zar zar;
        int sira;

        public Deste(int adet, Zar zar)
        {
            this.zar = zar;
            kartlar = new byte[52 * adet];
            for (var i = 0; i < kartlar.Length; i++) kartlar[i] = (byte)(i % 52);
            Karistir();
        }

        public int Kalan => kartlar.Length - sira;
        public float Kullanilan => sira / (float)kartlar.Length;

        /// <summary>Fisher-Yates: her dizilişin olasılığı eşittir.</summary>
        public void Karistir()
        {
            for (var i = kartlar.Length - 1; i > 0; i--)
            {
                var j = zar.At(i + 1);
                (kartlar[i], kartlar[j]) = (kartlar[j], kartlar[i]);
            }
            sira = 0;
        }

        public byte Cek()
        {
            if (sira == kartlar.Length) Karistir();
            return kartlar[sira++];
        }

        /// <summary>Yalnızca denemeler için: sıradaki kartları belirler.</summary>
        public void Diz(IReadOnlyList<byte> ust)
        {
            for (var i = 0; i < ust.Count; i++)
            {
                var j = Array.IndexOf(kartlar, ust[i], sira + i);
                (kartlar[sira + i], kartlar[j]) = (kartlar[j], kartlar[sira + i]);
            }
        }
    }
}
