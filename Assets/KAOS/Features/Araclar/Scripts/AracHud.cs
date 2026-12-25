using UnityEngine;

namespace Kaos.Araclar
{
    /// <summary>Sürerken görünen gösterge: hız, vites, araç canı ve ilk saniyelerde tuşlar.</summary>
    public class AracHud : MonoBehaviour
    {
        GUIStyle hiz, kucuk, orta, baslik;
        Arac son;
        float binis;

        void OnGUI()
        {
            var a = Arac.Surulen;
            if (a != son) { son = a; binis = Time.time; }
            if (a == null || a.OzelSurus || KaosPlayer.Local == null || KaosPlayer.Local.MenuOpen || Event.current.type != EventType.Repaint) return;
            hiz ??= new GUIStyle(GUI.skin.label) { fontSize = 54, fontStyle = FontStyle.Bold, alignment = TextAnchor.LowerRight };
            kucuk ??= new GUIStyle(GUI.skin.label) { fontSize = 16, alignment = TextAnchor.LowerRight };
            orta ??= new GUIStyle(GUI.skin.label) { fontSize = 16, alignment = TextAnchor.MiddleCenter };
            baslik ??= new GUIStyle(GUI.skin.label) { fontSize = 26, fontStyle = FontStyle.BoldAndItalic, alignment = TextAnchor.LowerRight };

            var olcek = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            var w = Screen.width / olcek;
            const float h = 720f;
            Yaz(new Rect(w - 264f, h - 92f, 180f, 66f), Mathf.RoundToInt(Mathf.Abs(a.Fizik.Hiz) * 3.6f).ToString(), hiz, Color.white);
            Yaz(new Rect(w - 80f, h - 58f, 60f, 26f), "km/s", kucuk, new Color(1f, 1f, 1f, 0.8f));
            var vites = !a.MotorAcik ? "-" : a.Fizik.Vites == 0 ? "R" : a.Fizik.VitesSayisi == 1 ? "D" : a.Fizik.Vites.ToString();
            Yaz(new Rect(w - 80f, h - 84f, 60f, 28f), vites, kucuk, new Color(1f, 0.82f, 0.3f));

            // devir çubuğu ve altında araç canı
            const float en = 224f;
            var x = w - 24f - en;
            Kutu(new Rect(x, h - 24f, en, 6f), new Color(0f, 0f, 0f, 0.45f));
            Kutu(new Rect(x, h - 24f, en * Mathf.Clamp01(a.Fizik.Devir), 6f), Color.Lerp(new Color(0.45f, 0.8f, 1f), new Color(1f, 0.35f, 0.25f), Mathf.InverseLerp(0.7f, 1f, a.Fizik.Devir)));
            var can = a.Can.Current / a.Can.Max;
            if (can < 1f)
            {
                Kutu(new Rect(x, h - 15f, en, 4f), new Color(0f, 0f, 0f, 0.45f));
                Kutu(new Rect(x, h - 15f, en * can, 4f), Color.Lerp(new Color(0.95f, 0.2f, 0.12f), new Color(0.4f, 0.85f, 0.35f), can));
            }

            var gecen = Time.time - binis;
            if (gecen < 3.4f) Yaz(new Rect(w - 424f, h - 134f, 400f, 40f), a.Ad, baslik, new Color(1f, 1f, 1f, Mathf.Clamp01(3.4f - gecen)));
            if (gecen < 9f)
            {
                var alfa = Mathf.Clamp01(9f - gecen);
                var metin = "W S gaz fren   ·   A D direksiyon   ·   Space el freni   ·   C kamera   ·   H korna   ·   L far" + (a.YolcuKapisi ? "   ·   F kapılar" : a.EkTus != null ? "   ·   " + a.EkTus : "") + "   ·   E in";
                var g = orta.CalcSize(new GUIContent(metin)).x + 28f;
                Kutu(new Rect(w / 2f - g / 2f, h - 62f, g, 30f), new Color(0.07f, 0.09f, 0.1f, 0.72f * alfa), 8f);
                Yaz(new Rect(w / 2f - g / 2f, h - 62f, g, 30f), metin, orta, new Color(1f, 1f, 1f, alfa), false);
            }
            else if (a.transform.up.y < 0.4f && a.Fizik.Govde.linearVelocity.sqrMagnitude < 9f) Yaz(new Rect(w / 2f - 150f, h - 62f, 300f, 30f), "R: aracı düzelt", orta, Color.white);
        }

        static void Kutu(Rect r, Color c, float yuvarlak = 3f) => GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, c, 0f, yuvarlak);

        static void Yaz(Rect r, string metin, GUIStyle s, Color renk, bool golge = true)
        {
            var eski = GUI.color;
            if (golge) { GUI.color = new Color(0f, 0f, 0f, renk.a * 0.55f); GUI.Label(new Rect(r.x + 1.5f, r.y + 1.5f, r.width, r.height), metin, s); }
            GUI.color = renk;
            GUI.Label(r, metin, s);
            GUI.color = eski;
        }
    }
}
