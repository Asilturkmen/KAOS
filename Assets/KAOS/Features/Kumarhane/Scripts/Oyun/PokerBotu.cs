using System;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Boş koltuğu dolduran masa oyuncusu. Rakiplerin kartını bilmez: eldeki ve yerdeki kartlarla yüzlerce olası devamı deneyip
    /// kazanma payını bulur, pot oranıyla karşılaştırır, huyuna göre artırır, blöf yapar ya da kaçar.
    /// </summary>
    public class PokerBotu
    {
        public readonly long Kimlik;
        public readonly string Ad;
        /// <summary>siki: ne kadar iyi el bekler. atak: iyi elde artırma isteği. blof: kötü elde bahis isteği.</summary>
        readonly float siki, atak, blof;

        public static readonly PokerBotu[] Hepsi =
        {
            new(-1, "Şeref Abi", .07f, .45f, .04f), new(-2, "Madam Rita", .02f, .75f, .13f), new(-3, "Dayı Kenan", -.03f, .35f, .05f),
            new(-4, "Lüks Nevzat", .00f, .85f, .20f), new(-5, "Profesör", .04f, .65f, .09f), new(-6, "Sessiz Ayla", .09f, .60f, .06f),
        };

        const int Deneme = 260;
        static readonly Random Sans = new();

        PokerBotu(long kimlik, string ad, float siki, float atak, float blof) => (Kimlik, Ad, this.siki, this.atak, this.blof) = (kimlik, ad, siki, atak, blof);

        internal void Oyna(Poker m, int yer)
        {
            var o = m.Oyuncular[yer];
            var rakip = 0;
            foreach (var x in m.Oyuncular) if (x != o && x.Elde) rakip++;
            int pot = m.Pot, gor = m.GormekIcin(o);
            var pay = (float)Pay(o.El, m.Yer5, rakip);
            var ortak = 1f / (rakip + 1);          // sıradan bir elin payı
            var guc = (pay - ortak) / (1f - ortak);  // 0 sıradan, 1 yenilmez
            // büyük bahis yapanın eli rastgele değildir: payı ona göre kırp
            // (yalnızca kör bahsi görmek baskı sayılmaz)
            var ilkSokak = m.Yer5.Count == 0;
            var baski = ilkSokak && m.EnYuksek <= Poker.Buyuk ? 0f : gor / (float)Math.Max(pot, 1);
            guc -= siki + .22f * Math.Min(baski, 1.2f);
            var oran = gor / (float)(pot + gor);
            var kirpik = pay - siki * .5f - .12f * Math.Min(baski, 1.2f);
            float z = (float)Sans.NextDouble(), z2 = (float)Sans.NextDouble();
            var sonSokak = m.Yer5.Count == 5;

            if (m.Artirabilir(o))
            {
                var esik = ilkSokak ? .08f : .20f;
                if (guc > esik && z < atak * (guc > esik * 2f ? 1.2f : .75f)) { Artir(m, yer, pot, gor, .5f + .45f * z2 + (guc > .6f ? .2f : 0f)); return; }
                var blofMu = gor == 0 ? z < blof * (rakip == 1 ? 1.6f : .6f) : z < blof * .3f && baski < .4f && rakip == 1;
                if (blofMu && (!sonSokak || z2 < .5f)) { Artir(m, yer, pot, gor, .5f + .25f * z2); return; }
            }
            // çoğu çipi ortadaysa ufak bir bahse çekilmez
            var bagli = gor <= pot / 6 && pay > ortak * .7f;
            m.Oyna(yer, gor == 0 || kirpik > oran || bagli ? Poker.Gor : Poker.Cekil, 0);
        }

        static void Artir(Poker m, int yer, int pot, int gor, float kat)
        {
            var o = m.Oyuncular[yer];
            var hedef = m.EnYuksek + (int)((pot + gor) * kat);
            hedef = Math.Max(hedef, m.EnAzArtir(o));
            hedef -= hedef % 10;
            // yığının üçte ikisini koyacaksa hepsini koyar
            if (hedef - o.Onunde > o.Yigin * .66f) hedef = m.EnCokArtir(o);
            m.Oyna(yer, Poker.Artir, hedef);
        }

        /// <summary>Rakiplerin eli bilinmezken potun beklenen payı, 0-1.</summary>
        public static double Pay(ReadOnlySpan<byte> el, System.Collections.Generic.IReadOnlyList<byte> yerdeki, int rakip, int deneme = Deneme)
        {
            Span<byte> kalan = stackalloc byte[52];
            Span<byte> k = stackalloc byte[7];
            var n = 0;
            for (byte c = 0; c < 52; c++)
            {
                var gorunen = c == el[0] || c == el[1];
                for (var i = 0; i < yerdeki.Count; i++) if (yerdeki[i] == c) gorunen = true;
                if (!gorunen) kalan[n++] = c;
            }
            for (var i = 0; i < yerdeki.Count; i++) k[i + 2] = yerdeki[i];
            int eksik = 5 - yerdeki.Count, cekilen = eksik + rakip * 2;
            double t = 0;
            for (var d = 0; d < deneme; d++)
            {
                for (var i = 0; i < cekilen; i++)
                {
                    var j = i + Sans.Next(n - i);
                    (kalan[i], kalan[j]) = (kalan[j], kalan[i]);
                }
                for (var i = 0; i < eksik; i++) k[7 - eksik + i] = kalan[i];
                k[0] = el[0];
                k[1] = el[1];
                var ben = PokerEli.Puan(k);
                var esit = 1;
                for (var r = 0; r < rakip; r++)
                {
                    k[0] = kalan[eksik + r * 2];
                    k[1] = kalan[eksik + r * 2 + 1];
                    var p = PokerEli.Puan(k);
                    if (p > ben) { esit = 0; break; }
                    if (p == ben) esit++;
                }
                if (esit > 0) t += 1.0 / esit;
            }
            return t / deneme;
        }
    }
}
