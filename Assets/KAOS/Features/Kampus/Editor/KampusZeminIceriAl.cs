using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using static Kaos.Kampus.KampusKotu;

namespace Kaos.Kampus.Editor
{
    /// <summary>
    /// FBX kaynakları yatay kalır. Uzun asfalt ve çim üçgenleri ızgaranın her
    /// kırığında bölünür. Böylece üzerlerindeki çizgi, bordür ve kaldırımın
    /// bağımsız üçgenleri farklı bir eğim kesip yolun altına geçmez.
    /// </summary>
    sealed class KampusZeminIceriAl : AssetPostprocessor
    {
        const string K = "Assets/KAOS/Features/Kampus/Models/";
        const string S = "Assets/KAOS/Features/SalamisYolu/Models/Zemin.fbx";

        [MenuItem("KAOS/Arazi kotlarını yenile")]
        static void Yenile()
        {
            KampusKotUret.Yaz();
            foreach (var yol in new[] { K + "Zemin.fbx", K + "Zemin_Ek.fbx", K + "Zemin_Cevre.fbx", S })
                AssetDatabase.ImportAsset(yol, ImportAssetOptions.ForceUpdate | ImportAssetOptions.ForceSynchronousImport);
            Kaos.Ekor.Editor.EkorKur.ZeminiYenile();
        }

        // Yalnız bu koordinat sistemindeki zemin FBX'leri içe aktarılır.
        bool GecitMi => assetImporter.userData == "KAOS/YayaGecitleri";
        bool ZeminMi => assetImporter.userData == "KAOS/KampusKotu" || GecitMi;

        void OnPreprocessModel()
        {
            if (ZeminMi) ((ModelImporter)assetImporter).isReadable = true;
        }

        void OnPostprocessModel(GameObject kok)
        {
            if (!ZeminMi) return;
            context.DependsOnSourceAsset(Dosya);
            context.DependsOnSourceAsset(GecitDosya);
            YenidenOku();

            foreach (var mf in kok.GetComponentsInChildren<MeshFilter>(true))
            {
                // Bu modelde yalnız yaklaşım yolu araziye serilir. Sahanlık
                // ve basamaklar CSV'deki iki mutlak kota göre üretilmiştir.
                if (GecitMi && !mf.name.StartsWith("BATI_YOLU")) continue;
                var m = mf.sharedMesh;
                if (!m || m.vertexCount == 0) continue;
                if (!m.isReadable)
                    throw new System.InvalidOperationException("Zemin verisi okunamıyor: " + assetPath);
                new Kesici().Isle(m);
                m.UploadMeshData(true);
            }
            // Yalnızca içe aktarma sırasında CPU kopyası gerekir.
            ((ModelImporter)assetImporter).isReadable = false;
        }

        struct Nokta
        {
            public Vector3 p, n;
            public Vector2 uv;

            public float Deger(int yon) => yon == 0 ? p.x : yon == 1 ? p.z : p.x + p.z;
            public Nokta Ara(Nokta b, float t) => new Nokta
            {
                p = Vector3.LerpUnclamped(p, b.p, t), n = Vector3.LerpUnclamped(n, b.n, t),
                uv = Vector2.LerpUnclamped(uv, b.uv, t)
            };
        }

        sealed class Kesici
        {
            const float Epsilon = .0002f;
            readonly List<Vector3> konum = new(), normal = new();
            readonly List<Vector2> uv = new();
            readonly Dictionary<(Vector3, Vector3, Vector2), int> nokta = new();
            readonly List<Nokta[]> tampon = new();
            List<int> indeks;
            // Zemin FBX'leri kampüs orijinini kullanır. Kesme dünya koordinatında.
            static readonly Vector3 Kaydir = new(303, 0, 120);

            Nokta[] Alan(int i)
            {
                while (tampon.Count <= i) tampon.Add(new Nokta[12]);
                return tampon[i];
            }

            public void Isle(Mesh m)
            {
                var p = m.vertices;
                var n = m.normals;
                var u = m.uv;
                var v = new Nokta[p.Length];
                for (int i = 0; i < v.Length; i++)
                    v[i] = new Nokta { p = p[i] + Kaydir, uv = i < u.Length ? u[i] : default,
                        n = i < n.Length ? n[i] : Vector3.up };
                var gruplar = new List<int>[m.subMeshCount];
                for (int g = 0; g < m.subMeshCount; g++)
                {
                    var f = m.GetTriangles(g);
                    gruplar[g] = indeks = new List<int>(f.Length);
                    var uc = Alan(0);
                    for (int i = 0; i < f.Length; i += 3)
                    {
                        uc[0] = v[f[i]];
                        uc[1] = v[f[i + 1]];
                        uc[2] = v[f[i + 2]];
                        Kes(uc, 3, 0, 1);
                    }
                }
                bool gorunen = !m.name.EndsWith("_CARPISMA", System.StringComparison.Ordinal);
                bool teget = gorunen && m.HasVertexAttribute(VertexAttribute.Tangent);
                m.Clear(false);
                m.indexFormat = konum.Count > 65534 ? IndexFormat.UInt32 : IndexFormat.UInt16;
                m.SetVertices(konum);
                if (gorunen && n.Length > 0) m.SetNormals(normal);
                if (gorunen && u.Length > 0) m.SetUVs(0, uv);
                m.subMeshCount = gruplar.Length;
                for (int g = 0; g < gruplar.Length; g++) m.SetTriangles(gruplar[g], g, false);
                m.RecalculateBounds();
                if (teget && u.Length > 0 && n.Length > 0) m.RecalculateTangents();
            }

