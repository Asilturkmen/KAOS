using UnityEngine;

namespace Kaos.Silahlar
{
    /// <summary>
    /// Yakın dövüş hareketi. Elin yeri ve silahın ucunun baktığı yön yazılır; keskin taraf hareketin gittiği yöne kendiliğinden döner.
    /// Birinci şahıs, kendi gövdemiz ve online oyundaki öteki oyuncular aynı hareketi kullanır.
    /// </summary>
    public class Savurus
    {
        /// <summary>Balyozun yer dövme vuruşu.</summary>
        public const int Ozel = 3;

        public float Sure, VurusAni;
        public Vector3 basYer, basUc, sonYer, sonUc;
        public bool sapla;

        static readonly Vector3 KatanaYer = new(0.15f, -0.27f, 0.50f), BalyozYer = new(0.20f, -0.30f, 0.50f);
        static readonly Quaternion KatanaYon = Bak(new Vector3(-0.30f, 0.80f, 0.52f), new Vector3(-0.75f, -0.2f, 0.6f)), BalyozYon = Bak(new Vector3(-0.32f, 0.84f, 0.42f), Vector3.forward);

        /// <summary>Katana: 0-5 kombo (sonuncusu bitirici), 6 iaido, 7 saplama, 8 savuşturma sonrası karşılık.</summary>
        public static readonly Savurus[] Kombo =
        {
            new() { Sure = 0.44f, VurusAni = 0.17f, basYer = new(0.30f, 0.02f, 0.42f), basUc = new(0.66f, 0.72f, 0.12f), sonYer = new(-0.24f, -0.30f, 0.52f), sonUc = new(-0.80f, -0.34f, 0.48f) },
            new() { Sure = 0.42f, VurusAni = 0.16f, basYer = new(-0.27f, -0.12f, 0.46f), basUc = new(-0.94f, 0.16f, 0.20f), sonYer = new(0.31f, -0.14f, 0.48f), sonUc = new(0.92f, -0.02f, 0.40f) },
            new() { Sure = 0.42f, VurusAni = 0.16f, basYer = new(0.22f, -0.34f, 0.44f), basUc = new(0.74f, -0.52f, 0.40f), sonYer = new(-0.12f, 0.05f, 0.46f), sonUc = new(-0.56f, 0.82f, 0.16f) },
            new() { Sure = 0.38f, VurusAni = 0.14f, basYer = new(-0.24f, 0.02f, 0.42f), basUc = new(-0.70f, 0.66f, 0.18f), sonYer = new(0.26f, -0.30f, 0.50f), sonUc = new(0.78f, -0.40f, 0.46f) },
            new() { Sure = 0.52f, VurusAni = 0.21f, basYer = new(0.04f, 0.16f, 0.36f), basUc = new(0.10f, 0.95f, -0.25f), sonYer = new(-0.02f, -0.34f, 0.56f), sonUc = new(-0.05f, -0.34f, 0.94f) },
            new() { Sure = 0.66f, VurusAni = 0.24f, basYer = new(0.34f, -0.06f, 0.40f), basUc = new(0.97f, 0.14f, 0.04f), sonYer = new(-0.34f, -0.10f, 0.48f), sonUc = new(-0.96f, 0.02f, 0.22f) },
            new() { Sure = 0.60f, VurusAni = 0.18f, basYer = new(-0.24f, -0.26f, 0.38f), basUc = new(-0.92f, -0.12f, 0.16f), sonYer = new(0.36f, 0.02f, 0.50f), sonUc = new(0.90f, 0.30f, 0.34f) },
            new() { Sure = 3.00f, VurusAni = 0.10f, sapla = true, basYer = new(0.03f, 0.04f, 0.40f), basUc = new(0f, -0.94f, 0.34f), sonYer = new(0.03f, -0.10f, 0.50f), sonUc = new(0f, -0.94f, 0.34f) },
            new() { Sure = 0.50f, VurusAni = 0.13f, sapla = true, basYer = new(0.20f, -0.16f, 0.24f), basUc = new(-0.10f, 0.08f, 0.98f), sonYer = new(0.02f, -0.12f, 0.82f), sonUc = new(-0.03f, 0.05f, 1f) },
        };
        static readonly Savurus[] Balyoz =
        {
            new() { Sure = 0.95f, VurusAni = 0.45f, basYer = new(0.30f, 0.06f, 0.36f), basUc = new(0.48f, 0.82f, -0.28f), sonYer = new(-0.10f, -0.34f, 0.56f), sonUc = new(-0.32f, -0.42f, 0.84f) },
            new() { Sure = 0.90f, VurusAni = 0.43f, basYer = new(-0.24f, -0.08f, 0.44f), basUc = new(-0.92f, 0.30f, 0.05f), sonYer = new(0.28f, -0.20f, 0.50f), sonUc = new(0.80f, -0.10f, 0.58f) },
            new() { Sure = 1.00f, VurusAni = 0.48f, basYer = new(0.05f, 0.18f, 0.32f), basUc = new(0.08f, 0.88f, -0.45f), sonYer = new(0f, -0.36f, 0.56f), sonUc = new(0f, -0.52f, 0.85f) },
            new() { Sure = 1.25f, VurusAni = 0.62f, basYer = new(0.02f, 0.26f, 0.30f), basUc = new(0f, 0.80f, -0.60f), sonYer = new(0f, -0.44f, 0.58f), sonUc = new(0f, -0.72f, 0.70f) },
        };

