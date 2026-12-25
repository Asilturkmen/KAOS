using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>Kumarhanenin ekran yazıları: 720p'ye göre ölçekli koyu kutular, tuş etiketleri, kartlar.</summary>
    public static class Ekran
    {
        public static readonly Color Altin = new(0.95f, 0.76f, 0.34f), Soluk = new(1f, 1f, 1f, 0.62f), Yesil = new(0.5f, 0.92f, 0.5f), Kirmizi = new(1f, 0.42f, 0.36f);
        static readonly Color Zemin = new(0.07f, 0.045f, 0.05f, 0.86f);
        static GUIStyle stil;
        static float olcek;

        public static float En => Screen.width / olcek;
        public static Texture Kartlar { get; set; }

        /// <summary>OnGUI'nin başında çağrılır. Çizim karesi değilse false.</summary>
        public static bool Basla()
        {
            if (Event.current.type != EventType.Repaint) return false;
            stil ??= new GUIStyle(GUI.skin.label) { richText = false, wordWrap = false };
            olcek = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            return true;
        }

        public static void Bitir() => GUI.matrix = Matrix4x4.identity;

        public static void Boya(Rect r, Color c, float kose = 0f) => GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, c, 0f, kose);

        public static void Kutu(Rect r)
        {
            Boya(r, Zemin, 8f);
            GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, new Color(0.75f, 0.54f, 0.2f, 0.8f), 1.5f, 8f);
        }

        public static float Genislik(string s, int boy, bool kalin = false)
        {
            stil.fontSize = boy;
            stil.fontStyle = kalin ? FontStyle.Bold : FontStyle.Normal;
            return stil.CalcSize(new GUIContent(s)).x;
        }

        public static void Yaz(Rect r, string s, int boy, Color renk, TextAnchor yasla = TextAnchor.MiddleLeft, bool kalin = false)
        {
            stil.fontSize = boy;
            stil.fontStyle = kalin ? FontStyle.Bold : FontStyle.Normal;
            stil.alignment = yasla;
            stil.normal.textColor = renk;
            GUI.Label(r, s, stil);
        }

        /// <summary>[1] Çek  [2] Dur ... Ortalanmış tuş sırası.</summary>
        public static void Tuslar(float x, float y, params (string tus, string yazi, bool acik)[] t)
        {
            var en = 0f;
            foreach (var (tus, yazi, _) in t) en += Genislik(tus, 14, true) + Genislik(yazi, 15) + 40f;
            x -= en / 2f;
            Boya(new Rect(x - 10f, y - 4f, en + 12f, 32f), new Color(0.05f, 0.03f, 0.035f, 0.62f), 8f);
            foreach (var (tus, yazi, acik) in t)
            {
                float a = Genislik(tus, 14, true) + 14f, b = Genislik(yazi, 15) + 8f;
                Boya(new Rect(x, y, a, 24f), acik ? Altin : new Color(1f, 1f, 1f, 0.18f), 5f);
                Yaz(new Rect(x, y, a, 24f), tus, 14, acik ? new Color(0.1f, 0.06f, 0.05f) : Soluk, TextAnchor.MiddleCenter, true);
                Yaz(new Rect(x + a + 5f, y, b, 24f), yazi, 15, acik ? Color.white : new Color(1f, 1f, 1f, 0.35f));
                x += a + b + 18f;
            }
        }

        public static void KartCiz(Rect r, byte kart)
        {
            GUI.DrawTextureWithTexCoords(r, Kartlar, KartYuzu.Uv(kart));
            GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, new Color(0f, 0f, 0f, 0.45f), 1f, 3f);
        }

        /// <summary>Yan yana, altında yazısı olan kartlar. x sıranın ortasıdır.</summary>
        public static void KartSirasi(float x, float y, System.Collections.Generic.IReadOnlyList<byte> kartlar, string yazi, bool parlak, float en = 58f)
        {
            float boy = en * 1.39f, ara = kartlar.Count > 4 ? en * 0.62f : en + 4f, w = ara * (kartlar.Count - 1) + en;
            Boya(new Rect(x - w / 2f - 8f, y - 8f, w + 16f, boy + 42f), new Color(0.05f, 0.03f, 0.035f, 0.62f), 8f);
            for (var i = 0; i < kartlar.Count; i++) KartCiz(new Rect(x - w / 2f + i * ara, y, en, boy), kartlar[i]);
            Yaz(new Rect(x - 150f, y + boy + 4f, 300f, 26f), yazi, 17, parlak ? Altin : Color.white, TextAnchor.MiddleCenter, true);
        }

        /// <summary>Dünyadaki bir noktanın üstünde konuşma balonu.</summary>
        public static void Balon(Camera k, Vector3 yer, string s, float uzak = 12f)
        {
            if (k == null) return;
            var p = k.WorldToScreenPoint(yer);
            if (p.z < 0.2f || p.z > uzak) return;
            var en = Genislik(s, 15) + 22f;
            var r = new Rect(p.x / olcek - en / 2f, (Screen.height - p.y) / olcek - 32f, en, 28f);
            r.x = Mathf.Clamp(r.x, 6f, En - en - 6f);
            Boya(r, new Color(0.96f, 0.93f, 0.86f, 0.95f), 8f);
            Yaz(r, s, 15, new Color(0.12f, 0.08f, 0.08f), TextAnchor.MiddleCenter);
        }

        public static string Sayi(int n) => n.ToString("#,0").Replace(',', '.');
        public static string Fark(int n) => (n > 0 ? "+" : n < 0 ? "-" : "") + Sayi(Mathf.Abs(n));
    }
}
