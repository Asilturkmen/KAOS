using System;
using System.Collections.Generic;

namespace Kaos.Kumarhane
{
    /// <summary>Beş, altı ya da yedi karttan çıkan en iyi poker elini tek sayıya çevirir: büyük sayı kazanır, eşit sayı böler.</summary>
    public static class PokerEli
    {
        static readonly string[] Adlar = { "Yüksek kart", "Per", "Döper", "Üçlü", "Kent", "Floş", "Ful", "Kare", "Sıralı floş" };

        public static int Puan(ReadOnlySpan<byte> kart)
        {
            Span<int> renk = stackalloc int[4];
            renk.Clear();
            int bir = 0, iki = 0, uc = 0, dort = 0;   // en az 1, 2, 3, 4 kez gelen değerler
            foreach (var k in kart)
            {
                var b = 1 << (k % 13);
                renk[k / 13] |= b;
                dort |= uc & b;
                uc |= iki & b;
                iki |= bir & b;
                bir |= b;
            }

            var flos = 0;
            for (var r = 0; r < 4; r++) if (Say(renk[r]) >= 5) flos = renk[r];
            if (flos != 0 && Kent(flos) is var sk && sk > 0) return 8 << 20 | sk;
            if (dort != 0)
            {
                var d = Ust(dort);
                return 7 << 20 | d << 4 | Ust(bir & ~(1 << d));
            }
            if (uc != 0)
            {
                var u = Ust(uc);
                var kalan = iki & ~(1 << u);
                if (kalan != 0) return 6 << 20 | u << 4 | Ust(kalan);
            }
            if (flos != 0) return 5 << 20 | Dizi(flos, 5);
            if (Kent(bir) is var kent && kent > 0) return 4 << 20 | kent;
            if (uc != 0)
            {
                var u = Ust(uc);
                return 3 << 20 | u << 8 | Dizi(bir & ~(1 << u), 2);
            }
            if (iki == 0) return Dizi(bir, 5);
            var p = Ust(iki);
            var ikinci = iki & ~(1 << p);
            if (ikinci == 0) return 1 << 20 | p << 12 | Dizi(bir & ~(1 << p), 3);
            var q = Ust(ikinci);
            return 2 << 20 | p << 8 | q << 4 | Ust(bir & ~(1 << p) & ~(1 << q));
        }

        /// <summary>0 yüksek kart ... 8 sıralı floş.</summary>
        public static int Tur(int puan) => puan >> 20;
        public static string Ad(int puan) => Tur(puan) == 8 && (puan & 15) == 13 ? "Floş royal" : Adlar[Tur(puan)];

        public static string Ad(IReadOnlyList<byte> el, IReadOnlyList<byte> yer)
        {
            Span<byte> k = stackalloc byte[7];
            var n = 0;
            foreach (var x in el) if (x != Kart.Kapali) k[n++] = x;
            foreach (var x in yer) k[n++] = x;
            return n < 2 ? "" : Ad(Puan(k.Slice(0, n)));
        }

        /// <summary>Kentin en üst kartı (as = 13), yoksa 0. A-2-3-4-5 de kenttir.</summary>
        static int Kent(int m)
        {
            m = m << 1 | m >> 12 & 1;
            m &= m << 1;
            m &= m << 2;
            m &= m << 1;
            return m == 0 ? 0 : Ust(m);
        }

        static int Dizi(int m, int n)
        {
            var s = 0;
            for (var i = 0; i < n; i++)
            {
                s <<= 4;
                if (m == 0) continue;
                var u = Ust(m);
                s |= u;
                m &= ~(1 << u);
            }
            return s;
        }

        static int Ust(int m)
        {
            var i = 0;
            if (m >= 1 << 8) { m >>= 8; i = 8; }
            if (m >= 1 << 4) { m >>= 4; i += 4; }
            if (m >= 1 << 2) { m >>= 2; i += 2; }
            return m >= 2 ? i + 1 : i;
        }

        static int Say(int m)
        {
            var n = 0;
            for (; m != 0; m &= m - 1) n++;
            return n;
        }
    }
}
