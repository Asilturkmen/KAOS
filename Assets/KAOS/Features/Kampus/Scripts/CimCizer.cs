using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.Kampus
{
    /// <summary>
    /// Kameranın yakınındaki toprağa ot kümeleri çizer: çimlikte kısa ve yeşil, boş yerde uzun ve sararmış. Nerede ne biteceğini
    /// kampus_peyzaj.py'nin yazdığı Ot.bytes söyler. Ot kare kare bir kez dizilir ve saklanır, uzaklaştıkça küçülmesini gölgelendirici yapar.
    /// </summary>
    public class CimCizer : MonoBehaviour
    {
        [SerializeField] TextAsset harita;
        [SerializeField] Material malzeme;
        [SerializeField, Tooltip("Altındaki arazinin malzemesi: ot rengini buradan alır.")] Material zemin;
        [SerializeField, Tooltip("x0, z0, genişlik, yükseklik (dünya metresi)")] Vector4 alan;
        [SerializeField] float uzaklik = 42f, uzaklikHafif = 13f, aralik = .34f;

        const int N = 2048, EnCokKare = 420;
        const float Kare = 8f;

        class Yama { public Matrix4x4[][] m = new Matrix4x4[2][]; public Bounds kutu; public int sonKare; }

        readonly Dictionary<(int, int), Yama> yamalar = new();
        readonly List<(int, int)> silinecek = new();
        readonly List<Matrix4x4>[] gecici = { new(), new() };
        readonly Plane[] duzlem = new Plane[6];
        byte[] veri; Mesh[] model; Material mal; RenderParams ayar; Camera kam;

        void Awake()
        {
            var s = Resources.Load<Material>("KaosGorunum/Cimen");
            if (!harita || !malzeme || !zemin || !s) { enabled = false; return; }
            veri = harita.bytes;
            model = new[] { Kume(3, 3, .62f, .19f), Kume(3, 2, .40f, .24f) };
            mal = new Material(s) { enableInstancing = true };
            mal.SetTexture("_BaseMap", malzeme.GetTexture("_BaseMap"));
            foreach (var d in new[] { "_Kontrol", "_A", "_B" }) mal.SetTexture(d, zemin.GetTexture(d));
            mal.SetVector("_Alan", zemin.GetVector("_Alan"));
            mal.SetFloat("_Olcek", zemin.GetFloat("_Olcek"));
            ayar = new RenderParams(mal) { shadowCastingMode = ShadowCastingMode.Off, receiveShadows = true, layer = gameObject.layer };
        }

        void OnDestroy() { if (model != null) foreach (var m in model) Destroy(m); if (mal) Destroy(mal); }

        /// <summary>Çapraz duran üç yaprak kartı; (x, y) yaprak dokusundaki göz.</summary>
        static Mesh Kume(int x, int y, float en, float boy)
        {
            var p = new Vector3[12]; var n = new Vector3[12]; var u = new Vector2[12]; var c = new Color[12]; var f = new int[18];
            for (int i = 0; i < 3; i++)
            {
                float a = i * Mathf.PI / 3f; var s = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * en * .5f; var e = new Vector3(-Mathf.Sin(a), 0, Mathf.Cos(a)) * boy * .22f; float v1 = y == 3 ? .60f : .97f;
                for (int k = 0; k < 4; k++) { bool ust = k > 1, sag = k is 1 or 2; p[i * 4 + k] = (sag ? s : -s) + (ust ? Vector3.up * boy + e : Vector3.down * .015f); n[i * 4 + k] = (Vector3.up + (sag ? s : -s) * 2f).normalized; u[i * 4 + k] = new Vector2((x + (sag ? .985f : .015f)) / 4f, 1f - (y + 1f - (ust ? v1 : .006f)) / 4f); c[i * 4 + k] = new Color(ust ? .22f : 0, ust ? 1f : .74f, 0, 1); }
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

        // Bina, basamak ve kaldırım üstünde ot bitmez (ArtSource/gorsel/ot_yasak.py)
        static byte[] yasak;
        static bool Yasak(float x, float z)
        {
            if (yasak == null)
            {
                yasak = new byte[2048 * 2048 / 8];
                var t = Resources.Load<TextAsset>("OtYasak");
                if (t) using (var g = new System.IO.Compression.GZipStream(new System.IO.MemoryStream(t.bytes), System.IO.Compression.CompressionMode.Decompress)) for (int i = 0, k; i < yasak.Length && (k = g.Read(yasak, i, yasak.Length - i)) > 0; i += k) { }
            }
            int a = (int)((x + 1000f) * 1.024f), b = (int)((z + 1000f) * 1.024f);
            if (a < 0 || b < 0 || a > 2047 || b > 2047) return false;
            var n = b * 2048 + a;
            return (yasak[n >> 3] >> (n & 7) & 1) != 0;
        }

        static uint Karma(int x, int y) { uint h = (uint)(x * 374761393 + y * 668265263); h = (h ^ (h >> 13)) * 1274126177u; return h ^ (h >> 16); }

        int kalite = -1;
        bool yuksek;

        void LateUpdate()
        {
            if (!kam || !kam.isActiveAndEnabled) kam = Camera.main;
            if (!kam) return;
            var y = kam.transform.position;
            if (y.y - KampusKotu.Yukseklik(y) > 30f) return;   // yukarıdan bakınca seçilmez
            var q = QualitySettings.GetQualityLevel();
            if (q != kalite) { kalite = q; yuksek = QualitySettings.names[q] == "PC"; }
            float R = yuksek ? uzaklik : uzaklikHafif;
            mal.SetFloat("_Uzaklik", R);
            GeometryUtility.CalculateFrustumPlanes(kam, duzlem);
            int n = Mathf.CeilToInt(R / Kare), kx = Mathf.FloorToInt(y.x / Kare), kz = Mathf.FloorToInt(y.z / Kare), yeni = 0;
            // yakından uzağa: karede en çok birkaç yama dizilir, hızlı araçta takılma olmaz
            for (int h = 0; h <= n; h++)
                for (int i = -h; i <= h; i++)
                    for (int j = -h; j <= h; j += Mathf.Abs(i) == h ? 1 : Mathf.Max(1, 2 * h))
                    {
                        float mx = (kx + i + .5f) * Kare - y.x, mz = (kz + j + .5f) * Kare - y.z;
                        if (mx * mx + mz * mz > (R + Kare * .75f) * (R + Kare * .75f)) continue;
                        var k = (kx + i, kz + j);
                        if (!yamalar.TryGetValue(k, out var v)) { if (yeni >= 6) continue; yeni++; yamalar[k] = v = Diz(k.Item1, k.Item2); }
                        v.sonKare = Time.frameCount;
                        if (!GeometryUtility.TestPlanesAABB(duzlem, v.kutu)) continue;
                        ayar.worldBounds = v.kutu;
                        for (int t = 0; t < 2; t++) if (v.m[t].Length > 0) for (int b = 0; b < v.m[t].Length; b += 500) Graphics.RenderMeshInstanced(ayar, model[t], 0, v.m[t], Mathf.Min(500, v.m[t].Length - b), b);
                    }
            if (yamalar.Count <= EnCokKare) return;
            silinecek.Clear();
            foreach (var (k, v) in yamalar) if (v.sonKare < Time.frameCount - 30) silinecek.Add(k);
            foreach (var k in silinecek) yamalar.Remove(k);
        }

        Yama Diz(int kx, int kz)
        {
            gecici[0].Clear(); gecici[1].Clear(); float alt = float.MaxValue, ust = float.MinValue; int adet = Mathf.RoundToInt(Kare / aralik); float a = Kare / adet;
            for (int i = 0; i < adet; i++) for (int j = 0; j < adet; j++)
            {
                uint h = Karma(kx * adet + i, kz * adet + j); float x = kx * Kare + (i + (h & 255) / 255f) * a, z = kz * Kare + (j + ((h >> 8) & 255) / 255f) * a;
                int t = Tur(x, z); if (t == 0 || Yasak(x, z)) continue; float r = ((h >> 16) & 255) / 255f; if (t == 2 && r > .40f || t == 3 && r > .05f) continue;
                float s = .7f + .55f * ((h >> 24) & 255) / 255f, k = KampusKotu.Yukseklik(x, z); alt = Mathf.Min(alt, k); ust = Mathf.Max(ust, k);
                gecici[t == 1 ? 0 : 1].Add(Matrix4x4.TRS(new Vector3(x, k + .02f, z), Quaternion.Euler(0, r * 720f, 0), new Vector3(s, s, s)));
            }
            var v = new Yama { kutu = new Bounds(new Vector3((kx + .5f) * Kare, ust < alt ? 0 : (alt + ust) * .5f + .2f, (kz + .5f) * Kare), new Vector3(Kare + 1f, ust < alt ? 0 : ust - alt + 1f, Kare + 1f)) };
            for (int t = 0; t < 2; t++) v.m[t] = gecici[t].ToArray();
            return v;
        }
    }
}
