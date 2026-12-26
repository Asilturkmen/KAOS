using System;
using System.Collections.Generic;
using System.Globalization;
using Kaos.Kampus;
using UnityEngine;
using Random = UnityEngine.Random;

namespace Kaos.Bmw
{
    /// <summary>Kampüsün araç yolları (ArtSource/bmw/yollar.py üretir). Trafik soldan akar.</summary>
    public class YolAgi
    {
        /// <summary>Bir kavşaktan ötekine tek yönde giden şerit, noktaları 3 m arayla.</summary>
        public class Serit
        {
            public Vector3[] n;
            public long bas, son;
            public Serit ters;
        }

        public readonly List<Serit> Seritler = new();
        readonly Dictionary<long, List<Serit>> cikanlar = new();

        public YolAgi(string metin)
        {
            foreach (var satir in metin.Split('\n'))
            {
                var a = satir.Trim().Split(' ');
                if (a.Length < 7) continue;
                float F(int i) => float.Parse(a[i], CultureInfo.InvariantCulture);
                var p = new Vector3[(a.Length - 3) / 2];
                for (var i = 0; i < p.Length; i++) p[i] = new Vector3(F(3 + i * 2), 0f, F(4 + i * 2));
                var ileri = Ekle(p, F(1));
                if (a[0] == "1") continue;
                Array.Reverse(p);
                var geri = Ekle(p, F(2));
                ileri.ters = geri;
                geri.ters = ileri;
            }
        }

        static long Anahtar(Vector3 p) => Mathf.RoundToInt(p.x * 10f) * 1000000L + Mathf.RoundToInt(p.z * 10f);

        Serit Ekle(Vector3[] eksen, float sol)
        {
            var sik = new List<Vector3> { eksen[0] };
            for (var i = 1; i < eksen.Length; i++)
            {
                var adim = Mathf.Max(1, Mathf.CeilToInt(Vector3.Distance(eksen[i - 1], eksen[i]) / 3f));
                for (var j = 1; j <= adim; j++) sik.Add(Vector3.Lerp(eksen[i - 1], eksen[i], j / (float)adim));
            }
            var n = new Vector3[sik.Count];
            for (var i = 0; i < n.Length; i++)
            {
                var y = (sik[Mathf.Min(i + 1, n.Length - 1)] - sik[Mathf.Max(i - 1, 0)]).normalized;
                n[i] = sik[i] + new Vector3(-y.z, 0f, y.x) * sol;
                n[i].y = KampusKotu.Yukseklik(n[i]);
            }
            var s = new Serit { n = n, bas = Anahtar(eksen[0]), son = Anahtar(eksen[^1]) };
            Seritler.Add(s);
            if (!cikanlar.TryGetValue(s.bas, out var l)) cikanlar[s.bas] = l = new List<Serit>();
            l.Add(s);
            return s;
        }

        /// <summary>Kavşakta devam edilecek şerit: geri dönülmez (başka yol varsa), düze yakın olan daha olası.</summary>
        public Serit Sonraki(Serit s)
        {
            if (!cikanlar.TryGetValue(s.son, out var l)) return s.ters ?? Seritler[Random.Range(0, Seritler.Count)];
            // Kavşaktaki dönüş tercihini yokuş değiştirmesin.
            static Vector3 YatayYon(Vector3 fark) => new Vector3(fark.x, 0f, fark.z).normalized;
            var yon = YatayYon(s.n[^1] - s.n[^2]);
            Serit secilen = null;
            var toplam = 0f;
            foreach (var c in l)
            {
                if (c == s.ters) continue;
                var w = 0.15f + Mathf.Max(0f, 1f + Vector3.Dot(yon, YatayYon(c.n[1] - c.n[0])));
                toplam += w;
                if (Random.value * toplam <= w) secilen = c;
            }
            return secilen ?? l[0];
        }
    }
}
