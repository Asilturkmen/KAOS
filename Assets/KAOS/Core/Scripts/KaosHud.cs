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

        void OnGUI()
        {
            if (player.MenuOpen) DrawMenu();
            if (Event.current.type != EventType.Repaint) return;
            big ??= new GUIStyle(GUI.skin.label) { fontSize = 30, fontStyle = FontStyle.Bold, alignment = TextAnchor.LowerRight };
            small ??= new GUIStyle(GUI.skin.label) { fontSize = 16, alignment = TextAnchor.LowerRight };

            center ??= new GUIStyle(GUI.skin.label) { fontSize = 16, alignment = TextAnchor.MiddleCenter };

            // 720p'ye göre ölçekle, her ekranda aynı boyda dursun
            var scale = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1f));
            var size = new Vector2(Screen.width, Screen.height) / scale;

            if (Time.time < hurtUntil) Fill(new Rect(Vector2.zero, size), new Color(0.8f, 0f, 0f, (hurtUntil - Time.time) * 0.8f));
            if (player.Health.IsDead)
            {
                DrawDeath(size);
                return;
            }
            DrawHealth(size);
            if (!player.ControlEnabled || player.MenuOpen) return;
            DrawWeapon(size);
            DrawCrosshair(size / 2f);
            var hint = player.Weapons.InHand != null ? player.Weapons.InHand.Hint : null;
            if (hint != null) Label(hint, size.x / 2f, size.y - 46f, true);
            var prompt = player.Target?.Prompt;
            if (!string.IsNullOrEmpty(prompt)) Label($"[E]  {prompt}", size.x / 2f + 26f, size.y / 2f, false);
        }

        void DrawDeath(Vector2 size)
        {
            var t = player.DeadFor;
            Fill(new Rect(Vector2.zero, size), new Color(0.22f, 0f, 0f, Mathf.Clamp01(t / 0.8f) * 0.42f));
            dead ??= new GUIStyle(GUI.skin.label) { fontSize = 64, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
            GUI.Label(new Rect(0f, size.y * 0.24f, size.x, 90f), "ÖLDÜN", dead);
            if (!string.IsNullOrEmpty(player.KillerName)) Label($"Seni öldüren: {player.KillerName}", size.x / 2f, size.y * 0.24f + 108f, true);
            if (t >= KaosPlayer.CanSkipAfter) Label("Space: yeniden doğ", size.x / 2f, size.y * 0.82f, true);
        }

        /// <summary>Her zeminde okunan, koyu kutulu yazı.</summary>
        void Label(string text, float x, float y, bool centered)
        {
            var width = center.CalcSize(new GUIContent(text)).x + 24f;
            var rect = new Rect(centered ? x - width / 2f : x, y - 15f, width, 30f);
            GUI.DrawTexture(rect, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, new Color(0.07f, 0.09f, 0.10f, 0.72f), 0f, 8f);
            GUI.Label(rect, text, center);
        }

        /// <summary>Esc menüsü: herkesin kendi ayarı.</summary>
        void DrawMenu()
        {
            var scale = Screen.height / 720f;
            var old = GUI.matrix;
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1f));
            GUILayout.BeginArea(new Rect(Screen.width / scale / 2f - 170f, 210f, 340f, 312f), "KAOS", GUI.skin.window);
            GUILayout.Label($"Fare hassasiyeti: {KaosSettings.Sensitivity:F2}");
            KaosSettings.Sensitivity = GUILayout.HorizontalSlider(KaosSettings.Sensitivity, 0.1f, 4f);
            GUILayout.Label($"Görüş açısı: {KaosSettings.Fov:F0}");
            KaosSettings.Fov = Mathf.Round(GUILayout.HorizontalSlider(KaosSettings.Fov, 60f, 110f));
            GUILayout.Label(KaosSettings.Volume > 0f ? $"Ses: %{KaosSettings.Volume * 100f:F0}" : "Ses: kapalı");
            KaosSettings.Volume = Mathf.Round(GUILayout.HorizontalSlider(KaosSettings.Volume, 0f, 1f) * 20f) / 20f;
            GUILayout.Space(8f);
            if (GUILayout.Button(KaosSettings.LightGraphics ? "Görüntü: Hafif (hızlı)" : "Görüntü: Yüksek")) KaosSettings.LightGraphics = !KaosSettings.LightGraphics;
            GUILayout.Space(12f);
            GUILayout.Label("WASD koş  ·  Ctrl yürü  ·  Shift kay  ·  C eğil\nSpace zıpla  ·  R şarjör  ·  1-9 silah  ·  H sırta as  ·  E kullan");
            GUILayout.FlexibleSpace();
            if (GUILayout.Button("Devam et", GUILayout.Height(34f))) player.SetMenu(false);
            GUILayout.EndArea();
            GUI.matrix = old;
        }

        void DrawHealth(Vector2 size)
        {
            var bar = new Rect(24f, size.y - 40f, 220f, 16f);
            var ratio = player.Health.Current / player.Health.Max;
            Fill(bar, new Color(0f, 0f, 0f, 0.5f));
            Fill(new Rect(bar.x + 2f, bar.y + 2f, (bar.width - 4f) * ratio, bar.height - 4f), Color.Lerp(new Color(0.9f, 0.15f, 0.1f), new Color(0.35f, 0.85f, 0.3f), ratio));
        }

        void DrawWeapon(Vector2 size)
        {
            var weapon = player.Weapons.Current;
            if (weapon == null) return;
            GUI.Label(new Rect(size.x - 324f, size.y - 64f, 300f, 44f), $"{weapon.Ammo} / {weapon.Reserve}", big);
            GUI.Label(new Rect(size.x - 324f, size.y - 92f, 300f, 26f), weapon.IsReloading ? "Şarjör değişiyor..." : weapon.DisplayName, small);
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
