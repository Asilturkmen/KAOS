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

        static void Save(string key, ref float? field, float value)
        {
            if (field == value) return;
            field = value;
            PlayerPrefs.SetFloat(key, value);
        }
    }
}
