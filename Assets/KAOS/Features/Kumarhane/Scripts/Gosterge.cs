using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>Kart ağları ve dokudaki yerleri (ArtSource/ekor/kartlar.py: 13 sütun, 5 sıra; son sıranın ilki kart arkası).</summary>
    public static class KartYuzu
    {
        public const float En = 0.092f, Boy = 0.128f;
        static readonly Mesh[] aglar = new Mesh[256];

        public static Rect Uv(byte k)
        {
            int s = k == Kart.Kapali ? 0 : k % 13, r = k == Kart.Kapali ? 4 : k / 13;
            return new Rect(s / 13f + 0.0008f, (4 - r) / 5f + 0.001f, 1f / 13f - 0.0016f, 0.2f - 0.002f);
        }

        /// <summary>Üstü +y'ye, başı +z'ye bakan, arkası da çizilen kart.</summary>
        public static Mesh Ag(byte k)
        {
            if (aglar[k] != null) return aglar[k];
            float x = En / 2f, z = Boy / 2f;
            Rect a = Uv(k), b = Uv(Kart.Kapali);
            return aglar[k] = new Mesh
            {
                name = "Kart " + Kart.Yazi(k),
                vertices = new Vector3[] { new(-x, 0f, -z), new(-x, 0f, z), new(x, 0f, z), new(x, 0f, -z), new(-x, -0.0006f, -z), new(x, -0.0006f, -z), new(x, -0.0006f, z), new(-x, -0.0006f, z) },
                uv = new Vector2[] { new(a.xMin, a.yMin), new(a.xMin, a.yMax), new(a.xMax, a.yMax), new(a.xMax, a.yMin), new(b.xMin, b.yMin), new(b.xMax, b.yMin), new(b.xMax, b.yMax), new(b.xMin, b.yMax) },
                normals = new[] { Vector3.up, Vector3.up, Vector3.up, Vector3.up, Vector3.down, Vector3.down, Vector3.down, Vector3.down },
                triangles = new[] { 0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7 },
            };
        }
    }

    /// <summary>
    /// Bir masanın üstündeki kartlar ve çipler. Her yenilemede Basla, sonra görünmesi gerekenler için KartKoy / PulKoy, sonunda Bitir
    /// çağrılır; yeni kart desteden uçarak gelir, yeri değişen kayar, açılan döner.
    /// </summary>
    public class Gosterge
    {
        class Parca
        {
            public Transform t;
            public MeshFilter ag;
            public Vector3 yer;
            public Quaternion yon;
            public float olcek, bekle;
            public byte kart;
            public bool taze;
        }

        static readonly int[] Degerler = { 500, 100, 50, 10 };
        const float PulBoyu = 0.0095f;

        readonly Transform kok;
        readonly Vector3 deste;
        readonly Material kartMalzemesi, pulMalzemesi;
        readonly Mesh[] pullar;
        readonly Dictionary<int, Parca> kartlar = new();
        readonly Dictionary<int, (int miktar, Vector3 yer, List<Transform> parcalar)> yiginlar = new();
        readonly HashSet<int> gorulen = new(), gorulenPul = new();
        readonly List<int> silinecek = new();
        readonly Stack<Parca> bosKart = new();
        readonly Stack<Transform> bosPul = new();
        int yeniSira;

        /// <param name="pullar">500, 100, 50, 10 sırasıyla.</param>
        public Gosterge(Transform kok, Vector3 deste, Material kart, Material pul, Mesh[] pullar) => (this.kok, this.deste, kartMalzemesi, pulMalzemesi, this.pullar) = (kok, deste, kart, pul, pullar);

        static Transform Olustur(Transform kok, string ad, Material m, out MeshFilter f)
        {
            var g = new GameObject(ad);
            g.transform.SetParent(kok, false);
            f = g.AddComponent<MeshFilter>();
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterial = m;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            return g.transform;
        }

        public void Basla()
        {
            gorulen.Clear();
            gorulenPul.Clear();
            yeniSira = 0;
        }

        /// <param name="bas">Kartın üst kenarının baktığı yatay yön.</param>
        public void KartKoy(int anahtar, byte kart, Vector3 yer, Vector3 bas, float olcek = 1f)
        {
            gorulen.Add(anahtar);
            if (!kartlar.TryGetValue(anahtar, out var p))
            {
                p = bosKart.Count > 0 ? bosKart.Pop() : new Parca();
                if (p.t == null) p.t = Olustur(kok, "Kart", kartMalzemesi, out p.ag);
                p.t.gameObject.SetActive(true);
                p.t.localPosition = deste;
                p.t.localRotation = Quaternion.Euler(0f, 0f, 180f);
                p.t.localScale = Vector3.one * olcek;
                p.bekle = yeniSira++ * 0.12f;
                p.kart = Kart.Kapali;
                p.ag.sharedMesh = KartYuzu.Ag(Kart.Kapali);
                kartlar[anahtar] = p;
            }
            if (p.kart != kart)
            {
                p.kart = kart;
                p.ag.sharedMesh = KartYuzu.Ag(kart);
            }
            p.yer = yer;
            p.yon = Quaternion.LookRotation(bas) * (kart == Kart.Kapali ? Quaternion.Euler(0f, 0f, 180f) : Quaternion.identity);
            p.olcek = olcek;
        }

        public void PulKoy(int anahtar, int miktar, Vector3 yer)
        {
            if (miktar <= 0) return;
            gorulenPul.Add(anahtar);
            if (yiginlar.TryGetValue(anahtar, out var y) && y.miktar == miktar && y.yer == yer) return;
            var l = y.parcalar ?? new List<Transform>();
            var n = 0;
            int sutun = 0, kat = 0, kalan = miktar;
            for (var d = 0; d < Degerler.Length; d++)
                for (; kalan >= Degerler[d] || d == Degerler.Length - 1 && kalan > 0; kalan -= Degerler[d])
                {
                    if (kat == 10) { kat = 0; sutun++; }
                    if (sutun == 4) { kalan = 0; break; }   // fazlası çizilmez
                    if (n == l.Count) l.Add(bosPul.Count > 0 ? bosPul.Pop() : Olustur(kok, "Çip", pulMalzemesi, out _));
                    var t = l[n++];
                    t.gameObject.SetActive(true);
                    t.GetComponent<MeshFilter>().sharedMesh = pullar[d];
                    // her çip biraz kayık dursun
                    var k = (anahtar * 7 + n * 13) % 11 / 11f - 0.5f;
                    t.localPosition = yer + new Vector3((sutun % 2) * 0.064f + k * 0.004f, kat * PulBoyu, (sutun / 2) * 0.064f - k * 0.003f);
                    t.localRotation = Quaternion.Euler(0f, k * 300f, 0f);
                    kat++;
                }
            for (var i = l.Count - 1; i >= n; i--) { l[i].gameObject.SetActive(false); bosPul.Push(l[i]); l.RemoveAt(i); }
            yiginlar[anahtar] = (miktar, yer, l);
        }

        public void Bitir()
        {
            silinecek.Clear();
            foreach (var k in kartlar.Keys) if (!gorulen.Contains(k)) silinecek.Add(k);
            foreach (var k in silinecek) { kartlar[k].t.gameObject.SetActive(false); bosKart.Push(kartlar[k]); kartlar.Remove(k); }
            silinecek.Clear();
            foreach (var k in yiginlar.Keys) if (!gorulenPul.Contains(k)) silinecek.Add(k);
            foreach (var k in silinecek)
            {
                foreach (var t in yiginlar[k].parcalar) { t.gameObject.SetActive(false); bosPul.Push(t); }
                yiginlar.Remove(k);
            }
        }

        public void Oynat(float dt)
        {
            var o = 1f - Mathf.Exp(-11f * dt);
            foreach (var p in kartlar.Values)
            {
                if (p.bekle > 0f) { p.bekle -= dt; continue; }
                var uzak = (p.yer - p.t.localPosition).magnitude;
                if (uzak < 0.0005f && Quaternion.Angle(p.t.localRotation, p.yon) < 0.3f) { p.t.localPosition = p.yer; p.t.localRotation = p.yon; continue; }
                var y = Vector3.Lerp(p.t.localPosition, p.yer, o);
                // dönerken masaya girmesin
                y.y = Mathf.Max(y.y, p.yer.y + Mathf.Sin(Quaternion.Angle(p.t.localRotation, p.yon) * Mathf.Deg2Rad) * 0.05f + Mathf.Min(uzak * 0.12f, 0.06f));
                if (uzak < 0.002f) y = Vector3.Lerp(y, p.yer, 0.3f);
                p.t.localPosition = y;
                p.t.localRotation = Quaternion.Slerp(p.t.localRotation, p.yon, o);
                p.t.localScale = Vector3.one * Mathf.Lerp(p.t.localScale.x, p.olcek, o);
            }
        }
    }
}
