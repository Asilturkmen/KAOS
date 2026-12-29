using System;
using System.Collections;
using System.Collections.Generic;
using Kaos.Kampus;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.GeceGunduz
{
    /// <summary>
    /// Sokak lambaları. Yüzlerce lamba var ama yalnızca kameraya en yakın birkaçı gerçek ışıktır; ötekilerin parıltısı ve yerdeki
    /// aydınlığı iki ağla (iki çizim çağrısı) çizilir. Gerçek ışık yanarken yerdeki taklidi söner, geçiş görünmez.
    /// </summary>
    public class GeceIsiklari : MonoBehaviour
    {
        [SerializeField] Material parilti;
        [SerializeField] Material havuz;
        [SerializeField, Range(0, Azami)] int isikSayisi = 8;
        [SerializeField, Range(0, Azami), Tooltip("Görüntü: Hafif iken.")] int hafifIsikSayisi = 3;

        const int Azami = 8;
        const float SecimAraligi = 0.2f, EnUzak = 95f;

        /// <summary>Bir direk modeli: ışık veren uçları (yerel) ve ışığı. aci 0 ise her yöne verir.</summary>
        class Cins
        {
            public string ad; public Vector3[] uclar; public Color renk; public float siddet, menzil, aci, havuz, kafa;
        }

        static readonly Color Sicak = new(1f, .80f, .52f), Sodyum = new(1f, .70f, .40f), Beyaz = new(.90f, .95f, 1f);
        // Dükkân camından kaldırıma dökülen ışık. Yerleri GorunumKur çıkarır (Resources/KaosGorunum/Vitrinler.txt)
        static readonly Cins VitrinCinsi = new() { ad = "vitrin", uclar = Array.Empty<Vector3>(), renk = new Color(1f, .84f, .62f), siddet = 20f, menzil = 9.5f, havuz = 4.6f, kafa = 0f };
        static readonly Cins[] Cinsler =
        {
            new() { ad = "lamba", uclar = new[] { new Vector3(1.81f, 8.08f, 0f) }, renk = Sicak, siddet = 150f, menzil = 21f, aci = 140f, havuz = 10.5f, kafa = .24f },
            new() { ad = "direk", uclar = new[] { new Vector3(0f, 3.64f, 0f) }, renk = Sicak, siddet = 24f, menzil = 13f, havuz = 6f, kafa = .17f },
            new() { ad = "kobra1", uclar = new[] { new Vector3(2.1f, 9.15f, 0f) }, renk = Sodyum, siddet = 180f, menzil = 24f, aci = 140f, havuz = 12f, kafa = .24f },
            new() { ad = "kobra2", uclar = new[] { new Vector3(2.1f, 9.15f, 0f), new Vector3(-2.1f, 9.15f, 0f) }, renk = Sodyum, siddet = 150f, menzil = 24f, aci = 140f, havuz = 12f, kafa = .24f },
            VitrinCinsi,
            new() { ad = "projektor", uclar = new[] { new Vector3(0f, 20.8f, 0f) }, renk = Beyaz, siddet = 800f, menzil = 58f, aci = 150f, havuz = 30f, kafa = 1.1f },
        };

        struct Lamba { public Vector3 uc; public float zemin, zar; public Cins cins; }
        class Yuva { public Light isik; public int lamba = -1; public float guc; public bool istenen; }

        static readonly int FenerId = Shader.PropertyToID("_KaosFener"), LambaId = Shader.PropertyToID("_KaosLamba"), RenkId = Shader.PropertyToID("_KaosLambaRenk");

        readonly List<Lamba> lambalar = new();
        readonly Yuva[] yuvalar = new Yuva[Azami];
        readonly int[] yakin = new int[Azami];
        readonly float[] yakinU = new float[Azami];
        readonly Vector4[] yerler = new Vector4[Azami], renkler = new Vector4[Azami];   // ağaç ve ot bunlarla aydınlanır (KampusYaprak)
        Renderer[] cizimler;
        Mesh havuzAgi, pariltiAgi;
        Color32[] havuzRenk;
        Camera kam;
        float secimSaati;
        bool acik, hazir;

        IEnumerator Start()
        {
            transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            transform.localScale = Vector3.one;
            Kapat();
            yield return null;   // öteki özellikler de dünyaya gelsin
            Topla();
            Vitrinler();
            if (lambalar.Count == 0) yield break;
            pariltiAgi = Ag(false, out _);
            havuzAgi = Ag(true, out havuzRenk);
            cizimler = new[] { Ciz("Havuzlar", havuzAgi, havuz), Ciz("Parıltılar", pariltiAgi, parilti) };
            for (var i = 0; i < Azami; i++)
            {
                var g = new GameObject("Lamba Işığı " + (i + 1));
                g.transform.SetParent(transform, false);
                g.transform.rotation = Quaternion.LookRotation(Vector3.down, Vector3.forward);
                var l = g.AddComponent<Light>();
                l.shadows = LightShadows.None;
                l.renderMode = LightRenderMode.ForcePixel;
                l.enabled = false;
                yuvalar[i] = new Yuva { isik = l };
            }
            hazir = true;
        }

        void OnDestroy()
        {
            Kapat();
            if (pariltiAgi != null) Destroy(pariltiAgi);
            if (havuzAgi != null) Destroy(havuzAgi);
        }

        void Topla()
        {
            var m = new List<Matrix4x4>();
            var rastgele = new System.Random(7);
            foreach (var k in FindObjectsByType<KampusCizer>())
                foreach (var c in Cinsler)
                {
                    m.Clear();
                    if (!k.Yerler(c.ad, m, out var kutu)) continue;
                    var yon = kutu.center.x < -0.05f ? -1f : 1f;   // modelin kolu hangi yana uzanıyorsa
                    foreach (var d in m)
                        foreach (var u in c.uclar)
                            lambalar.Add(new Lamba { uc = d.MultiplyPoint3x4(new Vector3(u.x * yon, u.y, u.z)), zemin = d.m13, zar = (float)rastgele.NextDouble(), cins = c });
                }
        }

        void Vitrinler()
        {
            var metin = Resources.Load<TextAsset>("KaosGorunum/Vitrinler");
            if (!metin) return;
            var rastgele = new System.Random(11);
            foreach (var satir in metin.text.Split('\n'))
            {
                var p = satir.Split(';');
                if (p.Length < 4) continue;
                float S(int i) => float.Parse(p[i], System.Globalization.CultureInfo.InvariantCulture);
                float x = S(0) + S(2) * 1.3f, z = S(1) + S(3) * 1.3f, y = KampusKotu.Yukseklik(x, z) + 0.12f;
                lambalar.Add(new Lamba { uc = new Vector3(x, y + 2.3f, z), zemin = y, zar = (float)rastgele.NextDouble() * 0.6f, cins = VitrinCinsi });
            }
        }

        Renderer Ciz(string ad, Mesh ag, Material mal)
        {
            var g = new GameObject(ad, typeof(MeshFilter), typeof(MeshRenderer));
            g.transform.SetParent(transform, false);
            g.GetComponent<MeshFilter>().sharedMesh = ag;
            var r = g.GetComponent<MeshRenderer>();
            r.sharedMaterial = mal;
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.lightProbeUsage = LightProbeUsage.Off;
            r.reflectionProbeUsage = ReflectionProbeUsage.Off;
            r.enabled = false;
            return r;
        }

        /// <summary>Lamba başına bir kare. Köşelerin hepsi lambanın yerindedir, kareyi gölgelendirici açar.</summary>
        Mesh Ag(bool yerde, out Color32[] renk)
        {
            var n = lambalar.Count;
            var p = new Vector3[n * 4];
            var u = new Vector4[n * 4];
            renk = new Color32[n * 4];
            var ucgen = new int[n * 6];
            for (var i = 0; i < n; i++)
            {
                var l = lambalar[i];
                for (var j = 0; j < 4; j++)
                {
                    var v = i * 4 + j;
                    p[v] = yerde ? new Vector3(l.uc.x, l.zemin + 0.05f, l.uc.z) : l.uc;
                    u[v] = new Vector4((j & 1) * 2 - 1, (j >> 1) * 2 - 1, yerde ? l.cins.havuz : l.cins.kafa, l.zar);
                    renk[v] = l.cins.renk.linear;
                }
                var (a, b) = (i * 6, i * 4);
                ucgen[a] = b; ucgen[a + 1] = b + 2; ucgen[a + 2] = b + 1;
                ucgen[a + 3] = b + 1; ucgen[a + 4] = b + 2; ucgen[a + 5] = b + 3;
            }
            var ag = new Mesh { name = yerde ? "Lamba havuzları" : "Lamba parıltıları", vertices = p, colors32 = renk };
            if (yerde) ag.MarkDynamic();
            ag.SetUVs(0, u);
            ag.SetTriangles(ucgen, 0, false);
            ag.bounds = new Bounds(Vector3.zero, Vector3.one * 6000f);
            return ag;
        }

        void Kapat()
        {
            acik = false;
            Shader.SetGlobalFloat(FenerId, 0f);
            Array.Clear(renkler, 0, Azami);
            Shader.SetGlobalVectorArray(LambaId, yerler);
            Shader.SetGlobalVectorArray(RenkId, renkler);
            if (!hazir) return;
            foreach (var r in cizimler) if (r != null) r.enabled = false;
            foreach (var y in yuvalar)
            {
                if (y.isik != null) y.isik.enabled = false;
                if (y.lamba >= 0) HavuzGucu(y.lamba, 1f);
                y.lamba = -1;
                y.guc = 0f;
            }
            if (havuzAgi != null) havuzAgi.colors32 = havuzRenk;
        }

        void LateUpdate()
        {
            if (!hazir) return;
            var fener = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.35f, 0.8f, Zaman.Gece));
            if (fener <= 0f) { if (acik) Kapat(); return; }
            if (!acik) { acik = true; secimSaati = 0f; foreach (var r in cizimler) r.enabled = true; }
            Shader.SetGlobalFloat(FenerId, fener);
            if (Time.unscaledTime >= secimSaati) { secimSaati = Time.unscaledTime + SecimAraligi; Sec(); }
            Yak(fener);
        }

        /// <summary>Kameraya en yakın lambaları seçer.</summary>
        void Sec()
        {
            if (!kam || !kam.isActiveAndEnabled) { kam = Camera.main; if (!kam) foreach (var c in Camera.allCameras) if (!c.targetTexture) { kam = c; break; } }
            if (!kam) return;
            var ileri = kam.transform.forward;
            ileri.y = 0f;
            var o = kam.transform.position + ileri.normalized * 9f;   // bakılan yöndekiler önce gelsin
            var sayi = KaosSettings.LightGraphics ? hafifIsikSayisi : isikSayisi;
            var dolu = 0;
            for (var i = 0; i < lambalar.Count; i++)
            {
                var d = (lambalar[i].uc - o).sqrMagnitude;
                if (d > EnUzak * EnUzak || dolu == sayi && (sayi == 0 || d >= yakinU[dolu - 1])) continue;
                var j = dolu < sayi ? dolu++ : dolu - 1;
                for (; j > 0 && yakinU[j - 1] > d; j--) { yakinU[j] = yakinU[j - 1]; yakin[j] = yakin[j - 1]; }
                yakinU[j] = d;
                yakin[j] = i;
            }
            foreach (var y in yuvalar)
            {
                y.istenen = false;
                for (var i = 0; i < dolu; i++) if (yakin[i] >= 0 && yakin[i] == y.lamba) { y.istenen = true; yakin[i] = -1; break; }
            }
            // boştaki ışıklar yeni lambalara gider; sönmekte olan, sönünce bir sonraki seçimde alır
            for (var i = 0; i < dolu; i++)
            {
                if (yakin[i] < 0) continue;
                foreach (var y in yuvalar)
                {
                    if (y.lamba >= 0) continue;
                    Yerlestir(y, yakin[i]);
                    break;
                }
            }
        }

        void Yerlestir(Yuva y, int no)
        {
            var l = lambalar[no];
            y.lamba = no;
            y.guc = 0f;
            y.istenen = true;
            y.isik.transform.position = l.uc;
            y.isik.type = l.cins.aci > 0f ? LightType.Spot : LightType.Point;
            y.isik.range = l.cins.menzil;
            if (l.cins.aci > 0f) { y.isik.spotAngle = l.cins.aci; y.isik.innerSpotAngle = l.cins.aci * 0.5f; }
            y.isik.color = l.cins.renk;
        }

        void Yak(float fener)
        {
            var degisti = false;
            for (var i = 0; i < Azami; i++)
            {
                var y = yuvalar[i];
                if (y.lamba >= 0)
                {
                    var eski = y.guc;
                    y.guc = Mathf.MoveTowards(y.guc, y.istenen ? 1f : 0f, Time.deltaTime * 2f);
                    if (y.guc != eski) { HavuzGucu(y.lamba, 1f - y.guc); degisti = true; }
                    if (y.guc <= 0f && !y.istenen) y.lamba = -1;
                }
                if (y.lamba < 0)
                {
                    y.isik.enabled = false;
                    renkler[i] = Vector4.zero;
                    continue;
                }
                var l = lambalar[y.lamba];
                var siddet = l.cins.siddet * y.guc * Mathf.Clamp01(fener * 1.6f - l.zar * 0.6f);   // gölgelendiricideki yanış sırasıyla aynı
                y.isik.enabled = siddet > 0.01f;
                y.isik.intensity = siddet;
                var renk = l.cins.renk.linear * (siddet * 0.45f);   // yaprak incedir, zemin kadar parlamasın
                yerler[i] = new Vector4(l.uc.x, l.uc.y, l.uc.z, 1f / (l.cins.menzil * l.cins.menzil));
                renkler[i] = new Vector4(renk.r, renk.g, renk.b, l.cins.aci > 0f ? 1f : 0f);
            }
            Shader.SetGlobalVectorArray(LambaId, yerler);
            Shader.SetGlobalVectorArray(RenkId, renkler);
            if (degisti) havuzAgi.colors32 = havuzRenk;
        }

        void HavuzGucu(int lamba, float guc)
        {
            var a = (byte)Mathf.RoundToInt(guc * 255f);
            for (var j = lamba * 4; j < lamba * 4 + 4; j++) havuzRenk[j].a = a;
        }
    }
}
