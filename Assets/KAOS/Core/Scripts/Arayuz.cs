using UnityEngine;

namespace Kaos
{
    /// <summary>Oyunun arayüz teması. Kur() ortak GUI.skin'i değiştirir; bütün özelliklerin düğme, pencere ve yazıları buna uyar.</summary>
    public static class Arayuz
    {
        public static readonly Color Vurgu = new(0.98f, 0.45f, 0.12f);
        public static readonly Color Zemin = new(0.055f, 0.065f, 0.09f, 0.92f);
        public static readonly Color Yazi = new(0.95f, 0.96f, 0.98f);
        public static readonly Color Soluk = new(0.64f, 0.68f, 0.76f);

        public static GUIStyle MenuDugmesi { get; private set; }
        public static GUIStyle Baslik { get; private set; }
        public static GUIStyle AltBaslik { get; private set; }
        public static GUIStyle Kucuk { get; private set; }

        /// <summary>Fare yeni bir menü düğmesinin üstüne geldi. Ses okuyunca indirir.</summary>
        public static bool UstuneGelindi { get; set; }
        static string ustundeki;

        /// <summary>Düğme çizilirken çağrılır: fare üstüne ilk geldiğinde UstuneGelindi olur.</summary>
        public static void Izle(Rect r, string ad)
        {
            if (Event.current.type != EventType.Repaint) return;
            if (r.Contains(Event.current.mousePosition)) { if (ustundeki != ad) { ustundeki = ad; UstuneGelindi = true; } }
            else if (ustundeki == ad) ustundeki = null;
        }

        static Font font;
        static Texture2D dugme;

        /// <summary>OnGUI içinden çağrılır; ilk çağrıda temayı kurar.</summary>
        public static void Kur()
        {
            if (dugme != null && GUI.skin.button.normal.background == dugme) return;
            if (!font) font = Font.CreateDynamicFontFromOSFont(new[] { "Bahnschrift", "Segoe UI", "Arial" }, 15);
            var s = GUI.skin;
            s.font = font;

            var acik = new Color(1f, 1f, 1f, 0.09f);
            var cizgi = new Color(1f, 1f, 1f, 0.14f);
            dugme = Kutu(acik, cizgi);
            var ustunde = Kutu(Vurgu, Vurgu);
            var basili = Kutu(new Color(0.78f, 0.33f, 0.06f), Vurgu);
            Durum(s.button, dugme, ustunde, basili, Yazi, Color.white);
            s.button.border = new RectOffset(8, 8, 8, 8);
            s.button.padding = new RectOffset(12, 12, 6, 7);
            s.button.margin = new RectOffset(4, 4, 4, 4);
            s.button.fontSize = 15;
            s.button.alignment = TextAnchor.MiddleCenter;

            var panel = Kutu(Zemin, cizgi);
            foreach (var k in new[] { s.box, s.window })
            {
                Durum(k, panel, panel, panel, Yazi, Yazi);
                k.onNormal.background = panel;
                k.border = new RectOffset(8, 8, 8, 8);
            }
            s.window.padding = new RectOffset(14, 14, 28, 14);

            var alan = Kutu(new Color(0f, 0f, 0f, 0.45f), cizgi);
            var secili = Kutu(new Color(0f, 0f, 0f, 0.6f), Vurgu);
            foreach (var t in new[] { s.textField, s.textArea })
            {
                Durum(t, alan, secili, secili, Yazi, Color.white);
                t.focused.background = secili;
                t.focused.textColor = Color.white;
                t.border = new RectOffset(8, 8, 8, 8);
                t.padding = new RectOffset(10, 10, 6, 7);
                t.fontSize = 15;
            }

            s.label.normal.textColor = Yazi;
            s.label.fontSize = 0;

            var bos = Onay(false);
            var dolu = Onay(true);
            var o = s.toggle;
            o.normal.background = o.hover.background = o.active.background = bos;
            o.onNormal.background = o.onHover.background = o.onActive.background = dolu;
            o.normal.textColor = o.onNormal.textColor = Soluk;
            o.hover.textColor = o.onHover.textColor = o.active.textColor = o.onActive.textColor = Color.white;
            o.border = new RectOffset(18, 0, 18, 0);
            o.overflow = new RectOffset(0, 0, 0, 0);
            o.padding = new RectOffset(26, 0, 1, 2);
            o.margin = new RectOffset(4, 4, 6, 6);

            var ray = Ray();
            var k_ = s.horizontalSlider;
            k_.normal.background = ray;
            k_.border = new RectOffset(4, 4, 0, 0);
            k_.fixedHeight = 16f;
            k_.padding = new RectOffset(0, 0, 0, 0);
            k_.overflow = new RectOffset(0, 0, 0, 0);
            k_.margin = new RectOffset(6, 6, 6, 8);
            var top = s.horizontalSliderThumb;
            top.normal.background = Nokta(Yazi);
            top.hover.background = top.active.background = Nokta(Vurgu);
            top.fixedWidth = top.fixedHeight = 16f;
            top.border = top.padding = top.overflow = new RectOffset(0, 0, 0, 0);

            MenuDugmesi = new GUIStyle(s.button) { fontSize = 22, alignment = TextAnchor.MiddleLeft, padding = new RectOffset(22, 12, 8, 10), fixedHeight = 46f, margin = new RectOffset(0, 0, 4, 4) };
            Baslik = new GUIStyle(s.label) { fontSize = 104, fontStyle = FontStyle.Bold, wordWrap = false };
            AltBaslik = new GUIStyle(s.label) { fontSize = 26, fontStyle = FontStyle.Bold };
            Kucuk = new GUIStyle(s.label) { fontSize = 14, wordWrap = true };
            Kucuk.normal.textColor = Soluk;
        }

