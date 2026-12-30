#if DEVELOPMENT_BUILD && !UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using System.Threading.Tasks;
using Kaos.Araclar;
using Kaos.Kampus;
using Kaos.Online;
using Unity.Services.Authentication;
using Unity.Services.Core;
using Unity.Services.Multiplayer;
using UnityEngine;
using Object = UnityEngine.Object;
using Random = UnityEngine.Random;

namespace Kaos.Gorunum
{
    /// <summary>
    /// Paketlenmiş oyunu kendi kendine sınar: KAOS.exe -kaosDene klasör. Sessiz açılır, birkaç yeri iki kalitede gezer, kare süresini ve
    /// hataları rapor.txt'ye yazar, resim çeker, kapanır. İki kopya -kaosOnline kur|gir -kaosOda dosya ile aynı odaya girip araç yakmayı ve
    /// patlamayı karşılaştırır (paket_online.sh). Mikrofonu hiç açmaz. Yalnızca geliştirme paketinde vardır, kişisel ayarlara dokunmaz.
    /// </summary>
    public class PaketDenemesi : MonoBehaviour
    {
        static string klasor;
        static readonly List<string> hatalar = new();
        static string rol, odaDosyasi;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Basla()
        {
            var a = System.Environment.GetCommandLineArgs();
            var i = System.Array.IndexOf(a, "-kaosDene");
            if (i < 0 || i + 1 >= a.Length) return;
            klasor = a[i + 1];
            int r = Array.IndexOf(a, "-kaosOnline"), o = Array.IndexOf(a, "-kaosOda");
            if (r > 0 && o > 0) (rol, odaDosyasi) = (a[r + 1], a[o + 1]);
            Directory.CreateDirectory(klasor);
            AudioListener.pause = true;
            AudioListener.volume = 0f;
            Application.logMessageReceived += (m, iz, t) => { if (t is LogType.Error or LogType.Exception or LogType.Assert && hatalar.Count < 200) hatalar.Add(t + ": " + m + "\n    " + iz.Split('\n')[0]); };
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Kur() { if (klasor != null) DontDestroyOnLoad(new GameObject("PaketDenemesi", typeof(PaketDenemesi))); }

        void Update() { AudioListener.pause = true; AudioListener.volume = 0f; }

        IEnumerator Start()
        {
            var acilis = Time.realtimeSinceStartup;
            while (!KaosPlayer.Local && Time.realtimeSinceStartup < 60f) yield return null;
            if (rol != null) { yield return OnlineDene(); yield break; }
            var y = new StringBuilder($"{SystemInfo.graphicsDeviceName}, {SystemInfo.graphicsDeviceType}, {Screen.width}x{Screen.height}, açılış {acilis:F1} sn\n");
            yield return new WaitForSeconds(2f);
            ScreenCapture.CaptureScreenshot(klasor + "/0-menu.png");
            yield return null; yield return null;
            var p = KaosPlayer.Local;
            p.SetMenu(false);
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = -1;
            foreach (var kalite in new[] { "PC", "Mobile" })
            {
                KaosSettings.DenemeHafif = kalite == "Mobile";
                KaosSettings.ApplyGraphics();
                foreach (var (ad, x, z, yon, saat) in new[] { ("cadde", 784f, -160f, 335f, 16.5f), ("meydan", 556f, -160f, 240f, 18.4f), ("gece", 784f, -160f, 335f, 21.5f), ("muhendislik", 230f, 160f, 20f, 11f) })
                {
                    GeceGunduz.Zaman.Ayarla(saat);
                    p.Teleport(new Vector3(x, KampusKotu.Yukseklik(x, z) + 0.3f, z), Quaternion.Euler(0f, yon, 0f));
                    yield return new WaitForSeconds(1.8f);
                    float top = 0f, enUzun = 0f;
                    var n = 0;
                    while (top < 1.6f) { yield return null; var d = Time.unscaledDeltaTime; top += d; enUzun = Mathf.Max(enUzun, d); n++; }
                    y.AppendLine($"{kalite} {ad}: ort {top / n * 1000f:F1} ms ({n / top:F0} fps), en uzun {enUzun * 1000f:F1} ms");
                    ScreenCapture.CaptureScreenshot($"{klasor}/{kalite}-{ad}.png");
                    yield return null; yield return null;
                }
            }
            y.AppendLine("hata: " + hatalar.Count);
            foreach (var h in hatalar) y.AppendLine(h);
            File.WriteAllText(klasor + "/rapor.txt", y.ToString());
            yield return new WaitForSeconds(0.5f);
            Application.Quit();
        }

        // ------------------------------------------------------------ online
        const BindingFlags Gizli = BindingFlags.Instance | BindingFlags.NonPublic;
        static readonly StringBuilder kayit = new();
        static void Yaz(string s) { kayit.AppendLine($"{DateTime.UtcNow:mm:ss.fff} {rol}: {s}"); File.WriteAllText(klasor + "/rapor.txt", kayit.ToString()); }
        static T Al<T>(object o, string ad) => (T)o.GetType().GetField(ad, Gizli).GetValue(o);
        static void Koy(object o, string ad, object deger) => o.GetType().GetField(ad, Gizli).SetValue(o, deger);
        static void Cagir(object o, string ad) => o.GetType().GetMethod(ad, Gizli, null, Type.EmptyTypes, null).Invoke(o, null);

        static async Task Kimlik()
        {
            var s = new InitializationOptions();
            s.SetProfile("deneme-" + rol);   // iki kopya aynı bilgisayarda ayrı oyuncu olsun
            await UnityServices.InitializeAsync(s);
            await AuthenticationService.Instance.SignInAnonymouslyAsync();
        }

        IEnumerator OnlineDene()
        {
            var p = KaosPlayer.Local;
            p.SetMenu(false);
            KaosSettings.DenemeHafif = true;
            KaosSettings.ApplyGraphics();
            Application.targetFrameRate = 60;
            var kurucu = rol == "kur";
            var park = new Vector3(262f, KampusKotu.Yukseklik(262f, 150f) + 0.3f, 150f);
            p.Teleport(park + (kurucu ? Vector3.zero : Vector3.right * 3f), Quaternion.identity);
            while (!OnlineSistemi.Ornek) yield return null;
            yield return new WaitForSeconds(1f);
            var s = OnlineSistemi.Ornek;
            Koy(s, "konusmaModu", Enum.ToObject(s.GetType().GetField("konusmaModu", Gizli).FieldType, 2));   // mikrofon kapalı
            Koy(s, "ad", kurucu ? "Deneme1" : "Deneme2");
            var kimlik = Kimlik();
            while (!kimlik.IsCompleted) yield return null;
            if (kimlik.IsFaulted) { Yaz("KİMLİK ALINAMADI " + kimlik.Exception.GetBaseException().Message); Application.Quit(); yield break; }
            if (kurucu) Cagir(s, "OdaKur");
            else
            {
                for (var b = Time.realtimeSinceStartup + 45f; !File.Exists(odaDosyasi) && Time.realtimeSinceStartup < b;) yield return null;
                yield return new WaitForSeconds(0.3f);
                Koy(s, "kod", File.Exists(odaDosyasi) ? File.ReadAllText(odaDosyasi) : "");
                Cagir(s, "KodlaGir");
            }
            for (var b = Time.realtimeSinceStartup + 30f; Al<ISession>(s, "oda") == null && Time.realtimeSinceStartup < b;) yield return null;
            if (Al<ISession>(s, "oda") == null) { Yaz("ODA YOK " + Al<string>(s, "bilgi")); Application.Quit(); yield break; }
            if (kurucu) File.WriteAllText(odaDosyasi, Al<ISession>(s, "oda").Code);
            Yaz("odada");
            var uzak = Al<Dictionary<ulong, UzakOyuncu>>(s, "uzaklar");
            for (var b = Time.realtimeSinceStartup + 40f; uzak.Count == 0 && Time.realtimeSinceStartup < b;) yield return null;
            if (uzak.Count == 0) { Yaz("ÖTEKİ OYUNCU GELMEDİ"); Application.Quit(); yield break; }
            var u = uzak.Values.First();
            yield return new WaitForSeconds(1.5f);
            Yaz($"öteki {u.Ad}, uzaklık {Vector3.Distance(u.transform.position, p.transform.position):F1} m, mikrofon {Microphone.devices.Any(Microphone.IsRecording)}");

            // iki tarafın da aynı araçları seçmesi için park sırasına göre
            var araclar = AracDunya.Instance.Gercekler.Where(a => !a.Yandi).OrderBy(a => (a.transform.position - park).sqrMagnitude).ThenBy(a => a.ParkYeri).Take(2).ToArray();
            var no = araclar.Select(a => a.ParkYeri).ToArray();
            // aynı araçlara baksınlar diye kurucu numaraları yazar, giren okur
            if (kurucu) File.WriteAllText(odaDosyasi + ".arac", string.Join(",", no));
            else
            {
                for (var b = Time.realtimeSinceStartup + 6f; !File.Exists(odaDosyasi + ".arac") && Time.realtimeSinceStartup < b;) yield return null;
                yield return new WaitForSeconds(0.2f);
                if (File.Exists(odaDosyasi + ".arac")) no = File.ReadAllText(odaDosyasi + ".arac").Split(',').Select(int.Parse).ToArray();
            }
            Yaz("araçlar " + string.Join(", ", no));
            p.Teleport(park + new Vector3(kurucu ? -14f : -17f, 0f, -14f), Quaternion.Euler(0f, 45f, 0f));
            var bas = Time.time;
            var eski = new string[2];
            var adim = 0;
            var eskiCan = p.Health.Current;
            while (Time.time < bas + 17f)
            {
                var t = Time.time - bas;
                for (var i = 0; i < 2; i++)
                {
                    var a = AracDunya.Instance.Gercekler.FirstOrDefault(v => v.ParkYeri == no[i]);
                    var h = !a ? "yok" : a.Yandi ? "PATLADI" : a.Yaniyor ? "yanıyor" : a.Can.Current < a.Can.Max ? "hasarlı %" + Mathf.RoundToInt(a.Can.Current / a.Can.Max * 20f) * 5 : "sağlam";
                    if (h != eski[i]) Yaz($"araç {i + 1} {eski[i] = h}");
                }
                if (Mathf.Abs(p.Health.Current - eskiCan) > 0.5f) Yaz($"kendi canım {eskiCan:F0} > {eskiCan = p.Health.Current:F0}");
                Arac Bul(int i) => AracDunya.Instance.Gercekler.FirstOrDefault(v => v.ParkYeri == no[i]);
                // kurucu 1. aracı kurşunla (art arda küçük hasar) bitirir
                if (kurucu && adim < 5 && t > 2f + adim * 0.12f) { adim++; if (Bul(0) is { } a) a.Can.TakeDamage(a.Can.Max * 0.21f, p.gameObject); }
                // giren 2. aracı tek darbeyle (roket) bitirir, sonra kurucuyu vurur
                if (!kurucu && adim == 0 && t > 9f) { adim++; if (Bul(1) is { } a) a.Can.TakeDamage(a.Can.Max * 2f, p.gameObject); }
                if (!kurucu && adim == 1 && t > 12f) { adim++; Yaz("ötekine 25 hasar"); Al<Health>(u, "can").TakeDamage(25f, p.gameObject); }
                if (Time.frameCount % 200 == 0) ScreenCapture.CaptureScreenshot($"{klasor}/{rol}-{t:00}.png");
                yield return null;
            }
            yield return SilahDene(p, uzak.Values.FirstOrDefault(), kurucu, park);
            Yaz($"hata: {hatalar.Count}");
            foreach (var h in hatalar) Yaz(h);
            yield return new WaitForSeconds(kurucu ? 3f : 0.5f);
            Application.Quit();
        }

        /// <summary>Karşı karşıya: giren tüfekle kurucuyu vurup öldürür, kurucu karakter değiştirip katanayla saldırır. İki taraf da gördüğünü yazar.</summary>
        IEnumerator SilahDene(KaosPlayer p, UzakOyuncu u, bool kurucu, Vector3 park)
        {
            if (!u) { Yaz("SİLAH DENEMESİ YOK: öteki çıktı"); yield break; }
            // Açık kaldırım: aralarında duvar olmasın (caddeye doğru)
            var kok = new Vector3(784f, 0f, -160f);
            var yonu = new Vector3(-0.815f, 0f, -0.579f);
            void Diz(float uzaklik)
            {
                var y = kok + (kurucu ? Vector3.zero : yonu * uzaklik);
                y.y = KampusKotu.Yukseklik(y.x, y.z) + 0.2f;
                p.Teleport(y, Quaternion.LookRotation(kurucu ? yonu : -yonu));
                Pitch(0f);
            }
            void Pitch(float d) => typeof(PlayerView).GetField("pitch", Gizli).SetValue(p.CameraRig, d);
            Weapon Eline(string ad)
            {
                var i = p.Weapons.All.ToList().FindIndex(w => w.name.StartsWith(ad));
                if (i >= 0) p.Weapons.Equip(i);
                return i >= 0 ? p.Weapons.All[i] : null;
            }
            void Bak()
            {
                var d = u.transform.position + Vector3.up * 1.15f - p.View.transform.position;
                var e = Quaternion.LookRotation(d).eulerAngles;
                p.transform.rotation = Quaternion.Euler(0f, e.y, 0f);
                Pitch(Mathf.DeltaAngle(0f, e.x));
            }
            p.Health.ResetHealth();
            Diz(7f);
            var silah = Eline(kurucu ? "Katana" : "Tufek");
            if (kurucu && Karakter.Karakterler.Ornek) Karakter.Karakterler.Ornek.Sec(2);
            yield return new WaitForSeconds(2.5f);
            Yaz($"silah {(silah ? silah.DisplayName : "YOK")}, ötekinde görünen {Al<string>(u, "silah")}, ötekinin gövdesi {Al<KaosCharacter>(u, "karakter").name}, uzaklık {Vector3.Distance(u.transform.position, p.transform.position):F1}");
            ScreenCapture.CaptureScreenshot($"{klasor}/{rol}-silah-durus.png");
            float bas = Time.time, can = p.Health.Current, uCan = u.CanOrani, sonraki = 0f;
            int atis = 0, savurma = 0;
            var oldu = false;
            var yaklasti = false;
            while (Time.time < bas + 22f)
            {
                var t = Time.time - bas;
                if (Mathf.Abs(p.Health.Current - can) > 0.5f) Yaz($"kendi canım {can:F0} > {can = p.Health.Current:F0}");
                if (u && Mathf.Abs(u.CanOrani - uCan) > 0.01f) Yaz($"ötekinin canı %{uCan * 100f:F0} > %{(uCan = u.CanOrani) * 100f:F0}");
                if (p.Health.IsDead != oldu) Yaz((oldu = p.Health.IsDead) ? $"öldüm, öldüren {p.KillerName}" : "yeniden doğdum");
                // giren: 1-6 sn arası öteki ölene kadar ateş
                if (!kurucu && u && t is > 1f and < 7f && uCan > 0.01f && Time.time > sonraki)
                {
                    sonraki = Time.time + 0.35f;
                    Bak();
                    yield return null;
                    silah.Tick(new HandInput { FirePressed = true, FireHeld = true });
                    if (++atis == 2) ScreenCapture.CaptureScreenshot($"{klasor}/{rol}-ates.png");
                }
                if (kurucu && atis == 0 && t > 1.75f) { atis = 1; ScreenCapture.CaptureScreenshot($"{klasor}/{rol}-vuruluyor.png"); }
                // 14. saniyede iki taraf katana mesafesine gelir, kurucu saldırır
                if (!yaklasti && t > 14f) { yaklasti = true; Diz(1.7f); Eline(kurucu ? "Katana" : "Tufek"); }
                if (kurucu && u && t is > 16f and < 20f && !p.Health.IsDead && Time.time > sonraki)
                {
                    sonraki = Time.time + 0.55f;
                    Bak();
                    yield return null;
                    if (p.Weapons.Current) p.Weapons.Current.Tick(new HandInput { FirePressed = true, FireHeld = true });
                    yield return null;
                    if (p.Weapons.Current) p.Weapons.Current.Tick(new HandInput());
                    if (++savurma == 2) ScreenCapture.CaptureScreenshot($"{klasor}/{rol}-katana.png");
                }
                if (!kurucu && savurma == 0 && t > 16.9f) { savurma = 1; ScreenCapture.CaptureScreenshot($"{klasor}/{rol}-kesiliyor.png"); }
                yield return null;
            }
            Yaz($"silah denemesi bitti: {(kurucu ? $"savurma {savurma}" : $"atış {atis}")}, ötekinde görünen {(u ? Al<string>(u, "silah") : "-")}");
        }
    }
}
#endif
