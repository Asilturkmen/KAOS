using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using static Kaos.Kampus.KampusKotu;

namespace Kaos.Kampus.Editor
{
    /// <summary>
    /// DeltaDTM'den oyun alanına göreli kotları aktarır. Bina tabanlarının temas
    /// ettiği düğümler beraber hareket eder. Sonuç cm biriminde, güneyden kuzeye.
    /// </summary>
    sealed class KampusKotUret
    {
        const int N = En * Boy;
        readonly int[] grup = Enumerable.Range(0, N).ToArray();
        readonly Dictionary<string, int> bina = new();
        readonly float[] kot = new float[N], agirlik = new float[N];
        readonly float[] hedef = new float[N], guven = new float[N];

        public static void Yaz()
        {
            var u = new KampusKotUret();
            u.Tabanlar();
            u.Ornekle();
            u.Coz();
            using (var f = new BinaryWriter(File.Create(Dosya)))
                for (int k = 0; k < N; k++) f.Write((ushort)Mathf.RoundToInt(100 * u.kot[u.grup[k]]));
            YenidenOku();
            AssetDatabase.ImportAsset(Dosya, ImportAssetOptions.ForceSynchronousImport);
        }

        int Kok(int k)
        {
            while (grup[k] != k) k = grup[k] = grup[grup[k]];
            return k;
        }

        // Bütün bina ve dükkân temellerini tek tek al. Birbirine değen temeller
        // ayrı kotlara zorlanmaz. Uzak LOD, yakın LOD ile aynı tabana oturur.
        void Tabanlar()
        {
            foreach (string ad in new[] { "Kampus", "SalamisYolu" })
            {
                var p = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/KAOS/Features/{ad}/Resources/KaosFeatures/{ad}.prefab");
                foreach (var g in p.GetComponentsInChildren<LODGroup>(true))
                {
                    var t = g.transform.Find("Yakin");
                    if (!t || !t.TryGetComponent<MeshFilter>(out var m)) continue;
                    var taban = new List<Vector3>();
                    TabanKenarlariniEkle(taban, t, m.sharedMesh);
                    foreach (var c in g.GetComponentsInChildren<MeshCollider>(true))
                        if (c.sharedMesh) TabanKenarlariniEkle(taban, c.transform, c.sharedMesh);
                    taban.Add(t.TransformPoint(m.sharedMesh.bounds.center));
                    Duz(g.name, taban);
                }
                var ic = p.transform.Find("Icler");
                if (ic)
                    foreach (var m in ic.GetComponentsInChildren<MeshFilter>(true))
                    {
                        var taban = new List<Vector3> { m.transform.TransformPoint(m.sharedMesh.bounds.center) };
                        TabanKenarlariniEkle(taban, m.transform, m.sharedMesh);
                        Duz(m.name, taban);
                    }
            }
            void Alan(string ad, int x0, int x1, int z0, int z1)
            {
                var liste = new List<Vector3>();
                for (int z = z0; z <= z1; z += Adim)
                    for (int x = x0; x <= x1; x += Adim) liste.Add(new Vector3(x, 0, z));
                Duz(ad, liste);
            }
            Alan("Kafe", -20, 20, -20, 20);
            // kampus_zemin.py içindeki pist, çim, sentetik, tenis, basket ve voleybol sahaları.
            Alan("Pist", -140, 95, -10, 155);
            Alan("Basket", 10, 45, -100, -65);
            Alan("Voleybol", 55, 110, -130, -65);
            Alan("Sentetik", 90, 180, -120, -45);
            Alan("Kortlar", 95, 220, -225, -110);
            Alan("GuneySaha", 565, 625, -590, -520);
            Alan("Ekor", 245, 315, 285, 365);
            Alan("Giris", 255, 290, 250, 275);
            Alan("Banka", 270, 310, -230, -180);
            for (int k = 0; k < N; k++)
                if (k < En || k >= N - En || k % En == 0 || k % En == En - 1) grup[Kok(k)] = Kok(0);
            for (int k = 0; k < N; k++) grup[k] = Kok(k);
        }

