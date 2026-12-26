using UnityEngine;

namespace Kaos.Kampus
{
    /// <summary>
    /// Dünya XZ'sinde ortak zemin. Görünen üçgenler, sürüş yüzeyi ve yerleşimler
    /// aynı köşeleri ve aynı köşegeni kullanır. Yükseklikler metre, kafe sıfır.
    /// </summary>
    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    public static class KampusKotu
    {
        public const int Adim = 5, Sol = -400, Sag = 1040, Alt = -800, Ust = 1000;
        public const int En = (Sag - Sol) / Adim + 1, Boy = (Ust - Alt) / Adim + 1;
        public const float InceAdim = YayaKotlari.Aralik;
        const string Ad = "KampusKotlari";
        static float[] kot;
        static YayaKotlari yaya;
#if UNITY_EDITOR
        public const string Dosya = "Assets/KAOS/Features/Kampus/Resources/" + Ad + ".bytes";

        // FBX içe aktarılırken Resources yerine doğrudan kaynak okunur.
        public const string GecitDosya = "Assets/KAOS/Features/Kampus/Resources/YayaGecitleri.csv";
        public static void YenidenOku() { kot = null; yaya = null; }
#endif

        static float[] Oku()
        {
#if UNITY_EDITOR
            byte[] veri = System.IO.File.ReadAllBytes(Dosya);
#else
            byte[] veri = Resources.Load<TextAsset>(Ad).bytes;
#endif
            if (veri.Length != En * Boy * 2) throw new System.IO.InvalidDataException("Kampüs kot ızgarasının boyutu değişmiş.");
            var y = new float[En * Boy];
            for (int i = 0; i < y.Length; i++) y[i] = (veri[2 * i] | veri[2 * i + 1] << 8) * .01f;
            yaya = new YayaKotlari(y);
            return y;
        }

        public static float Yukseklik(Vector3 yer) => Yukseklik(yer.x, yer.z);

        public static float Yukseklik(float x, float z)
        {
            if (x <= Sol || z <= Alt || x >= Sag || z >= Ust) return 0f;
            kot ??= Oku();
            int i = Mathf.FloorToInt(x / Adim), j = Mathf.FloorToInt(z / Adim);
            int k = (j - Alt / Adim) * En + i - Sol / Adim;
            float dx = x - i * Adim, dz = z - j * Adim;
            if (yaya.Ince(k, dx, dz, out var h)) return h;
            return Ucgen(kot, k, En, dx / Adim, dz / Adim);
        }

        // Sadece kesişen hücrelerde zemin FBX'ini ve fizik ağını aynı ölçüde böl.
        public static bool Ayrintili(float x0, float z0, float x1, float z1)
        {
            kot ??= Oku();
            return yaya.Kesisir(x0, z0, x1, z1);
        }

        internal static float Ucgen(float[] y, int k, int en, float u, float v)
        {
            float a = y[k], b = y[k + 1], c = y[k + en], d = y[k + en + 1];
            return u + v <= 1f ? a + (b - a) * u + (c - a) * v
                : d + (c - d) * (1f - u) + (b - d) * (1f - v);
        }

        public static Vector3 Normal(float x, float z) =>
            new Vector3(Yukseklik(x - 1f, z) - Yukseklik(x + 1f, z), 2f,
                        Yukseklik(x, z - 1f) - Yukseklik(x, z + 1f)).normalized;
    }
}
