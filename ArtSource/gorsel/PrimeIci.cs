using System.Linq; using System.Threading.Tasks; using UnityEngine; using Kaos;
public static class PrimeIci
{
    // Prime'ın bölümlerini oyuncu gözünden gezer: her türden birkaç yer.
    public static async Task<string> Cek(string klasor)
    {
        System.IO.Directory.CreateDirectory(klasor); foreach (var f in System.IO.Directory.GetFiles(klasor, "*.png")) System.IO.File.Delete(f); var p = KaosPlayer.Local; p.SetMenu(false); p.Health.ResetHealth(); p.Weapons.Holster(); var b = Object.FindObjectsByType<Kaos.BinaIci.Bina>(FindObjectsInactive.Exclude).First(x => x.name.StartsWith("Prime")); var fl = typeof(Kaos.BinaIci.Bina).GetField("bolumler", (System.Reflection.BindingFlags)36); var l = (Kaos.BinaIci.Bina.Bolum[])fl.GetValue(b); var r = string.Join(", ", l.GroupBy(x => x.tur).Select(g => g.Key + " " + g.Count())) + "\n"; var n = 0;
        var sec = l.Where(x => x.tur == Kaos.BinaIci.Bina.Tur.Lobi).Take(3).Concat(l.Where(x => x.tur == Kaos.BinaIci.Bina.Tur.Koridor && !x.tasinir).Take(1)).Concat(l.Where(x => x.tur == Kaos.BinaIci.Bina.Tur.Oda).Where((x, i) => i % 13 == 0).Take(5));
        foreach (var x in sec) { var k = x.tasinir ? Mathf.Max(0, b.Kat) : x.kat; var m = b.transform.TransformPoint((x.alan.x + x.alan.z) / 2, b.KatKotu(k) + .15f, (x.alan.y + x.alan.w) / 2); var uzun = x.alan.z - x.alan.x > x.alan.w - x.alan.y ? 90 : 0; var uc = b.transform.TransformPoint(uzun == 90 ? x.alan.x + 1.2f : (x.alan.x + x.alan.z) / 2, b.KatKotu(k) + .15f, uzun == 90 ? (x.alan.y + x.alan.w) / 2 : x.alan.y + 1.2f); p.Teleport(uc, Quaternion.Euler(0, b.transform.eulerAngles.y + uzun, 0)); await Awaitable.WaitForSecondsAsync(.7f); ScreenCapture.CaptureScreenshot($"{klasor}/{n++}-{x.tur}.png"); await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync(); r += $"{x.ad} {x.tur} kat {x.kat} oyuncu {p.transform.position:F1} kare {Time.smoothDeltaTime * 1000:F1} ms\n"; }
        p.Weapons.Draw(); return r;
    }
}
