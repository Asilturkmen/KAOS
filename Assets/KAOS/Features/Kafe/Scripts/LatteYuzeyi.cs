using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>
    /// Fincanın üstündeki süt ve kahve. Dökülen süt eskisini kenara iter (mermer desen hesabı),
    /// bu yüzden kalp, lale ve yaprak desenleri gerçek latte art'taki gibi kendiliğinden oluşur.
    /// Konumlar fincan yarıçapı 1 olacak şekilde -1..1 arasındadır.
    /// </summary>
    public class LatteYuzeyi
    {
        const int N = 176;

        static readonly Color Koyu = new(0.36f, 0.19f, 0.09f);
        static readonly Color Krema = new(0.62f, 0.38f, 0.20f);
        static readonly Color Beyaz = new(0.98f, 0.94f, 0.86f);

        readonly float[] sut = new float[N * N];
        readonly float[] eski = new float[N * N];
        readonly float[] leke = new float[N * N];
        readonly Color32[] renkler = new Color32[N * N];
        bool degisti = true;
        float acilma;

        public Texture2D Doku { get; }

        public LatteYuzeyi()
        {
            Doku = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, name = "LatteArt" };
            var tohum = Random.value * 50f;
            for (var i = 0; i < leke.Length; i++)
                leke[i] = Mathf.PerlinNoise(tohum + i % N * 0.055f, tohum + i / N * 0.055f) * 0.7f + Mathf.PerlinNoise(tohum - i % N * 0.21f, tohum + i / N * 0.21f) * 0.3f;
        }

        /// <summary>Kahvenin süte karışıp açılması, 0-1.</summary>
        public float Acilma
        {
            get => acilma;
            set { acilma = value; degisti = true; }
        }

        /// <summary>p noktasına süt ekler. alan: eklenen sütün kapladığı yer, suruklenme: sürahinin hareketi.</summary>
        public void Dok(Vector2 p, float alan, Vector2 suruklenme)
        {
            var r2 = alan / Mathf.PI;
            const float etki = 0.055f;
            Tasi((x, y) =>
            {
                var d = new Vector2(x - p.x, y - p.y);
                var d2 = d.sqrMagnitude;
                if (d2 <= r2) return new Vector3(0f, 0f, 1f);
                var k = Mathf.Sqrt(1f - r2 / d2);
                var kay = suruklenme * (0.55f * Mathf.Exp(-d2 / etki));
                return new Vector3(p.x + d.x * k - kay.x, p.y + d.y * k - kay.y, 0f);
            }, 0.16f);
        }

        /// <summary>Kürdanla çizer: yüzeyi a'dan b'ye doğru ince bir çizgi boyunca sürükler.</summary>
        public void Ciz(Vector2 a, Vector2 b)
        {
            var yol = b - a;
            if (yol.sqrMagnitude < 1e-7f) return;
            Tasi((x, y) =>
            {
                var q = new Vector2(x, y);
                var t = Mathf.Clamp01(Vector2.Dot(q - a, yol) / yol.sqrMagnitude);
                var kay = yol * (0.9f * Mathf.Exp(-(q - a - yol * t).sqrMagnitude / 0.0032f));
                return new Vector3(x - kay.x, y - kay.y, 0f);
            }, 0.08f);
        }

        void Tasi(System.Func<float, float, Vector3> kaynak, float keskinlik)
        {
            System.Array.Copy(sut, eski, sut.Length);
            for (var j = 0; j < N; j++)
            {
                var y = (j + 0.5f) * 2f / N - 1f;
                for (var i = 0; i < N; i++)
                {
                    var x = (i + 0.5f) * 2f / N - 1f;
                    if (x * x + y * y > 1.06f) continue;
                    var k = kaynak(x, y);
                    var v = k.z > 0f ? 1f : Oku(k.x, k.y);
                    sut[j * N + i] = Mathf.Lerp(v, v * v * (3f - 2f * v), keskinlik);
                }
            }
            degisti = true;
        }

        float Oku(float x, float y)
        {
            var u = Mathf.Clamp((x + 1f) * 0.5f * N - 0.5f, 0f, N - 1.001f);
            var v = Mathf.Clamp((y + 1f) * 0.5f * N - 0.5f, 0f, N - 1.001f);
            int i = (int)u, j = (int)v;
            float fu = u - i, fv = v - j;
            var o = j * N + i;
            return (eski[o] * (1f - fu) + eski[o + 1] * fu) * (1f - fv) + (eski[o + N] * (1f - fu) + eski[o + N + 1] * fu) * fv;
        }

        /// <summary>Değişiklik varsa dokuyu günceller.</summary>
        public void Guncelle()
        {
            if (!degisti) return;
            degisti = false;
            for (var j = 0; j < N; j++)
            {
                var y = (j + 0.5f) * 2f / N - 1f;
                for (var i = 0; i < N; i++)
                {
                    var o = j * N + i;
                    var x = (i + 0.5f) * 2f / N - 1f;
                    var kenar = Mathf.Clamp01((Mathf.Sqrt(x * x + y * y) - 0.8f) * 5f);
                    var kahve = Color.Lerp(Koyu, Krema, Mathf.Clamp01(0.12f + acilma * 0.62f + leke[o] * 0.42f - kenar * 0.32f));
                    var s = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.3f, 0.7f, sut[o]));
                    renkler[o] = Color.Lerp(kahve, Beyaz * (0.96f + leke[o] * 0.05f), s);
                }
            }
            Doku.SetPixels32(renkler);
            Doku.Apply(false);
        }

        /// <summary>Desenin puanı: iki yarısı ne kadar benziyor ve sütle kahve ne kadar dengeli.</summary>
        public int Puanla()
        {
            float beyaz = 0f, toplam = 0f, enIyi = 0f;
            for (var i = 0; i < sut.Length; i++)
            {
                if (!Icinde(i % N, i / N)) continue;
                toplam++;
                beyaz += sut[i];
            }
            var oran = beyaz / toplam;
            if (oran < 0.02f) return 0;

            // Fincanı döndürerek en iyi simetri eksenini arar
            System.Array.Copy(sut, eski, sut.Length);
            for (var a = 0; a < 24; a++)
            {
                var aci = a * Mathf.PI / 24f;
                var eksen = new Vector2(Mathf.Cos(aci), Mathf.Sin(aci));
                float fark = 0f, hepsi = 0f;
                for (var j = 2; j < N; j += 4)
                for (var i = 2; i < N; i += 4)
                {
                    if (!Icinde(i, j)) continue;
                    var p = new Vector2((i + 0.5f) * 2f / N - 1f, (j + 0.5f) * 2f / N - 1f);
                    var q = 2f * Vector2.Dot(p, eksen) * eksen - p;
                    float u = sut[j * N + i], v = Oku(q.x, q.y);
                    fark += Mathf.Abs(u - v);
                    hepsi += Mathf.Max(u, v);
                }
                enIyi = Mathf.Max(enIyi, 1f - fark / Mathf.Max(hepsi, 0.01f));
            }
            var denge = Mathf.Clamp01(oran / 0.16f) * Mathf.Clamp01((0.85f - oran) / 0.25f);
            return Mathf.RoundToInt(100f * Mathf.Clamp01(enIyi * 1.12f) * denge);
        }

        static bool Icinde(int i, int j)
        {
            float x = (i + 0.5f) * 2f / N - 1f, y = (j + 0.5f) * 2f / N - 1f;
            return x * x + y * y < 0.95f;
        }
    }
}
