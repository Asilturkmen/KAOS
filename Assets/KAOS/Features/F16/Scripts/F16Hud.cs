using Kaos.Araclar;
using UnityEngine;

namespace Kaos.F16
{
    /// <summary>Uçak göstergesi: nişan, hedef kutusu, bomba noktası, hız, yükseklik, gaz, silahlar ve uyarılar.</summary>
    [RequireComponent(typeof(F16Ucus), typeof(F16Silah))]
    public class F16Hud : MonoBehaviour
    {
        static readonly Color Yesil = new(0.45f, 1f, 0.55f, 0.95f), Kirmizi = new(1f, 0.32f, 0.22f), Soluk = new(1f, 1f, 1f, 0.75f);

        F16Ucus ucus;
        F16Silah silah;
        GUIStyle buyuk, kucuk, orta;
        float binis = -1f, olcek;
        bool vardi;

        void Awake()
        {
            ucus = GetComponent<F16Ucus>();
            silah = GetComponent<F16Silah>();
        }

        void OnGUI()
        {
            var icinde = Arac.Surulen == ucus.Arac;
            if (icinde && !vardi) binis = Time.time;
            vardi = icinde;
            if (!icinde || KaosPlayer.Local == null || KaosPlayer.Local.MenuOpen || Event.current.type != EventType.Repaint) return;
            buyuk ??= new GUIStyle(GUI.skin.label) { fontSize = 34, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, wordWrap = false };
            kucuk ??= new GUIStyle(GUI.skin.label) { fontSize = 14, alignment = TextAnchor.MiddleCenter, wordWrap = false };
            orta ??= new GUIStyle(GUI.skin.label) { fontSize = 20, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, wordWrap = false };
            olcek = Screen.height / 720f;
            var eski = GUI.matrix;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            var w = Screen.width / olcek;
            var kam = AracDunya.Instance.Kamera.Kam;

            // ------------------------------------------------ nişan
            if (Ekran(kam, transform.position + ucus.Nisan * 1200f, out var f)) Halka(f, 17f, 2f, Soluk);
            if (Ekran(kam, transform.position + silah.NisanYonu * 1200f, out var n))
            {
                foreach (var y in new[] { Vector2.left, Vector2.right, Vector2.up, Vector2.down }) Kutu(new Rect(n.x + y.x * 10f - (y.x != 0f ? 5f : 1f), n.y + y.y * 10f - (y.y != 0f ? 5f : 1f), y.x != 0f ? 10f : 2f, y.y != 0f ? 10f : 2f), Yesil);
                Kutu(new Rect(n.x - 1f, n.y - 1f, 2f, 2f), Yesil);
            }
            if (silah.HedefVar && Ekran(kam, silah.HedefYeri, out var h))
            {
                Kose(h, 17f, Kirmizi);
                Yaz(new Rect(h.x - 60f, h.y + 20f, 120f, 20f), Mathf.RoundToInt(Vector3.Distance(transform.position, silah.HedefYeri)) + " m", kucuk, Kirmizi);
            }
            if (ucus.Havada && ucus.Yukseklik > 25f && silah.Hazir(true) > 0 && Ekran(kam, silah.BombaYeri, out var b)) { Halka(b, 9f, 2f, new Color(1f, 0.78f, 0.25f, 0.9f)); Kutu(new Rect(b.x - 1.5f, b.y - 1.5f, 3f, 3f), new Color(1f, 0.78f, 0.25f)); }

            // ------------------------------------------------ hız ve yükseklik
            Panel(new Rect(w * 0.5f - 330f, 320f, 104f, 62f), Mathf.RoundToInt(ucus.Hiz * 3.6f).ToString(), "km/s");
            Panel(new Rect(w * 0.5f + 226f, 320f, 104f, 62f), Mathf.RoundToInt(ucus.Yukseklik).ToString(), "metre");
            var gaz = ucus.Havada ? ucus.GazKolu : Mathf.Clamp01(ucus.Arac.Fizik.Gaz);
            Kutu(new Rect(w * 0.5f - 344f, 320f, 6f, 62f), new Color(0f, 0f, 0f, 0.45f));
            Kutu(new Rect(w * 0.5f - 344f, 382f - 62f * (ucus.Yakici ? 1f : gaz), 6f, 62f * (ucus.Yakici ? 1f : gaz)), ucus.Yakici ? new Color(1f, 0.55f, 0.15f) : Yesil);

            // ------------------------------------------------ silahlar ve can
            var x = w - 254f;
            Kutu(new Rect(x, 612f, 234f, 88f), new Color(0.05f, 0.07f, 0.09f, 0.6f), 9f);
            Silah(x + 12f, "Sol fare", "20 mm", silah.Doluyor ? "doluyor" : silah.Mermi.ToString(), 616f);
            Silah(x + 12f, "Sağ fare", "Füze", silah.Hazir(false) + " / 4", 638f);
            Silah(x + 12f, "F", "Bomba", silah.Hazir(true) + " / 2", 660f);
            var can = ucus.Arac.Can.Current / ucus.Arac.Can.Max;
            Kutu(new Rect(x + 12f, 688f, 210f, 5f), new Color(0f, 0f, 0f, 0.5f));
            Kutu(new Rect(x + 12f, 688f, 210f * can, 5f), Color.Lerp(Kirmizi, new Color(0.4f, 0.85f, 0.4f), can));

            // ------------------------------------------------ uyarılar
            var yanip = Mathf.Repeat(Time.time, 0.4f) < 0.26f;
            if (ucus.CarpmaUyarisi) { if (yanip) Yaz(new Rect(w * 0.5f - 200f, 235f, 400f, 34f), "YÜKSEL!", buyuk, Kirmizi); }
            else if (ucus.SinirDisi) Yaz(new Rect(w * 0.5f - 250f, 235f, 500f, 30f), "Harita bitti, uçak geri dönüyor", orta, new Color(1f, 0.8f, 0.3f));

            if (ucus.Atlama > 0f) { Yaz(new Rect(w * 0.5f - 100f, 270f, 200f, 24f), "Atlıyorsun", orta, Color.white); Kutu(new Rect(w * 0.5f - 60f, 298f, 120f * ucus.Atlama, 5f), Yesil); }
            var gecen = Time.time - binis;
            if (gecen < 16f || !ucus.Havada)
            {
                var satirlar = ucus.Havada
                    ? new[] { "Fare nişan   ·   W S gaz   ·   A D yatış   ·   Q E dümen   ·   Shift art yakıcı", "C kamera   ·   C basılı serbest bakış   ·   J basılı atla" }
                    : new[] { "Space roketle kalk   ·   C kamera   ·   E in", "ya da W + Shift ile hızlan, fareyi yukarı çek" };
                var g = Mathf.Max(kucuk.CalcSize(new GUIContent(satirlar[0])).x, kucuk.CalcSize(new GUIContent(satirlar[1])).x) + 28f;
                Kutu(new Rect(w * 0.5f - g * 0.5f, 648f, g, 48f), new Color(0.05f, 0.07f, 0.09f, 0.7f), 8f);
                for (var i = 0; i < 2; i++) Yaz(new Rect(w * 0.5f - g * 0.5f, 650f + i * 21f, g, 22f), satirlar[i], kucuk, Color.white);
            }
            GUI.matrix = eski;
        }

