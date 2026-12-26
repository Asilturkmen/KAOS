using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.Kampus
{
    /// <summary>
    /// Kampüsteki binlerce ağacı ve eşyayı tek tek GameObject yapmadan çizer. Her tür için yakın / orta / uzak model vardır,
    /// kameranın görmediği 40 m'lik kareler atlanır, liste yalnızca kamera oynayınca yenilenir. Çarpışmaları da burası kurar.
    /// </summary>
    [DefaultExecutionOrder(-100)]
    public class KampusCizer : MonoBehaviour
    {
        [Serializable] public class Duzey { public Mesh mesh; public Material[] malzeme; public float uzaklik; }
        [Serializable] public class Tur { public string ad; public Duzey[] duzey; public Duzey golge; /* gölgeyi sade model düşürür */ public Mesh carpisma; public Vector3 govde; /* x yarıçap, y yükseklik */ }

        [SerializeField] Tur[] turler;
        [SerializeField] TextAsset yerlesim;
        [SerializeField, Tooltip("Görüş uzaklıklarının çarpanı. Zayıf bilgisayarda düşür.")] float uzaklikCarpani = 1f;

        const float Kare = 40f, HepUzaklik = 48f;
        struct Ornek { public Matrix4x4 m; public Vector2 p; }
        struct Obek { public Vector3 merkez; public float yaricap; public int bas, son; }
        class TurVeri { public Ornek[] ornek; public List<Obek> obek = new(); public Matrix4x4[][] liste; public int[] say; public float enUzak; }   // listenin son sırası gölge
        readonly List<TurVeri> veri = new();
        readonly Plane[] duzlem = new Plane[6];
        Vector3 sonYer; Quaternion sonYon; float sonFov, sonKalite; RenderParams[][][] ayar; Camera kam;

        /// <summary>Son karede çizilen örnek sayısı (ölçüm için).</summary>
        public int Cizilen { get; private set; }
        public float UzaklikCarpani { get => uzaklikCarpani; set { uzaklikCarpani = value; sonFov = 0; } }

        /// <summary>Bir türün dünyadaki yerlerini listeye ekler (sokak lambası gibi). Bu çizicide yoksa false döner. kutu: modelin yerel sınırı.</summary>
        public bool Yerler(string ad, List<Matrix4x4> sonuc, out Bounds kutu)
        {
            kutu = default;
            for (int t = 0; t < turler.Length && t < veri.Count; t++)
            {
                if (turler[t].ad != ad) continue;
                kutu = turler[t].duzey[0].mesh.bounds;
                foreach (var o in veri[t].ornek) sonuc.Add(o.m);
                return true;
            }
            return false;
        }

        // Her iki kampüs çizicisinde binalar ortak FBX orijinini paylaşır.
        // Tek bir bina kökünü taşıyarak iki LOD ve çarpışmasını birlikte tut.
        void YapilariYerlestir()
        {
            var kok = transform.parent;
            if (!kok) return;
            foreach (var grup in kok.GetComponentsInChildren<LODGroup>(true))
            {
                var yakin = grup.transform.Find("Yakin");
                if (!yakin || !yakin.TryGetComponent<MeshFilter>(out var mf)) continue;
                var orta = yakin.TransformPoint(mf.sharedMesh.bounds.center);
                grup.transform.position += Vector3.up * KampusKotu.Yukseklik(orta);
            }
            var icler = kok.Find("Icler");
            if (icler)
                foreach (var m in icler.GetComponentsInChildren<MeshFilter>(true))
                    m.transform.position += Vector3.up * KampusKotu.Yukseklik(m.transform.TransformPoint(m.sharedMesh.bounds.center));
        }

        void Awake()
        {
            YapilariYerlestir();
            using var o = new BinaryReader(new MemoryStream(yerlesim.bytes)); var kok = transform.localToWorldMatrix; var sinir = new Bounds(transform.position, Vector3.one * 6000f);
            if (o.ReadInt32() != turler.Length)
            {
                Debug.LogError("Kampüs yerleşimi prefab'dan yeni. Menüden KAOS > Kampüsü Kur'a bas.");
                enabled = false;
                return;
            }
            ayar = new RenderParams[turler.Length][][];
            for (int t = 0; t < turler.Length; t++)
            {
                int n = o.ReadInt32(); var v = new TurVeri { ornek = new Ornek[n], liste = new Matrix4x4[turler[t].duzey.Length + 1][], say = new int[turler[t].duzey.Length + 1] }; float boy = 1f; veri.Add(v); var kareler = new Dictionary<(int, int), List<Ornek>>();
                foreach (var d in turler[t].duzey) { boy = Mathf.Max(boy, d.mesh.bounds.extents.magnitude); v.enUzak = Mathf.Max(v.enUzak, d.uzaklik); }
                for (int i = 0; i < n; i++)
                {
                    float x = o.ReadSingle(), y = o.ReadSingle(), z = o.ReadSingle(), a = o.ReadSingle(), s = o.ReadSingle(), sx = o.ReadSingle();
                    var m = kok * Matrix4x4.TRS(new Vector3(x, y, z), Quaternion.Euler(0, a, 0), new Vector3(s * sx, s, s));
                    m.m13 += KampusKotu.Yukseklik(m.m03, m.m23);
                    var q = new Ornek { m = m, p = new Vector2(m.m03, m.m23) };
                    var k = (Mathf.FloorToInt(m.m03 / Kare), Mathf.FloorToInt(m.m23 / Kare));
                    if (!kareler.TryGetValue(k, out var l)) kareler[k] = l = new List<Ornek>(); l.Add(q);
                }
                int j = 0;
                foreach (var (k, l) in kareler)
                {
                    l.CopyTo(v.ornek, j);
                    float mx = (k.Item1 + .5f) * Kare, mz = (k.Item2 + .5f) * Kare;
                    var merkez = new Vector3(mx, KampusKotu.Yukseklik(mx, mz) + 3f, mz);
                    v.obek.Add(new Obek { merkez = merkez, yaricap = Kare * .7072f + boy * 1.3f, bas = j, son = j + l.Count });
                    j += l.Count;
                }
                int dn = turler[t].duzey.Length; ayar[t] = new RenderParams[dn + 1][];
                for (int d = 0; d <= dn; d++)
                {
                    var z = d < dn ? turler[t].duzey[d] : turler[t].golge; v.liste[d] = new Matrix4x4[64]; ayar[t][d] = new RenderParams[z.malzeme.Length];
                    for (int s = 0; s < z.malzeme.Length; s++) ayar[t][d][s] = new RenderParams(z.malzeme[s]) { worldBounds = sinir, shadowCastingMode = d < dn ? ShadowCastingMode.Off : ShadowCastingMode.ShadowsOnly, receiveShadows = true, layer = gameObject.layer };
                }
            }
        }

        IEnumerator Start()
        {
            if (!enabled) yield break;
            // çarpışmalar kare kare, oyuncuya yakın olandan başlayarak eklenir ki açılışta takılma olmasın
            var kap = new GameObject("Carpismalar").transform; kap.SetParent(transform, false); var is_ = new List<(float, int, int)>();
            Vector3 yer = KaosPlayer.Local ? KaosPlayer.Local.transform.position : Vector3.zero;
            for (int t = 0; t < turler.Length; t++) if (turler[t].carpisma || turler[t].govde.x > 0) for (int k = 0; k < veri[t].obek.Count; k++) is_.Add(((veri[t].obek[k].merkez - yer).sqrMagnitude, t, k));
            is_.Sort((a, b) => a.Item1.CompareTo(b.Item1)); int say = 0;
            foreach (var (_, t, k) in is_)
            {
                var tur = turler[t]; var b = veri[t].obek[k]; Transform g = null;
                for (int i = b.bas; i < b.son; i++)
                {
                    var m = veri[t].ornek[i].m;
                    if (tur.carpisma)
                    {
                        var e = new GameObject(tur.ad) { layer = gameObject.layer }; e.transform.SetParent(kap, false); e.transform.SetPositionAndRotation(m.GetColumn(3), m.rotation); e.transform.localScale = m.lossyScale; e.AddComponent<MeshCollider>().sharedMesh = tur.carpisma;
                    }
                    else
                    {
                        if (!g) { g = new GameObject(tur.ad) { layer = gameObject.layer }.transform; g.SetParent(kap, false); g.position = b.merkez; }
                        float s = m.lossyScale.y; var c = g.gameObject.AddComponent<CapsuleCollider>(); c.radius = tur.govde.x * s; c.height = tur.govde.y * s; c.center = new Vector3(m.m03 - b.merkez.x, tur.govde.y * s * .5f - b.merkez.y + m.m13, m.m23 - b.merkez.z);
                    }
                    if (++say % 300 == 0) yield return null;
                }
            }
        }

        void LateUpdate()
        {
            if (!kam || !kam.isActiveAndEnabled) { kam = Camera.main; if (!kam) foreach (var c in Camera.allCameras) if (!c.targetTexture) { kam = c; break; } }
            if (!kam) return;
            var y = kam.transform; if ((y.position - sonYer).sqrMagnitude > 1f || Quaternion.Angle(y.rotation, sonYon) > 2f || Mathf.Abs(kam.fieldOfView - sonFov) > 1f || sonKalite != QualitySettings.lodBias) Yenile(y);
            for (int t = 0; t < turler.Length; t++) for (int d = 0; d <= turler[t].duzey.Length; d++)
            {
                int n = veri[t].say[d]; if (n == 0) continue; var z = d < turler[t].duzey.Length ? turler[t].duzey[d] : turler[t].golge;
                for (int s = 0; s < z.malzeme.Length; s++) for (int i = 0; i < n; i += 500) Graphics.RenderMeshInstanced(ayar[t][d][s], z.mesh, s, veri[t].liste[d], Mathf.Min(500, n - i), i);
            }
        }

        static void Koy(TurVeri v, int d, int i)
        {
            if (v.say[d] == v.liste[d].Length) Array.Resize(ref v.liste[d], v.liste[d].Length * 2);
            v.liste[d][v.say[d]++] = v.ornek[i].m;
        }

        void Yenile(Transform y)
        {
            sonYer = y.position; sonYon = y.rotation; sonFov = kam.fieldOfView; GeometryUtility.CalculateFrustumPlanes(kam, duzlem); var p = new Vector2(sonYer.x, sonYer.z); Cizilen = 0; sonKalite = QualitySettings.lodBias; float k = uzaklikCarpani * Mathf.Sqrt(sonKalite * .5f), kf = k * Mathf.Clamp(60f / sonFov, 1f, 3f);
            for (int t = 0; t < turler.Length; t++)
            {
                var v = veri[t]; var dz = turler[t].duzey; float go = turler[t].golge.uzaklik * turler[t].golge.uzaklik; Array.Clear(v.say, 0, v.say.Length);
                foreach (var b in v.obek)
                {
                    float u = (b.merkez - sonYer).magnitude; if (u - b.yaricap > v.enUzak * kf) continue;
                    if (u - b.yaricap > HepUzaklik) { bool disi = false; for (int i = 0; i < 5 && !disi; i++) disi = duzlem[i].GetDistanceToPoint(b.merkez) < -b.yaricap - 3f - u * .04f; if (disi) continue; }
                    for (int i = b.bas; i < b.son; i++)
                    {
                        float q = (v.ornek[i].p - p).sqrMagnitude; int d = 0; while (d < dz.Length && q > dz[d].uzaklik * kf * dz[d].uzaklik * kf) d++; if (d == dz.Length) continue;
                        Koy(v, d, i); Cizilen++; if (q < go) Koy(v, dz.Length, i);
                    }
                }
            }
        }
    }
}
