using System;
using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Sahnenin ortak saati (saniye). Bilgisayarın saatinden sayar, o yüzden online'da herkes aynı şarkının aynı yerini duyar.
    /// Vuruş 120'dir: saniyede iki vuruş, dansın döngüsü 8 saniye.
    /// </summary>
    public static class SahneSaati
    {
        const double Tur = 8 * 3600 * 77;   // 8'in ve şarkı turunun (7 x 88 sn) katı, sayı küçük kalsın diye

        static double fark;
        static double kaydir = 0;   // deneme için: sahneyi istenen ana götürür
        static int kare = -1;

        /// <summary>Kare boyunca aynı değeri verir. Oyunun zamanıyla akar, bilgisayarın saatinden çeyrek saniye ayrılırsa düzeltilir.</summary>
        public static double Simdi
        {
            get
            {
                if (kare != Time.frameCount)
                {
                    kare = Time.frameCount;
                    var gercek = (DateTime.UtcNow - DateTime.UnixEpoch).TotalSeconds % Tur + kaydir - Time.unscaledTimeAsDouble;
                    if (Math.Abs(gercek - fark) > 0.25) fark = gercek;
                }
                return Time.unscaledTimeAsDouble + fark;
            }
        }
    }
}
