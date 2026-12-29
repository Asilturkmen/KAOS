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

        const float GunesGucu = 2.55f, AyGucu = 1.05f, HavaYogunlugu = 0.00027f;
        const float Aralik = 0.2f, GunesYonu = 145f, YeraltiYuksekligi = -6f;   // öğlen güneş güneydoğuda, sahnenin ilk hâlindeki gibi

        static readonly int GeceId = Shader.PropertyToID("_KaosGece"), PencereId = Shader.PropertyToID("_KaosPencere");
        static readonly int Tepe = Shader.PropertyToID("_KaosGokTepe"), Ufuk = Shader.PropertyToID("_KaosGokUfuk"), Alt = Shader.PropertyToID("_KaosGokAlt"), GunRenk = Shader.PropertyToID("_KaosGokGun"),
            Alaca = Shader.PropertyToID("_KaosGokAlaca"), GunYon = Shader.PropertyToID("_KaosGunYon"), AyYon = Shader.PropertyToID("_AyYon"), GokGece = Shader.PropertyToID("_Gece"),
            Hava_ = Shader.PropertyToID("_KaosHava"), BulutIsik = Shader.PropertyToID("_KaosBulutIsik"), BulutGolge = Shader.PropertyToID("_KaosBulutGolge");

        struct Hava
        {
            public Color tepe, ufuk, alt, ust, yan, yer;   // gök: tepe, ufuk (sis), altı; ortam ışığı: üst, yan, yer
            public static Hava Arasi(in Hava a, in Hava b, float t) => new()
            {
                tepe = Color.Lerp(a.tepe, b.tepe, t), ufuk = Color.Lerp(a.ufuk, b.ufuk, t), alt = Color.Lerp(a.alt, b.alt, t),
                ust = Color.Lerp(a.ust, b.ust, t), yan = Color.Lerp(a.yan, b.yan, t), yer = Color.Lerp(a.yer, b.yer, t),
            };
        }

        // Gölge gökten gelen mavi ışıkla, güneşli yüz sıcak güneşle dolar: ikisinin arası bilerek açık tutulur, dümdüz görünen gündüz buradan geliyordu
        static readonly Hava Gunduz = new() { tepe = new(.16f, .38f, .74f), ufuk = new(.66f, .78f, .90f), alt = new(.52f, .60f, .66f), ust = new(.60f, .71f, .88f), yan = new(.53f, .57f, .63f), yer = new(.37f, .35f, .29f) };
        static readonly Hava Alacakaranlik = new() { tepe = new(.17f, .24f, .48f), ufuk = new(.79f, .56f, .42f), alt = new(.36f, .30f, .33f), ust = new(.47f, .48f, .64f), yan = new(.50f, .42f, .44f), yer = new(.29f, .24f, .21f) };
        static readonly Hava Geceleyin = new() { tepe = new(.040f, .070f, .175f), ufuk = new(.115f, .165f, .285f), alt = new(.06f, .08f, .14f), ust = new(.39f, .45f, .58f), yan = new(.33f, .37f, .47f), yer = new(.22f, .22f, .25f) };

        Light gunes;
        Material kopya;
        bool yeraltinda;
        float bekleme, yansimaSaati, yansimaParlak;
        int surum;
        float golgeGucu;

        // sahnenin ilk hâli
        Material ilkGok; AmbientMode ilkOrtam; Color ilkUst, ilkYan, ilkYer, ilkSis, ilkRenk; bool ilkSisAcik; float ilkYansima, ilkGuc; Quaternion ilkYon;

        void Awake()
        {
            Zaman.Ayarla(Zaman.Baslangic);
            gunes = RenderSettings.sun;
            if (gunes == null) foreach (var l in FindObjectsByType<Light>()) if (l.type == LightType.Directional) { gunes = l; break; }
            ilkGok = RenderSettings.skybox; ilkOrtam = RenderSettings.ambientMode; ilkUst = RenderSettings.ambientSkyColor; ilkYan = RenderSettings.ambientEquatorColor;
            ilkYer = RenderSettings.ambientGroundColor; ilkSis = RenderSettings.fogColor; ilkSisAcik = RenderSettings.fog; ilkYansima = RenderSettings.reflectionIntensity;
            if (gunes != null) { ilkRenk = gunes.color; ilkGuc = gunes.intensity; ilkYon = gunes.transform.rotation; RenderSettings.sun = gunes; }
            kopya = new Material(gok);
            RenderSettings.skybox = kopya;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.fog = false;   // uzaklık rengini tek yerden Gorunum/Hava.shader verir
            surum = Zaman.Surum;
            Uygula(true);
        }

        void OnDestroy()
        {
            RenderSettings.skybox = ilkGok; RenderSettings.ambientMode = ilkOrtam; RenderSettings.ambientSkyColor = ilkUst; RenderSettings.ambientEquatorColor = ilkYan;
            RenderSettings.ambientGroundColor = ilkYer; RenderSettings.fogColor = ilkSis; RenderSettings.fog = ilkSisAcik; RenderSettings.reflectionIntensity = ilkYansima;
            if (gunes != null) { gunes.color = ilkRenk; gunes.intensity = ilkGuc; gunes.transform.rotation = ilkYon; }
            Shader.SetGlobalFloat(GeceId, 0f);
            Shader.SetGlobalFloat(PencereId, 0f);
            Shader.SetGlobalVector(Hava_, Vector4.zero);
            Zaman.Gece = 0f;
            Destroy(kopya);
        }

        void Update()
        {
            Zaman.Ilerle(Time.deltaTime);
            Gorunum.Gorunum.Bulutlar(golgeGucu);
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

        // Renk alanları doğrusal uzayda verilir: gölgelendirici bunları çevirmeden kullanır
        static void Renk(int ad, Color c, float a) { var l = c.linear; Shader.SetGlobalVector(ad, new Vector4(l.r, l.g, l.b, a)); }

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
            var gunRengi = Color.Lerp(new Color(1f, .46f, .20f), new Color(1f, .945f, .85f), Gecis(-0.02f, 0.42f, y));
            var gunduzMu = y > -0.03f;
            var gunGucu = Gecis(-0.02f, 0.24f, y);
            if (gunes != null)
            {
                gunes.transform.rotation = Quaternion.LookRotation(-(gunduzMu ? EnAz(gun, 0.07f) : EnAz(ay, 0.25f)));
                gunes.color = gunduzMu ? gunRengi : new Color(.68f, .79f, 1f);
                gunes.intensity = Mathf.Max(0.005f, gunduzMu ? GunesGucu * gunGucu : AyGucu * geceAydinligi * Gecis(0.04f, 0.2f, -y));
            }

            var kizil = Mathf.Exp(-Mathf.Pow((y - 0.02f) / 0.15f, 2f));
            Renk(Tepe, h.tepe, 1f);
            Renk(Ufuk, h.ufuk, 1f);
            Renk(Alt, h.alt, 1f);
            Renk(GunRenk, gunRengi, Gecis(-0.12f, 0.03f, y));
            Renk(Alaca, new Color(1f, .47f, .22f), kizil);
            Shader.SetGlobalVector(GunYon, new Vector4(gun.x, gun.y, gun.z, y > -0.1f ? 1f : 0f));
            kopya.SetVector(AyYon, ay);
            kopya.SetFloat(GokGece, gece);

            // Bulutun güneşe bakan yüzü ve gölge yüzü. Batarken önce taban kızarır, gece ay ışığıyla belli belirsiz kalır.
            var bulutGun = Color.Lerp(new Color(1f, .42f, .20f), new Color(1f, .97f, .92f), Gecis(0.0f, 0.30f, y)).linear * Mathf.Lerp(0.05f, 1.05f, Gecis(-0.14f, 0.20f, y));
            var bulutGolge = Color.Lerp(h.tepe.linear, h.ufuk.linear, 0.55f) * Mathf.Lerp(0.72f, 0.60f, gece);
            Shader.SetGlobalVector(BulutIsik, Color.Lerp(bulutGun, new Color(.040f, .055f, .095f), gece));
            Shader.SetGlobalVector(BulutGolge, bulutGolge);
            golgeGucu = 0.62f * Gecis(0.05f, 0.35f, y);

            // Hava: öğlen berrak, sabah ve akşam tozlu, gece sakin. Yeraltında kapalı.
            var pus = Mathf.Lerp(1f, 1.9f, kizil) * Mathf.Lerp(1f, 1.15f, gece);
            Shader.SetGlobalVector(Hava_, yeraltinda ? Vector4.zero : new Vector4(HavaYogunlugu * pus, 1f / 420f, 25f, KaosSettings.LightGraphics || !gunduzMu ? 0f : Mathf.Lerp(0.0014f, 0.0100f, Mathf.Clamp01(1f - Gecis(0.12f, 0.50f, y) + kizil * 0.4f)) * Gecis(-0.02f, 0.10f, y)));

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
