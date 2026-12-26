using System.Collections.Generic;
using UnityEngine;
using static Kaos.Kampus.KampusKotu;

namespace Kaos.Kampus
{
    /// <summary>
    /// Sahnedeki düz kutunun üst yüzünü oyun süresince yolun ortak üçgen ağıyla değiştirir.
    /// Parke ve bordürün kendi çarpışması bu temel üzerinde kalır.
    /// </summary>
    public sealed class KampusTaban : MonoBehaviour
    {
        Mesh yuzey;

        public static void Kur()
        {
            foreach (var kutu in FindObjectsByType<BoxCollider>())
            {
                if (!kutu.enabled || kutu.isTrigger || kutu.transform.parent || kutu.name != "Zemin") continue;
                var b = kutu.bounds;
                if (b.size.x < 2000 || b.size.z < 2000 || Mathf.Abs(b.max.y) > .1f) continue;
                var g = new GameObject("Kampüs arazi yüzeyi") { layer = kutu.gameObject.layer };
                g.AddComponent<KampusTaban>().Olustur(kutu, b, FindAnyObjectByType<Kaos.Ekor.Ekor>());
                break;
            }
        }

        void Olustur(BoxCollider kutu, Bounds b, Kaos.Ekor.Ekor ekor)
        {
            // Tek yüklemede dizileri büyütüp kopyalama.
            var p = new List<Vector3>((En + 8) * (Boy + 8));
            var f = new List<int>(p.Capacity * 6);
            var u = new List<Vector2>(p.Capacity);
            var xler = Eksen(b.min.x, b.max.x, Sol, Sag);
            var zler = Eksen(b.min.z, b.max.z, Alt, Ust);
            int en = xler.Count;
            void Ekle(Vector3 v)
            {
                p.Add(v);
                u.Add(new Vector2((v.x - b.min.x) / b.size.x, (v.z - b.min.z) / b.size.z));
            }

            // Ekor merdiveni düz bir terasın içinde. Yalnız ağzın geçtiği hücreleri
            // çıkarıp aynı sınırları izleyen, içi boş bir çerçeveyle kapat.
            Vector3[] agiz = ekor ? ekor.MerdivenAgzi() : null;
            var bosluk = new Rect();
            if (agiz != null)
            {
                var k = new Bounds(agiz[0], Vector3.zero);
                foreach (var v in agiz) k.Encapsulate(v);
                bosluk = Rect.MinMaxRect(Mathf.Floor(k.min.x / Adim) * Adim, Mathf.Floor(k.min.z / Adim) * Adim,
                    Mathf.Ceil(k.max.x / Adim) * Adim, Mathf.Ceil(k.max.z / Adim) * Adim);
            }
            foreach (var z in zler)
                foreach (var x in xler) Ekle(new Vector3(x, Yukseklik(x, z), z));

            void Dortgen(int a, int satir)
            {
                f.Add(a); f.Add(a + satir); f.Add(a + 1);
                f.Add(a + 1); f.Add(a + satir); f.Add(a + satir + 1);
            }

            for (int j = 0; j < zler.Count - 1; j++)
                for (int i = 0; i < en - 1; i++)
                {
                    if (agiz != null && bosluk.Contains(new Vector2(xler[i], zler[j]))) continue;
                    if (!Ayrintili(xler[i], zler[j], xler[i+1], zler[j+1]))
                    {
                        Dortgen(j * en + i, en);
                        continue;
                    }

                    int ilk = p.Count;
                    const int n = YayaKotlari.Bolum;
                    for (int v = 0; v <= n; v++)
                        for (int h = 0; h <= n; h++)
                        {
                            float x = xler[i] + h * YayaKotlari.Aralik;
                            float z = zler[j] + v * YayaKotlari.Aralik;
                            Ekle(new Vector3(x, Yukseklik(x, z), z));
                            if (h < n && v < n) Dortgen(ilk + v * (n + 1) + h, n + 1);
                        }
                }

            if (agiz != null)
            {
                var cerceve = Kaos.Ekor.Ekor.Cerceve(new Vector3(bosluk.xMin, 0, bosluk.yMin),
                    new Vector3(bosluk.xMax, 0, bosluk.yMax), Yukseklik(agiz[0]), agiz, v => v, default);
                int ilk = p.Count;
                foreach (var v in cerceve.vertices) Ekle(v);
                foreach (int i in cerceve.triangles) f.Add(ilk + i);
                Destroy(cerceve);
            }
            yuzey = new Mesh { name = "Kampüs temel kotları" };
            if (p.Count > 65534) yuzey.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            yuzey.SetVertices(p);
            yuzey.SetUVs(0, u);
            yuzey.SetTriangles(f, 0);
            yuzey.RecalculateNormals();
            var c = gameObject.AddComponent<MeshCollider>();
            c.sharedMaterial = kutu.sharedMaterial;
            c.sharedMesh = yuzey;
            kutu.enabled = false;
            if (kutu.TryGetComponent<MeshRenderer>(out var eski) && eski.enabled)
            {
                gameObject.AddComponent<MeshFilter>().sharedMesh = yuzey;
                var r = gameObject.AddComponent<MeshRenderer>();
                r.sharedMaterials = eski.sharedMaterials;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                eski.enabled = false;
            }
            yuzey.UploadMeshData(true);
            Physics.SyncTransforms();
        }

        static List<float> Eksen(float min, float max, int bas, int son)
        {
            var a = new List<float> { min };
            for (float x = min + 200; x < bas; x += 200) a.Add(x);
            for (int i = bas; i <= son; i += Adim)
                if (i > min && i < max) a.Add(i);
            for (float x = son + 200; x < max; x += 200) a.Add(x);
            a.Add(max);
            return a;
        }

        void OnDestroy()
        {
            if (yuzey) Destroy(yuzey);
        }
    }
}