        static void TabanKenarlariniEkle(List<Vector3> taban, Transform t, Mesh mesh)
        {
            var mat = t.localToWorldMatrix;
            var p = mesh.vertices;
            for (int i = 0; i < p.Length; i++)
            {
                p[i] = mat.MultiplyPoint3x4(p[i]);
                if (p[i].y <= .55f) taban.Add(p[i]);
            }
            var f = mesh.triangles;
            for (int i = 0; i < f.Length; i += 3)
                for (int j = 0; j < 3; j++)
                {
                    Vector3 a = p[f[i + j]], b = p[f[i + (j + 1) % 3]];
                    if (a.y > .55f || b.y > .55f) continue;
                    Kes(a.x, b.x);
                    Kes(a.z, b.z);
                    Kes(a.x + a.z, b.x + b.z);
                    void Kes(float u, float v)
                    {
                        int ilk = Mathf.FloorToInt(Mathf.Min(u, v) / Adim) + 1;
                        for (int k = ilk * Adim; k < Mathf.Max(u, v); k += Adim)
                            taban.Add(Vector3.LerpUnclamped(a, b, (k - u) / (v - u)));
                    }
                }
        }

        void Duz(string ad, IEnumerable<Vector3> noktalar)
        {
            // XZ izdüşümünün kesiştiği üçgenlerin köşeleri. Her satırda ilk
            // ve son temas arasını da doldur ki temelin içerisi kabarmasın.
            var satir = new Dictionary<int, (int a, int b)>();
            void Ekle(int x, int z)
            {
                if (x < 0 || z < 0 || x >= En || z >= Boy) return;
                if (satir.TryGetValue(z, out var s)) satir[z] = (Math.Min(s.a, x), Math.Max(s.b, x));
                else satir[z] = (x, x);
            }
            foreach (var p in noktalar)
            {
                float x = (p.x - Sol) / Adim, z = (p.z - Alt) / Adim;
                int i = Mathf.FloorToInt(x), j = Mathf.FloorToInt(z);
                float u = x - i, v = z - j;
                const float esik = .0001f;
                if (u + v < 1f - esik) Ekle(i, j);
                if (u > esik && v < 1f - esik) Ekle(i + 1, j);
                if (v > esik && u < 1f - esik) Ekle(i, j + 1);
                if (u + v > 1f + esik) Ekle(i + 1, j + 1);
            }
            if (satir.Count == 0) return;
            int ilk = satir.Keys.Min(), son = satir.Keys.Max(), k = Kok(ilk * En + satir[ilk].a);
            for (int z = ilk; z <= son; z++)
            {
                if (!satir.TryGetValue(z, out var s)) continue;
                for (int x = s.a; x <= s.b; x++) grup[Kok(z * En + x)] = k;
            }
            bina[ad] = k;
        }

