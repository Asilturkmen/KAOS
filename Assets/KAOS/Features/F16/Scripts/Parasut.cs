using UnityEngine;

namespace Kaos.F16
{
    /// <summary>Uçaktan fırlayan oyuncunun paraşütü: yere değene kadar düşüşü yavaşlatır.</summary>
    public class Parasut : MonoBehaviour
    {
        const float Dusus = 6.5f, AcilmaSuresi = 1.1f;

        static Mesh kubbe;
        static Material kumas;
        KaosPlayer oyuncu;
        Transform gorunen;
        float basladi;

        public static void MalzemeVer(Material m) => kumas = m;

        public static void Ac(KaosPlayer p, Vector3 firlat)
        {
            foreach (var eski in p.GetComponents<Parasut>()) eski.Kapat();
            var s = p.gameObject.AddComponent<Parasut>();
            s.oyuncu = p;
            s.basladi = Time.time;
            p.Motor.AddVelocity(firlat);
        }

        void LateUpdate()
        {
            var m = oyuncu.Motor;
            var gecen = Time.time - basladi;
            if (oyuncu.Health.IsDead || Araclar.Arac.Surulen != null || gecen > 0.4f && m.IsGrounded) { Kapat(); return; }
            var v = m.Velocity;
            var dt = Time.deltaTime;
            var yatay = new Vector3(v.x, 0f, v.z);
            if (yatay.magnitude > 9f) m.AddVelocity(-yatay * Mathf.Min(1f, 1.6f * dt));
            if (gecen < AcilmaSuresi) return;
            if (gorunen == null) Goster();
            var ac = Mathf.SmoothStep(0.15f, 1f, (gecen - AcilmaSuresi) / 0.7f);
            gorunen.localScale = new Vector3(ac, Mathf.Lerp(1.4f, 1f, ac), ac);
            gorunen.localRotation = Quaternion.Euler(Mathf.Sin(gecen * 1.3f) * 4f, 0f, Mathf.Sin(gecen * 0.9f) * 5f);
            // AddVelocity yukarı itince önce düşüşü sıfırlar, bu yüzden tam istenen hıza getirilir
            if (v.y < -Dusus) { m.AddVelocity(Vector3.up * 0.001f); m.AddVelocity(Vector3.down * Dusus); }
        }

        void Goster()
        {
            if (kubbe == null) kubbe = Yap();
            gorunen = new GameObject("Parasut").transform;
            gorunen.SetParent(transform, false);
            gorunen.localPosition = Vector3.up * 1.3f;
            gorunen.gameObject.AddComponent<MeshFilter>().sharedMesh = kubbe;
            var r = gorunen.gameObject.AddComponent<MeshRenderer>();
            r.sharedMaterials = new[] { kumas };
        }

        void Kapat()
        {
            if (gorunen != null) Destroy(gorunen.gameObject);
            Destroy(this);
        }

        /// <summary>Dilimli kubbe ve ipler. Renk köşeden gelir: dilimler sırayla turuncu ve beyaz.</summary>
        static Mesh Yap()
        {
            const int dilim = 16, kat = 5;
            const float r = 3.4f, y0 = 5.2f;
            var v = new System.Collections.Generic.List<Vector3>();
            var c = new System.Collections.Generic.List<Color>();
            var t = new System.Collections.Generic.List<int>();
            Vector3 Nokta(float d, float k) { var a = d * Mathf.PI * 2f / dilim; var b = k * Mathf.PI * 0.5f / kat; return new Vector3(Mathf.Cos(a) * Mathf.Cos(b) * r, y0 + Mathf.Sin(b) * r * 0.55f, Mathf.Sin(a) * Mathf.Cos(b) * r); }
            void Dort(Vector3 a, Vector3 b, Vector3 d, Vector3 e, Color renk) { var n = v.Count; v.AddRange(new[] { a, b, d, e }); for (var i = 0; i < 4; i++) c.Add(renk); t.AddRange(new[] { n, n + 1, n + 2, n, n + 2, n + 3 }); }
            for (var i = 0; i < dilim; i++)
            {
                var renk = i % 2 == 0 ? new Color(0.92f, 0.36f, 0.1f) : new Color(0.93f, 0.92f, 0.88f);
                for (var k = 0; k < kat; k++) Dort(Nokta(i, k), Nokta(i + 1, k), Nokta(i + 1, k + 1), Nokta(i, k + 1), renk);
                if (i % 2 == 0) { var u = Nokta(i, 0); var a = new Vector3(u.x > 0f ? 0.2f : -0.2f, 0.1f, 0f); var g = Vector3.Cross(u - a, Vector3.up).normalized * 0.012f; Dort(a - g, a + g, u + g, u - g, new Color(0.2f, 0.2f, 0.2f)); }
            }
            var m = new Mesh { name = "Parasut" };
            m.SetVertices(v);
            m.SetColors(c);
            m.SetTriangles(t, 0);
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }
    }
}
