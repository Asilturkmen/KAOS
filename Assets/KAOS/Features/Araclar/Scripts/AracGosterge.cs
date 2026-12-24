using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Araclar
{
    /// <summary>İçeriden sürerken torpidodaki gösterge: solda devir, sağda hız ibresi, ortada hız ve vites. Tek mesh, bütün araçlar paylaşır.</summary>
    [RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
    public class AracGosterge : MonoBehaviour
    {
        const float En = 0.15f, Boy = 0.047f;   // yarım ölçüler (m)
        const float Bas = 220f, Son = -40f;     // ibrenin gezdiği açı

        static readonly byte[] Parcalar = { 0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F };   // 7 parçalı rakamlar
        static readonly Color Zemin = new(0.012f, 0.014f, 0.018f), Cizgi = new(0.75f, 0.8f, 0.85f), Ibre = new(1f, 0.28f, 0.12f), Rakam = new(0.75f, 0.95f, 1f), Kirmizi = new(1f, 0.15f, 0.1f);

        readonly List<Vector3> nokta = new(1024);
        readonly List<Color> renk = new(1024);
        readonly List<int> ucgen = new(1536);
        Mesh mesh;
        MeshRenderer cizen;
        float hiz, devir;

        void Awake()
        {
            mesh = new Mesh { name = "Gosterge" };
            mesh.MarkDynamic();
            GetComponent<MeshFilter>().sharedMesh = mesh;
            cizen = GetComponent<MeshRenderer>();
            cizen.enabled = false;
        }

        void OnDestroy() => Destroy(mesh);

        void LateUpdate()
        {
            var a = Arac.Surulen;
            var acik = a != null && a.Gosterge != null && AracDunya.Instance.Kamera.Icerden;
            if (cizen.enabled != acik) cizen.enabled = acik;
            if (!acik) return;
            transform.SetPositionAndRotation(a.Gosterge.position, a.Gosterge.rotation);
            var kmh = Mathf.Abs(a.Fizik.Hiz) * 3.6f;
            hiz = PlayerView.Damp(hiz, a.MotorAcik ? kmh : 0f, 10f, Time.deltaTime);
            devir = PlayerView.Damp(devir, a.MotorAcik ? a.Fizik.Devir : 0f, 14f, Time.deltaTime);

            nokta.Clear(); renk.Clear(); ucgen.Clear();
            Dort(new(-En, -Boy), new(-En, Boy), new(En, Boy), new(En, -Boy), 0f, Zemin);
            AyakBoslugu(a);
            Kadran(new(-0.1f, -0.004f), 8, 7, devir);
            Kadran(new(0.1f, -0.004f), 12, 99, hiz / 240f);
            var sayi = Mathf.Min(999, Mathf.RoundToInt(kmh));
            for (var i = 0; i < 3; i++, sayi /= 10) if (i == 0 || sayi > 0) Hane(sayi % 10, new(0.024f - i * 0.024f, 0.008f), 0.016f, 0.03f, Rakam);
            var vites = a.Fizik.Vites;
            if (vites > 0) Hane(vites % 10, new(0f, -0.031f), 0.009f, 0.016f, Ibre);
            else Cubuk(new(-0.006f, -0.031f), new(0.006f, -0.031f), 0.003f, Ibre);

            mesh.Clear();
            mesh.SetVertices(nokta);
            mesh.SetColors(renk);
            mesh.SetTriangles(ucgen, 0);
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 4f);
        }

        /// <summary>Torpidonun altındaki boşluğu karanlık bir duvarla kapatır, yoksa oradan yol görünür.</summary>
        void AyakBoslugu(Arac a)
        {
            var t = a.Fizik.Tekerler;
            var g = a.Gosterge.localPosition;
            float x = Mathf.Abs(t[0].nokta.x) - 0.06f, alt = t[0].nokta.y - 0.05f, ust = g.y - 0.03f, on = g.z + 0.2f, arka = g.z + 0.02f;
            var ters = Quaternion.Inverse(a.Gosterge.localRotation);
            Vector3 P(float px, float py, float pz) => ters * (new Vector3(px, py, pz) - g);
            Duvar(P(-x, alt, on), P(-x, ust, on), P(x, ust, on), P(x, alt, on));
            Duvar(P(-x, alt, arka), P(-x, ust, arka), P(-x, ust, on), P(-x, alt, on));
            Duvar(P(x, alt, on), P(x, ust, on), P(x, ust, arka), P(x, alt, arka));
        }

        void Duvar(Vector3 a, Vector3 b, Vector3 c, Vector3 d)
        {
            var i = nokta.Count;
            nokta.Add(a); nokta.Add(b); nokta.Add(c); nokta.Add(d);
            for (var k = 0; k < 4; k++) renk.Add(Zemin);
            ucgen.Add(i); ucgen.Add(i + 1); ucgen.Add(i + 2); ucgen.Add(i); ucgen.Add(i + 2); ucgen.Add(i + 3);
        }

        void Kadran(Vector2 orta, int aralik, int kirmizidan, float oran)
        {
            for (var i = 0; i <= aralik; i++)
            {
                var y = Yon(Mathf.Lerp(Bas, Son, (float)i / aralik));
                Cubuk(orta + y * 0.033f, orta + y * (i % 2 == 0 ? 0.04f : 0.0375f), 0.0018f, i >= kirmizidan ? Kirmizi : Cizgi);
            }
            var d = Yon(Mathf.Lerp(Bas, Son, Mathf.Clamp01(oran)));
            Cubuk(orta - d * 0.006f, orta + d * 0.034f, 0.0028f, Ibre, 0.0012f);
        }

        static Vector2 Yon(float derece) => new(Mathf.Cos(derece * Mathf.Deg2Rad), Mathf.Sin(derece * Mathf.Deg2Rad));

        void Hane(int n, Vector2 o, float en, float boy, Color c)
        {
            float x = en / 2f, y = boy / 2f, k = en * 0.18f;
            int p = Parcalar[n];
            if ((p & 1) != 0) Cubuk(new(o.x - x, o.y + y), new(o.x + x, o.y + y), k, c);
            if ((p & 2) != 0) Cubuk(new(o.x + x, o.y + y), new(o.x + x, o.y), k, c);
            if ((p & 4) != 0) Cubuk(new(o.x + x, o.y), new(o.x + x, o.y - y), k, c);
            if ((p & 8) != 0) Cubuk(new(o.x - x, o.y - y), new(o.x + x, o.y - y), k, c);
            if ((p & 16) != 0) Cubuk(new(o.x - x, o.y), new(o.x - x, o.y - y), k, c);
            if ((p & 32) != 0) Cubuk(new(o.x - x, o.y + y), new(o.x - x, o.y), k, c);
            if ((p & 64) != 0) Cubuk(new(o.x - x, o.y), new(o.x + x, o.y), k, c);
        }

        void Cubuk(Vector2 a, Vector2 b, float kalin, Color c, float yukari = 0.0006f)
        {
            var d = (b - a).normalized * (kalin * 0.5f);
            var n = new Vector2(-d.y, d.x);
            Dort(a - d - n, a - d + n, b + d + n, b + d - n, yukari, c);
        }

        void Dort(Vector2 a, Vector2 b, Vector2 c, Vector2 d, float yukari, Color r)
        {
            var i = nokta.Count;
            nokta.Add(new(a.x, a.y, -yukari)); nokta.Add(new(b.x, b.y, -yukari)); nokta.Add(new(c.x, c.y, -yukari)); nokta.Add(new(d.x, d.y, -yukari));
            for (var k = 0; k < 4; k++) renk.Add(r);
            ucgen.Add(i); ucgen.Add(i + 1); ucgen.Add(i + 2); ucgen.Add(i); ucgen.Add(i + 2); ucgen.Add(i + 3);
        }
    }
}
