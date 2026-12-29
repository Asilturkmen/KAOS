using Kaos.Kampus;
using UnityEngine;

namespace Kaos.Gorunum
{
    /// <summary>
    /// Bütün dünyanın ortak görünüm verisi: arazi yüksekliği, göğün nereden ne kadar göründüğü (Dunya.png), yüzey gürültüsü ve bulutlar.
    /// Gölgelendiriciler Shaders/KaosOrtak.hlsl üzerinden okur. Renkleri saate göre Gokyuzu verir.
    /// </summary>
    public static class Gorunum
    {
        /// <summary>Dunya.png'nin kapladığı alan: x0, z0, en, boy (m). DunyaPisir ile aynı olmalı.</summary>
        public static readonly Rect Alan = new(-1000f, -1000f, 2000f, 2000f);
        public const float BulutTaban = 1050f, BulutTavan = 1750f, BulutDoseme = 9500f;

        static readonly int Hazir = Shader.PropertyToID("_KaosHazir"), Kot = Shader.PropertyToID("_KaosKot"), KotAlan = Shader.PropertyToID("_KaosKotAlan"), Dunya = Shader.PropertyToID("_KaosDunya"), DunyaAlan = Shader.PropertyToID("_KaosDunyaAlan"),
            Gurultu = Shader.PropertyToID("_KaosGurultu"), Bulut = Shader.PropertyToID("_KaosBulut"), BulutAyar = Shader.PropertyToID("_KaosBulutAyar"), BulutKat = Shader.PropertyToID("_KaosBulutKat"), BulutAdim = Shader.PropertyToID("_KaosBulutAdim");

        static Texture2D kot;

        /// <summary>Göğün ne kadarının bulutla kaplı olduğu: 0 açık, 1 kapalı.</summary>
        public static float Bulutluluk { get; set; } = 0.42f;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Kur()
        {
            Shader.SetGlobalTexture(Gurultu, Resources.Load<Texture2D>("KaosGorunum/Gurultu"));
            Shader.SetGlobalTexture(Bulut, Resources.Load<Texture2D>("KaosGorunum/Bulut"));
            Shader.SetGlobalTexture("_KaosBulut3B", Resources.Load<Texture3D>("KaosGorunum/Bulut3B"));
            var dunya = Resources.Load<Texture2D>("KaosGorunum/Dunya");
            Shader.SetGlobalTexture(Dunya, dunya ? dunya : Texture2D.redTexture);
            Shader.SetGlobalVector(DunyaAlan, new Vector4(Alan.x, Alan.y, 1f / Alan.width, 1f / Alan.height));

            kot = new Texture2D(KampusKotu.En, KampusKotu.Boy, TextureFormat.RFloat, false, true) { name = "Arazi kotu", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            var y = new float[KampusKotu.En * KampusKotu.Boy];
            for (var j = 0; j < KampusKotu.Boy; j++)
                for (var i = 0; i < KampusKotu.En; i++)
                    y[j * KampusKotu.En + i] = KampusKotu.Yukseklik(KampusKotu.Sol + i * KampusKotu.Adim, KampusKotu.Alt + j * KampusKotu.Adim);
            kot.SetPixelData(y, 0);
            kot.Apply(false, true);
            // köşe değerleri pikselin ortasına gelsin diye yarım adım geniş alan
            const float a = KampusKotu.Adim;
            Shader.SetGlobalTexture(Kot, kot);
            Shader.SetGlobalVector(KotAlan, new Vector4(KampusKotu.Sol - a / 2, KampusKotu.Alt - a / 2, 1f / (KampusKotu.En * a), 1f / (KampusKotu.Boy * a)));
            Shader.SetGlobalFloat(Hazir, 1f);
            Application.quitting += Birak;
        }

        static void Birak()
        {
            Application.quitting -= Birak;
            Shader.SetGlobalFloat(Hazir, 0f);
            Shader.SetGlobalVector(BulutKat, Vector4.zero);
            if (kot) Object.Destroy(kot);
        }

        /// <summary>Bulutları yürütür. golge: bulut gölgesinin gücü (güneş alçaldıkça söner).</summary>
        public static void Bulutlar(float golge)
        {
            var t = Time.timeSinceLevelLoad;
            Shader.SetGlobalVector(BulutAyar, new Vector4(t * 9f / BulutDoseme + 0.13f, t * 4f / BulutDoseme + 0.41f, 1f / BulutDoseme, Mathf.Lerp(0.86f, 0.30f, Bulutluluk)));
            Shader.SetGlobalVector(BulutKat, new Vector4(BulutTaban, BulutTavan, golge, 1f));
            Shader.SetGlobalFloat(BulutAdim, KaosSettings.LightGraphics ? 12f : 44f);
        }
    }
}
