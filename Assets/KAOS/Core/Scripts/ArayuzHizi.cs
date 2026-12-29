using System.Collections;
using UnityEngine;

namespace Kaos
{
    /// <summary>
    /// GUILayout kullanmayan ekran betiklerinde Unity'nin karede bir kez daha yaptığı yerleşim turunu kapatır: her karede
    /// yaklaşık 2 ms. GUILayout kullanan bir ekranı bu listeye ekleme, düğmeleri kaybolur.
    /// </summary>
    static class ArayuzHizi
    {
        static readonly string[] Yalin =
        {
            "AracHud", "F16Hud", "Fakulte", "Garaj", "SaatYazisi", "Kafe", "LatteArt", "Donanim", "KasnakTakimi", "Kopekler", "Kumarhane", "Minimap", "Oda618", "KeskinNisanci", "SoygunEkrani",
        };

        public static IEnumerator Uygula()
        {
            for (var tur = 0; tur < 3; tur++)   // sonradan doğan ekranlar da yakalansın
            {
                foreach (var m in Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include))
                    if (m && m.useGUILayout && System.Array.IndexOf(Yalin, m.GetType().Name) >= 0) m.useGUILayout = false;
                yield return new WaitForSecondsRealtime(4f);
            }
        }
    }
}
