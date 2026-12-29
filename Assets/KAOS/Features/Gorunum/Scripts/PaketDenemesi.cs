#if DEVELOPMENT_BUILD && !UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using Kaos.Kampus;
using UnityEngine;

namespace Kaos.Gorunum
{
    /// <summary>
    /// Paketlenmiş oyunu kendi kendine sınar: KAOS.exe -kaosDene klasör. Sessiz açılır, birkaç yeri iki kalitede gezer, kare süresini ve
    /// hataları rapor.txt'ye yazar, resim çeker, kapanır. Yalnızca geliştirme paketinde vardır, kişisel ayarlara dokunmaz.
    /// </summary>
    public class PaketDenemesi : MonoBehaviour
    {
        static string klasor;
        static readonly List<string> hatalar = new();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Basla()
        {
            var a = System.Environment.GetCommandLineArgs();
            var i = System.Array.IndexOf(a, "-kaosDene");
            if (i < 0 || i + 1 >= a.Length) return;
            klasor = a[i + 1];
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
                QualitySettings.SetQualityLevel(System.Array.IndexOf(QualitySettings.names, kalite), true);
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
    }
}
#endif