            // Düz bir bölgede kalan üçgenleri olduğu gibi sakla. Yalnız köşeleri
            // denetlemek yetmez, uzun bir kenarın altında tümsek kalabilir.
            static bool Duz(Nokta[] q, int adet)
            {
                float x0 = q[0].p.x, x1 = x0, z0 = q[0].p.z, z1 = z0;
                for (int i = 1; i < adet; i++)
                {
                    var p = q[i].p;
                    x0 = Mathf.Min(x0, p.x); x1 = Mathf.Max(x1, p.x);
                    z0 = Mathf.Min(z0, p.z); z1 = Mathf.Max(z1, p.z);
                }
                if (x1 <= Sol || x0 >= Sag || z1 <= Alt || z0 >= Ust) return true;
                if (Ayrintili(x0, z0, x1, z1)) return false;
                int a = Mathf.Max(Sol, Mathf.FloorToInt(x0 / Adim) * Adim);
                int b = Mathf.Min(Sag, Mathf.CeilToInt(x1 / Adim) * Adim);
                int c = Mathf.Max(Alt, Mathf.FloorToInt(z0 / Adim) * Adim);
                int d = Mathf.Min(Ust, Mathf.CeilToInt(z1 / Adim) * Adim);
                float h = Yukseklik(a, c);
                float dx = a < b ? (Yukseklik(a + Adim, c) - h) / Adim : 0;
                float dz = c < d ? (Yukseklik(a, c + Adim) - h) / Adim : 0;
                if ((x0 < Sol || x1 > Sag) && dx != 0 || (z0 < Alt || z1 > Ust) && dz != 0) return false;
                for (int z = c; z <= d; z += Adim)
                    for (int x = a; x <= b; x += Adim)
                    {
                        float duzlem = h + dx * (x - a) + dz * (z - c);
                        if (Mathf.Abs(Yukseklik(x, z) - duzlem) > .0001f) return false;
                    }
                return true;
            }

            // Dışbükey parçayı sırasıyla x, z ve x+z ızgara çizgilerinden böl.
            // Her derinlikte iki tampon kullanılır. Parça başına tahsis yapılmaz.
            void Kes(Nokta[] q, int adet, int yon, int sira, float adim = Adim)
            {
                if (adet < 3) return;
                bool duz = adim == Adim && Duz(q, adet);
                if (duz) yon = 3;
                for (; yon < 3; yon++)
                {
                    float min = q[0].Deger(yon), max = min;
                    for (int i = 1; i < adet; i++)
                    {
                        float k = q[i].Deger(yon);
                        min = Mathf.Min(min, k);
                        max = Mathf.Max(max, k);
                    }
                    if (adim == Adim && yon == 2 && Duz(q, adet)) break;
                    int ilk = Mathf.FloorToInt((min + Epsilon) / adim) + 1;
                    int son = Mathf.CeilToInt((max - Epsilon) / adim) - 1;
                    if (ilk > son) continue;
                    if (yon == 0 && (max <= Sol || min >= Sag)) break;
                    if (yon == 1 && (max <= Alt || min >= Ust)) break;
                    float cizgi = Mathf.Floor((ilk + son) * .5f) * adim;
                    var sol = Alan(sira);
                    var sag = Alan(sira + 1);
                    int a = 0, b = 0;
                    var once = q[adet - 1];
                    float d = once.Deger(yon) - cizgi;
                    for (int i = 0; i < adet; i++)
                    {
                        var simdi = q[i];
                        float e = simdi.Deger(yon) - cizgi;
                        if ((d < -Epsilon && e > Epsilon) || (d > Epsilon && e < -Epsilon))
                        {
                            // İki komşu üçgen aynı kenarı ters yönde de kesse kesişim aynı olsun.
                            var ara = d < 0 ? once.Ara(simdi, d / (d - e)) : simdi.Ara(once, e / (e - d));
                            sol[a++] = sag[b++] = ara;
                        }
                        if (e <= Epsilon) sol[a++] = simdi;
                        if (e >= -Epsilon) sag[b++] = simdi;
                        once = simdi;
                        d = e;
                    }
                    Kes(sol, a, yon, sira + 2, adim);
                    Kes(sag, b, yon, sira + 2, adim);
                    return;
                }
                // Önce 5 m hücreleri ayır. Yalnız dış merdiven sahanlıkları
                // ve yan şevleriyle örtüşen hücreleri yarım metrede yeniden kes.
                if (!duz && adim == Adim)
                {
                    var orta = Vector3.zero;
                    for (int i = 0; i < adet; i++) orta += q[i].p;
                    orta /= adet;
                    if (Ayrintili(orta.x, orta.z, orta.x, orta.z))
                    {
                        Kes(q, adet, 0, sira, InceAdim);
                        return;
                    }
                }
                int bas = Ekle(q[0]), ikinci = Ekle(q[1]);
                for (int i = 2; i < adet; i++)
                {
                    int uc = Ekle(q[i]);
                    if (Vector3.Cross(konum[ikinci] - konum[bas], konum[uc] - konum[bas]).sqrMagnitude > 1e-14f)
                    {
                        indeks.Add(bas);
                        indeks.Add(ikinci);
                        indeks.Add(uc);
                    }
                    ikinci = uc;
                }
            }

            int Ekle(Nokta v)
            {
                var key = (v.p, v.n, v.uv);
                if (nokta.TryGetValue(key, out int i)) return i;
                i = konum.Count;
                nokta.Add(key, i);
                var p = v.p;
                p.y += Yukseklik(p);
                konum.Add(p - Kaydir);
                uv.Add(v.uv);
                var n = Normal(p.x, p.z);
                normal.Add((v.n + new Vector3(n.x, 0, n.z) * (v.n.y / n.y)).normalized);
                return i;
            }
        }
    }
}
