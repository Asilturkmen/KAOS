using System;
using System.Collections;
using UnityEngine;

namespace Kaos.Ekor
{
    /// <summary>
    /// Ekor Vista ve altındaki kumarhane. Açılışta kampüsün eski kaba Ekor binasını gizler, bodrum merdiveninin geçtiği yerde
    /// zemini delikli kopyasıyla değiştirir; sonra kamera neredeyse yalnızca oradan görünebilecek parçaları çizer.
    /// </summary>
    public class Ekor : MonoBehaviour
    {
        [Serializable]
        public struct Delik
        {
            [Tooltip("Kampüsün özgün zemin modeli")] public Mesh asil;
            [Tooltip("Aynısının merdiven boşluğu açılmış kopyası")] public Mesh delikli;
            [Tooltip("Kopya alındığında asıl modelin nokta sayısı")] public int nokta;
        }

        const string EskiBina = "SIMITSARAYI";

        [SerializeField] Delik[] delikler;
        [SerializeField, Tooltip("Merdiven ağzı, kendi ekseninde x0, z0, x1, z1")] Vector4 agiz;
        [SerializeField, Tooltip("Yer altının kapladığı alan")] Vector4 altAlan = new(0f, -8f, 48f, 98f);
        [SerializeField] Renderer[] disYakin, disUzak, teras, salon, mutfak, tunel, kumarhane;
        [SerializeField, Tooltip("Yer altındayken güneşi kesen, kendisi görünmeyen örtü")] Renderer golgelik;
        [SerializeField, Tooltip("Bu uzaklıktan sonra sade model çizilir (m)")] float yakinlik = 62f;
        [SerializeField] float enUzak = 1500f;

        bool ilk = true;
        bool[] durum = new bool[7];

        IEnumerator Start()
        {
            // özelliklerin yüklenme sırası belli değil: kampüs gelene kadar beklenir
            for (float bitis = Time.time + 20f; Time.time < bitis;)
            {
                var kampus = GameObject.Find("Kampus");
                if (kampus) { Yerles(kampus.transform); yield break; }
                yield return null;
            }
            Debug.LogWarning("[Ekor] Kampüs bulunamadı; eski bina ve zemin olduğu gibi kaldı.");
        }

        void Yerles(Transform kampus)
        {
            foreach (var t in kampus.GetComponentsInChildren<Transform>(true))
                if (t.name == EskiBina) t.gameObject.SetActive(false);

            var zemin = kampus.Find("Zemin");
            foreach (var d in delikler)
            {
                bool oldu = false;
                if (zemin && d.asil && d.asil.vertexCount == d.nokta)
                {
                    foreach (var m in zemin.GetComponentsInChildren<MeshFilter>(true)) if (m.sharedMesh == d.asil) { m.sharedMesh = d.delikli; oldu = true; }
                    foreach (var c in zemin.GetComponentsInChildren<MeshCollider>(true)) if (c.sharedMesh == d.asil) { c.sharedMesh = d.delikli; oldu = true; }
                }
                if (!oldu) Debug.LogWarning("[Ekor] Kampüs zemini değişmiş, merdiven boşluğu açılamadı. Menüden KAOS > Ekor'u Kur'a bas.");
            }
            foreach (var kutu in FindObjectsByType<BoxCollider>(FindObjectsSortMode.None))
                if (kutu.enabled && !kutu.isTrigger && !kutu.transform.parent && kutu.bounds.size.x > 500f && kutu.bounds.size.z > 500f && Mathf.Abs(kutu.bounds.max.y) < .1f) SahneZemininiAc(kutu);
            Physics.SyncTransforms();
        }

        /// <summary>
        /// Sahnenin altındaki tek parça dev kutu yer altını doldurur. Kutu, yer altının çevresinde dört kutuya bölünür; ortada kalan
        /// kareyi merdiven ağzı açık ince bir yüzey kapatır. Sahne dosyası değişmez.
        /// </summary>
        void SahneZemininiAc(BoxCollider kutu)
        {
            var b = kutu.bounds;
            var ic = new Bounds(transform.TransformPoint(altAlan.x, 0f, altAlan.y), Vector3.zero);
            foreach (var (x, z) in new[] { (altAlan.z, altAlan.y), (altAlan.z, altAlan.w), (altAlan.x, altAlan.w) }) ic.Encapsulate(transform.TransformPoint(x, 0f, z));
            var kose = new[] { transform.TransformPoint(agiz.x, 0f, agiz.y), transform.TransformPoint(agiz.x, 0f, agiz.w), transform.TransformPoint(agiz.z, 0f, agiz.w), transform.TransformPoint(agiz.z, 0f, agiz.y) };

            void Parca(float x0, float z0, float x1, float z1)
            {
                var k = kutu.gameObject.AddComponent<BoxCollider>();
                k.sharedMaterial = kutu.sharedMaterial;
                k.center = kutu.transform.InverseTransformPoint(new Vector3((x0 + x1) / 2f, b.center.y, (z0 + z1) / 2f));
                var o = kutu.transform.lossyScale;
                k.size = new Vector3((x1 - x0) / o.x, b.size.y / o.y, (z1 - z0) / o.z);
            }
            Parca(b.min.x, b.min.z, ic.min.x, b.max.z);
            Parca(ic.max.x, b.min.z, b.max.x, b.max.z);
            Parca(ic.min.x, b.min.z, ic.max.x, ic.min.z);
            Parca(ic.min.x, ic.max.z, ic.max.x, b.max.z);

            var orta = new GameObject("Zemin (Ekor)") { layer = kutu.gameObject.layer };
            orta.transform.SetParent(transform, true);
            orta.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            orta.AddComponent<MeshCollider>().sharedMesh = Cerceve(ic.min, ic.max, b.max.y, kose, v => v, default);
            kutu.enabled = false;

            if (kutu.TryGetComponent<MeshFilter>(out var mf) && kutu.TryGetComponent<MeshRenderer>(out _))
            {
                var t = kutu.transform;
                mf.sharedMesh = Cerceve(b.min, b.max, b.max.y, kose, t.InverseTransformPoint, b);   // görünen üst yüz
            }
        }

