using UnityEngine;

namespace Kaos
{
    /// <summary>Kişisel ayarlar. Bilgisayarda saklanır, repoya girmez.</summary>
    public static class KaosSettings
    {
        static float? sensitivity;
        static float? fov;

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

        /// <summary>Zayıf bilgisayarlar için hafif görüntü: düşük çözünürlük, sade gölge, daha yakın görüş mesafesi.</summary>
        public static bool LightGraphics
        {
            get => PlayerPrefs.GetInt("kaos.hafif", 0) == 1;
            set
            {
                if (value == LightGraphics) return;
                PlayerPrefs.SetInt("kaos.hafif", value ? 1 : 0);
                ApplyGraphics();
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
