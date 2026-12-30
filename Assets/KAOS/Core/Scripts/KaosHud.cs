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
        float hitAt = -9f;
        readonly System.Collections.Generic.List<(GameObject source, Vector3 at, float time)> threats = new();
        bool lastHitHead;
        float hurtUntil;
        bool lastHitKilled;

        void Start()
        {
            player = GetComponent<KaosPlayer>();
            player.Weapons.HitConfirmed += killed =>
            {
                // seri isabette ölüm işareti hemen silinmesin
                if (!killed && lastHitKilled && Time.time < hitAt + 0.18f) return;
                hitAt = Time.time;
                lastHitKilled = killed;
                lastHitHead = player.Weapons.LastHitHead;
            };
            player.Health.Damaged += (_, source) =>
            {
                hurtUntil = Time.time + 0.35f;
                if (source == null || source == player.gameObject) return;
                // aynı kişiden gelen vuruşlar tek yayda birleşir
                var i = threats.FindIndex(t => t.source == source);
                var item = (source, source.transform.position, Time.time);
                if (i >= 0) threats[i] = item; else threats.Add(item);
            };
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
            DrawThreats(size / 2f);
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

        const float ThreatTime = 1.6f;
        static Texture2D arc;

        /// <summary>Hasarın geldiği yön: ortanın çevresinde, sana ateş edene bakan kırmızı yay.</summary>
        void DrawThreats(Vector2 c)
        {
            threats.RemoveAll(t => Time.time > t.time + ThreatTime);
            if (threats.Count == 0) return;
            var view = player.View != null && player.View.isActiveAndEnabled ? player.View.transform : Camera.main != null ? Camera.main.transform : null;
            if (view == null) return;
            var matrix = GUI.matrix;
            var color = GUI.color;
            foreach (var (source, at, time) in threats)
            {
                var d = Vector3.ProjectOnPlane((source != null ? source.transform.position : at) - view.position, Vector3.up);
                var ahead = Vector3.ProjectOnPlane(view.forward, Vector3.up);
                if (d.sqrMagnitude < 0.01f || ahead.sqrMagnitude < 0.0001f) continue;
                var age = (Time.time - time) / ThreatTime;
                var size = 350f + 60f * Mathf.Exp(-age * 14f);
                GUI.matrix = matrix * Matrix4x4.TRS(c, Quaternion.Euler(0f, 0f, Vector3.SignedAngle(ahead, d, Vector3.up)), Vector3.one);
                GUI.color = new Color(1f, 1f, 1f, 1f - Mathf.SmoothStep(0.35f, 1f, age));
                GUI.DrawTexture(new Rect(-size / 2f, -size / 2f, size, size), Arc(), ScaleMode.StretchToFill, true);
            }
            GUI.matrix = matrix;
            GUI.color = color;
        }

        /// <summary>Tepede ince, uçları eriyen yay ve ortasında küçük ok.</summary>
        static Texture2D Arc()
        {
            if (arc) return arc;
            const int n = 256;
            arc = new Texture2D(n, n, TextureFormat.RGBA32, false) { hideFlags = HideFlags.HideAndDontSave, wrapMode = TextureWrapMode.Clamp };
            var pixels = new Color[n * n];
            for (var y = 0; y < n; y++)
                for (var x = 0; x < n; x++)
                {
                    float u = (x + 0.5f) / n * 2f - 1f, v = (y + 0.5f) / n * 2f - 1f, r = Mathf.Sqrt(u * u + v * v), a = Mathf.Abs(Mathf.Atan2(u, v)) * Mathf.Rad2Deg;
                    var fade = 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(9f, 27f, a));
                    var band = Mathf.Clamp01(1f - Mathf.Abs(r - 0.90f) / (0.018f + 0.055f * fade));
                    var tip = v > 0f ? Mathf.Clamp01((0.055f - Mathf.Abs(u) - Mathf.Max(0f, r - 0.925f) * 0.9f) * 40f) * (r is > 0.90f and < 0.985f ? 1f : 0f) : 0f;
                    pixels[y * n + x] = new Color(1f, 0.16f, 0.10f, Mathf.Clamp01(Mathf.Max(Mathf.SmoothStep(0f, 1f, band) * Mathf.Sqrt(fade), tip)));
                }
            arc.SetPixels(pixels);
            arc.Apply();
            return arc;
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
            // Şarjör azalınca sayı turuncuya, bitince yanıp sönen kırmızıya döner
            var left = weapon.Ammo / (float)Mathf.Max(1, weapon.MagazineSize);
            var old = GUI.color;
            if (weapon.Ammo == 0) GUI.color = new Color(1f, 0.25f, 0.2f, 0.6f + 0.4f * Mathf.Sin(Time.time * 9f));
            else if (left <= 0.3f && weapon.MagazineSize > 5) GUI.color = new Color(1f, 0.66f, 0.25f);
            GUI.Label(new Rect(panel.x, panel.y + 24f, right - 62f, 52f), weapon.Ammo.ToString(), big);
            GUI.color = old;
            if (weapon.IsReloading) Arayuz.Doldur(new Rect(panel.x + 12f, panel.yMax - 6f, (panel.width - 24f) * weapon.ReloadProgress, 2f), Arayuz.Vurgu, 1f);
            GUI.Label(new Rect(panel.x, panel.y + 24f, right, 46f), $"/ {weapon.Reserve}", small);
        }

        /// <summary>Nişangâh gerçek dağılmayı gösterir: kollar merminin gidebileceği alanın kenarında durur, nişan alınca erir.</summary>
        void DrawCrosshair(Vector2 c)
        {
            var weapon = player.Weapons.Current;
            if (weapon == null || !weapon.FiresBullets) Dot(c, 0.85f);
            else
            {
                var alpha = Mathf.Clamp01(1f - weapon.Aim01 * 1.8f) * (1f - weapon.Sprint01 * 0.75f) * (weapon.IsReloading ? 0.45f : 1f);
                if (alpha > 0.02f)
                {
                    var perDegree = 360f / Mathf.Tan(player.View.fieldOfView * 0.5f * Mathf.Deg2Rad) * Mathf.Deg2Rad;
                    var gap = Mathf.Clamp(3f + weapon.SpreadDegrees * perDegree, 5f, 90f);
                    Arm(new Rect(c.x - gap - 9f, c.y - 1f, 9f, 2f), alpha);
                    Arm(new Rect(c.x + gap, c.y - 1f, 9f, 2f), alpha);
                    Arm(new Rect(c.x - 1f, c.y - gap - 9f, 2f, 9f), alpha);
                    Arm(new Rect(c.x - 1f, c.y + gap, 2f, 9f), alpha);
                    Dot(c, alpha * 0.7f);
                }
            }
            DrawHit(c);
        }

        static void Dot(Vector2 c, float alpha) => Arm(new Rect(c.x - 1f, c.y - 1f, 2f, 2f), alpha);

        /// <summary>Beyaz çizgi, açık gökte de okunsun diye ince koyu kenarlı.</summary>
        static void Arm(Rect r, float alpha)
        {
            Fill(new Rect(r.x - 0.75f, r.y - 0.75f, r.width + 1.5f, r.height + 1.5f), new Color(0f, 0f, 0f, 0.38f * alpha));
            Fill(r, new Color(1f, 1f, 1f, 0.95f * alpha));
        }

        /// <summary>İsabet çarpısı: dışa sıçrar, içe oturur, söner. Kafada sarı ve iri, öldürünce kırmızı ve uzun.</summary>
        void DrawHit(Vector2 c)
        {
            var life = lastHitKilled ? 0.42f : lastHitHead ? 0.26f : 0.18f;
            var t = (Time.time - hitAt) / life;
            if (t is < 0f or >= 1f) return;
            var pop = Mathf.Exp(-t * 7f);
            var strong = lastHitKilled ? 1f : lastHitHead ? 0.6f : 0f;
            var near = 6f + pop * Mathf.Lerp(4f, 9f, strong);
            var length = Mathf.Lerp(8f, 12f, strong) * (0.75f + 0.25f * pop);
            var width = Mathf.Lerp(2f, 3.2f, strong);
            var color = lastHitKilled ? new Color(1f, 0.17f, 0.12f) : lastHitHead ? new Color(1f, 0.8f, 0.25f) : Color.white;
            var alpha = 1f - Mathf.SmoothStep(0.45f, 1f, t);
            var matrix = GUI.matrix;
            for (var i = 0; i < 4; i++)
            {
                GUI.matrix = matrix * Matrix4x4.TRS(c, Quaternion.Euler(0f, 0f, 45f + i * 90f), Vector3.one);
                Fill(new Rect(near - 0.75f, -width * 0.5f - 0.75f, length + 1.5f, width + 1.5f), new Color(0f, 0f, 0f, 0.4f * alpha));
                Fill(new Rect(near, -width * 0.5f, length, width), new Color(color.r, color.g, color.b, alpha));
            }
            GUI.matrix = matrix;
        }

        static void Fill(Rect rect, Color color) => GUI.DrawTexture(rect, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, color, 0f, 0f);
    }
}
