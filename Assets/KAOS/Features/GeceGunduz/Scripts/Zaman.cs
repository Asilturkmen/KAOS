using UnityEngine;

namespace Kaos.GeceGunduz
{
    /// <summary>Oyunun saati. Gündüz 16, gece 8 gerçek dakika sürer; oyun sabah 10'da başlar.</summary>
    public static class Zaman
    {
        public const float Dogus = 6f, Batis = 20f, Baslangic = 10f;
        const float GunduzSuresi = 16f * 60f, GeceSuresi = 8f * 60f;

        /// <summary>0-24 arası saat (14.5 = 14:30).</summary>
        public static float Saat { get; private set; } = Baslangic;
        /// <summary>0 gündüz, 1 gece; alacakaranlıkta arası.</summary>
        public static float Gece { get; internal set; }
        /// <summary>Saat elle her değiştirildiğinde artar.</summary>
        internal static int Surum { get; private set; }

        static float kayma;

        /// <summary>Saati hemen değiştirir. Odadayken yalnızca odayı kuranınki kalıcıdır, ötekiler ona uyar.</summary>
        public static void Ayarla(float saat)
        {
            Saat = Mathf.Repeat(saat, 24f);
            kayma = 0f;
            Surum++;
        }

        /// <summary>Verilen saate, fark azsa belli etmeden yaklaşır.</summary>
        internal static void Uy(float saat)
        {
            var fark = Mathf.Repeat(saat - Saat + 12f, 24f) - 12f;
            if (Mathf.Abs(fark) > 1f) Ayarla(saat);
            else kayma = fark;
        }

        internal static void Ilerle(float dt)
        {
            var adim = kayma * (1f - Mathf.Exp(-dt));
            kayma -= adim;
            var hiz = Saat >= Dogus && Saat < Batis ? (Batis - Dogus) / GunduzSuresi : (24f - Batis + Dogus) / GeceSuresi;
            Saat = Mathf.Repeat(Saat + hiz * dt + adim, 24f);
        }
    }
}
