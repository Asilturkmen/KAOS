using UnityEngine;

namespace Kaos
{
    /// <summary>Basit HUD: nişangâh, isabet işareti, mermi, can ve [E] yazısı.</summary>
    public class KaosHud : MonoBehaviour
    {
        KaosPlayer player;
        GUIStyle big;
        GUIStyle small;
        GUIStyle center;
        GUIStyle dead;
        float hitUntil;
        float hurtUntil;
        bool lastHitKilled;

        void Start()
        {
            player = GetComponent<KaosPlayer>();
            player.Weapons.HitConfirmed += killed =>
            {
                hitUntil = Time.time + (killed ? 0.3f : 0.12f);
                lastHitKilled = killed;
            };
            player.Health.Damaged += (_, _) => hurtUntil = Time.time + 0.35f;
        }

        void LateUpdate()
        {
            KaosMenu.Guncelle(player);
            useGUILayout = player.MenuOpen;   // yerleşim turu yalnız menüde gerekir
        }

        void OnGUI()
        {
            Arayuz.Kur();
            GUI.depth = player.MenuOpen ? -100 : 1;   // menü her şeyin üstünde
            if (player.MenuOpen)
            {
                KaosMenu.Ciz(player);
                return;
            }
            if (Event.current.type != EventType.Repaint) return;
            big ??= new GUIStyle(GUI.skin.label) { fontSize = 40, fontStyle = FontStyle.Bold, alignment = TextAnchor.LowerRight };
            small ??= new GUIStyle(GUI.skin.label) { fontSize = 15, alignment = TextAnchor.LowerRight };
            center ??= new GUIStyle(GUI.skin.label) { fontSize = 16, alignment = TextAnchor.MiddleCenter, wordWrap = false };

            // 720p'ye göre ölçekle, her ekranda aynı boyda dursun
            var scale = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1f));
            var size = new Vector2(Screen.width, Screen.height) / scale;