        static void Durum(GUIStyle s, Texture2D normal, Texture2D ustunde, Texture2D basili, Color yazi, Color ustYazi)
        {
            s.normal.background = normal;
            s.hover.background = ustunde;
            s.active.background = basili;
            s.normal.textColor = yazi;
            s.hover.textColor = s.active.textColor = ustYazi;
#if UNITY_EDITOR   // yalnız editörde olan bir özellik, oyunda derlenmez
            s.normal.scaledBackgrounds = s.hover.scaledBackgrounds = s.active.scaledBackgrounds = System.Array.Empty<Texture2D>();
            s.onNormal.scaledBackgrounds = s.focused.scaledBackgrounds = System.Array.Empty<Texture2D>();
#endif
        }

        // ------------------------------------------------------------ çizim
        public static void Doldur(Rect r, Color renk, float yuvarlak = 0f) =>
            GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, renk, 0f, yuvarlak);

        public static void Golgeli(Rect r, string metin, GUIStyle s, Color renk)
        {
            var eski = GUI.color;
            var yazi = s.normal.textColor;
            s.normal.textColor = Color.white;
            GUI.color = new Color(0f, 0f, 0f, renk.a * 0.6f);
            GUI.Label(new Rect(r.x + 2f, r.y + 2f, r.width, r.height), metin, s);
            GUI.color = renk;
            GUI.Label(r, metin, s);
            GUI.color = eski;
            s.normal.textColor = yazi;
        }

        // ------------------------------------------------------------ dokular
        static Texture2D Doku(int en, int boy, System.Func<int, int, Color> renk)
        {
            var t = new Texture2D(en, boy, TextureFormat.RGBA32, false) { hideFlags = HideFlags.HideAndDontSave, wrapMode = TextureWrapMode.Clamp };
            for (var y = 0; y < boy; y++)
                for (var x = 0; x < en; x++) t.SetPixel(x, y, renk(x, y));
            t.Apply();
            return t;
        }

        /// <summary>Köşeleri yuvarlak, ince çerçeveli kare.</summary>
        static Texture2D Kutu(Color ic, Color cerceve) => Doku(24, 24, (x, y) =>
        {
            const float r = 7f;
            var d = new Vector2(Mathf.Max(r - x - 0.5f, x + 0.5f - (24 - r), 0f), Mathf.Max(r - y - 0.5f, y + 0.5f - (24 - r), 0f)).magnitude;
            var kenar = Mathf.Min(x + 0.5f, 23.5f - x, y + 0.5f, 23.5f - y);
            if (d > 0f) kenar = r - d;
            var c = kenar < 1.2f ? cerceve : ic;
            c.a *= Mathf.Clamp01(r - d + 0.5f);
            return c;
        });

        static Texture2D Onay(bool secili) => Doku(32, 32, (x, y) =>
        {
            var ust = 31 - y;   // kutu sol üstteki 18x18
            if (x >= 18 || ust >= 18) return Color.clear;
            var kenar = x < 2 || x > 15 || ust < 2 || ust > 15;
            if (secili) return kenar || x > 4 && x < 13 && ust > 4 && ust < 13 ? Vurgu : new Color(0f, 0f, 0f, 0.45f);
            return kenar ? new Color(1f, 1f, 1f, 0.35f) : new Color(0f, 0f, 0f, 0.45f);
        });

        static Texture2D Ray() => Doku(16, 16, (_, y) => y >= 6 && y < 10 ? new Color(1f, 1f, 1f, 0.18f) : Color.clear);

        static Texture2D Nokta(Color renk) => Doku(16, 16, (x, y) =>
        {
            var c = renk;
            c.a *= Mathf.Clamp01(8f - new Vector2(x - 7.5f, y - 7.5f).magnitude);
            return c;
        });
    }
}
