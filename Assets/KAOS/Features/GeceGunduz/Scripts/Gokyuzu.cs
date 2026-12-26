using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.GeceGunduz
{
    /// <summary>
    /// Saate göre güneşi, ayı, gökyüzünü, ortam ışığını ve sisi değiştirir. Sahnenin güneşi gece ay ışığı olur.
    /// Ortak malzemelere dokunmaz, sahne ayarlarını kapanırken eski hâline getirir.
    /// </summary>
    [DefaultExecutionOrder(-50)]
    public class Gokyuzu : MonoBehaviour
    {
        [SerializeField] Material gok;
        [SerializeField, Range(0.4f, 2.5f), Tooltip("Gecenin aydınlığı: ay ışığı ve ortam.")] float geceAydinligi = 0.66f;
        [SerializeField, Range(30f, 80f), Tooltip("Öğlen güneşin yüksekliği (derece).")] float ogleYuksekligi = 48f;

        const float Aralik = 0.2f, GunesYonu = 145f, YeraltiYuksekligi = -6f;   // öğlen güneş güneydoğuda, sahnenin ilk hâlindeki gibi

        static readonly int GeceId = Shader.PropertyToID("_KaosGece"), PencereId = Shader.PropertyToID("_KaosPencere");
        static readonly int Tepe = Shader.PropertyToID("_Tepe"), Ufuk = Shader.PropertyToID("_Ufuk"), Alt = Shader.PropertyToID("_Alt"), GunRenk = Shader.PropertyToID("_GunRenk"),
            Alaca = Shader.PropertyToID("_Alaca"), GunYon = Shader.PropertyToID("_GunYon"), AyYon = Shader.PropertyToID("_AyYon"), GokGece = Shader.PropertyToID("_Gece");

        struct Hava
        {
            public Color tepe, ufuk, alt, ust, yan, yer;   // gök: tepe, ufuk (sis), altı; ortam ışığı: üst, yan, yer
            public static Hava Arasi(in Hava a, in Hava b, float t) => new()
            {
                tepe = Color.Lerp(a.tepe, b.tepe, t), ufuk = Color.Lerp(a.ufuk, b.ufuk, t), alt = Color.Lerp(a.alt, b.alt, t),
                ust = Color.Lerp(a.ust, b.ust, t), yan = Color.Lerp(a.yan, b.yan, t), yer = Color.Lerp(a.yer, b.yer, t),
            };
        }

        static readonly Hava Gunduz = new() { tepe = new(.27f, .50f, .82f), ufuk = new(.68f, .77f, .86f), alt = new(.60f, .70f, .80f), ust = new(.55f, .65f, .80f), yan = new(.50f, .50f, .50f), yer = new(.25f, .24f, .20f) };
        static readonly Hava Alacakaranlik = new() { tepe = new(.26f, .31f, .53f), ufuk = new(.66f, .53f, .52f), alt = new(.40f, .34f, .37f), ust = new(.40f, .40f, .54f), yan = new(.42f, .35f, .36f), yer = new(.20f, .17f, .16f) };
        static readonly Hava Geceleyin = new() { tepe = new(.085f, .12f, .25f), ufuk = new(.15f, .20f, .325f), alt = new(.09f, .115f, .19f), ust = new(.25f, .31f, .47f), yan = new(.21f, .25f, .35f), yer = new(.12f, .13f, .16f) };

        Light gunes;
        Material kopya;
        bool yeraltinda;
        float bekleme, yansimaSaati, yansimaParlak;
        int surum;

        // sahnenin ilk hâli
        Material ilkGok; AmbientMode ilkOrtam; Color ilkUst, ilkYan, ilkYer, ilkSis, ilkRenk; float ilkYansima, ilkGuc; Quaternion ilkYon;

        void Awake()
        {
            Zaman.Ayarla(Zaman.Baslangic);
            gunes = RenderSettings.sun;
            if (gunes == null) foreach (var l in FindObjectsByType<Light>()) if (l.type == LightType.Directional) { gunes = l; break; }
            ilkGok = RenderSettings.skybox; ilkOrtam = RenderSettings.ambientMode; ilkUst = RenderSettings.ambientSkyColor; ilkYan = RenderSettings.ambientEquatorColor;
            ilkYer = RenderSettings.ambientGroundColor; ilkSis = RenderSettings.fogColor; ilkYansima = RenderSettings.reflectionIntensity;
            if (gunes != null) { ilkRenk = gunes.color; ilkGuc = gunes.intensity; ilkYon = gunes.transform.rotation; RenderSettings.sun = gunes; }
            kopya = new Material(gok);
            RenderSettings.skybox = kopya;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            surum = Zaman.Surum;
            Uygula(true);
        }

        void OnDestroy()
        {
            RenderSettings.skybox = ilkGok; RenderSettings.ambientMode = ilkOrtam; RenderSettings.ambientSkyColor = ilkUst; RenderSettings.ambientEquatorColor = ilkYan;
            RenderSettings.ambientGroundColor = ilkYer; RenderSettings.fogColor = ilkSis; RenderSettings.reflectionIntensity = ilkYansima;
            if (gunes != null) { gunes.color = ilkRenk; gunes.intensity = ilkGuc; gunes.transform.rotation = ilkYon; }
            Shader.SetGlobalFloat(GeceId, 0f);
            Shader.SetGlobalFloat(PencereId, 0f);
            Zaman.Gece = 0f;
            Destroy(kopya);
        }

        void Update()
        {
            Zaman.Ilerle(Time.deltaTime);
            // Yer altındaki kumarhaneyi gün ışığı değil kendi lambaları aydınlatır: orada ışık hep gündüz ayarında kalır,
            // yoksa gece oradaki insanlar kararır
            var p = KaosPlayer.Local;
            var derinde = p != null && p.transform.position.y < Kampus.KampusKotu.Yukseklik(p.transform.position) + YeraltiYuksekligi;
            var elle = surum != Zaman.Surum || derinde != yeraltinda;
            yeraltinda = derinde;
            if (!elle && Time.unscaledTime < bekleme) return;
            surum = Zaman.Surum;
            Uygula(elle);
        }

        /// <summary>a kenardan b kenara 0'dan 1'e yumuşak geçiş.</summary>
        static float Gecis(float a, float b, float x) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(a, b, x));

        /// <summary>Doğudan doğup güneyden geçen yay. t: 0 doğuş, 1 batış, ötesi ufkun altı.</summary>
        static Vector3 Yay(float t, float yukseklik)
        {
            var a = t * Mathf.PI;
            var dogu = Quaternion.Euler(0f, GunesYonu - 90f, 0f) * Vector3.forward;
            var tepe = Quaternion.Euler(-yukseklik, GunesYonu, 0f) * Vector3.forward;
            return dogu * Mathf.Cos(a) + tepe * Mathf.Sin(a);
        }

        static Vector3 EnAz(Vector3 yon, float y) { yon.y = Mathf.Max(yon.y, y); return yon.normalized; }

        Vector3 GunYonu(float s)
        {
            const float gunduz = Zaman.Batis - Zaman.Dogus;
            return Yay(s >= Zaman.Dogus && s < Zaman.Batis ? (s - Zaman.Dogus) / gunduz : 1f + Mathf.Repeat(s - Zaman.Batis, 24f) / (24f - gunduz), ogleYuksekligi);
        }

        static float Karanlik(float gunYuksekligi) => 1f - Gecis(-0.14f, 0.09f, gunYuksekligi);

        void Uygula(bool hemen)
        {
            bekleme = Time.unscaledTime + Aralik;
            var s = yeraltinda ? Zaman.Baslangic : Zaman.Saat;
            var gun = GunYonu(s);
            var ay = Yay(Mathf.Repeat(s - 19f, 24f) / 12f, 56f);   // 19'da doğar, 7'de batar
            var y = gun.y;
            var gece = Karanlik(y);
            Zaman.Gece = yeraltinda ? Karanlik(GunYonu(Zaman.Saat).y) : gece;

            var h = Hava.Arasi(Geceleyin, Alacakaranlik, Gecis(-0.24f, -0.01f, y));
            h = Hava.Arasi(h, Gunduz, Gecis(0.02f, 0.32f, y));
            var guc = Mathf.Lerp(1f, geceAydinligi, gece);
            RenderSettings.ambientSkyColor = h.ust * guc;
            RenderSettings.ambientEquatorColor = h.yan * guc;
            RenderSettings.ambientGroundColor = h.yer * guc;
            RenderSettings.fogColor = h.ufuk;

            // Tek ışık: güneş sönünce aynı ışık ay olur. Değişim ışık neredeyse sıfırken yapılır, gölgeler sıçramaz.
            var gunRengi = Color.Lerp(new Color(1f, .50f, .24f), new Color(1f, .94f, .82f), Gecis(0f, 0.34f, y));
            if (gunes != null)
            {
                var gunduzMu = y > -0.03f;
                gunes.transform.rotation = Quaternion.LookRotation(-(gunduzMu ? EnAz(gun, 0.07f) : EnAz(ay, 0.25f)));
                gunes.color = gunduzMu ? gunRengi : new Color(.58f, .71f, 1f);
                gunes.intensity = Mathf.Max(0.005f, gunduzMu ? 1.6f * Gecis(-0.02f, 0.26f, y) : 0.5f * geceAydinligi * Gecis(0.04f, 0.2f, -y));
            }

            var kizil = Mathf.Exp(-Mathf.Pow((y - 0.02f) / 0.15f, 2f));
            kopya.SetColor(Tepe, h.tepe);
            kopya.SetColor(Ufuk, h.ufuk);
            kopya.SetColor(Alt, h.alt);
            kopya.SetColor(GunRenk, new Color(gunRengi.r, gunRengi.g, gunRengi.b, Gecis(-0.12f, 0.03f, y)));
            kopya.SetColor(Alaca, new Color(1f, .47f, .22f, kizil));
            kopya.SetVector(GunYon, gun);
            kopya.SetVector(AyYon, ay);
            kopya.SetFloat(GokGece, gece);

            Shader.SetGlobalFloat(GeceId, gece);
            // gece ilerledikçe odaların ışıkları birer birer söner, sabaha karşı geri gelir
            var o = Mathf.Repeat(s + 12f, 24f);
            Shader.SetGlobalFloat(PencereId, 0.8f * Gecis(10.5f, 15f, o) * (1f - Gecis(16.5f, 19.5f, o)));

            // Camların ve arabaların yansıttığı gök pahalı: ara sıra yeniden çekilir, aradaki kararma çarpanla verilir.
            var parlak = (h.tepe.linear.grayscale + h.ufuk.linear.grayscale) * 0.5f + kizil * 0.03f;
            var oran = yansimaParlak > 0f ? parlak / yansimaParlak : 0f;
            if (hemen || (oran < 0.75f || oran > 1.2f) && Time.unscaledTime > yansimaSaati)
            {
                yansimaSaati = Time.unscaledTime + 3f;
                yansimaParlak = parlak;
                oran = 1f;
                DynamicGI.UpdateEnvironment();
            }
            RenderSettings.reflectionIntensity = ilkYansima * Mathf.Clamp01(oran);
        }
    }
}
