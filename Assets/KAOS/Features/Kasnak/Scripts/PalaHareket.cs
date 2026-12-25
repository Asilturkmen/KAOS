using Kaos.Silahlar;
using UnityEngine;

namespace Kaos.Kasnak
{
    /// <summary>Çift palanın duruşları ve vuruşları. Sağ el yazılır, sol el aynasıdır. Birinci şahıs ve gövde aynı vuruşu kullanır.</summary>
    public static class PalaHareket
    {
        public const int VurusSayisi = 3;

        static readonly Savurus[] Vuruslar =
        {
            // makas: yukarıdan içe çapraz
            new() { Sure = 0.42f, VurusAni = 0.17f, basYer = new(0.40f, 0.04f, 0.40f), basUc = new(0.72f, 0.68f, 0.05f), sonYer = new(-0.06f, -0.31f, 0.54f), sonUc = new(-0.78f, -0.35f, 0.52f) },
            // açılış: içten dışa biçme
            new() { Sure = 0.40f, VurusAni = 0.16f, basYer = new(-0.05f, -0.20f, 0.46f), basUc = new(-0.92f, 0.20f, 0.26f), sonYer = new(0.40f, -0.12f, 0.46f), sonUc = new(0.95f, -0.04f, 0.22f) },
            // çift dikey
            new() { Sure = 0.50f, VurusAni = 0.21f, basYer = new(0.17f, 0.15f, 0.34f), basUc = new(0.16f, 0.94f, -0.28f), sonYer = new(0.12f, -0.36f, 0.55f), sonUc = new(0.04f, -0.36f, 0.93f) },
        };

        public static Savurus Al(int no) => Vuruslar[Mathf.Abs(no) % VurusSayisi];

        static (Vector3, Quaternion) Ayna((Vector3 yer, Quaternion yon) p, bool sol) =>
            sol ? (new Vector3(-p.yer.x, p.yer.y, p.yer.z), new Quaternion(p.yon.x, -p.yon.y, -p.yon.z, p.yon.w)) : p;

        static (Vector3, Quaternion) Karistir((Vector3 yer, Quaternion yon) a, Vector3 yer, Quaternion yon, float o) => (Vector3.Lerp(a.yer, yer, o), Quaternion.Slerp(a.yon, yon, o));

        /// <summary>Kameraya göre bir elin yeri. kos ve ucus 0..1.</summary>
        public static (Vector3 yer, Quaternion yon) Goz(bool sol, float kos, float ucus, float adim, Savurus v, float t)
        {
            var s = Mathf.Sin(adim * Mathf.PI) * (sol ? -1f : 1f);
            var d = (yer: new Vector3(0.25f, -0.27f, 0.49f), yon: Savurus.Bak(new Vector3(-0.16f, 0.80f, 0.58f), new Vector3(-0.25f, -0.4f, 0.9f)));
            d = Karistir(d, new Vector3(0.30f, -0.31f + 0.02f * Mathf.Abs(s), 0.41f + 0.085f * s), Savurus.Bak(new Vector3(0.20f, 0.72f - 0.10f * s, 0.62f), new Vector3(-0.1f, -0.5f, 0.85f)), kos);
            d = Karistir(d, new Vector3(0.40f, -0.29f, 0.43f), Savurus.Bak(new Vector3(0.62f, 0.46f, 0.62f), new Vector3(0.1f, -0.8f, 0.5f)), ucus);
            if (v != null) d = v.Hareket(d.yer, d.yon, sol ? t - 0.035f : t);
            return Ayna(d, sol);
        }

        /// <summary>Gövdenin üst göğsüne göre bir elin yeri.</summary>
        public static (Vector3 yer, Quaternion yon) Govde(bool sol, float kos, float ucus, float adim, Savurus v, float t)
        {
            var s = Mathf.Sin(adim * Mathf.PI) * (sol ? -1f : 1f);
            var d = (yer: new Vector3(0.25f, -0.17f, 0.30f), yon: Savurus.Bak(new Vector3(-0.10f, 0.72f, 0.68f), new Vector3(-0.1f, -0.5f, 0.85f)));
            d = Karistir(d, new Vector3(0.32f, -0.33f + 0.04f * Mathf.Abs(s), 0.02f + 0.17f * s), Savurus.Bak(new Vector3(0.62f, -0.28f, -0.62f + 0.25f * s), new Vector3(0.3f, -0.9f, 0.1f)), kos);
            d = Karistir(d, new Vector3(0.44f, -0.16f, -0.12f), Savurus.Bak(new Vector3(0.66f, 0.02f, -0.75f), new Vector3(0.2f, -0.95f, 0.1f)), ucus);
            if (v != null && t < v.Sure)
            {
                var (yer, yon) = v.Hareket(d.yer - Vector3.up * 0.14f, d.yon, sol ? t - 0.035f : t);
                d = (new Vector3(yer.x, yer.y + 0.14f, yer.z * 0.82f), yon);
            }
            return Ayna(d, sol);
        }

        /// <summary>Karakterin elindeki palaları yerleştirir; kollar onları izler.</summary>
        public static void GovdeyeUygula(KaosCharacter k, float kos, float ucus, Savurus v, float t)
        {
            var h = k.Held;
            if (h == null) return;
            Transform sag = h.transform.Find("Sag"), sol = h.transform.Find("Sol");
            if (sag == null || sol == null) return;
            // Vururken bakışla eğilsin, koşarken ve uçarken gövdeyle dursun
            var duz = Quaternion.Inverse(Quaternion.Inverse(k.transform.rotation) * h.transform.rotation);
            duz = Quaternion.Slerp(Quaternion.identity, duz, v != null && t < v.Sure ? 0f : Mathf.Max(kos, ucus));
            foreach (var (el, solMu) in new[] { (sag, false), (sol, true) })
            {
                var (yer, yon) = Govde(solMu, kos, ucus, k.StridePhase, v, t);
                el.SetLocalPositionAndRotation(duz * yer, duz * yon);
            }
        }
    }
}
