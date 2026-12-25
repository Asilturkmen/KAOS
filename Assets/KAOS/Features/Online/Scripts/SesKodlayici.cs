using System;

namespace Kaos.Online
{
    /// <summary>
    /// Konuşmayı dörtte birine sıkıştırır (IMA ADPCM, örnek başına 4 bit). Her paket kendi başına çözülür: yolda kaybolan paket sonrakileri bozmaz.
    /// </summary>
    public static class SesKodlayici
    {
        /// <summary>Saniyedeki örnek.</summary>
        public const int Hiz = 16000;
        /// <summary>Bir paketteki örnek: 40 ms.</summary>
        public const int Parca = 640;
        /// <summary>Başlangıç değeri (2), adım (1), örnekler.</summary>
        public const int Boy = 3 + Parca / 2;

        static readonly int[] AdimFarki = { -1, -1, -1, -1, 2, 4, 6, 8 };
        static readonly int[] Adimlar =
        {
            7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190,
            209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272,
            2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500,
            20350, 22385, 24623, 27086, 29794, 32767,
        };

        /// <summary>adim çağrılar arasında saklanır ki yeni paket doğru adımla başlasın.</summary>
        public static void Sikistir(ReadOnlySpan<float> ses, byte[] cikti, ref int adim)
        {
            var deger = Tam(ses[0]);
            cikti[0] = (byte)deger;
            cikti[1] = (byte)(deger >> 8);
            cikti[2] = (byte)adim;
            for (var i = 0; i < Parca; i++)
            {
                var fark = Tam(ses[i]) - deger;
                var kod = 0;
                if (fark < 0) { kod = 8; fark = -fark; }
                var a = Adimlar[adim];
                if (fark >= a) { kod |= 4; fark -= a; }
                if (fark >= a >> 1) { kod |= 2; fark -= a >> 1; }
                if (fark >= a >> 2) kod |= 1;
                Ilerle(kod, ref deger, ref adim);
                if ((i & 1) == 0) cikti[3 + i / 2] = (byte)kod;
                else cikti[3 + i / 2] |= (byte)(kod << 4);
            }
        }

        public static void Ac(byte[] paket, float[] ses)
        {
            int deger = (short)(paket[0] | paket[1] << 8);
            var adim = Math.Min((int)paket[2], Adimlar.Length - 1);
            for (var i = 0; i < Parca; i++)
            {
                Ilerle(paket[3 + i / 2] >> ((i & 1) * 4) & 15, ref deger, ref adim);
                ses[i] = deger / 32768f;
            }
        }

        static void Ilerle(int kod, ref int deger, ref int adim)
        {
            var a = Adimlar[adim];
            var fark = a >> 3;
            if ((kod & 4) != 0) fark += a;
            if ((kod & 2) != 0) fark += a >> 1;
            if ((kod & 1) != 0) fark += a >> 2;
            deger = Math.Clamp((kod & 8) != 0 ? deger - fark : deger + fark, short.MinValue, short.MaxValue);
            adim = Math.Clamp(adim + AdimFarki[kod & 7], 0, Adimlar.Length - 1);
        }

        static int Tam(float x) => (int)(Math.Clamp(x, -1f, 1f) * 32767f);
    }
}