        bool Ekran(Camera kam, Vector3 yer, out Vector2 p)
        {
            var s = kam.WorldToScreenPoint(yer);
            p = new Vector2(s.x, Screen.height - s.y) / olcek;
            return s.z > 0f;
        }

        void Panel(Rect r, string sayi, string birim)
        {
            Kutu(r, new Color(0.05f, 0.07f, 0.09f, 0.45f), 8f);
            Yaz(new Rect(r.x, r.y + 2f, r.width, 38f), sayi, buyuk, Yesil);
            Yaz(new Rect(r.x, r.y + 39f, r.width, 18f), birim, kucuk, Soluk);
        }

        void Silah(float x, string tus, string ad, string adet, float y)
        {
            kucuk.alignment = TextAnchor.MiddleLeft;
            Yaz(new Rect(x, y, 80f, 22f), tus, kucuk, Soluk);
            Yaz(new Rect(x + 82f, y, 70f, 22f), ad, kucuk, Color.white);
            kucuk.alignment = TextAnchor.MiddleRight;
            Yaz(new Rect(x + 130f, y, 80f, 22f), adet, kucuk, Yesil);
            kucuk.alignment = TextAnchor.MiddleCenter;
        }

        static void Halka(Vector2 m, float r, float kalin, Color c) => GUI.DrawTexture(new Rect(m.x - r, m.y - r, r * 2f, r * 2f), Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, c, kalin, r);

        static void Kose(Vector2 m, float r, Color c)
        {
            foreach (var x in new[] { -1f, 1f })
                foreach (var y in new[] { -1f, 1f })
                {
                    Kutu(new Rect(m.x + x * r - (x > 0f ? 9f : 0f), m.y + y * r - 1f, 9f, 2f), c);
                    Kutu(new Rect(m.x + x * r - 1f, m.y + y * r - (y > 0f ? 9f : 0f), 2f, 9f), c);
                }
        }

        static void Kutu(Rect r, Color c, float yuvarlak = 0f) => GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, c, 0f, yuvarlak);

        static void Yaz(Rect r, string metin, GUIStyle s, Color renk)
        {
            var eski = GUI.color;
            GUI.color = new Color(0f, 0f, 0f, renk.a * 0.55f);
            GUI.Label(new Rect(r.x + 1.2f, r.y + 1.2f, r.width, r.height), metin, s);
            GUI.color = renk;
            GUI.Label(r, metin, s);
            GUI.color = eski;
        }
    }
}