        public static Savurus Al(bool balyoz, int no) { var l = balyoz ? Balyoz : Kombo; return l[Mathf.Clamp(no, 0, l.Length - 1)]; }

        /// <summary>Uç +Z, keskin taraf -Y.</summary>
        public static Quaternion Bak(Vector3 uc, Vector3 keskin) => Quaternion.LookRotation(uc, -keskin);

        /// <summary>Kameraya göre yer ve yön. s null ise bekleme duruşu.</summary>
        public static (Vector3 yer, Quaternion yon) Durus(bool balyoz, Savurus s, float t)
        {
            var (yer, yon) = balyoz ? (BalyozYer, BalyozYon) : (KatanaYer, KatanaYon);
            return s == null ? (yer, yon) : s.Hareket(yer, yon, t);
        }

        /// <summary>Savurmanın t anı: verilen duruştan çıkar, ona geri döner.</summary>
        public (Vector3 yer, Quaternion yon) Hareket(Vector3 yer, Quaternion yon, float t)
        {
            var s = this;
            if (t >= s.Sure) return (yer, yon);

            Vector3 a = s.basUc.normalized, b = s.sonUc.normalized;
            var eksen = Vector3.Cross(a, b).normalized;
            Quaternion Kes(Vector3 uc) => s.sapla ? Bak(uc, Vector3.down) : Bak(uc, Vector3.Cross(eksen, uc));

            // Gerilme, savurma (vuruş anında en hızlı), toparlanma
            var gerBiter = s.VurusAni * 0.62f;
            var savBiter = s.VurusAni + (s.VurusAni - gerBiter) * 0.9f;
            if (t < gerBiter)
            {
                var g = Mathf.SmoothStep(0f, 1f, t / gerBiter);
                return (Vector3.Lerp(yer, s.basYer, g), Quaternion.Slerp(yon, Kes(a), g));
            }
            if (t < savBiter)
            {
                var g = Mathf.InverseLerp(gerBiter, savBiter, t);
                g = g * g * (3f - 2f * g);
                var orta = Vector3.forward * (s.sapla ? 0f : 0.10f * Mathf.Sin(g * Mathf.PI));   // kol en öndeyken uzanır
                return (Vector3.Lerp(s.basYer, s.sonYer, g) + orta, Kes(Vector3.Slerp(a, b, g)));
            }
            var d = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(savBiter + (s.Sure - savBiter) * 0.15f, s.Sure, t));
            return (Vector3.Lerp(s.sonYer, yer, d), Quaternion.Slerp(Kes(b), yon, d));
        }

        /// <summary>Aynı hareketi karakterin elindeki modele yapar; kollar silahı izler.</summary>
        public static void GovdeyeUygula(HeldModel eldeki, bool balyoz, Savurus s, float t)
        {
            if (eldeki == null) return;
            if (!eldeki.TryGetComponent<KilicGovde>(out var g)) g = eldeki.gameObject.AddComponent<KilicGovde>();
            var bos = Durus(balyoz, null, 0f);
            var d = Durus(balyoz, s, t);
            g.Uygula((d.yer - bos.yer) * 0.8f, d.yon, !balyoz && (s == null || t >= s.Sure));
        }

        // ------------------------------------------------------------ koşu
        /// <summary>Koşarken katana, birinci şahıs: sağ el yanda kılıcı taşır, adımla ileri geri gider.</summary>
        public static (Vector3 yer, Quaternion yon) KosuDurusu(float adim)
        {
            var s = Mathf.Sin(adim * Mathf.PI);
            return (new Vector3(0.29f, -0.31f + 0.018f * Mathf.Abs(s), 0.42f + 0.075f * s), Bak(new Vector3(-0.10f + 0.05f * s, 0.86f, 0.42f - 0.16f * s), new Vector3(-0.25f, -0.3f, 0.9f)));
        }

        /// <summary>Koşarken boşta kalan sol yumruk, kameraya göre.</summary>
        public static (Vector3 yer, Quaternion yon) KosuSolEl(float adim)
        {
            var s = -Mathf.Sin(adim * Mathf.PI);
            return (new Vector3(-0.25f + 0.05f * s, -0.40f + 0.07f * s, 0.36f + 0.12f * s), Bak(new Vector3(0.25f, 0.85f, 0.35f), new Vector3(0.2f, -0.35f, 0.9f)));
        }
    }
}
