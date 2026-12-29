using System.IO;
using System.IO.Compression;
using Kaos.Kampus;
using UnityEngine;

namespace Kaos.Ses
{
    /// <summary>
    /// Dünyanın her yarım metresinin neyle kaplı olduğu. Haritayı SesKur, zemin modellerinin üçgenlerinden çıkarır
    /// (Resources/KaosSes/ZeminTuru.bytes: 4096 x 4096, nokta başına 4 bit, sıkıştırılmış).
    /// </summary>
    public static class SesZemini
    {
        public const int N = 4096;
        static byte[] harita;

        static byte[] Oku()
        {
            var t = Resources.Load<TextAsset>("KaosSes/ZeminTuru");
            var y = new byte[N * N / 2];
            if (!t) return y;
            using var z = new GZipStream(new MemoryStream(t.bytes), CompressionMode.Decompress);
            for (int i = 0, k; i < y.Length && (k = z.Read(y, i, y.Length - i)) > 0; i += k) { }
            return y;
        }

        public static Yuzey Arazi(float x, float z)
        {
            harita ??= Oku();
            int i = (int)((x + 1000f) / 2000f * N), j = (int)((z + 1000f) / 2000f * N);
            if (i < 0 || j < 0 || i >= N || j >= N) return Yuzey.Toprak;
            var k = j * N + i;
            return (Yuzey)((harita[k >> 1] >> ((k & 1) * 4)) & 15);
        }

        /// <summary>Verilen noktada ayağın bastığı yüzey. Bina içini ve platformları çarpışan objenin kökünden tanır.</summary>
        public static Yuzey Bul(Vector3 ayak)
        {
            if (!Physics.Raycast(ayak + Vector3.up * 0.4f, Vector3.down, out var h, 1.6f, ~0, QueryTriggerInteraction.Ignore)) return Arazi(ayak.x, ayak.z);
            var kok = h.collider.transform.root.name;
            if (kok.StartsWith("Kafe")) return Yuzey.Ahsap;
            if (kok.StartsWith("Kumarhane") || kok.StartsWith("Oda618")) return Yuzey.Hali;
            if (kok.StartsWith("BinaIci") || kok.StartsWith("Ekor") || kok.StartsWith("Fakulte") || kok.StartsWith("Soygun")) return Yuzey.Karo;
            if (h.collider.GetComponentInParent<Araclar.Arac>()) return Yuzey.Metal;
            // arazinin üstünde duran çarpışma: kaldırım haritadan okunur, yüksekse basamak, çatı ya da platformdur
            return h.point.y - KampusKotu.Yukseklik(h.point) > 0.35f ? Yuzey.Parke : Arazi(h.point.x, h.point.z);
        }
    }
}
