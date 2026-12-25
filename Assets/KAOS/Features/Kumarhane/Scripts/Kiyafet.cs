using System;
using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>Ortak karakterin malzeme adlarına göre renk takımı. Model ve malzeme dosyaları değişmez.</summary>
    [Serializable]
    public class Kiyafet
    {
        public string ad;
        public int fiyat;
        readonly (string malzeme, Color renk, float metal)[] renkler;

        static Color R(string h) => ColorUtility.TryParseHtmlString("#" + h, out var c) ? c : Color.magenta;

        Kiyafet(string ad, int fiyat, params (string, string, float)[] r)
        {
            this.ad = ad;
            this.fiyat = fiyat;
            renkler = new (string, Color, float)[r.Length];
            for (var i = 0; i < r.Length; i++) renkler[i] = (r[i].Item1, R(r[i].Item2), r[i].Item3);
        }

        /// <summary>Dükkânda satılanlar; 0 kendi kıyafeti.</summary>
        public static readonly Kiyafet[] Hepsi =
        {
            new("Kendi kıyafetin", 0),
            new("Smokin", 2500, ("Mont", "121216", 0f), ("Triko", "F3F0E8", 0f), ("Pantolon", "121216", 0f), ("Cep", "1C1C22", 0f), ("Canta", "121216", 0f), ("Ayakkabi", "0E0E10", 0f), ("Taban", "0E0E10", 0f), ("Turuncu", "B0182A", 0f), ("Krem", "F3F0E8", 0f), ("Eldiven", "F3F0E8", 0f)),
            new("Kumarbaz kırmızısı", 4000, ("Mont", "8E1220", 0f), ("Triko", "141216", 0f), ("Pantolon", "2A0A10", 0f), ("Cep", "8E1220", 0f), ("Canta", "141216", 0f), ("Ayakkabi", "141216", 0f), ("Taban", "D9A92E", 0f), ("Turuncu", "E3B23C", .6f), ("Krem", "E3B23C", .6f), ("Kask", "1B1518", 0f)),
            new("Altın takım", 12000, ("Mont", "E0A52A", .85f), ("Triko", "2A2010", 0f), ("Pantolon", "C48A1C", .75f), ("Cep", "E0A52A", .85f), ("Canta", "E0A52A", .85f), ("Ayakkabi", "E0A52A", .85f), ("Taban", "FFF2CC", 0f), ("Turuncu", "FFFFFF", 0f), ("Krem", "FFF2CC", 0f), ("Kask", "E8B23A", .85f), ("Eldiven", "C48A1C", .75f)),
        };

        public static readonly Kiyafet Koruma = new("Koruma", 0, ("Mont", "15151A", 0f), ("Triko", "0F0F12", 0f), ("Pantolon", "15151A", 0f), ("Cep", "15151A", 0f), ("Canta", "15151A", 0f), ("Ayakkabi", "0E0E10", 0f), ("Taban", "0E0E10", 0f), ("Turuncu", "B0182A", 0f), ("Krem", "2A2A30", 0f), ("Kask", "1B1B20", 0f), ("Goz", "FF3B2A", 0f), ("Eldiven", "0F0F12", 0f));
        public static readonly Kiyafet Krupiye = new("Krupiye", 0, ("Mont", "6D1220", 0f), ("Triko", "F3F0E8", 0f), ("Pantolon", "15151A", 0f), ("Cep", "15151A", 0f), ("Canta", "6D1220", 0f), ("Ayakkabi", "0E0E10", 0f), ("Taban", "0E0E10", 0f), ("Turuncu", "E3B23C", .6f), ("Krem", "E3B23C", .6f), ("Kask", "F3EBDA", 0f), ("Goz", "FFD27A", 0f), ("Eldiven", "F3F0E8", 0f));

        /// <summary>Masadaki yabancılar birbirine benzemesin.</summary>
        public static Kiyafet Yabanci(int tohum)
        {
            var c = new[] { "2F4A6B", "5B3A22", "3F5A3A", "6B6B74", "5A2A52", "8A6A2A" }[Mathf.Abs(tohum) % 6];
            return new Kiyafet("", 0, ("Mont", c, 0f), ("Canta", "2A2420", 0f), ("Turuncu", "D8C8A0", 0f), ("Pantolon", "26262C", 0f), ("Ayakkabi", "2A1A12", 0f));
        }

        public void Giydir(Component kok)
        {
            var blok = new MaterialPropertyBlock();
            foreach (var r in kok.GetComponentsInChildren<Renderer>(true))
            {
                var m = r.sharedMaterials;
                for (var i = 0; i < m.Length; i++)
                {
                    if (m[i] == null) continue;
                    var ad_ = m[i].name;
                    var n = Array.FindIndex(renkler, x => x.malzeme == ad_);
                    if (n < 0) { r.SetPropertyBlock(null, i); continue; }
                    blok.Clear();
                    blok.SetColor("_BaseColor", renkler[n].renk);
                    if (ad_ == "Goz") blok.SetColor("_EmissionColor", renkler[n].renk * 1.6f);
                    if (renkler[n].metal > 0f) { blok.SetFloat("_Metallic", renkler[n].metal); blok.SetFloat("_Smoothness", 0.72f); }
                    r.SetPropertyBlock(blok, i);
                }
            }
        }
    }
}
