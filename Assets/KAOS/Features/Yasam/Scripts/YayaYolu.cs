using System.Collections.Generic;
using Kaos.Kampus;
using Kaos.Ses;
using UnityEngine;

namespace Kaos.Yasam
{
    /// <summary>
    /// Yayaların yol ağı: dünya 2,5 metrelik karelere bölünür, kaldırım ucuz, yol pahalı, çim yasaktır. Kareler ilk sorulduğunda
    /// zemin haritasından ve çarpışmalardan okunur, elle nokta koymaya gerek yoktur.
    /// </summary>
    public static class YayaYolu
    {
        public const float Kare = 2.5f;
        const int N = 800, EnCok = 2600;
        static readonly byte[] kare = new byte[N * N];   // 0 bilinmiyor, 1 kapalı, 2 kaldırım, 3 yol
        static readonly Dictionary<int, (int once, float g)> gezilen = new();
        static readonly List<(float f, int k)> yigin = new();

        static int No(Vector3 p) => Mathf.Clamp((int)((p.z + 1000f) / Kare), 0, N - 1) * N + Mathf.Clamp((int)((p.x + 1000f) / Kare), 0, N - 1);
        static Vector3 Orta(int k) { float x = (k % N + 0.5f) * Kare - 1000f, z = (k / N + 0.5f) * Kare - 1000f; return new Vector3(x, KampusKotu.Yukseklik(x, z), z); }

        static readonly Collider[] degen = new Collider[16];

        // Yalnız yerinden oynamayan şeyler yolu kapatır; geçen araç, köpek, insan kareyi kalıcı kapatmasın
        static bool Kapali(Vector3 o)
        {
            var n = Physics.OverlapCapsuleNonAlloc(o + Vector3.up * 0.75f, o + Vector3.up * 1.7f, 0.42f, degen, ~0, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++) if (!degen[i].attachedRigidbody && degen[i] is not CharacterController) return true;
            return false;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() { System.Array.Clear(kare, 0, kare.Length); gezilen.Clear(); yigin.Clear(); }

        static byte Tur(int k)
        {
            if (kare[k] != 0) return kare[k];
            var o = Orta(k);
            int parke = 0, yol = 0;
            for (var i = -1; i <= 1; i++)
                for (var j = -1; j <= 1; j++)
                    switch (SesZemini.Arazi(o.x + i * 0.8f, o.z + j * 0.8f)) { case Yuzey.Parke: parke++; break; case Yuzey.Asfalt: yol++; break; }
            byte t = 1;
            if (parke >= 5) t = 2; else if (parke + yol >= 7) t = 3;
            if (t > 1 && Kapali(o)) t = 1;
            return kare[k] = t;
        }

        /// <summary>Oyuncudan enAz-enCok uzakta, üstü boş bir kaldırım noktası.</summary>
        public static bool Nokta(Vector3 yer, float enAz, float enCok, out Vector3 p)
        {
            for (var i = 0; i < 14; i++)
            {
                var d = Random.insideUnitCircle.normalized * Random.Range(enAz, enCok);
                var k = No(new Vector3(yer.x + d.x, 0f, yer.z + d.y));
                if (Tur(k) != 2) continue;
                p = Orta(k);
                return true;
            }
            p = default;
            return false;
        }

        static void Koy(float f, int k)
        {
            yigin.Add((f, k));
            for (var i = yigin.Count - 1; i > 0;) { var u = (i - 1) / 2; if (yigin[u].f <= yigin[i].f) break; (yigin[u], yigin[i]) = (yigin[i], yigin[u]); i = u; }
        }

        static int Al()
        {
            var r = yigin[0].k;
            var son = yigin.Count - 1;
            yigin[0] = yigin[son];
            yigin.RemoveAt(son);
            for (var i = 0; ;)
            {
                int a = 2 * i + 1, b = a + 1;
                if (a >= son) break;
                if (b < son && yigin[b].f < yigin[a].f) a = b;
                if (yigin[i].f <= yigin[a].f) break;
                (yigin[i], yigin[a]) = (yigin[a], yigin[i]);
                i = a;
            }
            return r;
        }

        /// <summary>a'dan b'ye yol. Bulunamazsa gidilebilen en yakın yere kadar olanı verir.</summary>
        public static void Bul(Vector3 a, Vector3 b, List<Vector3> yol)
        {
            yol.Clear();
            gezilen.Clear();
            yigin.Clear();
            int bas = No(a), son = No(b), en = bas;
            var bo = new Vector2(son % N, son / N);
            float Kalan(int k) => (new Vector2(k % N, k / N) - bo).magnitude;
            gezilen[bas] = (-1, 0f);
            Koy(Kalan(bas), bas);
            var enU = Kalan(bas);
            for (var n = 0; n < EnCok && yigin.Count > 0; n++)
            {
                var k = Al();
                if (k == son) { en = k; break; }
                var g = gezilen[k].g;
                for (var j = -1; j <= 1; j++)
                    for (var i = -1; i <= 1; i++)
                    {
                        if (i == 0 && j == 0) continue;
                        int x = k % N + i, z = k / N + j;
                        if (x < 0 || z < 0 || x >= N || z >= N) continue;
                        var y = z * N + x;
                        var t = Tur(y);
                        if (t == 1 || i != 0 && j != 0 && (Tur(k + i) == 1 || Tur(k + j * N) == 1)) continue;
                        var yeni = g + (i != 0 && j != 0 ? 1.41f : 1f) * (t == 2 ? 1f : 4.5f);
                        if (gezilen.TryGetValue(y, out var v) && v.g <= yeni) continue;
                        gezilen[y] = (k, yeni);
                        var h = Kalan(y);
                        if (h < enU) { enU = h; en = y; }
                        Koy(yeni + h, y);
                    }
            }
            for (var k = en; k != -1 && yol.Count < 400; k = gezilen[k].once) yol.Add(Orta(k));
            yol.Reverse();
        }
    }
}