            // darbe kenarlardan içeri kızarır, ortası açık kalır; can azken hafifçe atar
            var az = Mathf.Clamp01(1f - player.Health.Current / (player.Health.Max * 0.35f)) * (0.32f + 0.12f * Mathf.Sin(Time.time * 5.5f));
            var kan = Mathf.Max(Mathf.Clamp01((hurtUntil - Time.time) / 0.35f) * 0.85f, player.Health.IsDead ? 0f : az);
            if (kan > 0.01f)
            {
                var eskiRenk = GUI.color;
                GUI.color = new Color(1f, 1f, 1f, kan);
                GUI.DrawTexture(new Rect(Vector2.zero, size), Kenar(), ScaleMode.StretchToFill, true);
                GUI.color = eskiRenk;
            }
            if (player.Health.IsDead)
            {
                DrawDeath(size);
                return;
            }
            DrawHealth(size);
            if (!player.ControlEnabled) return;
            DrawWeapon(size);
            DrawCrosshair(size / 2f);
            var hint = player.Weapons.InHand != null ? player.Weapons.InHand.Hint : null;
            if (hint != null) Label(hint, size.x / 2f, size.y - 46f, true);
            var prompt = player.Target?.Prompt;
            if (string.IsNullOrEmpty(prompt)) return;
            var key = new Rect(size.x / 2f + 26f, size.y / 2f - 15f, 30f, 30f);
            Arayuz.Doldur(key, Arayuz.Vurgu, 7f);
            GUI.Label(key, "E", center);
            Label(prompt, key.xMax + 6f, size.y / 2f, false);
        }

        static Texture2D kenar;
        static Texture2D Kenar()
        {
            if (kenar) return kenar;
            kenar = new Texture2D(96, 54, TextureFormat.RGBA32, false) { hideFlags = HideFlags.HideAndDontSave, wrapMode = TextureWrapMode.Clamp };
            for (var y = 0; y < 54; y++)
                for (var x = 0; x < 96; x++)
                {
                    float u = Mathf.Abs(x / 95f * 2f - 1f), v = Mathf.Abs(y / 53f * 2f - 1f), k = Mathf.Pow(Mathf.Pow(u, 3.2f) + Mathf.Pow(v, 3.2f), 1f / 3.2f) + (Mathf.PerlinNoise(x * 0.13f, y * 0.13f) - 0.5f) * 0.22f;
                    kenar.SetPixel(x, y, new Color(0.42f, 0.015f, 0.01f, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.52f, 1.12f, k))));
                }
            kenar.Apply();
            return kenar;
        }

        void DrawDeath(Vector2 size)
        {
            var t = player.DeadFor;
            Fill(new Rect(Vector2.zero, size), new Color(0.2f, 0f, 0f, Mathf.Clamp01(t / 0.8f) * 0.46f));
            dead ??= new GUIStyle(GUI.skin.label) { fontSize = 78, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
            Arayuz.Golgeli(new Rect(0f, size.y * 0.22f, size.x, 100f), "ÖLDÜN", dead, Color.white);
            Arayuz.Doldur(new Rect(size.x / 2f - 38f, size.y * 0.22f + 100f, 76f, 6f), Arayuz.Vurgu, 3f);
            if (!string.IsNullOrEmpty(player.KillerName)) Label($"Seni öldüren: {player.KillerName}", size.x / 2f, size.y * 0.22f + 136f, true);
            if (t >= KaosPlayer.CanSkipAfter) Label("Space: yeniden doğ", size.x / 2f, size.y * 0.82f, true);
        }

        /// <summary>Her zeminde okunan, koyu kutulu yazı.</summary>
        void Label(string text, float x, float y, bool centered)
        {
            var width = center.CalcSize(new GUIContent(text)).x + 26f;
            var rect = new Rect(centered ? x - width / 2f : x, y - 15f, width, 30f);
            Arayuz.Doldur(rect, new Color(0.055f, 0.065f, 0.09f, 0.78f), 7f);
            GUI.Label(rect, text, center);
        }

        void DrawHealth(Vector2 size)
        {
            var panel = new Rect(20f, size.y - 58f, 268f, 40f);
            Arayuz.Doldur(panel, new Color(0.055f, 0.065f, 0.09f, 0.78f), 10f);
            var ratio = Mathf.Clamp01(player.Health.Current / player.Health.Max);
            var color = Color.Lerp(new Color(0.95f, 0.2f, 0.14f), new Color(0.4f, 0.86f, 0.42f), ratio);
            Arayuz.Doldur(new Rect(panel.x + 14f, panel.y + 17f, 16f, 6f), color, 2f);
            Arayuz.Doldur(new Rect(panel.x + 19f, panel.y + 12f, 6f, 16f), color, 2f);
            var bar = new Rect(panel.x + 40f, panel.y + 15f, 176f, 10f);
            Arayuz.Doldur(bar, new Color(1f, 1f, 1f, 0.12f), 5f);
            if (ratio > 0f) Arayuz.Doldur(new Rect(bar.x, bar.y, Mathf.Max(10f, bar.width * ratio), bar.height), color, 5f);
            GUI.Label(new Rect(bar.xMax, panel.y, 46f, panel.height), Mathf.CeilToInt(player.Health.Current).ToString(), center);
        }

        void DrawWeapon(Vector2 size)
        {
            var weapon = player.Weapons.Current;
            if (weapon == null) return;
            var panel = new Rect(size.x - 232f, size.y - 96f, 212f, 78f);
            Arayuz.Doldur(panel, new Color(0.055f, 0.065f, 0.09f, 0.78f), 10f);
            Arayuz.Doldur(new Rect(panel.xMax - 5f, panel.y + 12f, 3f, panel.height - 24f), Arayuz.Vurgu, 1.5f);
            var right = panel.width - 18f;
            GUI.Label(new Rect(panel.x, panel.y + 4f, right, 26f), weapon.IsReloading ? "Dolduruluyor..." : weapon.DisplayName, small);
            if (!weapon.ShowsAmmo)
            {
                GUI.Label(new Rect(panel.x, panel.y + 34f, right, 26f), "Yakın dövüş", small);
                return;
            }
            GUI.Label(new Rect(panel.x, panel.y + 24f, right - 62f, 52f), weapon.Ammo.ToString(), big);
            GUI.Label(new Rect(panel.x, panel.y + 24f, right, 46f), $"/ {weapon.Reserve}", small);
        }

        void DrawCrosshair(Vector2 c)
        {
            var weapon = player.Weapons.Current;
            if (weapon == null)
            {
                Fill(new Rect(c.x - 2f, c.y - 2f, 4f, 4f), new Color(1f, 1f, 1f, 0.85f));
            }
            else if (!weapon.IsAiming)
            {
                var gap = 5f + player.Motor.Speed * 0.8f + (player.Motor.IsGrounded ? 0f : 6f);
                Fill(new Rect(c.x - gap - 8f, c.y - 1f, 8f, 2f), Color.white);
                Fill(new Rect(c.x + gap, c.y - 1f, 8f, 2f), Color.white);
                Fill(new Rect(c.x - 1f, c.y - gap - 8f, 2f, 8f), Color.white);
                Fill(new Rect(c.x - 1f, c.y + gap, 2f, 8f), Color.white);
            }
            if (Time.time >= hitUntil) return;

            var matrix = GUI.matrix;
            var color = lastHitKilled ? new Color(1f, 0.2f, 0.15f) : Color.white;
            GUI.matrix = matrix * Matrix4x4.TRS(c, Quaternion.Euler(0f, 0f, 45f), Vector3.one);
            Fill(new Rect(-16f, -1.5f, 9f, 3f), color);
            Fill(new Rect(7f, -1.5f, 9f, 3f), color);
            Fill(new Rect(-1.5f, -16f, 3f, 9f), color);
            Fill(new Rect(-1.5f, 7f, 3f, 9f), color);
            GUI.matrix = matrix;
        }

        static void Fill(Rect rect, Color color) => GUI.DrawTexture(rect, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, color, 0f, 0f);
    }
}
