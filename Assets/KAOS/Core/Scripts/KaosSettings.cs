using UnityEngine;

namespace Kaos
{
    /// <summary>Kişisel ayarlar. Bilgisayarda saklanır, repoya girmez.</summary>
    public static class KaosSettings
    {
        static float? sensitivity;
        static float? fov;
        static float? volume;

        public static float Sensitivity
        {
            get => sensitivity ??= PlayerPrefs.GetFloat("kaos.hassasiyet", 1f);
            set => Save("kaos.hassasiyet", ref sensitivity, value);
        }

        public static float Fov
        {
            get => fov ??= PlayerPrefs.GetFloat("kaos.fov", 80f);
            set => Save("kaos.fov", ref fov, value);
        }

        /// <summary>Oyunun genel ses düzeyi, 0-1.</summary>
        public static float Volume
        {
            get => volume ??= PlayerPrefs.GetFloat("kaos.ses", 1f);
            set
            {
                Save("kaos.ses", ref volume, value);
                ApplyVolume();
            }
        }

        // Kare alınınca çubuğun ortası kulağa da yarı ses gibi gelir
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void ApplyVolume() => AudioListener.volume = Volume * Volume;

        /// <summary>Zayıf bilgisayarlar için hafif görüntü: düşük çözünürlük, sade gölge, daha yakın görüş mesafesi.</summary>
        public static bool LightGraphics
        {
            get => DenemeHafif ?? PlayerPrefs.GetInt("kaos.hafif", ZayifEkranKarti ? 1 : 0) == 1;
            set
            {
                if (value == LightGraphics) return;
                PlayerPrefs.SetInt("kaos.hafif", value ? 1 : 0);
                ApplyGraphics();
            }
        }

        /// <summary>Paket denemesi kaliteyi kayda dokunmadan geçici değiştirir.</summary>
        public static bool? DenemeHafif { get; set; }

        static bool? zayif;

        /// <summary>İşlemciye gömülü ya da belleği az ekran kartı. Oyuncu Ayarlar'dan seçim yapmadıysa oyun Hafif görüntüyle açılır.</summary>
        static bool ZayifEkranKarti
        {
            get
            {
                if (zayif is { } z) return z;
                var ad = SystemInfo.graphicsDeviceName;
                var gomulu = ad.Contains("Intel") && !ad.Contains("Arc") || ad.EndsWith("Radeon(TM) Graphics") || ad.EndsWith("Radeon Graphics") || ad.Contains("Vega 8") || ad.Contains("Vega 3");
                zayif = gomulu || SystemInfo.graphicsMemorySize < 3000;
                return zayif.Value;
            }
        }

        /// <summary>Seçili görüntü kalitesini uygular, oyun açılırken bir kez çağrılır.</summary>
        public static void ApplyGraphics()
        {
            int level = System.Array.IndexOf(QualitySettings.names, LightGraphics ? "Mobile" : "PC");
            if (level >= 0 && level != QualitySettings.GetQualityLevel()) QualitySettings.SetQualityLevel(level, true);
        }

        static void Save(string key, ref float? field, float value)
        {
            if (field == value) return;
            field = value;
            PlayerPrefs.SetFloat(key, value);
        }
    }
}
