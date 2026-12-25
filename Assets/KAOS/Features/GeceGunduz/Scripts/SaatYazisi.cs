using UnityEngine;

namespace Kaos.GeceGunduz
{
    /// <summary>Küçük haritanın sol alt köşesindeki boşluğa saati yazar.</summary>
    public class SaatYazisi : MonoBehaviour
    {
        const float HaritaBoyu = 0.25f;   // Minimap'teki boyla aynı

        GUIStyle yazi;
        string metin = "";
        int dakika = -1;

        void OnGUI()
        {
            var o = KaosPlayer.Local;
            if (o == null || o.MenuOpen || Event.current.type != EventType.Repaint) return;
            var d = (int)(Zaman.Saat * 60f) % 1440;
            if (d != dakika) { dakika = d; metin = $"{d / 60:00}:{d % 60:00}"; }
            var olcek = Screen.height / 720f;
            yazi ??= new GUIStyle(GUI.skin.label) { alignment = TextAnchor.LowerRight, fontStyle = FontStyle.Bold, wordWrap = false };
            yazi.fontSize = Mathf.RoundToInt(14f * olcek);
            var b = Mathf.Round(Screen.height * HaritaBoyu);
            var r = new Rect(Screen.width - b - 18f * olcek - 44f * olcek, 18f * olcek + b - 24f * olcek, 66f * olcek, 24f * olcek);
            var eski = GUI.color;
            GUI.color = new Color(0f, 0f, 0f, 0.7f);
            GUI.Label(new Rect(r.x + 1.3f, r.y + 1.3f, r.width, r.height), metin, yazi);
            GUI.color = Color.Lerp(new Color(1f, .93f, .74f), new Color(.74f, .84f, 1f), Zaman.Gece);
            GUI.Label(r, metin, yazi);
            GUI.color = eski;
        }
    }
}
