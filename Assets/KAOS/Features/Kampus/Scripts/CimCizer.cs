using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.Kampus
{
    /// <summary>
    /// Kameranın yakınındaki toprağa ot kümeleri çizer: çimlikte kısa ve yeşil, boş yerde uzun ve sararmış. Nerede ne biteceğini
    /// kampus_peyzaj.py'nin yazdığı Ot.bytes söyler. "Hafif" görüntü ayarında çok daha dar bir çevreye ve az sayıda çizilir.
    /// </summary>
    public class CimCizer : MonoBehaviour
    {
        [SerializeField] TextAsset harita;
        [SerializeField] Material malzeme;
        [SerializeField, Tooltip("x0, z0, genişlik, yükseklik (dünya metresi)")] Vector4 alan;
        [SerializeField] float uzaklik = 17f, uzaklikHafif = 7f, aralik = .36f;

        const int N = 2048;
        byte[] veri; Mesh[] model; RenderParams ayar; readonly Matrix4x4[][] liste = { new Matrix4x4[4096], new Matrix4x4[4096] }; readonly int[] say = new int[2]; Vector3 son = Vector3.one * 1e6f; int sonKalite = -1; Camera kam;

        void Awake()
        {
            if (!harita || !malzeme) { enabled = false; return; }
            veri = harita.bytes; model = new[] { Kume(3, 3, .62f, .19f), Kume(3, 2, .40f, .24f) };
            ayar = new RenderParams(malzeme) { worldBounds = new Bounds(Vector3.zero, Vector3.one * 6000f), shadowCastingMode = ShadowCastingMode.Off, receiveShadows = true, layer = gameObject.layer };
        }

        void OnDestroy() { if (model != null) foreach (var m in model) Destroy(m); }

        /// <summary>Çapraz duran üç yaprak kartı; (x, y) yaprak dokusundaki göz.</summary>
        static Mesh Kume(int x, int y, float en, float boy)
        {
            var p = new Vector3[12]; var n = new Vector3[12]; var u = new Vector2[12]; var c = new Color[12]; var f = new int[18];
            for (int i = 0; i < 3; i++)
            {
                float a = i * Mathf.PI / 3f; var s = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * en * .5f; var e = new Vector3(-Mathf.Sin(a), 0, Mathf.Cos(a)) * boy * .22f; float v1 = y == 3 ? .60f : .97f;
                for (int k = 0; k < 4; k++) { bool ust = k > 1, sag = k is 1 or 2; p[i * 4 + k] = (sag ? s : -s) + (ust ? Vector3.up * boy + e : Vector3.down * .015f); n[i * 4 + k] = Vector3.up; u[i * 4 + k] = new Vector2((x + (sag ? .985f : .015f)) / 4f, 1f - (y + 1f - (ust ? v1 : .006f)) / 4f); c[i * 4 + k] = new Color(ust ? .22f : 0, ust ? 1f : .74f, 0, 1); }
                int b = i * 4, q = i * 6; f[q] = b; f[q + 1] = b + 2; f[q + 2] = b + 1; f[q + 3] = b; f[q + 4] = b + 3; f[q + 5] = b + 2;
            }
            var m = new Mesh { name = "OtKumesi", vertices = p, normals = n, uv = u, colors = c, triangles = f }; m.RecalculateBounds(); return m;
        }

        /// <summary>0 yok, 1 çim, 2 kuru ot, 3 seyrek kuru ot.</summary>
        int Tur(float x, float z)
        {
            int i = (int)((x - alan.x) / alan.z * N), j = (int)((1f - (z - alan.y) / alan.w) * N); if (i < 0 || j < 0 || i >= N || j >= N) return 0;
            int k = j * N + i; return (veri[k >> 2] >> ((k & 3) * 2)) & 3;
        }

        static uint Karma(int x, int y) { uint h = (uint)(x * 374761393 + y * 668265263); h = (h ^ (h >> 13)) * 1274126177u; return h ^ (h >> 16); }

        void LateUpdate()
        {
            if (!kam || !kam.isActiveAndEnabled) kam = Camera.main;
            if (!kam) return;
            var y = kam.transform.position; int kalite = QualitySettings.GetQualityLevel();
            if (y.y - KampusKotu.Yukseklik(y) > 14f) return;   // yukarıdan bakınca seçilmez
            if ((new Vector2(y.x - son.x, y.z - son.z)).sqrMagnitude > 1.2f || kalite != sonKalite) { son = y; sonKalite = kalite; Diz(QualitySettings.names[kalite] == "PC" ? uzaklik : uzaklikHafif); }
            for (int t = 0; t < 2; t++) for (int i = 0; i < say[t]; i += 500) Graphics.RenderMeshInstanced(ayar, model[t], 0, liste[t], Mathf.Min(500, say[t] - i), i);
        }

        void Diz(float R)
        {
            say[0] = say[1] = 0; int x0 = Mathf.FloorToInt((son.x - R) / aralik), x1 = Mathf.CeilToInt((son.x + R) / aralik), z0 = Mathf.FloorToInt((son.z - R) / aralik), z1 = Mathf.CeilToInt((son.z + R) / aralik);
            for (int i = x0; i <= x1; i++) for (int j = z0; j <= z1; j++)
            {
                uint h = Karma(i, j); float x = (i + (h & 255) / 255f) * aralik, z = (j + ((h >> 8) & 255) / 255f) * aralik, dx = x - son.x, dz = z - son.z, q = dx * dx + dz * dz; if (q > R * R) continue;
                int t = Tur(x, z); if (t == 0) continue; float r = ((h >> 16) & 255) / 255f, kenar = Mathf.Clamp01((R - Mathf.Sqrt(q)) / (R * .35f)); if (t == 2 && r > .40f || t == 3 && r > .05f || r > .25f + kenar) continue;
                int d = t == 1 ? 0 : 1; float s = (.7f + .55f * ((h >> 24) & 255) / 255f) * (.45f + .55f * kenar); if (say[d] == liste[d].Length) Array.Resize(ref liste[d], liste[d].Length * 2);
                liste[d][say[d]++] = Matrix4x4.TRS(new Vector3(x, KampusKotu.Yukseklik(x, z) + .02f, z), Quaternion.Euler(0, r * 720f, 0), new Vector3(s, s, s));
            }
        }
    }
}
