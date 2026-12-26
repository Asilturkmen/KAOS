using System.Globalization;
using UnityEngine;
using static Kaos.Kampus.KampusKotu;

namespace Kaos.Kampus
{
    /// <summary>
    /// Dış basamakların iki ucunda sahanlık açar. Blender da aynı tablodan basamak
    /// ve yanakları üretir. Diğer yerlerde beş metrelik arazi aynen korunur.
    /// </summary>
    internal sealed class YayaKotlari
    {
        public const int Bolum = 10;
        public const float Aralik = (float)Adim / Bolum;
        const int Sira = Bolum + 1;
        readonly float[][] hucre = new float[En * Boy][];
        readonly RectInt[] alanlar;

        internal YayaKotlari(float[] temel)
        {
#if UNITY_EDITOR
            string metin = System.IO.File.ReadAllText(GecitDosya);
#else
            string metin = Resources.Load<TextAsset>("YayaGecitleri").text;
#endif
            var satirlar = metin.Trim().Split('\n');
            alanlar = new RectInt[satirlar.Length - 1];
            for (int satir = 1; satir < satirlar.Length; satir++)
            {
                var p = satirlar[satir].Split(',');
                float F(int j) => float.Parse(p[j], CultureInfo.InvariantCulture);
                Vector2 a = new(F(1), F(2)), b = new(F(3), F(4));
                float alt = F(5), ust = F(6), kol = F(7) * F(8), yari = F(9) * .5f + .38f;
                float pay = F(10), kenar = F(11), gecis = F(12);
                var yon = (b - a).normalized;
                float boy = (b - a).magnitude;
                float bos = (boy - kol) * .5f;
                // Dıştaki hücre sınırlarında etki tamamen sıfırlanır.
                var d = new Vector2(Mathf.Abs(yon.x), Mathf.Abs(yon.y));
                var marj = d * (pay + gecis) + new Vector2(d.y, d.x) * (yari + kenar);
                Vector2Int min = Vector2Int.FloorToInt((Vector2.Min(a, b) - marj) / Adim) * Adim;
                Vector2Int max = Vector2Int.CeilToInt((Vector2.Max(a, b) + marj) / Adim) * Adim;
                bool cadde = p[0] == "CMPE";
                if (cadde)
                {
                    min = Vector2Int.Min(min, new Vector2Int(265, 235));
                    max = Vector2Int.Max(max, new Vector2Int(310, 290));
                }
                alanlar[satir - 1] = new RectInt(min, max - min);
                for (int z = min.y; z < max.y; z += Adim)
                    for (int x = min.x; x < max.x; x += Adim)
                    {
                        int k = (z - Alt) / Adim * En + (x - Sol) / Adim;
                        bool ilk = hucre[k] == null;
                        var h = hucre[k] ??= new float[Sira * Sira];
                        for (int j = 0; j < Sira; j++)
                            for (int i = 0; i < Sira; i++)
                            {
                                var delta = new Vector2(x + i * Aralik, z + j * Aralik) - a;
                                float t = Vector2.Dot(delta, yon);
                                float yan = Mathf.Abs(delta.x * yon.y - delta.y * yon.x);
                                float w = Karisim(yan - yari, kenar) * Karisim(Mathf.Max(-t, t - boy) - pay, gecis);
                                int q = j * Sira + i;
                                if (ilk) h[q] = Ucgen(temel, k, En, i / (float)Bolum, j / (float)Bolum);
                                // Eğimli zemin görünür rıhtların içinde kalır. Uçlarda
                                // hem alt hem de üst yürüyüş yoluna düz bağlanır.
                                float hedef = kol == 0 ? alt : Mathf.Lerp(alt, ust, (t - bos - .12f) / kol);
                                float yer = Mathf.Lerp(h[q], hedef, w);
                                h[q] = cadde ? Cadde(x + i * Aralik, z + j * Aralik, h[q], yer, ust) : yer;
                            }
                    }
            }
        }

        // w91640976 yol eksenine dik ve paralel uzaklıklar. Merdiven
        // sahanlığının kısa şevini asfalt boyunca devam ettirirsek
        // otobüsün arka aksı %20 eğime girer. Yolun iki ucunda eğimi
        // yaklaşık 19 metreye yay, karşı kaldırımdan sonra tabana dön.
        static float Cadde(float x, float z, float taban, float yer, float ust)
        {
            float dx = x - 287f, dz = z - 262f;
            float enine = .930f * dx + .368f * dz;
            float boyuna = .930f * dz - .368f * dx;
            float agirlik = Karisim(Mathf.Abs(boyuna) - 4.9f, 19f) * Karisim(enine + 6f, 15.5f);
            float yol = Mathf.Lerp(taban, ust, agirlik);
            return Mathf.Lerp(yer, yol, Karisim(-enine - 6f, 3.25f));
        }

        static float Karisim(float mesafe, float pay) => Mathf.SmoothStep(1, 0, mesafe / pay);

        internal bool Kesisir(float x0, float z0, float x1, float z1)
        {
            foreach (var r in alanlar)
                if (x1 > r.xMin && x0 < r.xMax && z1 > r.yMin && z0 < r.yMax) return true;
            return false;
        }

        internal bool Ince(int k, float dx, float dz, out float h)
        {
            var v = hucre[k];
            if (v == null) { h = 0; return false; }
            float x = dx / Aralik, z = dz / Aralik;
            int i = Mathf.Clamp(Mathf.FloorToInt(x), 0, Bolum - 1);
            int j = Mathf.Clamp(Mathf.FloorToInt(z), 0, Bolum - 1);
            h = Ucgen(v, j * Sira + i, Sira, x - i, z - j);
            return true;
        }
    }
}