        /// <summary>Dört köşeli deliği olan yatay dikdörtgen. Köşeler saat yönünde verilir.</summary>
        static Mesh Cerceve(Vector3 a, Vector3 c, float y, Vector3[] delik, Func<Vector3, Vector3> yerel, Bounds uv)
        {
            var dis = new[] { new Vector3(a.x, y, a.z), new Vector3(a.x, y, c.z), new Vector3(c.x, y, c.z), new Vector3(c.x, y, a.z) };
            // iki halka boyunca saat yönünde ilerle: dış köşe sıradaki delik kenarını görüyorsa onu, görmüyorsa dış kenarı kapat
            int kay = 0;
            for (int k = 1; k < 4; k++) if ((delik[k] - dis[0]).sqrMagnitude < (delik[kay] - dis[0]).sqrMagnitude) kay = k;
            var v = new Vector3[8]; var n = new Vector3[8]; var u = new Vector2[8]; var f = new System.Collections.Generic.List<int>(24);
            for (int i = 0; i < 4; i++) { v[i] = dis[i]; v[i + 4] = new Vector3(delik[(i + kay) % 4].x, y, delik[(i + kay) % 4].z); }
            bool Disinda(Vector3 p, Vector3 q, Vector3 r) => (r.x - q.x) * (p.z - q.z) - (r.z - q.z) * (p.x - q.x) > 0f;   // saat yönündeki kenarın solu
            for (int d = 0, k = 0; d < 4 || k < 4;)
            {
                int d0 = d % 4, k0 = 4 + k % 4, k1 = 4 + (k + 1) % 4;
                if (k < 4 && (d == 4 || Disinda(v[d0], v[k0], v[k1]))) { f.Add(d0); f.Add(k1); f.Add(k0); k++; }
                else { f.Add(d0); f.Add((d + 1) % 4); f.Add(k0); d++; }
            }
            for (int i = 0; i < 8; i++)
            {
                if (uv.size.x > 0f) u[i] = new Vector2((v[i].x - uv.min.x) / uv.size.x, (v[i].z - uv.min.z) / uv.size.z);
                v[i] = yerel(v[i]);
                n[i] = Vector3.up;
            }
            var m = new Mesh { name = "Zemin (Ekor)", vertices = v, normals = n, uv = u, triangles = f.ToArray() };
            m.RecalculateBounds();
            m.RecalculateTangents();
            return m;
        }

        void LateUpdate()
        {
            var kam = Camera.main;
            if (!kam) return;
            var p = transform.InverseTransformPoint(kam.transform.position);   // x yol boyunca, z yoldan içeri
            bool altta = p.y < -1.2f;
            float bina = Uzaklik(p, -14f, -15.5f, 23f, 11f), kafe = Uzaklik(p, -.5f, -6.4f, 17.4f, 3.2f);
            bool yakin = bina < yakinlik && !altta;

            Goster(0, disYakin, yakin);
            Goster(1, disUzak, !altta && !yakin && bina < enUzak);
            Goster(2, teras, yakin);
            Goster(3, salon, yakin);
            Goster(4, mutfak, p.y > -7f && p.y < 6f && (kafe < 14f || Uzaklik(p, 17.4f, -6.4f, 22.8f, 5.2f) < .5f));
            Goster(5, tunel, altta || p.y < 4f && Uzaklik(p, 17.4f, -6.2f, 22.8f, 3.1f) < .3f);
            Goster(6, kumarhane, p.y < -3f);
            if (golgelik.enabled != altta) golgelik.enabled = altta;
            ilk = false;
        }

        void Goster(int i, Renderer[] parca, bool ac)
        {
            if (!ilk && durum[i] == ac) return;
            durum[i] = ac;
            foreach (var r in parca) r.enabled = ac;
        }

        static float Uzaklik(Vector3 p, float x0, float z0, float x1, float z1) => new Vector2(Mathf.Max(x0 - p.x, p.x - x1, 0f), Mathf.Max(z0 - p.z, p.z - z1, 0f)).magnitude;
    }
}
