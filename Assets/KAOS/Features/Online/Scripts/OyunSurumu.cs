using System;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;

namespace Kaos.Online
{
    /// <summary>
    /// Kodun parmak izi: aynı koddan alınan yapılar ve editör aynı sürümü gösterir, tek satır değişse farklı olur. Elle
    /// sayı artırmak gerekmez. Editörde dosyalardan hesaplanır, yapıya SurumYaz.cs koyar.
    /// </summary>
    public static class OyunSurumu
    {
        public const string Dosya = "kaos_surum.txt";
        static string kod;

        public static string Kod => kod ??= Oku();

        static string Oku()
        {
            try
            {
#if UNITY_EDITOR
                return Hesapla(Path.Combine(Application.dataPath, "KAOS"));
#else
                return File.ReadAllText(Path.Combine(Application.streamingAssetsPath, Dosya)).Trim();
#endif
            }
            catch (Exception hata)
            {
                Debug.LogWarning($"[KAOS] Oyun sürümü okunamadı: {hata.Message}");
                return "?";
            }
        }

        /// <summary>Editor klasörleri dışındaki bütün betiklerden altı haneli parmak izi. Satır sonu farkı sayılmaz.</summary>
        public static string Hesapla(string klasor)
        {
            var dosyalar = Directory.GetFiles(klasor, "*.cs", SearchOption.AllDirectories)
                .Select(yol => (yol, ad: yol.Substring(klasor.Length).Replace('\\', '/')))
                .Where(d => !d.ad.Contains("/Editor/"))
                .OrderBy(d => d.ad, StringComparer.Ordinal);
            var ozet = 14695981039346656037UL;   // FNV-1a
            foreach (var (yol, ad) in dosyalar)
                foreach (var b in Encoding.UTF8.GetBytes(ad + "\n" + File.ReadAllText(yol).Replace("\r", "")))
                    ozet = unchecked((ozet ^ b) * 1099511628211UL);
            return (ozet & 0xFFFFFF).ToString("X6");
        }
    }
}
