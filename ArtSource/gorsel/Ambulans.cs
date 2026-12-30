using System.Linq; using System.Threading.Tasks; using UnityEngine; using Kaos; using Kaos.Araclar;
public static class Ambulans
{
    // Ambulansa park yerinde biner, rampadan aşağı sürer, lambasını ve sağlık merkezini çeker.
    public static async Task<string> Dene(string klasor)
    {
        System.IO.Directory.CreateDirectory(klasor); var p = KaosPlayer.Local; p.SetMenu(false); p.Health.ResetHealth(); Kaos.GeceGunduz.Zaman.Ayarla(10.5f); var r = "";
        p.Teleport(new Vector3(303, 8, 273), Quaternion.Euler(0, 140, 0)); await Awaitable.WaitForSecondsAsync(2); r += $"revakta zemin {p.transform.position.y:F2}\n"; ScreenCapture.CaptureScreenshot(klasor + "/1-revak.png"); await Awaitable.WaitForSecondsAsync(.2f);
        var a = AracDunya.Instance.Gercekler.FirstOrDefault(v => v.name.StartsWith("Ambulans")); if (!a) return r + "ambulans yok: " + string.Join(",", AracDunya.Instance.Gercekler.Select(v => v.name)); r += $"ambulans {a.transform.position} egim {Vector3.Angle(a.transform.up, Vector3.up):F1}, {a.Prompt}\n";
        a.Interact(p); await Awaitable.WaitForSecondsAsync(1.9f); if (Arac.Surulen != a) return r + "binilemedi"; ScreenCapture.CaptureScreenshot(klasor + "/2-surucu.png"); var b = a.transform.position; float t = Time.time, en = 0; int yan = 0, kare = 0; var tl = a.GetComponent<TepeLambasi>(); var isik = a.GetComponentsInChildren<Transform>(true).Where(x => x.name is "Isik1" or "Isik2").ToArray();
        while (Time.time < t + 4) { await Awaitable.EndOfFrameAsync(); a.Sur(.55f, 0, false); en = Mathf.Max(en, a.Fizik.Hiz); kare++; if (isik.Any(x => x.gameObject.activeSelf)) yan++; if (kare == 60) ScreenCapture.CaptureScreenshot(klasor + "/3-suruyor.png"); }
        r += $"yol {(a.transform.position - b).magnitude:F1} m, hiz {en * 3.6f:F0} km/s, kot {b.y:F2}>{a.transform.position.y:F2}, can {a.Can.Current}/{a.Can.Max}, lamba yanik {yan}/{kare} kare, isik {isik.Length}\n"; ScreenCapture.CaptureScreenshot(klasor + "/4-son.png"); await Awaitable.WaitForSecondsAsync(.2f); a.In(); return r;
    }
}