        void Ornekle()
        {
            // Pronk vd., DeltaDTM v1.1 N35E033. CSV'nin kuzeybatı hücre
            // merkezi 33.901111111° D, 35.152500° K. Piksel aralığı 1 yay saniyesi.
            var ham = File.ReadAllLines("ArtSource/kampus/kampus_deltadtm.csv")
                .Select(l => l.Split(',').Select(int.Parse).ToArray()).ToArray();
            int w = ham[0].Length, h = ham.Length;
            var dtm = new float[h, w];
            var pencere = new int[9];
            for (int j = 0; j < h; j++)
                for (int i = 0; i < w; i++)
                {
                    int n = 0;
                    for (int z = j - 1; z <= j + 1; z++)
                        for (int x = i - 1; x <= i + 1; x++)
                            pencere[n++] = ham[Mathf.Clamp(z, 0, h - 1)][Mathf.Clamp(x, 0, w - 1)];
                    Array.Sort(pencere);
                    dtm[j, i] = Mathf.Max(0, pencere[4] * .01f - 2.47f); // stadyum referansı
                }

            for (int k = 0; k < N; k++)
            {
                int x = Sol + k % En * Adim, z = Alt + k / En * Adim;
                // kampus_kit.py orijini ve Gazimağusa enlemindeki metre dönüşümü
                float u = (float)((33.90908 - 33.901111111 + (x - 303) / 91130.0) * 3600);
                float v = (float)((35.1525 - 35.14518 - (z - 120) / 110950.0) * 3600);
                if (u < 0 || v < 0 || u >= w - 1 || v >= h - 1) continue;
                int a = (int)u, b = (int)v;
                float y = Mathf.Lerp(Mathf.Lerp(dtm[b, a], dtm[b, a + 1], u - a),
                    Mathf.Lerp(dtm[b + 1, a], dtm[b + 1, a + 1], u - a), v - b);
                Hedef(grup[k], y, .0008f * Adim * Adim);
            }

            // Geniş çevrelerin 3×3 ortancaları. Meydanın 45 cm'lik platformu
            // ve CL aynı tabanda. Yurt, yol ve girişlerdeki farkları yay.
            void Kontrol(string key, float y, float w = 600) => Hedef(grup[bina[key]], y, w);
            Kontrol("PRIMELIVINGDORM", 2.40f);
            Kontrol("CMPE", 3.29f);
            Kontrol("Giris", 3.29f);
            Kontrol("Ekor", 3.3f);
            Kontrol("EENG", 2.82f);
            Kontrol("REGISTRAR", 5.10f);
            Kontrol("CL", 7.96f);
            Kontrol("MEYDANCL", 8.12f);
            Kontrol("FBE", 6.69f);
            Kontrol("LIBRARY", 9.60f);
            Kontrol("KOOP", 5.40f);
            Kontrol("NOVELDORM", 4.02f);
            Kontrol("DAU1", 5.36f);
        }

        void Hedef(int k, float y, float w)
        {
            hedef[k] += y * w;
            guven[k] += w;
        }

        void Coz()
        {
            var sabit = new HashSet<int> { grup[0], grup[bina["STADIUM"]], grup[bina["Kafe"]], grup[bina["Pist"]] };
            foreach (var p in bina)
                if (p.Key.StartsWith("TUNEL", StringComparison.Ordinal)) sabit.Add(grup[p.Value]);
            var komsu = new List<(int a, int b)>();
            void Bagla(int a, int b)
            {
                if (a == b) return;
                komsu.Add((a, b));
                agirlik[a]++;
                agirlik[b]++;
            }
            for (int k = 0; k < N; k++)
            {
                if (k % En != En - 1) Bagla(grup[k], grup[k + 1]);
                if (k < N - En) Bagla(grup[k], grup[k + En]);
            }
            var serbest = Enumerable.Range(0, N).Where(k => k == grup[k] && !sabit.Contains(k)).ToArray();
            var pay = new float[N];
            var esneklik = new float[N];
            foreach (int k in serbest)
            {
                esneklik[k] = 1 / (agirlik[k] + guven[k]);
                if (guven[k] > 0) kot[k] = hedef[k] / guven[k];
            }
            // DTM hedefine yakın kalırken komşuların kot farkını en aza indir.
            // Ardından çok dar geçişleri yumuşat. Tek bir eksende en fazla %11.
            for (int tur = 0; tur < 360; tur++)
            {
                if (tur < 250)
                {
                    Array.Copy(hedef, pay, N);
                    foreach (var (a, b) in komsu) { pay[a] += kot[b]; pay[b] += kot[a]; }
                    foreach (int k in serbest) kot[k] = Mathf.Lerp(kot[k], pay[k] * esneklik[k], .8f);
                }
                foreach (var (a, b) in komsu)
                {
                    float fark = kot[a] - kot[b], w = esneklik[a] + esneklik[b];
                    if (Mathf.Abs(fark) <= .11f * Adim || w == 0) continue;
                    float paylas = (fark - Mathf.Sign(fark) * .11f * Adim) / w;
                    kot[a] -= paylas * esneklik[a];
                    kot[b] += paylas * esneklik[b];
                }
            }
        }
    }
}
